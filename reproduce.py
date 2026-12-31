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
SCRIPTS = {"w1": "w01_staffing", "w2": "w02_charging", "w3": "w03_line", "w5": "w05_ota",
           "w6": "w06_recovery", "w7": "w07_regression", "w8": "w08_gap", "w9": "w09_fleet",
           "w10": "w10_interop", "w11": "w11_observe", "w12": "w12_plant",
           "w13": "w13_robustness", "w14": "w14_detour", "w15": "w15_site",
           "w16": "w16_scenarios", "w17": "w17_strategies", "w19": "w19_two_way",
           "w20": "w20_planners", "w21": "w21_move_or_repair",
           "w22": "w22_measured_faults", "w23": "w23_update_tests",
           "w24": "w24_deadlines", "w25": "w25_extra_staff",
           "w26": "w26_joined", "w27": "w27_loose_ends",
           "w28": "w28_last_questions", "w29": "w29_one_version"}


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
        for part in ("factory", "experiments", "results"):
            shutil.copytree(HERE / part, work / part, ignore=shutil.ignore_patterns("__pycache__"))
        for week in weeks or SCRIPTS:
            for name in published(week, work / "results"):   # copies only, so none can pass unmade
                (work / "results" / name).unlink()
            start = time.time()
            done = subprocess.run([sys.executable, "-m", f"experiments.{SCRIPTS[week]}"], cwd=work,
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
