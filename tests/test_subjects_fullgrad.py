"""MLPSubjectの学習の不具合の再現と、直した版(MLPSubjectFullGrad)の検査。"""
import copy
import random
import unittest

from nichika.subjects import MLPSubject
from nichika.subjects_fullgrad import MLPSubjectFullGrad

TASKS = ("product", "action")


def _untrained_units(cls, sizes, task, steps=3):
    """学習の前後で入力側の重みもバイアスも変わらなかったユニットの番号(0始まり)を層ごとに返す。"""
    s = cls(sizes, seed=1)
    before = copy.deepcopy(s._net)
    s.train(steps=steps, batch=4, seed=2, task=task)
    return [
        [o for o in range(len(b)) if before.W[li][o] == s._net.W[li][o] and before.b[li][o] == b[o]]
        for li, b in enumerate(s._net.b)
    ]


def _max_gradient_error(cls, sizes):
    """1回の更新量(lr=1)と、二乗誤差の半分の中心差分との差の最大値。"""
    s = cls(sizes, seed=3)
    rng = random.Random(5)
    data = [s._draw_task("product", rng) for _ in range(3)]
    net = copy.deepcopy(s._net)
    s._train_block(random.Random(5), 1, len(data), 1.0, "product")

    def loss():
        return sum(sum((a - t) ** 2 for a, t in zip(net(x), y)) / 2.0 for x, y in data) / len(data)

    h = 1e-5
    worst = 0.0
    for li in range(len(net.W)):
        rows = [(net.b[li], s._net.b[li])] + list(zip(net.W[li], s._net.W[li]))
        for old, new in rows:
            for i, v in enumerate(old):
                old[i] = v + h
                up = loss()
                old[i] = v - h
                down = loss()
                old[i] = v
                worst = max(worst, abs((up - down) / (2.0 * h) - (v - new[i])))
    return worst


class TestFrozenBug(unittest.TestCase):
    """凍結済みのMLPSubjectの挙動の記録(過去の測定はこの挙動で得た)。"""

    def test_first_hidden_units_from_ninth_are_untrained(self):
        for task in TASKS:
            with self.subTest(task=task):
                self.assertEqual(_untrained_units(MLPSubject, [8, 24, 24, 4], task), [list(range(8, 24)), [], []])

    def test_narrowing_and_narrow_shapes_raise(self):
        for sizes in ([8, 16, 12, 4], [8, 6, 4]):
            with self.subTest(sizes=sizes), self.assertRaises(IndexError):
                MLPSubject(sizes, seed=1).train(steps=1, batch=1, seed=2)

    def test_gradient_disagrees_with_finite_difference(self):
        self.assertGreater(_max_gradient_error(MLPSubject, [8, 12, 12, 4]), 1e-2)


class TestFullGrad(unittest.TestCase):
    def test_all_units_are_trained(self):
        for sizes in ([8, 24, 24, 4], [8, 24, 24, 24, 24, 4], [8, 16, 12, 4], [8, 6, 4]):
            for task in TASKS:
                with self.subTest(sizes=sizes, task=task):
                    self.assertEqual(_untrained_units(MLPSubjectFullGrad, sizes, task), [[]] * (len(sizes) - 1))

    def test_gradient_matches_finite_difference(self):
        for sizes in ([8, 12, 12, 4], [8, 12, 10, 4]):
            with self.subTest(sizes=sizes):
                self.assertLess(_max_gradient_error(MLPSubjectFullGrad, sizes), 1e-8)

    def test_matches_frozen_version_when_width_is_eight(self):
        """不具合が効かない幅8では、元の版と完全に同じ重みになる。"""
        a, b = MLPSubject([8, 8, 8, 4], seed=1), MLPSubjectFullGrad([8, 8, 8, 4], seed=1)
        for s in (a, b):
            s.train(steps=10, seed=2)
        self.assertEqual((a._net.W, a._net.b), (b._net.W, b._net.b))

    def test_training_reduces_error(self):
        f = MLPSubjectFullGrad([8, 16, 4], seed=24)
        before = f.mean_squared_error(seed=25, n=100)
        f.train(steps=60, batch=8, lr=0.05, seed=26)
        self.assertLess(f.mean_squared_error(seed=25, n=100), before)

    def test_checkpoint_keeps_type_and_is_independent(self):
        s = MLPSubjectFullGrad([8, 12, 4], seed=1)
        cps = {}
        s.train_with_checkpoints((2, 4), seed=2, on_checkpoint=lambda n, cp: cps.update({n: cp}))
        self.assertIs(type(cps[2]), MLPSubjectFullGrad)
        self.assertEqual(cps[4]._net.W, s._net.W)
        self.assertNotEqual(cps[2]._net.W, s._net.W)
        kept = copy.deepcopy(s._net.W)
        cps[4].train(steps=1, seed=3)
        self.assertEqual(s._net.W, kept)


if __name__ == "__main__":
    unittest.main()
