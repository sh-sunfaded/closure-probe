"""MLPSubjectの学習の不具合を直した版(MLPSubjectFullGrad)。

凍結済みのsubjects.pyの_train_blockは、下の層へ返す誤差の長さを、その層の幅len(acts[li])
ではなく一つ前の層の幅len(acts[li - 1])にしている。第1隠れ層では入力の長さ8になるため、
9番目以降のユニットは重みもバイアスも初期値のまま残る。幅が途中で減る形と、第1隠れ層の幅が
8未満の形ではIndexErrorになる。

subjects.pyはFREEZE.mdでハッシュ固定され、過去の測定はその挙動で得たものなので変更しない。
nichika/__init__.pyも固定されているため、このモジュールから直接読み込む:

    from nichika.subjects_fullgrad import MLPSubjectFullGrad
"""
import random

from .subjects import MLPSubject


class MLPSubjectFullGrad(MLPSubject):
    """全ての層の全ユニットに勾配を渡すMLPSubject。初期値と学習データの乱数列は元と同じ。"""

    def _train_block(self, rng: random.Random, steps: int, batch: int, lr: float, task: str):
        """元の_train_blockと同じ更新。違いは誤差ndの長さだけ。"""
        net = self._net
        for _ in range(steps):
            gw = [[[0.0] * len(r) for r in w] for w in net.W]
            gb = [[0.0] * len(b) for b in net.b]
            for _ in range(batch):
                x, target = self._draw_task(task, rng)
                acts = net.forward(x)
                delta = [(a - t) for a, t in zip(acts[-1], target)]
                for li in range(len(net.W) - 1, -1, -1):
                    a_prev = acts[li]
                    for o in range(len(delta)):
                        gb[li][o] += delta[o] / batch
                        row_g = gw[li][o]
                        for i in range(len(a_prev)):
                            row_g[i] += delta[o] * a_prev[i] / batch
                    if li > 0:
                        w = net.W[li]
                        nd = [0.0] * len(acts[li])  # 元の版はlen(acts[li - 1])
                        for i in range(len(nd)):
                            nd[i] = sum(w[o][i] * delta[o] for o in range(len(delta)))
                        nd = [s * (1.0 - a * a) for s, a in zip(nd, acts[li])]
                        delta = nd
            for li in range(len(net.W)):
                for o in range(len(net.b[li])):
                    net.b[li][o] -= lr * gb[li][o]
                    row_w = net.W[li][o]
                    row_g = gw[li][o]
                    for i in range(len(row_w)):
                        row_w[i] -= lr * row_g[i]

    def checkpoint(self):
        """重みを複製した同じ型の被験体を返す(元の版はMLPSubjectを返すため、続きの学習が元の挙動に戻る)。"""
        clone = type(self).__new__(type(self))
        clone._net = super().checkpoint()._net
        clone._eval_rng = None
        return clone
