"""コマンド `nichika` の入口。`demo --json` に第2標準タスクの結果も含める。

cli.py の run_demo は、JSON出力では第1標準タスクを出したところで戻るため、第2標準タスクを測らない。
cli.py は FREEZE.md でハッシュ固定されているので変更せず、demo --json だけをここで補う。
引数の処理・表形式の demo・m1c〜m1g は cli.py のまま使う。`python -m nichika` は固定された入口
(__main__.py)から cli.py を直接呼ぶので、この補いは効かない。
"""
import contextlib
import io
import json
import sys

from . import cli
from .measure import DEFAULT_THETAS, TASK2_ANGLES_RAD, TASK2_AXIS, measure
from .quat import rotation_q
from .subjects import ConstantSubject, ExactActionSubject, MLPSubject
from .verdict import classify

_frozen_run_demo = cli.run_demo


def _task2(steps, batch, lr, seed, thetas):
    """第2標準タスク(回転の作用回帰)の結果。被験体・乱数種・測定条件は cli.run_demo の表形式と同じ。"""
    trained = MLPSubject([8, 24, 24, 4], seed=seed)
    trained.train(steps=steps, batch=batch, lr=lr, seed=seed + 1, task="action")
    mse = trained.mean_squared_error(seed=seed + 2, task="action")
    subjects = {
        "陽性対照(厳密な共役作用)": ExactActionSubject(),
        "陰性対照(乱数NN)": MLPSubject([8, 12, 12, 4], seed=seed + 3),
        "消極対照(定数NN)": ConstantSubject(),
        f"本被験体(学習済みMLP・作用回帰、MSE {mse:.3f})": trained,
    }
    angle = TASK2_ANGLES_RAD[1]
    results = []
    for name, f in subjects.items():
        profile = measure(f, thetas=thetas, seed=seed + 6, mode="action", q=rotation_q(angle, TASK2_AXIS))
        per_theta = {str(theta): vars(m) for theta, m in profile.items()}
        results.append({"name": name, "verdict": classify(profile), "per_theta": per_theta})
    return {
        "mode": "action",
        "injection": "left-multiplication on vector argument (fixed q)",
        "q_rotation_angle_rad": angle,
        "subjects": results,
    }


def run_demo(steps=1200, batch=16, lr=0.05, seed=42, thetas=DEFAULT_THETAS, json_output=False):
    """cli.run_demo と同じ実演。JSON出力では、第2標準タスクの結果を task2 に加えて1つのJSONで出す。"""
    conditions = {"steps": steps, "batch": batch, "lr": lr, "seed": seed, "thetas": thetas}
    if not json_output:
        return _frozen_run_demo(**conditions)
    first = io.StringIO()
    with contextlib.redirect_stdout(first):
        _frozen_run_demo(**conditions, json_output=True)
    payload = json.loads(first.getvalue())
    payload["task2"] = _task2(**conditions)
    print(json.dumps(payload, ensure_ascii=False, indent=1))
    return 0


def main(argv=None):
    """引数の処理は cli.main に任せ、その間だけ cli.run_demo を上の run_demo に差し替える。"""
    cli.run_demo = run_demo
    try:
        return cli.main(argv)
    finally:
        cli.run_demo = _frozen_run_demo


if __name__ == "__main__":
    sys.exit(main())
