"""検証報告書の HTML を作る。数値は results/ の JSON から取る(本文に直接書いた数値は text.py の注にある検査スクリプトの出力)。

使い方(numpy・scipy・matplotlib、Noto Sans CJK JP、Node の Playwright が要る):
  python3 verification/report/build.py report.html
  node verification/report/pdf.js report.html verification/report/theory-verification-report.pdf
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import figures as fig  # noqa: E402
import text  # noqa: E402

CSS = """
@page { size: A4; margin: 17mm 18mm; }
* { box-sizing: border-box; }
html { font-family: "Noto Sans CJK JP", sans-serif; font-size: 9.6pt; line-height: 1.72; color: #191919; }
body { margin: 0; font-feature-settings: "palt" 0; line-break: strict; overflow-wrap: anywhere; }
h1 { font-size: 20pt; line-height: 1.35; margin: 0 0 2mm; letter-spacing: .01em; }
h2 { font-size: 13.5pt; line-height: 1.4; margin: 9mm 0 2.5mm; padding-top: 2.5mm; border-top: 1.2pt solid #191919; break-after: avoid; }
h3 { font-size: 10.6pt; line-height: 1.5; margin: 5.5mm 0 1.2mm; break-after: avoid; }
p { margin: 0 0 2.4mm; text-align: justify; }
ul, ol { margin: 0 0 2.6mm; padding-left: 5mm; }
li { margin: 0 0 1mm; }
.sub { color: #555; margin: 0 0 6mm; }
.lead { font-size: 11.4pt; line-height: 1.75; font-weight: 700; margin-bottom: 3mm; }
.formula { font-size: 12pt; margin: 3mm 0 3.4mm; padding: 2.6mm 5mm; background: #f4f6f8; break-inside: avoid; }
.formula small { display: block; font-size: 9pt; color: #444; line-height: 1.7; margin-top: 1mm; }
table { width: 100%; border-collapse: collapse; margin: 1.5mm 0 4mm; font-size: 8.7pt; line-height: 1.55; font-variant-numeric: tabular-nums; }
caption { text-align: left; font-weight: 700; font-size: 9pt; padding: 0 0 1.4mm; break-after: avoid; }
th { text-align: left; font-weight: 700; color: #444; border-bottom: .9pt solid #191919; padding: 1.1mm 2.4mm 1.1mm 0; vertical-align: bottom; white-space: nowrap; }
td { border-bottom: .5pt solid #d5d5d5; padding: 1.25mm 2.4mm 1.25mm 0; vertical-align: top; }
table, tr { break-inside: avoid; }
th.n, td.n { text-align: right; padding-right: 3.4mm; white-space: nowrap; }
td.v { font-weight: 700; white-space: nowrap; }
td.v2 { font-weight: 700; width: 25%; }
td.w { width: 40%; }
td.k { white-space: nowrap; }
figure { margin: 3mm 0 5mm; break-inside: avoid; }
figure svg { display: block; width: 100%; height: auto; }
figcaption { font-size: 8.7pt; line-height: 1.6; color: #333; margin-top: 1.6mm; }
figcaption b { color: #191919; }
code { font-family: "Noto Sans Mono CJK JP", monospace; font-size: 8.4pt; }
pre { font-family: "Noto Sans Mono CJK JP", monospace; font-size: 7.9pt; line-height: 1.6; background: #f4f6f8; padding: 2.5mm 3.5mm; margin: 1.5mm 0 4mm; white-space: pre-wrap; break-inside: avoid; }
.note { font-size: 8.7pt; color: #444; }
sub, sup { line-height: 0; font-size: 75%; }
"""


def main(path):
    figures = {"position": fig.fig_position(), "params": fig.fig_params(text.param_items()), "stage_b": fig.fig_stage_b(), "residuals": fig.fig_residuals(), "wilson": fig.fig_wilson()}
    html = f'<!DOCTYPE html>\n<html lang="ja"><head><meta charset="utf-8"><title>「信頼の運搬の理論」の検証報告</title><style>{CSS}</style></head><body>\n{text.body(figures)}\n</body></html>\n'
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(html)


if __name__ == "__main__":
    main(sys.argv[1])
