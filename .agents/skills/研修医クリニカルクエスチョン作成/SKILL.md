---
name: resident-clinical-question-writer
description: Write one Japanese Obsidian/Quartz-ready clinical question note for medical residents. Use when the user asks to create, revise, standardize, or expand a resident-facing clinical question article under content/, with unified frontmatter, standardized Markdown headings, clinical safety framing, evidence-based references, related-note candidates, and MOC update candidates. Do not provide individualized diagnosis or treatment orders.
---

# resident-clinical-question-writer

## 目的

研修医が当直・病棟・外来で参照できる、1問1記事のクリニカルクエスチョンノートを作る。

## 基本方針

- 日本語で書く。
- 文字化けを避ける。Markdown、CSV、ログ、Python出力は UTF-8 / UTF-8-SIG を前提にし、読めない文字列や mojibake が混入した場合はそのまま保存せず修正する。
- `content/` を vault root として扱う。
- 新規記事は `{クリニカルクエスチョン}.md` の形式で保存する。
- 研修医向けに、結論、判断の型、見逃し、検査、治療、指導医確認、患者説明まで含める。
- 個別症例への診断・治療指示として読める断定を避ける。
- 緊急疾患、禁忌、レッドフラッグ、相談基準を明確にする。
- 重要な臨床主張には `[1]` 形式の番号付き引用を付ける。
- 英語圏のガイドライン・レビュー・公的資料だけでなく、日本の診療ガイドライン、厚生労働省、PMDA、国内学会、日本語標準資料も同時に調べる。
- 日本と海外で推奨、薬剤名、用量、制度、保険適用、運用が異なる場合は、日本の研修医が使うときの注意として明示する。
- 参考文献には DOI URL または公式URLを含める。
- 記事完成後に必ず `$imagegen` で2-3個の関連図解を生成する。
- 図解は `content/assets/diagrams/{{note_slug}}/` に保存し、本文の適切な位置へMarkdown画像リンクで添付する。
- 図解は概念地図、初期対応フロー、鑑別表、検査・治療の判断アルゴリズムなど、研修医の臨床判断を助けるものにする。
- 図解生成にSVG、Mermaid、HTML/CSS、Canvas、Graphviz、PlantUML、Markdown表、ASCIIアート、その他コードネイティブ/ベクター形式を使うことを完全に禁止する。
- 図解は必ず `$imagegen` 由来のPNG/WebP/JPEGラスター画像にする。失敗時もSVGやMermaidで代替してはならない。

## 高速ワークフロー

1. 問いを1つの臨床判断に絞る。
2. 既存ノートを確認し、保存先カテゴリを選ぶ。
3. 主要ソースを3-8件選ぶ。診療ガイドライン、公的資料、レビューを優先する。
4. 研修医が最初に使う結論と安全確認を先に組み立てる。
5. 標準テンプレートに沿って本文を書く。
6. 関連ノート候補、MOC更新候補、未解決問題を残す。

## 保存先カテゴリ

```text
content/
├── 01_救急・初期対応/
├── 02_輸液・電解質・酸塩基/
├── 03_感染症・抗菌薬/
├── 04_心電図・循環器/
├── 05_呼吸器/
├── 06_消化器/
├── 07_腎臓・泌尿器/
├── 08_内分泌・代謝/
├── 09_神経/
├── 10_精神・せん妄・睡眠/
├── 11_血液・腫瘍・輸血/
├── 12_膠原病・免疫・アレルギー/
├── 13_小児・産婦人科/
├── 14_外科・整形・皮膚/
├── 15_検査・画像・手技/
├── 16_薬剤・処方・副作用/
├── 17_病棟管理・退院支援/
├── 18_医療安全・法律・倫理/
├── 19_研修医の働き方・学習法/
├── 80_テンプレート/
└── 90_未分類・インボックス/
```

## 標準frontmatter

```yaml
---
title: "{{clinical_question}}"
description: "{{one_sentence_summary}}"
aliases:
  - "{{short_alias}}"
tags:
  - 領域/{{clinical_area}}
  - 種類/クリニカルクエスチョン
  - 対象/研修医
question: "{{clinical_question}}"
clinical_area: "{{clinical_area}}"
audience: "研修医"
evidence_level: "{{guideline/review/mixed/limited}}"
created: "{{YYYY-MM-DD}}"
updated: "{{YYYY-MM-DD}}"
enableToc: true
---
```

## 標準見出し

```markdown
# {{clinical_question}}

> このノートは研修医教育のための一般的整理であり、個別患者の診断・治療指示ではありません。緊急性が高い、判断に迷う、施設方針が関わる場合は上級医・専門科に相談してください。

## クリニカルクエスチョン
## まず結論
## 判断の型
## 初期対応
## 鑑別・見逃し
## 検査
## 治療・マネジメント
## 図解
## 指導医に確認するポイント
## 患者説明
## ピットフォール
## 関連ノート
## MOC更新候補
## 参考文献
## 更新ログ
```

## 書き方

- 「まず結論」は5-8行程度で、最初に読む価値を作る。
- 「判断の型」は、研修医がベッドサイドで使える順序にする。
- 「初期対応」は ABCDE、バイタル、重症度、隔離、安全確保などを必要に応じて含める。
- 「鑑別・見逃し」は重症疾患を先に置く。
- 「検査」は目的別に書き、ルーチン検査の羅列にしない。
- 「治療・マネジメント」は一般原則、禁忌、相談基準を中心にする。
- 「図解」には `$imagegen` で生成した2-3個のラスター画像を添付する。画像ファイルは `content/assets/diagrams/{{note_slug}}/` に置き、存在確認後にリンクする。
- SVG、Mermaid、HTML/CSS、Canvas、Graphviz、PlantUMLなどで図解を作らない。
- 「患者説明」は短い日本語で、過度な安心や断定を避ける。
- 「ピットフォール」は研修医が実際に間違えやすい点に絞る。
