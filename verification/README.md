# 理論の検証(2026-12-28)

[THEORY-TRUST.md](../THEORY-TRUST.md)(信頼の運搬の理論)が正しいかを、証明・再計算・新しい測定で確かめた記録とコード。
結果のまとめは [THEORY-TRUST.md](../THEORY-TRUST.md) の第11節と [報告書(PDF)](report/theory-verification-report.pdf)、証明は [REPORT-LEAN.md](../REPORT-LEAN.md) と [lean/](../lean/) にある。
`nichika/` の実装・凍結済みの記録・登録ブロックは変えていない。
訂正版の式は、2026-12-29 に次の版 rev3 として採用した(THEORY-TRUST.md 第10.10節、[REV3-COMPLETION.md](../REV3-COMPLETION.md))。報告書(PDF)は採用前の版で、8章の1つ目の問いはこの採用で決まった。

## 登録してから測定したもの

| 段階 | 登録(測定の前に push) | 被験体 | 結果 |
| --- | --- | --- | --- |
| A | [PREREG-A.md](PREREG-A.md) | 既存の93被験体・165腕を学習し直したもの | [results/stage-a.json](results/stage-a.json) |
| B | [PREREG-B.md](PREREG-B.md)、[results/prereg-b.json](results/prereg-b.json)、[results/prereg-b-kappa.npz](results/prereg-b-kappa.npz) | 新しく学習した48被験体・336腕 | [results/stage-b.json](results/stage-b.json) |

登録文書に SHA-256 を書いたファイルは、登録の後に変えていない。

## ファイル

| ファイル | 内容 | 時間の目安 |
| --- | --- | --- |
| `port/` | 学習・(κ)・閉包測定の C 移植。`port/test_port.py` が元の Python 実装とビット単位で一致することを確かめる | 1分 |
| `records.py` | 全腕の生記録・学習条件・(κ) の係数を集める | — |
| `model.py` | 位置曲線の当てはめの独立実装(`theory/` の実装は使わない) | — |
| `check_records.py` | 仮定(S1) と記録の整合を全提案で確かめる | 数秒 |
| `check_verdicts.py` | (P1)〜(P14) を登録ブロックの文と生記録から判定し直す | 数秒 |
| `check_numbers.py` | THEORY-TRUST.md の数値170項目を正本から計算し直す | 15秒 |
| `check_procedures.py` | (Wilson) 区間・第10.3節の区間・外れ数の検定の性質 | 1分 |
| `check_s2.py` | 仮定(S2)の形の診断 | 1分 |
| `reproduce.py` | 93被験体を学習し直し、208腕×500提案を記録と照合する | 4分割で約25分 |
| `measure_a.py`・`analyze_a.py` | 段階Aの測定と判定 | 4分割で約40分 |
| `stage_b.py` | 段階Bの設計・予測・測定・判定 | 4分割で約60分 |
| `explain_params.py` | 訂正前の理論の数値が (M) の測定誤差だけから出ることの計算(事後の分析。段階Aの出力を使う)。結果は [results/explain.json](results/explain.json) | 数秒 |
| `report_b.py` | 段階Bの、判定に使わない集計(結果を見る前に固定) | 数秒 |
| `posthoc_b.py` | 訂正版の式の誤差がどこに出るか、隠れ層つきの (κ) が外れる原因は何か(事後の分析。段階A・Bの出力を使う)。結果は [results/posthoc.json](results/posthoc.json) | 数秒 |
| `report/` | 報告書の本文・図・組版のコードと PDF | 数秒 |

## 動かし方

Python 3.11 以上、numpy、scipy、gcc(AVX2)が要る。段階Bの設計(`stage_b.py design`)の焼きなましだけは `nichika-scorer` も要る。

```sh
cd verification
python3 port/test_port.py
python3 check_records.py
python3 check_verdicts.py
python3 check_numbers.py
python3 check_procedures.py
python3 check_s2.py

# 全記録の再現(番号 0〜3 を同時に走らせる)
python3 reproduce.py 4 0

# 段階A(番号 0〜3 を同時に)と判定
python3 measure_a.py 4 0 out-a
python3 analyze_a.py out-a
python3 explain_params.py out-a results/explain.json

# 段階B(番号 0〜3 を同時に。design が全部終わってから measure)と判定
python3 stage_b.py design 4 0 out-b
python3 stage_b.py measure 4 0 out-b
python3 stage_b.py judge out-b results/prereg-b.json out-b/stage-b.json
python3 report_b.py
python3 posthoc_b.py out-a out-b results/posthoc.json

# 報告書(matplotlib、Noto Sans CJK JP、Node の Playwright と Chromium も要る)
python3 report/build.py report.html
node report/pdf.js report.html report/theory-verification-report.pdf
```
