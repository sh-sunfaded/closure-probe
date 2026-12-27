# Closure Probe

[![lean](https://github.com/sh-sunfaded/closure-probe/actions/workflows/lean.yml/badge.svg?branch=main)](https://github.com/sh-sunfaded/closure-probe/actions/workflows/lean.yml)

English | [日本語](README.ja.md)

A Python research tool that measures how well a trained neural network has learned the rules of rotation.

It rotates the input slightly and checks whether the output changes in a matching, regular way. This shows structure in a network's errors that accuracy alone does not.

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

You need Python 3.10 or later and a C++ compiler such as g++.

```sh
pip install git+https://github.com/sh-sunfaded/closure-probe
closure-probe demo
```

The renamed `closure-scorer` dependency is not yet published on PyPI as of 2026-12-27. This installation command works only after that separate publication step. See the [rename and reseal record](RENAME-RESEAL-2026-12-27.md).

`closure-probe demo` measures and compares examples that follow the rules, examples that do not, and a small trained network.

## Usage

```python
from closure_probe import MLPSubject, classify, measure

subject = MLPSubject([8, 24, 24, 4], seed=42)
subject.train(steps=1200, batch=16, lr=0.05, seed=43)

profile = measure(subject, thetas=(0.05, 0.1, 0.2, 0.4), seed=44)
print(classify(profile))
```

To measure your own network, pass a function of the form above instead of `subject`.

## Research records

- [Measurement details](docs/measurements.md): metric definitions and how to run each experiment
- [Research record index](docs/research-records.md): frozen criteria, task orders, reports, and result directories
- [Rename and reseal record](RENAME-RESEAL-2026-12-27.md): identifier mapping, registration hashes, and verification limits
- [FREEZE.md](FREEZE.md): criteria fixed before the experiments (Japanese)
- [REPORT-LEAN.md](REPORT-LEAN.md): Lean 4 proofs of the derivations in the trust-transport theory (THEORY-TRUST.md) (Japanese)

## Development

```sh
python -m unittest discover -s tests -v
```

## License

[Apache-2.0](LICENSE)
