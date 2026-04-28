param(
  [string]$QuestionFile = "$PSScriptRoot\questions.sample.csv",
  [string]$CodexCommand = "codex"
)

$ErrorActionPreference = "Stop"
$Root = Resolve-Path (Join-Path $PSScriptRoot "..")
$QuestionPath = Resolve-Path $QuestionFile
$LogDir = Join-Path $Root "logs"
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

$questions = Import-Csv -Encoding UTF8 $QuestionPath |
  ForEach-Object { $_.クリニカルクエスチョン.Trim() } |
  Where-Object { $_ }

if (-not $questions) {
  Write-Host "No questions found: $QuestionPath"
  exit 1
}

$systemPrompt = @"
あなたは resident-question-knowledge-base の作成エージェントです。
content/ を Obsidian/Quartz の vault root として扱ってください。
1問1記事で、ファイル名は {クリニカルクエスチョン}.md としてください。
標準frontmatterと標準見出しは content/80_テンプレート/Template｜クリニカルクエスチョン.md に厳密に合わせてください。
文字化けを残さないでください。
日本のガイドライン・厚生労働省・PMDA・国内学会資料と、英語圏・国際資料を両方確認してください。
研修医向けに、まず結論、判断の型、初期対応、鑑別・見逃し、検査、治療・マネジメント、指導医に確認するポイント、患者説明、ピットフォールを必ず書いてください。
医療内容は教育目的の一般的整理として書き、個別診断・治療指示として断定しないでください。
重要な臨床主張には番号付き引用を付け、参考文献にはURLまたはDOIを含めてください。
記事完成後に必ず$imagegenで図解を2-3個生成し、content/assets/diagrams/ 配下に保存して本文へ添付してください。
SVG、Mermaid、HTML/CSS、Canvas、Graphviz、PlantUML、Markdown表などで図解を代替することは完全に禁止です。
作成後、MOC更新候補を本文に残し、可能なら scripts/check_resident_vault_quality.py --root content を実行してください。
"@

$index = 0
foreach ($question in $questions) {
  $index += 1
  $stamp = Get-Date -Format "yyyyMMdd_HHmmss"
  $log = Join-Path $LogDir ("{0:D3}_{1}.log" -f $index, $stamp)
  $prompt = "$systemPrompt`n`n今回作成するクリニカルクエスチョン: $question"

  Write-Host "[$index/$($questions.Count)] $question"
  Push-Location $Root
  try {
    & $CodexCommand exec $prompt *> $log
  } finally {
    Pop-Location
  }
}

Write-Host "Done. Logs: $LogDir"
