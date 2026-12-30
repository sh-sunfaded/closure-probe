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


def _output_errors(net, acts, target):
    """各層の出力側の誤差(活性化前の値に対する勾配)を、入力側の層から順に並べて返す。"""
    errors = [[a - t for a, t in zip(acts[-1], target)]]
    for w, act in zip(reversed(net.W[1:]), reversed(acts[1:-1])):
        upper = errors[0]
        # 長さはこの層の幅len(act)。元の版は一つ前の層の幅を使っていた。
        back = [sum(row[i] * e for row, e in zip(w, upper)) for i in range(len(act))]
        errors.insert(0, [g * (1.0 - a * a) for g, a in zip(back, act)])
    return errors


class MLPSubjectFullGrad(MLPSubject):
    """全ての層の全ユニットに勾配を渡すMLPSubject。初期値と学習データの乱数列は元と同じ。"""

    def _train_block(self, rng: random.Random, steps: int, batch: int, lr: float, task: str):
        """元の_train_blockと同じミニバッチ勾配降下。違いは下の層へ返す誤差の長さだけ。"""
        net = self._net
        for _ in range(steps):
            grad_w = [[[0.0] * len(row) for row in w] for w in net.W]
            grad_b = [[0.0] * len(b) for b in net.b]
            for _ in range(batch):
                x, target = self._draw_task(task, rng)
                acts = net.forward(x)
                for li, errors in enumerate(_output_errors(net, acts, target)):
                    for o, e in enumerate(errors):
                        grad_b[li][o] += e / batch
                        grad_w[li][o] = [g + e * a / batch for g, a in zip(grad_w[li][o], acts[li])]
            net.W = [
                [[v - lr * g for v, g in zip(row, row_g)] for row, row_g in zip(w, w_g)]
                for w, w_g in zip(net.W, grad_w)
            ]
            net.b = [[v - lr * g for v, g in zip(b, b_g)] for b, b_g in zip(net.b, grad_b)]

    def checkpoint(self):
        """重みを複製した同じ型の被験体を返す(元の版はMLPSubjectを返すため、続きの学習が元の挙動に戻る)。"""
        clone = type(self).__new__(type(self))
        clone._net = super().checkpoint()._net
        clone._eval_rng = None
        return clone
