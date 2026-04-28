---
name: resident-vault-linker-moc-builder
description: Organize resident clinical question notes under content/, suggest confirmed internal links, update MOC pages, assign clinical categories and tags, and check Obsidian/Quartz-safe paths. Use when the user asks to connect notes, maintain MOCs, organize the vault, or prepare resident clinical question notes for publication.
---

# resident-vault-linker-moc-builder

## 目的

`content/` 配下の研修医向けクリニカルクエスチョンを、Obsidian / Quartz で読みやすい形に整理する。

## 方針

- `content/` を vault root として扱う。
- MOC は `content/00_MOC/` に置く。
- 内部リンクは存在確認済みノートだけ `[[...]]` にする。
- 未作成ノートは「関連ノート候補」として通常テキストで置く。
- ファイル名は原則 `{クリニカルクエスチョン}.md`。
- 添付は `content/asset/` 配下に置く。
- 図解画像は `content/assets/diagrams/{{note_slug}}/` に置く。画像リンクは必ず実在確認してから本文に入れる。
- 図解画像は必ず `$imagegen` 由来のPNG/WebP/JPEGラスター画像に限定する。
- SVG、Mermaid、HTML/CSS、Canvas、Graphviz、PlantUML、Markdown表、その他コードネイティブ/ベクター図解へのリンクは禁止する。
- 文字化けしたファイル名、見出し、MOC名、リンク名を作らない。

## ディレクトリ分類

```text
01_救急・初期対応
02_輸液・電解質・酸塩基
03_感染症・抗菌薬
04_心電図・循環器
05_呼吸器
06_消化器
07_腎臓・泌尿器
08_内分泌・代謝
09_神経
10_精神・せん妄・睡眠
11_血液・腫瘍・輸血
12_膠原病・免疫・アレルギー
13_小児・産婦人科
14_外科・整形・皮膚
15_検査・画像・手技
16_薬剤・処方・副作用
17_病棟管理・退院支援
18_医療安全・法律・倫理
19_研修医の働き方・学習法
80_テンプレート
90_未分類・インボックス
```

## 便利スクリプト

```bash
python .agents/skills/VaultリンクMOC管理/scripts/vault_index.py --root content --json
python .agents/skills/VaultリンクMOC管理/scripts/suggest_links.py --root content --title "{{title}}" --tags "{{tags}}"
python .agents/skills/VaultリンクMOC管理/scripts/update_moc.py --moc content/00_MOC/MOC｜{{domain}}.md --link "{{note_title}}"
python .agents/skills/VaultリンクMOC管理/scripts/quartz_check.py --root content
```
