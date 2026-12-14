"""Judge published controls and submitted answers in a temporary copy."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix="pg-rankings-") as tmp:
    work = Path(tmp) / "goal"
    shutil.copytree(root, work, ignore=shutil.ignore_patterns(
        ".git", ".lake", "__pycache__", "judge_jobs.json", "*.log"))
    proofs = work / "Proofs"
    proofs.mkdir(exist_ok=True)
    controls = [work / "reference" / "proofs" / (name + ".lean")
                for name in ("eight_in_18", "nine_in_24")]

    def judge():
        subprocess.run([sys.executable, "tools/selfcheck.py"], cwd=work, check=True)

    if any((proofs / p.name).exists() and (proofs / p.name).read_bytes() != p.read_bytes()
           for p in controls):
        judge()
    for p in controls:
        shutil.copyfile(p, proofs / p.name)
    judge()
