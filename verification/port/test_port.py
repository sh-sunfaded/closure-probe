"""C 移植が Python 実装とビット単位で一致すること、trunc の意味、を確かめる。

実行: python3 verification/port/test_port.py
"""
import random
import unittest

import numpy as np

from port import Net, _l, _p, measure, rungs, subjects

SIZES = ([8, 24, 24, 4], [8, 48, 48, 48, 48, 4], [8, 72, 72, 72, 72, 72, 72, 4])


class TestPort(unittest.TestCase):
    def test_training_and_measurement_bitwise(self):
        for sizes in SIZES:
            py = subjects.MLPSubject(sizes, seed=5)
            py.train(steps=20, batch=16, lr=0.05, seed=6, task="product")
            net = Net(sizes, 5).train(20, 6)
            for (w, b), pw, pb in zip(net.weights(), py._net.W, py._net.b):
                self.assertTrue(np.array_equal(w, np.array(pw)) and np.array_equal(b, np.array(pb)))
            a, c = measure.measure(py, n_x=6, n_g=4, seed=77), net.measure(77, n_x=6, n_g=4)
            self.assertEqual({t: (m.nontriv_med, m.consistency_med, m.hom_med) for t, m in a.items()}, c)

    def test_kappa_bitwise(self):
        rng, py, net = random.Random(1), subjects.MLPSubject(SIZES[0], seed=5), Net(SIZES[0], 5)
        for rung in ("linear14", "affine20", "hidden24", "hidden96x2"):
            params = [v + rng.gauss(0, 0.05) for v in rungs.identity_params(rung)]
            kap, k = rungs.make_kappa(rung, params), net.with_kappa(rung, params)
            for _ in range(20):
                x = [rng.gauss(0, 1) for _ in range(8)]
                self.assertEqual(tuple(kap(tuple(py(x)))), k(x))

    def test_truncated_gradient(self):
        """元の実装(trunc=1)は第1隠れ層の先頭8ユニットだけを更新する。trunc=0 は数値微分と一致する。"""
        sizes, rng = SIZES[0], random.Random(3)
        py = subjects.MLPSubject(sizes, seed=5)
        x, t = py._draw_task("product", rng)
        loss = lambda: 0.5 * sum((u - v) ** 2 for u, v in zip(py._net.forward(x)[-1], t))
        grads = {}
        for tr in (0, 1):
            net = Net(sizes, 5)
            before = net.weights()
            _l.train(net._h, _p(np.array(list(x) + list(t))), 1, 1, 1.0, tr)
            grads[tr] = [a[0] - b[0] for a, b in zip(before, net.weights())]
        self.assertTrue((grads[1][0][8:] == 0).all() and (grads[1][0][:8] != 0).any())
        for li, w in enumerate(py._net.W):
            for o in (0, len(w) - 1):
                v, h = w[o][0], 1e-6
                w[o][0] = v + h
                hi = loss()
                w[o][0] = v - h
                lo = loss()
                w[o][0] = v
                self.assertAlmostEqual((hi - lo) / (2 * h), grads[0][li][o, 0], places=7)


if __name__ == "__main__":
    unittest.main()
