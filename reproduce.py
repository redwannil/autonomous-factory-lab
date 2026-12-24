"""Rerun the experiments in a temporary folder and compare every file with results/.

python3 reproduce.py          everything
python3 reproduce.py w5 w12   only these weeks
Nothing in this folder is changed. Exit code 1 means that something differs.
"""
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = {"w1": "experiments", "w2": "charging_experiments", "w3": "line_experiments",
           "w5": "ota_experiments", "w6": "recovery_experiments", "w7": "regression_experiments",
           "w8": "gap_experiments", "w9": "fleet_experiments", "w10": "interop_experiments",
           "w11": "observe_experiments", "w12": "plant_experiments", "w13": "robustness_experiments"}


def published(week, folder):
    """Names of a week's files; W1's have no week in their name."""
    names = {p.name for p in folder.glob("*")}
    if week == "w1":
        return {n for n in names if n.split("_")[0] not in SCRIPTS}
    return {n for n in names if n.startswith(week + "_")}


def differences(week, ours, theirs):
    names = published(week, ours) | published(week, theirs)
    return sorted(n for n in names if not ((ours / n).exists() and (theirs / n).exists()
                                           and (ours / n).read_bytes() == (theirs / n).read_bytes()))


def main(weeks):
    if unknown := set(weeks) - set(SCRIPTS):
        raise SystemExit(f"Unknown: {', '.join(sorted(unknown))}. Choose from {', '.join(SCRIPTS)}")
    failed = False
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        for source in HERE.glob("*.py"):
            shutil.copy(source, work)
        shutil.copytree(HERE / "results", work / "results")
        for week in weeks or SCRIPTS:
            for name in published(week, work / "results"):   # copies only, so none can pass unmade
                (work / "results" / name).unlink()
            start = time.time()
            done = subprocess.run([sys.executable, f"{SCRIPTS[week]}.py"], cwd=work,
                                  stdout=subprocess.DEVNULL)
            wrong = differences(week, HERE / "results", work / "results")
            failed |= bool(done.returncode or wrong)
            count = len(published(week, HERE / "results"))
            print(f"{week:4} {time.time() - start:5.0f} s  "
                  + (f"DIFFERENT: {', '.join(wrong)}" if wrong else f"{count} files identical")
                  + (f"  exit code {done.returncode}" if done.returncode else ""), flush=True)
    if not weeks:
        output = subprocess.run([sys.executable, "reliability.py"], cwd=HERE, capture_output=True)
        same = output.stdout == (HERE / "baseline.csv").read_bytes()
        failed |= not same
        print("baseline.csv", "identical" if same else "DIFFERENT")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
