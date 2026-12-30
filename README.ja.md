# closure-probe

[![lean](https://github.com/sh-sunfaded/closure-probe/actions/workflows/lean.yml/badge.svg?branch=main)](https://github.com/sh-sunfaded/closure-probe/actions/workflows/lean.yml)

[English](README.md) | 日本語

正解率だけでは見えない、ニューラルネットワークの「間違い方の規則性」を測るPythonの研究用ツールです。

題材は3次元の回転です。入力を少し回転させ、出力がそれに合わせて規則的に変わるかを調べると、ネットワークが回転の規則をどれだけ身に付けたかが分かります。

## 特徴

- **判定基準を先に固定**: 基準は実験の前に決めて記録し、変わっていないことをハッシュ値で検査します
- **理論をLean 4で証明**: 理論の導出を定理71本と補題12本で検証しました。この過程と、[新しい測定での検証](verification/report/theory-verification-report.pdf)で、理論の文書にあった誤りを見つけ、直しています
- **記録を公開**: 判定基準、報告書、実験データをこのリポジトリに置いています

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

Python 3.10以上と、g++などのC++コンパイラーが必要です。先に、計算を担当する[closure-scorer](https://github.com/sh-sunfaded/closure-scorer)を入れます。

```sh
pip install git+https://github.com/sh-sunfaded/closure-scorer
pip install git+https://github.com/sh-sunfaded/closure-probe
nichika demo
```

Pythonパッケージとコマンドの名前は `nichika` です。`nichika demo` は、規則に従う例と従わない例、学習済みの小さなネットワークを測って比べます。

## 使い方

```python
from nichika import MLPSubject, classify, measure

subject = MLPSubject([8, 24, 24, 4], seed=42)
subject.train(steps=1200, batch=16, lr=0.05, seed=43)

profile = measure(subject, thetas=(0.05, 0.1, 0.2, 0.4), seed=44)
print(classify(profile))
```

自分のネットワークを測るには、`subject` の代わりに上の形式の関数を渡します。

## 研究の記録

- [測定の詳細](docs/measurements.ja.md): 指標の定義と、各実験の実行方法
- [研究記録の索引](docs/research-records.ja.md): 直下にある `FREEZE`・`TASK`・`REPORT` などのファイルと、結果ディレクトリの案内
- [FREEZE.md](FREEZE.md): 実験の前に固定した判定基準
- [REPORT-LEAN.md](REPORT-LEAN.md): 信頼の運搬の理論(THEORY-TRUST.md)の導出を Lean 4 で証明した報告

## 作者とAIの分担

理論の考案と構築は作者(Kennedy)が行い、実装、実験、Lean 4での証明などの実作業はAIが担当しました。

## 開発

```sh
python -m unittest discover -s tests -v
```

## ライセンス

[Apache-2.0](LICENSE)
