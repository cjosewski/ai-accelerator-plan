"""Legacy entry point: read-only by default; optional project number must equal the configured Project number."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from project_tracker import main

if __name__ == "__main__":
    raise SystemExit(main(legacy=True))
