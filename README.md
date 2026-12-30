# closure-probe

[![lean](https://github.com/sh-sunfaded/closure-probe/actions/workflows/lean.yml/badge.svg?branch=main)](https://github.com/sh-sunfaded/closure-probe/actions/workflows/lean.yml)

English | [日本語](README.ja.md)

A Python research tool that measures the structure in a neural network's errors, which accuracy alone does not show.

The test case is 3D rotation. It rotates the input slightly and checks whether the output changes in a matching, regular way. This shows how well the network has learned the rules of rotation.

## Highlights

- **Criteria fixed in advance**: the criteria are recorded before each experiment, and hashes check that they have not changed
- **Theory proved in Lean 4**: 71 theorems and 12 lemmas verify the derivations. This work and a [check against new measurements](verification/report/theory-verification-report.pdf) (PDF, in Japanese) exposed errors in the theory document, which have been corrected
- **Open records**: the criteria, reports and experiment data are in this repository

## What it can measure

Any function that takes 8 numbers (two quaternions) and returns a unit quaternion (4 numbers). A quaternion represents a 3D rotation with four numbers.

The result is one of these classes.

| Class | Meaning |
| --- | --- |
| A | The output changes according to the rules of rotation |
| C | It does not follow the rules |
| D | The output barely changes when the input does |

A C result that follows the rules once its output is corrected is called B. `classify` returns only A, C or D; telling B from C takes a separate measurement.

## Installation

You need Python 3.10 or later and a C++ compiler such as g++. Install [closure-scorer](https://github.com/sh-sunfaded/closure-scorer), which does the heavy computation, first.

```sh
pip install git+https://github.com/sh-sunfaded/closure-scorer
pip install git+https://github.com/sh-sunfaded/closure-probe
nichika demo
```

The Python package and the command are named `nichika`. `nichika demo` measures and compares examples that follow the rules, examples that do not, and a small trained network.

## Usage

```python
from nichika import MLPSubject, classify, measure

subject = MLPSubject([8, 24, 24, 4], seed=42)
subject.train(steps=1200, batch=16, lr=0.05, seed=43)

profile = measure(subject, thetas=(0.05, 0.1, 0.2, 0.4), seed=44)
print(classify(profile))
```

To measure your own network, pass a function of the form above instead of `subject`.

## Research records

- [Measurement details](docs/measurements.md): metric definitions and how to run each experiment
- [Research record index](docs/research-records.md): a guide to the `FREEZE`, `TASK` and `REPORT` files at the top level, and to the result directories
- [FREEZE.md](FREEZE.md): criteria fixed before the experiments (Japanese)
- [REPORT-LEAN.md](REPORT-LEAN.md): Lean 4 proofs of the derivations in the trust-transport theory (THEORY-TRUST.md) (Japanese)

## Author and use of AI

The author (Kennedy) conceived and built the theory. AI carried out the practical work, including the implementation, the experiments and the Lean 4 proofs.

## Development

```sh
python -m unittest discover -s tests -v
```

## License

[Apache-2.0](LICENSE)
