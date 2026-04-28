#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Codex batch runner for resident clinical-question notes.

CSV format:
クリニカルクエスチョン,説明,保存先ディレクトリ

Example:
発熱患者で抗菌薬を始める前に何を確認するか,培養採取・重症度・感染巣推定・抗菌薬開始判断を整理する,content/03_感染症・抗菌薬/抗菌薬総論

Usage:
python gen_article.py --csv scripts/questions.sample.csv --workers 3
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from threading import Lock


INVALID_FILENAME_CHARS = r'[\\/:*?"<>|]'
DEFAULT_CODEX_BIN = r"C:\Users\mtmoi\AppData\Roaming\npm\codex.cmd"
VAULT_ROOT_REL = "content"
DIAGRAM_ROOT_REL = "content/assets/diagrams"

print_lock = Lock()


def log_print(message: str) -> None:
    with print_lock:
        print(message, flush=True)


def strip_wikilink_title(raw: str) -> str:
    raw = raw.strip()
    match = re.fullmatch(r"\[\[(.+?)\]\]", raw)
    return match.group(1).strip() if match else raw


def safe_filename(name: str) -> str:
    name = re.sub(INVALID_FILENAME_CHARS, "_", name)
    name = re.sub(r"\s+", " ", name)
    return name.strip()


def normalize_relative_dir(raw_dir: str) -> str:
    raw_dir = raw_dir.strip().replace("\\", "/").strip("/")
    if not raw_dir:
        raise ValueError("保存先ディレクトリが空です")
    path = Path(raw_dir)
    if path.is_absolute():
        raise ValueError(f"絶対パスは使えません: {raw_dir}")
    if ".." in path.parts:
        raise ValueError(f"'..' を含むパスは使えません: {raw_dir}")
    if path.parts[0] != VAULT_ROOT_REL:
        raise ValueError(f"保存先は content/ 配下にしてください: {raw_dir}")
    return raw_dir


def resolve_codex_bin(codex_bin: str) -> str:
    if codex_bin:
        candidate = Path(codex_bin)
        if candidate.exists():
            return str(candidate)
        found = shutil.which(codex_bin)
        if found:
            return found

    default_path = Path(DEFAULT_CODEX_BIN)
    if default_path.exists():
        return str(default_path)

    for name in ["codex.cmd", "codex.exe", "codex"]:
        found = shutil.which(name)
        if found:
            return found

    raise FileNotFoundError(
        "codex 実行ファイルが見つかりません。--codex-bin で codex.cmd のパスを指定してください。"
    )


def default_codex_args(extra_args: list[str]) -> list[str]:
    args = list(extra_args)
    if "--skip-git-repo-check" not in args:
        args.append("--skip-git-repo-check")
    if "--full-auto" not in args:
        args.append("--full-auto")
    return args


def read_tasks(csv_path: Path) -> list[dict]:
    tasks: list[dict] = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        for row_index, row in enumerate(reader, start=1):
            if not row or all(not col.strip() for col in row):
                continue
            if len(row) < 3:
                log_print(f"[WARN] {row_index}行目は列数不足のためスキップ: {row}")
                continue

            title_raw = row[0].strip()
            description = row[1].strip()
            output_dir_raw = row[2].strip()

            if title_raw.lower() in {"title", "question", "クリニカルクエスチョン", "記事タイトル"}:
                continue
            if not title_raw:
                log_print(f"[WARN] {row_index}行目はタイトル空欄のためスキップ")
                continue

            try:
                output_dir = normalize_relative_dir(output_dir_raw)
            except ValueError as exc:
                log_print(f"[WARN] {row_index}行目をスキップ: {exc}")
                continue

            title = strip_wikilink_title(title_raw)
            tasks.append(
                {
                    "row_index": row_index,
                    "title_raw": title_raw,
                    "title": title,
                    "description": description,
                    "output_dir": output_dir,
                }
            )
    return tasks


