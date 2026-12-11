#!/usr/bin/env python3
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

FLEET_CHANGES = [
    "crossplay-output-contract",
    "wedding-ssot-canon-1a-5a",
    "indiana-sd29-compliance-and-budget",
]

def main() -> int:
    repo = Path(__file__).resolve().parents[2]
    validator = repo / "openspec" / "changes" / "crossplay-output-contract" / "skill-package" / "scripts" / "openspec_spark_validator.py"
    with tempfile.TemporaryDirectory() as td:
        troot = Path(td)
        (troot / "openspec" / "changes").mkdir(parents=True)
        (troot / "openspec" / "config.yaml").write_text("schema: spec-driven\n", encoding="utf-8")
        for ch in FLEET_CHANGES:
            src = repo / "openspec" / "changes" / ch
            if not src.is_dir():
                print(f"Missing expected change dir: {src}", file=sys.stderr)
                return 1
            shutil.copytree(src, troot / "openspec" / "changes" / ch)
        res = subprocess.run([sys.executable, "-B", str(validator), str(troot), "--strict"])
        return res.returncode

if __name__ == "__main__":
    raise SystemExit(main())
