"""コマンド nichika の入口(cli_demo)の検査。固定された cli.py の出力と突き合わせる(学習は最小規模)。"""
import contextlib
import io
import json
import os
import unittest

from nichika import cli, cli_demo
from nichika.measure import DEFAULT_THETAS, TASK2_ANGLES_RAD

ARGS = ["demo", "--steps", "40", "--seed", "61"]


def _run(main, argv):
    """終了コードと標準出力を返す。"""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = main(argv)
    return code, buf.getvalue()


class TestCliDemo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.code, out = _run(cli_demo.main, ARGS + ["--json"])
        cls.payload = json.loads(out)  # 出力の全体が1つのJSONでなければ、ここで失敗する
        cls.table = _run(cli.main, ARGS)

    def test_first_task_is_same_as_frozen_json(self):
        """第2標準タスクを除けば、固定された cli.py のJSON(第1標準タスクだけ)と同じ。"""
        code, out = _run(cli.main, ARGS + ["--json"])
        first = {k: v for k, v in self.payload.items() if k != "task2"}
        self.assertEqual((self.code, first), (code, json.loads(out)))

    def test_second_task_matches_table(self):
        """第2標準タスクの名前・一貫性・判定は、表形式の末尾4行と同じ。"""
        task2 = self.payload["task2"]
        self.assertEqual((task2["mode"], task2["q_rotation_angle_rad"]), ("action", TASK2_ANGLES_RAD[1]))
        rows = []
        for s in task2["subjects"]:
            self.assertEqual(list(s["per_theta"]), [str(t) for t in DEFAULT_THETAS])
            consistency = s["per_theta"][str(DEFAULT_THETAS[-1])]["consistency_med"]
            rows.append(f"{s['name']} | 一貫性 {consistency:.2f} | {cli._VERDICT_TEXT[s['verdict']]}")
        self.assertEqual(rows, self.table[1].splitlines()[-4:])

    def test_table_is_same_as_frozen_cli(self):
        self.assertEqual(_run(cli_demo.main, ARGS), self.table)

    def test_frozen_function_is_restored(self):
        """途中で止まっても、差し替えた cli.run_demo は元に戻る。"""
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            cli_demo.main(["nope"])
        self.assertEqual(cli.run_demo.__module__, "nichika.cli")

    def test_installed_command_uses_this_entry(self):
        with open(os.path.join(os.path.dirname(__file__), "..", "pyproject.toml"), encoding="utf-8") as fh:
            self.assertIn('\nnichika = "nichika.cli_demo:main"\n', fh.read())


if __name__ == "__main__":
    unittest.main()