def build_article_prompt(
    *,
    title_raw: str,
    title: str,
    description: str,
    output_file: str,
    output_dir: str,
    diagram_save_dir: str,
    diagram_markdown_dir: str,
    image_prefix: str,
    max_sources: int,
    image_count: str,
    parallel_safe: bool,
) -> str:
    moc_instruction = (
        "このジョブは並列実行される可能性があります。MOCの大規模更新は避け、本文末尾のMOC更新候補に留めてください。"
        if parallel_safe
        else "必要最小限のMOC更新を行ってください。"
    )

    return f"""
このプロジェクトの Skills を使って、研修医向けクリニカルクエスチョン記事を1本作成してください。

# 対象
- クリニカルクエスチョン: {title_raw}
- 実タイトル: {title}
- 説明: {description}

# 保存先
- 保存先ディレクトリ: {output_dir}
- 記事ファイル: {output_file}
- 図解保存先: {diagram_save_dir}
- Markdown画像リンク用ディレクトリ: {diagram_markdown_dir}
- 図解ファイル接頭辞: {image_prefix}

# 絶対条件
1. 文字化けを残さない。Markdown、引用、図解内テキスト、ログに mojibake や読めない文字列が混入した場合は修正する。
2. `content/80_テンプレート/Template｜クリニカルクエスチョン.md` と同じfrontmatter・見出し構成で書く。
3. 英語圏・国際資料だけでなく、日本の診療ガイドライン、厚生労働省、PMDA、国内学会、医薬品添付文書も同時に調べる。
4. 日本と海外で推奨、薬剤、用量、制度、保険適用、運用が違う場合は「日本での注意」として明示する。
5. 参考文献は最大 {max_sources} 件を目安に、本文中引用 [1], [2] と対応させ、URLまたはDOIを必ず含める。
6. 医療内容は教育目的の一般的整理として書き、個別患者への診断・治療指示として断定しない。
7. 記事完成後に必ず `$imagegen` を使い、関連図解を {image_count} 個生成する。
8. SVG、Mermaid、HTML/CSS、Canvas、ASCIIアート、PowerPoint、手書き風のコード生成図、その他のベクター/コードネイティブ図解で代替することを完全に禁止する。
9. 図解は `$imagegen` で生成したラスター画像だけを使う。保存形式は原則 `.png` とし、必要な場合のみ `.webp` または `.jpg` を使う。
10. 図解は `図解保存先` に保存し、本文の「図解」セクションおよび理解に自然な位置へ添付する。
11. 図解ファイル名は `{image_prefix}_01.png`, `{image_prefix}_02.png`, `{image_prefix}_03.png` のようにする。
12. `$imagegen` の生成物をプロジェクト内へ移動・保存してからMarkdownリンクを張る。`$CODEX_HOME` など外部既定保存先だけを参照してはならない。
13. Markdownリンクは `![日本語alt]({diagram_markdown_dir}/{image_prefix}_01.png)` の形式にする。
14. 画像リンクを挿入する前に、画像ファイルが実在することを確認する。
15. 画像生成に失敗した場合は、存在しない画像リンクを挿入せず、「$imagegenで生成する図解案」としてプロンプトを残す。SVGやMermaidで穴埋めしてはならない。
16. {moc_instruction}

# $imagegen図解方針
- 1枚目: CQ全体の判断フローまたは概念地図
- 2枚目: 見逃し・鑑別・検査・治療のアルゴリズム
- 3枚目: 必要に応じて患者説明、薬剤注意、重症度分類、比較表
- 図解は必ず `$imagegen` で生成する。SVG、Mermaid、HTML/CSS、Canvas、Graphviz、PlantUML、Markdown表の画像代替は禁止。
- 図解は研修医が一目で使える日本語ラスターインフォグラフィックにする。
- 図解内テキストも文字化けがないか確認する。

# 最終報告
- 作成・更新した記事ファイル
- 作成した図解ファイル
- 確認した日本の主要ソース
- 確認した海外・国際主要ソース
""".strip()


def build_moc_prompt(output_dirs: list[str]) -> str:
    dirs_text = "\n".join(f"- {d}" for d in sorted(set(output_dirs)))
    return f"""
今回のバッチ生成後に、研修医向けObsidian vaultを整理してください。

# 対象ディレクトリ
{dirs_text}

# 実行要件
1. 文字化けがないか確認する。
2. 生成記事のMOC更新候補を見て、該当する `content/00_MOC/MOC｜*.md` に必要最小限のリンクを追加する。
3. 未作成ノートへの wikilink は作らない。
4. 図解リンクが `$imagegen` で生成された `content/assets/diagrams/` 配下の実在ラスター画像ファイルを参照しているか確認する。
5. SVG、Mermaid、HTML/CSS、Canvas、Graphviz、PlantUMLなどのコード/ベクター図解リンクがあれば、公開不可の問題として報告する。
6. 大規模リライトは避ける。

# 最終報告
- 更新したMOC
- 修正したリンク
- 見つけた問題
""".strip()


