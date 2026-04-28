# AGENTS.md

このリポジトリは、研修医向けのクリニカルクエスチョンを Obsidian / Quartz で蓄積・公開するための作業場です。

## 基本方針

- 日本語で、研修医が当直・病棟・外来で読み返せる実践的なノートを書く。
- 文字化けを残さない。Markdown、CSV、ログ、Pythonスクリプトは UTF-8 / UTF-8-SIG を前提にし、読めない文字列や mojibake は一次情報に戻って修正する。
- 個別患者への診断・治療指示ではなく、教育目的の臨床判断支援として記述する。
- 重要な臨床判断、検査、治療、リスク評価には根拠を付ける。
- 英語圏・国際資料に加え、日本の診療ガイドライン、厚生労働省、PMDA、国内学会、添付文書も同時に調べる。
- ガイドライン、公的資料、システマティックレビュー、主要レビュー、主要原著を優先する。
- 保存先は `content/` を vault root として扱い、`vault/` は作らない。
- 新規ノートは原則として `{クリニカルクエスチョン}.md` の形式で保存する。
- frontmatter と見出し構成は `content/80_テンプレート/Template｜クリニカルクエスチョン.md` と同じ形式に統一する。
- 記事完成後に必ず `$imagegen` で関連図解を2-3個生成し、`content/assets/diagrams/{{note_slug}}/` 配下に保存して本文へ添付する。
- 図解画像をSVG、Mermaid、HTML/CSS、Canvas、Graphviz、PlantUML、Markdown表、その他コードネイティブ/ベクター形式で代替することを完全に禁止する。図解は必ず `$imagegen` 由来のPNG/WebP/JPEGラスター画像にする。
- 未作成ノートを勝手に `[[...]]` 化しない。内部リンクは存在確認済みノート、または明示的に作るノートだけにする。

## 標準ヘッダー

すべての通常記事は、次の見出しを基本形にする。

```markdown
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
## 参考文献
## 更新ログ
```

テーマにより不要な項目がある場合も、見出しは残して「該当なし」または短い説明を置く。

## Obsidian / Quartz

- Obsidian のカスタムCSSは `content/.obsidian/snippets/resident-question.css` に置く。
- Quartz 側のCSS断片は `quartz/styles/custom.scss` に置く。
- Markdown frontmatter は Quartz で解釈しやすい YAML にする。
- 添付画像や図を使う場合は `content/asset/` 配下に置く。

## 完了条件

- 新規・更新ノートに統一frontmatterと標準見出しがある。
- 主要な臨床主張に番号付き引用がある。
- 参考文献に DOI URL または公式URLがある。
- 日本の資料と海外・国際資料の両方を確認している。
- `$imagegen` によるラスター図解が2-3個添付され、画像リンク先が実在する。
- SVG、Mermaid、HTML/CSS、Canvas、Graphviz、PlantUML等の図解が含まれていない。
- MOC更新候補と関連ノート候補が明示されている。
- 公開前チェックで blocking issue が残っていない。
