---
name: resident-quartz-publish-preflight
description: Check resident clinical question notes under content/ for Obsidian/Quartz publication readiness, including unified frontmatter, standardized headings, references, citation matching, clinical safety language, wikilinks, paths, and custom CSS compatibility.
---

# resident-quartz-publish-preflight

## 目的

研修医向けクリニカルクエスチョンノートを、Obsidian / Quartz で公開できる状態か確認する。

## チェック項目

- frontmatter が標準形式か。
- 必須見出しが揃っているか。
- 医療安全の免責・相談表現があるか。
- 「まず結論」があるか。
- 「鑑別・見逃し」「指導医に確認するポイント」「ピットフォール」が空でないか。
- 本文中引用と参考文献番号が対応しているか。
- 参考文献にURLまたはDOIがあるか。
- 未作成ノートへの wikilink がないか。
- Obsidian/Quartzで扱いにくいパスや添付参照がないか。
- 文字化け、mojibake、読めない日本語が混入していないか。
- `$imagegen` で生成した関連図解が2-3個あり、`content/assets/diagrams/` 配下の実在ファイルを参照しているか。
- 図解が必ず `$imagegen` 由来のPNG/WebP/JPEGラスター画像になっているか。
- SVG、Mermaid、HTML/CSS、Canvas、Graphviz、PlantUML、Markdown表、その他コードネイティブ/ベクター図解が混入していないか。
- 日本のガイドライン・基準・公的資料と、英語圏または国際資料の両方を確認しているか。

## 出力形式

```markdown
## Preflight report

### Blocking issues

- 

### Warnings

- 

### Suggested fixes

- 

### Publish readiness

- verdict: ready / needs-fixes / do-not-publish
- reason:
```
