"""Run: python3 -I tests/goals_test.py"""
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parent.parent / "plugins/tana/skills/goals/goals.py"


def goal(**kw):
    return {"name": "n", "measure": "echo 5", "direction": "down", "limit": 10, "target": 1, **kw}


class GoalsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = pathlib.Path(tmp.name)

    def write(self, *goals):
        (self.dir / "goals.json").write_text(json.dumps({"goals": list(goals)}))

    def commit(self):
        for a in (["init", "-q"], ["add", "-A"], ["-c", "user.email=e@x", "-c", "user.name=e", "commit", "-qm", "x", "--allow-empty"]):
            subprocess.run(["git", *a], cwd=self.dir, check=True)

    def run_it(self, *args):
        r = subprocess.run([sys.executable, "-I", str(SCRIPT), *args], cwd=self.dir, capture_output=True, text=True)
        self.assertNotIn("Traceback", r.stderr)
        return r.returncode, r.stdout

    def test_limits(self):
        for g, code in [
            (goal(), 0), (goal(limit=5), 0), (goal(limit=4), 1),
            (goal(direction="up", limit=5), 0), (goal(direction="up", limit=6), 1),
        ]:
            self.write(g)
            self.assertEqual(self.run_it()[0], code, g)

    def test_unmeasured_is_not_a_pass(self):
        for cmd in ("exit 3", "echo hello", "true", "echo nan"):
            self.write(goal(measure=cmd))
            self.assertEqual(self.run_it()[0], 2, cmd)

    def test_bad_files(self):
        self.assertEqual(self.run_it()[0], 2)
        for goals in ([], [goal(), goal()], [goal(direction="left")], [goal(limit="9")], [goal(runs=0)], [{"name": "n"}]):
            self.write(*goals)
            self.assertEqual(self.run_it()[0], 2, goals)

    def test_median(self):
        self.write(goal(measure="echo x >> c; case $(wc -l < c) in 2) echo 99;; *) echo 5;; esac", runs=3))
        self.assertEqual(self.run_it()[0], 0)

    def test_base_refuses_weakening(self):
        self.write(goal())
        self.commit()
        for new, code in [
            ([goal()], 0), ([goal(limit=8)], 0), ([goal(), goal(name="extra")], 0), ([goal(target=2)], 0),
            ([goal(limit=11)], 1), ([goal(measure="echo 1")], 1), ([goal(direction="up", limit=1)], 1),
            ([goal(runs=2)], 1), ([goal(name="renamed")], 1),
        ]:
            self.write(*new)
            self.assertEqual(self.run_it("--base", "HEAD")[0], code, new)
        (self.dir / "goals.json").unlink()
        self.assertEqual(self.run_it("--base", "HEAD")[0], 1)

    def test_branch_behind_a_tightened_base(self):
        self.write(goal())
        self.commit()
        git = lambda *a: subprocess.run(["git", "-c", "user.email=e@x", "-c", "user.name=e", *a], cwd=self.dir, check=True, capture_output=True)
        git("branch", "feature")
        self.write(goal(limit=7))
        git("commit", "-qam", "tighten")
        git("branch", "-m", "trunk")
        git("checkout", "-q", "feature")
        self.assertEqual(self.run_it("--base", "trunk")[0], 0)
        self.write(goal(limit=11))
        self.assertEqual(self.run_it("--base", "trunk")[0], 1)

    def test_prints_the_exact_number(self):
        self.write(goal(measure="echo 1234567", limit=1234566))
        self.assertIn("1234567 (limit 1234566,", self.run_it()[1])

    def test_base_without_goals_and_missing_base(self):
        self.commit()
        self.write(goal())
        self.assertEqual(self.run_it("--base", "HEAD")[0], 0)
        self.assertEqual(self.run_it("--base", "origin/main")[0], 2)


if __name__ == "__main__":
    unittest.main()
