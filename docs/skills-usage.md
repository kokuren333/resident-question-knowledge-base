# Skills 使用例

## クリニカルクエスチョンを1本作る

```text
$resident-clinical-question-writer
「発熱患者で抗菌薬を始める前に何を確認するか」を、研修医向けのObsidian/Quartzノートとして作って。標準ヘッダーで、感染症・抗菌薬MOC更新候補も入れて。文字化けに注意し、日本のガイドライン・PMDA・国内学会資料と英語圏の主要資料を両方確認して。記事後に必ず$imagegenで図解を2-3個生成して添付して。SVG、Mermaid、HTML/CSS、Canvasなどでの代替は禁止。
```

## 先に根拠だけ整理する

```text
$clinical-evidence-curator
「低ナトリウム血症を見たとき最初に何を判断するか」について、研修医向けノートに使うエビデンス表と参考文献を作って。日本国内資料と英語圏資料を両方見て。
```

## MOCを整理する

```text
$resident-vault-linker-moc-builder
content/ 以下を走査して、既存CQを領域別MOCへ整理して。未作成ノートへのwikilinkは作らないで。
```

## 公開前チェック

```text
$resident-quartz-publish-preflight
content/03_感染症/発熱患者で抗菌薬を始める前に何を確認するか.md をQuartz公開前チェックして。
```

## バッチ生成

```powershell
python .\gen_article.py --csv .\scripts\questions.sample.csv --workers 3
```
