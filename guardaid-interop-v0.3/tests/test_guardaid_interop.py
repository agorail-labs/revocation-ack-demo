"""Pytest wrapper: the executable cases live in run_cases.py (single source
of truth). This asserts the frozen outcome: every case passes against the
reference model, with the counts recorded in the run report."""
import json, subprocess, sys, pathlib
HERE = pathlib.Path(__file__).parent

def test_all_cases_pass_against_reference_model(tmp_path):
    out = tmp_path / "run.json"
    env = {"PYTHONPATH": str(HERE.parent / "src"), "PATH": "/usr/bin:/bin"}
    p = subprocess.run([sys.executable, str(HERE / "run_cases.py"), "--out", str(out)],
                       capture_output=True, text=True, env=env)
    assert p.returncode == 0, p.stdout + p.stderr
    report = json.loads(out.read_text())
    assert report["counts"] == {"total": 22, "pass": 22, "fail": 0}
    ids = [r["id"] for r in report["results"]]
    assert ids == ["PC-01","GA-01","GA-02","GA-03","GA-04","GA-05","GA-06","GA-07","GA-08",
                   "GA-09","GA-10","GA-11","GA-12","GA-13","GA-14","GA-15","GA-16","GA-17",
                   "NC-01","NC-02","GA-18","GA-19"]