def run_codex(
    *,
    codex_bin: str,
    prompt: str,
    cwd: Path,
    log_path: Path,
    extra_args: list[str],
    timeout: int | None,
) -> tuple[int, str, str]:
    cmd = [codex_bin, "exec", *extra_args, "-"]
    started = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with log_path.open("w", encoding="utf-8", newline="\n") as logf:
        logf.write(f"[START] {started}\n")
        logf.write(f"[CWD] {cwd}\n")
        logf.write(f"[COMMAND] {' '.join(cmd)} <STDIN_PROMPT>\n")
        logf.write("=" * 80 + "\n")
        logf.write(prompt)
        logf.write("\n" + "=" * 80 + "\n\n")

        try:
            proc = subprocess.run(
                cmd,
                cwd=str(cwd),
                input=prompt,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
            )
        except subprocess.TimeoutExpired as exc:
            logf.write("[TIMEOUT]\n")
            logf.write(str(exc))
            return 124, "", str(exc)
        except Exception as exc:
            logf.write("[EXCEPTION]\n")
            logf.write(repr(exc))
            return 1, "", repr(exc)

        logf.write("[STDOUT]\n")
        logf.write(proc.stdout or "")
        logf.write("\n\n[STDERR]\n")
        logf.write(proc.stderr or "")
        logf.write("\n")
        return proc.returncode, proc.stdout or "", proc.stderr or ""


def prepare_task(
    *,
    task: dict,
    index: int,
    total: int,
    project_root: Path,
    logs_dir: Path,
    max_sources: int,
    image_count: str,
    parallel_safe: bool,
) -> dict:
    title = task["title"]
    safe_title = safe_filename(title)
    output_dir = task["output_dir"]
    output_dir_abs = project_root / output_dir
    output_file_abs = output_dir_abs / f"{safe_title}.md"
    output_file_rel = output_file_abs.relative_to(project_root).as_posix()

    diagram_dir_abs = project_root / DIAGRAM_ROOT_REL / safe_title
    diagram_save_dir_rel = diagram_dir_abs.relative_to(project_root).as_posix()
    diagram_markdown_dir = os.path.relpath(diagram_dir_abs, start=output_dir_abs).replace("\\", "/")

    output_dir_abs.mkdir(parents=True, exist_ok=True)
    diagram_dir_abs.mkdir(parents=True, exist_ok=True)

    prompt = build_article_prompt(
        title_raw=task["title_raw"],
        title=title,
        description=task["description"],
        output_file=output_file_rel,
        output_dir=output_dir,
        diagram_save_dir=diagram_save_dir_rel,
        diagram_markdown_dir=diagram_markdown_dir,
        image_prefix=safe_title,
        max_sources=max_sources,
        image_count=image_count,
        parallel_safe=parallel_safe,
    )

    return {
        "index": index,
        "total": total,
        "title": title,
        "output_dir": output_dir,
        "output_file_abs": output_file_abs,
        "output_file_rel": output_file_rel,
        "prompt": prompt,
        "log_path": logs_dir / f"{index:03d}_{safe_title}.log",
    }


