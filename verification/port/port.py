"""被験体の学習・(kappa) の適用・閉包測定の C 移植(nn.c)の呼び出し口。

乱数列(初期重み・学習データ・検定標本・攪動)は repo の Python 実装(nichika)をそのまま使い、
順伝播・逆伝播・輸送の計算だけを C で行う。演算の順序は Python 実装と同じで、結果はビット単位で一致する
(test_port.py で確認する)。trunc=True は元の実装と同じ学習(第1隠れ層の誤差が入力の長さ8で打ち切られる)、
trunc=False は正しい勾配での学習。
"""
import ctypes as C
import importlib
import os
import random
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, ROOT)
subjects, rungs, measure, quat = [importlib.import_module("nichika." + m) for m in ("subjects", "rungs", "measure", "quat")]
THETAS = measure.DEFAULT_THETAS

_so = os.path.join(HERE, "libnn.so")
if not os.path.exists(_so) or os.path.getmtime(_so) < os.path.getmtime(os.path.join(HERE, "nn.c")):
    _tmp = f"{_so}.{os.getpid()}"
    subprocess.run(["gcc", "-O3", "-mavx2", "-ffp-contract=off", "-fno-math-errno", "-shared", "-fPIC", "-o", _tmp,
                    os.path.join(HERE, "nn.c"), "-lm"], check=True)
    os.replace(_tmp, _so)
_l = C.CDLL(_so)
_P, _V, _I = C.POINTER(C.c_double), C.c_void_p, C.c_int
_l.net_new.restype, _l.net_new.argtypes = _V, [_I, C.POINTER(_I)]
_l.net_set.argtypes = _l.net_get.argtypes = [_V, _I, _P, _P]
_l.train.argtypes = [_V, _P, C.c_long, _I, C.c_double, _I]
_l.kap_new.restype, _l.kap_new.argtypes = _V, [_I, _I, _I, _P, _P, _P]
_l.eval.argtypes = [_V, _V, _P, C.c_long, _P]
_l.measure_theta.argtypes = [_V, _V, _P, _P, _I, _P, _I, _P]
_l.base_inv.argtypes = [_V, _V, _P, _I, _P]


def _p(a):
    return a.ctypes.data_as(_P)


class Net:
    """MLPSubject(sizes, seed) と同じ初期重みから始まる被験体。"""

    def __init__(self, sizes, seed):
        self.sizes = list(sizes)
        self._py = subjects.MLPSubject(sizes, seed=seed)
        self._h = _l.net_new(len(sizes) - 1, (_I * len(sizes))(*sizes))
        self._k = None
        self.set_weights([(np.array(w), np.array(b)) for w, b in zip(self._py._net.W, self._py._net.b)])

    def set_weights(self, layers):
        for i, (w, b) in enumerate(layers):
            _l.net_set(self._h, i, _p(np.ascontiguousarray(w, float)), _p(np.ascontiguousarray(b, float)))

    def weights(self):
        out = []
        for i in range(len(self.sizes) - 1):
            w, b = np.zeros((self.sizes[i + 1], self.sizes[i])), np.zeros(self.sizes[i + 1])
            _l.net_get(self._h, i, _p(w), _p(b))
            out.append((w, b))
        return out

    def train(self, steps, seed, *, batch=16, lr=0.05, trunc=True, rng=None):
        """MLPSubject.train(task="product") と同じ乱数列での学習。rng を渡すと続きから学習する。"""
        rng = rng or random.Random(seed)
        done = 0
        while done < steps:
            m, buf = min(400, steps - done), []
            for _ in range(m * batch):
                x, t = self._py._draw_task("product", rng)
                buf.extend(x)
                buf.extend(t)
            _l.train(self._h, _p(np.array(buf)), m, batch, lr, int(trunc))
            done += m
        return self

    def with_kappa(self, rung, params):
        """rungs.make_kappa(rung, params) を後ろに合成した被験体。"""
        o = Net.__new__(Net)
        o.sizes, o._py, o._h, params, z = self.sizes, self._py, self._h, tuple(params), np.zeros(1)
        if rung in rungs.M1H_FREE_PREFIX:
            params, rung = params + rungs.identity_params("affine20")[rungs.M1H_FREE_PREFIX[rung]:], "affine20"
        if rung == "affine20":
            o._k = _l.kap_new(1, 0, 0, _p(np.array(params, float)), _p(z), _p(z))
            return o
        flat = lambda us: np.array([list(w) + list(c) + list(v) for w, c, v in us], float)
        if rung.endswith("x2"):
            h = 12 * rungs._layer_width(rung)
            u1, u2 = flat(rungs._hidden_units(rung, params[:h])), flat(rungs._hidden_units(rung, params[h:]))
            o._k = _l.kap_new(3, len(u1), len(u2), _p(z), _p(u1), _p(u2))
        else:
            u1 = flat(rungs._hidden_units(rung, params))
            o._k = _l.kap_new(2, len(u1), 0, _p(z), _p(u1), _p(z))
        return o

    def __call__(self, x):
        o = np.zeros(4)
        _l.eval(self._h, self._k, _p(np.array(x, float)), 1, _p(o))
        return tuple(o.tolist())

    def measure(self, seed, *, n_x=40, n_g=30, thetas=THETAS):
        """measure.measure(mode="product") と同じ乱数列。{theta: (非自明性, 一貫性, 準同型性)}、小数6桁。"""
        rng = random.Random(seed)
        xs, fi, out = np.array(measure._sample_xs(rng, n_x, "product", None)), np.zeros((n_x, 4)), {}
        _l.base_inv(self._h, self._k, _p(xs), n_x, _p(fi))
        for t in thetas:
            g, o = np.array([quat.perturb(rng, t) for _ in range(n_g)]), np.zeros(3)
            _l.measure_theta(self._h, self._k, _p(xs), _p(fi), n_x, _p(g), n_g, _p(o))
            out[float(t)] = tuple(round(v, 6) for v in o.tolist())
        return out

    def cons(self, seed, **kw):
        """一貫性の掃引角最大((M) または提案ごとの (S))。"""
        return max(v[1] for v in self.measure(seed, **kw).values())
