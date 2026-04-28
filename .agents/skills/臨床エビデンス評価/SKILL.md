---
name: clinical-evidence-curator
description: Evaluate and summarize clinical evidence for one resident-facing clinical question. Use when the user asks for guidelines, source selection, citation planning, evidence grading, clinical claims, references with URLs/DOIs, or an evidence brief before writing an Obsidian/Quartz note.
---

# clinical-evidence-curator

## 目的

研修医向けクリニカルクエスチョンの前工程として、使うべき根拠を選び、本文に入れる主張と引用番号を整理する。

文字化けを避ける。検索語、引用、文献名、ログ、Markdownには UTF-8 で読める日本語・英語だけを残し、mojibake が見えた場合は一次情報に戻って修正する。

## ソース優先順位

1. 日本の診療ガイドライン、国内学会声明、厚生労働省、PMDA、医薬品添付文書
2. 英語圏・国際ガイドライン、WHO、CDC、NICE、IDSA、AHA/ACC、ESCなどの公的資料
3. システマティックレビュー、メタ解析
4. 大規模RCT、重要な観察研究
5. 主要レビュー、教科書的総説
6. FDA/EMAなどの海外規制当局情報
7. 主要原著論文

## 評価軸

- その根拠が何の臨床判断を支えるか。
- 対象患者が研修医の現場と近いか。
- 効果だけでなく害、禁忌、限界が分かるか。
- 推奨の強さとエビデンスの質が明示されているか。
- DOI URL または公式URLを確認できるか。
- 日本の研修医が使う際に、国内適応、用量、製剤、制度、保険、施設運用の差が問題にならないか。

## 出力形式

```markdown
## Evidence brief

- 中心CQ:
- 対象読者:
- 重要な安全論点:
- 確立している点:
- 議論中の点:
- 避けるべき断定:
- 日本の資料:
- 海外の資料:
- 日本と海外の違い:

## Claim-evidence table

| citation_no | section | 主張 | 根拠 | ソース種別 | 確信度 | 注意点 |
|---|---|---|---|---|---|---|
| [1] | まず結論 |  |  | guideline/review/original | 高/中/低 |  |

## 参考文献

[1] 著者または組織. (年). タイトル. URL
```

## 医療安全

根拠が不十分な介入、施設差の大きい運用、専門科判断が必要な内容は、本文では「上級医・専門科に相談」と明示する。