def run_one_task(
    *,
    prepared: dict,
    codex_bin: str,
    project_root: Path,
    extra_args: list[str],
    retries: int,
    delay: float,
    timeout: int | None,
) -> dict:
    title = prepared["title"]
    log_print(f"[RUN ] {prepared['index']}/{prepared['total']} {title}")
    log_print(f"      -> {prepared['output_file_rel']}")

    last_rc = 1
    last_stderr = ""
    for attempt in range(1, retries + 2):
        if attempt > 1:
            log_print(f"[RETRY] {title} attempt={attempt}")
        rc, _stdout, stderr = run_codex(
            codex_bin=codex_bin,
            prompt=prepared["prompt"],
            cwd=project_root,
            log_path=prepared["log_path"],
            extra_args=extra_args,
            timeout=timeout,
        )
        last_rc = rc
        last_stderr = stderr
        if rc == 0:
            log_print(f"[ OK ] {title}")
            return {"ok": True, "title": title, "exit_code": 0, "log": prepared["log_path"].as_posix()}
        log_print(f"[FAIL] {title} exit={rc}")
        if delay > 0:
            time.sleep(delay)

    return {
        "ok": False,
        "title": title,
        "exit_code": last_rc,
        "log": prepared["log_path"].as_posix(),
        "stderr_tail": "\n".join((last_stderr or "").splitlines()[-8:]),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Codex batch jobs from a resident CQ CSV.")
    parser.add_argument("--csv", required=True, help="入力CSV。形式: クリニカルクエスチョン,説明,保存先ディレクトリ")
    parser.add_argument("--workdir", default=".", help="resident-question-knowledge-base のルート。既定はカレントディレクトリ")
    parser.add_argument("--codex-bin", default=DEFAULT_CODEX_BIN, help=f"codex.cmd のパス。既定: {DEFAULT_CODEX_BIN}")
    parser.add_argument("--workers", type=int, default=1, help="並列実行数。デフォルト: 1")
    parser.add_argument("--retries", type=int, default=1, help="失敗時の再試行回数。デフォルト: 1")
    parser.add_argument("--delay", type=float, default=0.0, help="リトライ間の待機秒数。デフォルト: 0")
    parser.add_argument("--timeout", type=int, default=None, help="1タスクあたりのタイムアウト秒数。未指定なら無制限")
    parser.add_argument("--skip-existing", action="store_true", help="既存記事があればスキップ")
    parser.add_argument("--dry-run", action="store_true", help="Codexを実行せずタスクだけ表示")
    parser.add_argument("--max-sources", type=int, default=10, help="参考文献の最大目安数。デフォルト: 10")
    parser.add_argument("--image-count", default="2-3", help="1記事あたりの図解数。デフォルト: 2-3")
    parser.add_argument("--extra-codex-arg", action="append", default=[], help="codex exec に追加で渡す引数。複数指定可")
    parser.add_argument("--no-final-moc-pass", action="store_true", help="最後のMOC整理ジョブを実行しない")
    args = parser.parse_args()

    if args.workers < 1:
        print("[ERROR] --workers は1以上にしてください")
        return 1

    project_root = Path(args.workdir).resolve()
    csv_path = Path(args.csv).resolve()
    if not project_root.exists():
        print(f"[ERROR] workdir が見つかりません: {project_root}")
        return 1
    if not csv_path.exists():
        print(f"[ERROR] CSV が見つかりません: {csv_path}")
        return 1

    try:
        codex_bin = resolve_codex_bin(args.codex_bin)
    except FileNotFoundError as exc:
        print(f"[ERROR] {exc}")
        return 1

    tasks = read_tasks(csv_path)
    if not tasks:
        print("[ERROR] 有効なタスクがありません。")
        return 1

    logs_dir = project_root / "logs" / "codex_batch"
    logs_dir.mkdir(parents=True, exist_ok=True)
    (project_root / DIAGRAM_ROOT_REL).mkdir(parents=True, exist_ok=True)
    extra_args = default_codex_args(args.extra_codex_arg)

    prepared_tasks: list[dict] = []
    skipped: list[str] = []
    for index, task in enumerate(tasks, start=1):
        prepared = prepare_task(
            task=task,
            index=index,
            total=len(tasks),
            project_root=project_root,
            logs_dir=logs_dir,
            max_sources=args.max_sources,
            image_count=args.image_count,
            parallel_safe=args.workers > 1,
        )
        if args.skip_existing and prepared["output_file_abs"].exists():
            skipped.append(prepared["output_file_rel"])
            log_print(f"[SKIP] {prepared['output_file_rel']}")
            continue
        prepared_tasks.append(prepared)

    log_print(f"[INFO] workdir: {project_root}")
    log_print(f"[INFO] csv: {csv_path}")
    log_print(f"[INFO] codex: {codex_bin}")
    log_print(f"[INFO] workers: {args.workers}")
    log_print(f"[INFO] timeout: {'none' if args.timeout is None else args.timeout}")
    log_print(f"[INFO] tasks: {len(prepared_tasks)}")

    if args.dry_run:
        for prepared in prepared_tasks:
            log_print(f"- {prepared['title']} -> {prepared['output_file_rel']}")
        return 0

    succeeded: list[dict] = []
    failed: list[dict] = []
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = [
            executor.submit(
                run_one_task,
                prepared=prepared,
                codex_bin=codex_bin,
                project_root=project_root,
                extra_args=extra_args,
                retries=args.retries,
                delay=args.delay,
                timeout=args.timeout,
            )
            for prepared in prepared_tasks
        ]
        for future in as_completed(futures):
            result = future.result()
            (succeeded if result["ok"] else failed).append(result)

    if failed:
        failed_path = logs_dir / "failed_tasks.tsv"
        with failed_path.open("w", encoding="utf-8", newline="\n") as handle:
            handle.write("title\texit_code\tlog\tstderr_tail\n")
            for item in failed:
                tail = (item.get("stderr_tail") or "").replace("\n", "\\n")
                handle.write(f"{item['title']}\t{item['exit_code']}\t{item['log']}\t{tail}\n")

    if succeeded and not args.no_final_moc_pass:
        moc_prompt = build_moc_prompt([p["output_dir"] for p in prepared_tasks])
        moc_log = logs_dir / "999_final_moc_pass.log"
        log_print("[RUN ] Final MOC pass")
        rc, _stdout, stderr = run_codex(
            codex_bin=codex_bin,
            prompt=moc_prompt,
            cwd=project_root,
            log_path=moc_log,
            extra_args=extra_args,
            timeout=args.timeout,
        )
        if rc == 0:
            log_print("[ OK ] Final MOC pass")
        else:
            log_print(f"[FAIL] Final MOC pass exit={rc}")
            if stderr:
                log_print("\n".join(stderr.splitlines()[-8:]))

    log_print("\n=== Batch finished ===")
    log_print(f"Total CSV tasks: {len(tasks)}")
    log_print(f"To run: {len(prepared_tasks)}")
    log_print(f"Succeeded: {len(succeeded)}")
    log_print(f"Skipped: {len(skipped)}")
    log_print(f"Failed: {len(failed)}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
