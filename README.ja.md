# Closure Probe

[![lean](https://github.com/sh-sunfaded/closure-probe/actions/workflows/lean.yml/badge.svg?branch=main)](https://github.com/sh-sunfaded/closure-probe/actions/workflows/lean.yml)

[English](README.md) | 日本語

学習済みのニューラルネットワークが、「回転」の規則をどれだけ正しく身に付けたかを測るPythonの研究用ツールです。

入力を少し回転させ、出力がそれに合わせて規則的に変わるかを調べます。正解率だけでは分からない、間違い方の規則性を見るためのものです。

## 対象

8個の数値(四元数2つ)を受け取り、長さ1の四元数(4個の数値)を返す関数なら測れます。四元数は、3次元の回転を4つの数で表したものです。

結果は次のどれかになります。

| 判定 | 意味 |
| --- | --- |
| A | 出力が回転の規則に従って変わる |
| C | 規則に従っていない |
| D | 入力を変えても出力がほとんど変わらない |

Cのうち、出力を補正すれば規則に従うものをBと呼びます。`classify` はA、C、Dだけを返し、Bかどうかは別の測定で調べます。

## インストール

Python 3.10以上と、g++などのC++コンパイラーが必要です。

```sh
pip install git+https://github.com/sh-sunfaded/closure-probe
closure-probe demo
```

改名後の(closure-scorer)は2026-12-27時点で(PyPI)未公開です。上の導入命令は、別工程の公開後に使えます。経緯は[改名・再封印の記録](RENAME-RESEAL-2026-12-27.md)にあります。

`closure-probe demo` は、規則に従う例と従わない例、学習済みの小さなネットワークを測って比べます。

## 使い方

```python
from closure_probe import MLPSubject, classify, measure

subject = MLPSubject([8, 24, 24, 4], seed=42)
subject.train(steps=1200, batch=16, lr=0.05, seed=43)

profile = measure(subject, thetas=(0.05, 0.1, 0.2, 0.4), seed=44)
print(classify(profile))
```

自分のネットワークを測るには、`subject` の代わりに上の形式の関数を渡します。

## 研究の記録

- [測定の詳細](docs/measurements.ja.md): 指標の定義と、各実験の実行方法
- [研究記録の索引](docs/research-records.ja.md): 凍結基準・作業指示書・報告書・結果ディレクトリの案内
- [改名・再封印の記録](RENAME-RESEAL-2026-12-27.md): 識別子の対応・登録hash・検証範囲
- [FREEZE.md](FREEZE.md): 実験の前に固定した判定基準
- [REPORT-LEAN.md](REPORT-LEAN.md): 信頼の運搬の理論(THEORY-TRUST.md)の導出を Lean 4 で証明した報告

## 開発

```sh
python -m unittest discover -s tests -v
```

## ライセンス

[Apache-2.0](LICENSE)
