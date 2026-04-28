from __future__ import annotations

import argparse
import re
from pathlib import Path


REQUIRED_FRONTMATTER = {
    "title",
    "description",
    "aliases",
    "tags",
    "question",
    "clinical_area",
    "audience",
    "evidence_level",
    "created",
    "updated",
    "enableToc",
}

REQUIRED_SECTIONS = [
    "クリニカルクエスチョン",
    "まず結論",
    "判断の型",
    "初期対応",
    "鑑別・見逃し",
    "検査",
    "治療・マネジメント",
    "図解",
    "指導医に確認するポイント",
    "患者説明",
    "ピットフォール",
    "関連ノート",
    "MOC更新候補",
    "参考文献",
    "更新ログ",
]


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def frontmatter_keys(text: str) -> set[str]:
    if not text.startswith("---\n"):
        return set()
    end = text.find("\n---", 4)
    if end < 0:
        return set()
    keys: set[str] = set()
    for line in text[4:end].splitlines():
        if ":" in line and not line.startswith((" ", "\t", "-")):
            keys.add(line.split(":", 1)[0].strip())
    return keys


def section_body(text: str, heading: str) -> str:
    match = re.search(rf"^##\s+{re.escape(heading)}\s*$", text, re.M)
    if not match:
        return ""
    start = match.end()
    next_heading = re.search(r"^##\s+", text[start:], re.M)
    end = start + next_heading.start() if next_heading else len(text)
    return text[start:end].strip()


def citation_numbers(text: str) -> set[str]:
    return set(re.findall(r"\[(\d+)\]", text))


def reference_numbers(text: str) -> set[str]:
    refs = section_body(text, "参考文献")
    return set(re.findall(r"^\[(\d+)\]", refs, re.M))


def wikilinks(text: str) -> set[str]:
    return set(re.findall(r"\[\[([^\]#|]+)", text))


def image_links(text: str) -> list[str]:
    return re.findall(r"!\[[^\]]+\]\(([^)]+)\)", text)


def fenced_diagram_blocks(text: str) -> list[str]:
    return re.findall(r"```(?:mermaid|svg|html|css|graphviz|dot|plantuml|canvas)\b", text, re.I)


def has_mojibake(text: str) -> bool:
    patterns = ["縺", "繧", "譁", "荳", "邱", "�"]
    return any(pattern in text for pattern in patterns)


def note_stems(root: Path) -> set[str]:
    return {p.stem for p in root.rglob("*.md")}


def check_file(path: Path, root: Path, stems: set[str]) -> list[str]:
    text = read_text(path)
    issues: list[str] = []

    if (
        path.name.startswith("MOC｜")
        or path.name.startswith("Template｜")
        or path.name.startswith("Inbox｜")
        or path.name.startswith("Draft｜")
        or "80_テンプレート" in path.parts
    ):
        return issues

    if has_mojibake(text):
        issues.append("possible mojibake detected")

    missing_fm = REQUIRED_FRONTMATTER - frontmatter_keys(text)
    if missing_fm:
        issues.append("missing frontmatter: " + ", ".join(sorted(missing_fm)))

    for section in REQUIRED_SECTIONS:
        if f"## {section}" not in text:
            issues.append(f"missing section: {section}")

    safety_words = ["教育", "個別患者", "上級医", "専門科"]
    if not all(word in text for word in safety_words):
        issues.append("missing clinical safety disclaimer or consultation language")

    for section in ["まず結論", "鑑別・見逃し", "図解", "指導医に確認するポイント", "ピットフォール"]:
        body = section_body(text, section)
        if len(body) < 10:
            issues.append(f"section appears empty: {section}")

    imgs = image_links(text)
    if len(imgs) < 2:
        issues.append(f"expected 2-3 image links, found {len(imgs)}")
    for img in imgs:
        if re.search(r"\.(svg|html?|css|mmd|mermaid|dot|gv|puml)(?:$|[?#])", img, re.I):
            issues.append(f"vector/code-native diagram is forbidden; use $imagegen raster image: {img}")
        if not re.search(r"\.(png|jpe?g|webp)(?:$|[?#])", img, re.I):
            issues.append(f"image should be a raster file generated via $imagegen: {img}")
        candidate = (path.parent / img).resolve()
        try:
            candidate.relative_to(root.resolve())
        except ValueError:
            issues.append(f"image outside content root: {img}")
            continue
        if "assets" not in candidate.parts or "diagrams" not in candidate.parts:
            issues.append(f"image should be under content/assets/diagrams: {img}")
        if not candidate.exists():
            issues.append(f"missing image file: {img}")

    if fenced_diagram_blocks(text):
        issues.append("code-native diagram block detected; SVG/Mermaid/HTML/CSS/Graphviz/PlantUML diagrams are forbidden")

    cites = citation_numbers(text)
    refs = reference_numbers(text)
    if not refs:
        issues.append("missing numbered references")
    elif not (cites & refs):
        issues.append("no in-text citation matching references")

    refs_body = section_body(text, "参考文献")
    if refs and not re.search(r"https?://|doi\.org", refs_body, re.I):
        issues.append("references lack URL or DOI")

    if not re.search(r"日本|国内|厚生労働省|PMDA|添付文書|日本.+学会", text):
        issues.append("missing Japanese guideline/source consideration")
    if not re.search(r"海外|国際|WHO|CDC|NICE|IDSA|AHA|ACC|ESC|guideline|review", text, re.I):
        issues.append("missing overseas/international source consideration")

    for link in wikilinks(text):
        if link not in stems:
            issues.append(f"wikilink target not found: {link}")

    try:
        path.relative_to(root)
    except ValueError:
        issues.append("file outside content root")

    return issues


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default="content")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    markdown_files = sorted(root.rglob("*.md"))
    stems = note_stems(root)

    total_issues = 0
    for path in markdown_files:
        issues = check_file(path, root, stems)
        if issues:
            total_issues += len(issues)
            print(f"\n{path.relative_to(root).as_posix()}")
            for issue in issues:
                print(f"  - {issue}")

    print(f"\nchecked={len(markdown_files)} issues={total_issues}")
    return 1 if total_issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
