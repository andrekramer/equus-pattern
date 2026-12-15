"""Run the decision-memory examples and proofs, optionally replaying Advaita."""
import argparse
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
LEAN = HERE.parent / "lean"


def check(advaita=None):
    subprocess.run([sys.executable, "-B", "tomorrow.py"], cwd=HERE, check=True)
    # Lake builds the local modules and selects the project's pinned toolchain.
    subprocess.run(["lake", "build", "Equus"], cwd=LEAN, check=True)
    subprocess.run(
        ["lake", "env", "lean", "-DwarningAsError=true", "CheckDecisionMemory.lean"],
        cwd=LEAN, check=True,
    )
    if advaita is not None:
        replay = subprocess.check_output(
            [sys.executable, "-B", "response_check.py", str(advaita.expanduser().resolve())],
            cwd=HERE, text=True,
        )
        if replay != (HERE / "response_check.json").read_text():
            raise SystemExit("Replay differed from response_check.json. Compare with the diff command in tomorrow.md.")
        print("Advaita replay matched response_check.json.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--advaita", type=Path, help="Path to the optional advaita-agent checkout")
    check(parser.parse_args().advaita)
