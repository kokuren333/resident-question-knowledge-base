# resident-question-knowledge-base

研修医向けのクリニカルクエスチョンを、Obsidian / Quartz で蓄積するための知識ベースです。

## 方針

- 1ファイル1問で、ファイル名は `{クリニカルクエスチョン}.md` を基本にします。
- 研修医が「いま何を見逃してはいけないか」「何を指導医に確認するか」「患者にどう説明するか」まで確認できる構成にします。
- 文字化けを残さず、UTF-8で読める日本語・英語だけを保存します。
- 英語圏・国際資料に加え、日本のガイドライン、厚生労働省、PMDA、国内学会、添付文書も同時に確認します。
- 記事完成後に `$imagegen` で図解を2-3個生成し、`content/assets/diagrams/` に保存して本文へ添付します。
- SVG、Mermaid、HTML/CSS、Canvasなどによる図解代替は禁止です。図解は必ず `$imagegen` 由来のPNG/WebP/JPEGラスター画像にします。
- 記事の見出しとfrontmatterは `content/80_テンプレート/Template｜クリニカルクエスチョン.md` に統一します。
- Obsidianでは `content/.obsidian/snippets/resident-question.css` を有効化すると読みやすくなります。
- Quartzでは `quartz/styles/custom.scss` の内容をQuartzプロジェクトのカスタムスタイルへ反映します。

## 主なディレクトリ

- `.agents/skills/`: Codex/Agent向けSkill群
- `content/`: Obsidian vault root / Quartz content root
- `content/00_MOC/`: 領域別MOC
- `gen_article.py`: CSVからCodexを並列起動するPythonバッチ生成器
- `scripts/`: 補助スクリプトとサンプルCSV
- `quartz/styles/`: Quartz向けCSS
- `logs/`: バッチ実行ログ

## 使い方

1. `content/80_テンプレート/Template｜クリニカルクエスチョン.md` を参照してノートを作成します。
2. 大量作成する場合は `scripts/questions.sample.csv` をコピーして問いを並べます。
3. `python gen_article.py --csv scripts/questions.sample.csv --workers 3` を実行します。
4. 作成後に `python scripts/check_resident_vault_quality.py --root content` で形式を確認します。

ローカルQwenサーバを起動してCodexを開く場合は、`codex_qwen_local.bat` または `codex_qwen_local_uncensored.bat` を使います。既存のローカル起動ロジックを踏襲し、開始プロンプトだけ研修医CQ作成向けに調整しています。

## CSV形式

```csv
クリニカルクエスチョン,説明,保存先ディレクトリ
発熱患者で抗菌薬を始める前に何を確認するか,培養採取・重症度・感染巣推定・抗菌薬開始判断を整理する,content/03_感染症・抗菌薬/抗菌薬総論
```

## 推奨Skill

- `$resident-clinical-question-writer`: 研修医向けCQノートを1本作成
- `$clinical-evidence-curator`: CQ作成前のエビデンス整理
- `$resident-vault-linker-moc-builder`: MOCと関連リンクの整理
- `$resident-quartz-publish-preflight`: Quartz公開前チェック
