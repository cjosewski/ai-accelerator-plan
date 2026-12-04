"""Fixture tracker identity for offline tests; never a real repository or Project."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import tracker_settings  # noqa: E402

FIXTURE = {"schema_version": 1, "owner": "example-owner", "repository": "example-owner/example-repo",
           "repository_visibility": "private", "number": 99, "id": "PROJECT_NODE_FIXTURE",
           "url": "https://github.com/users/example-owner/projects/99"}


def install():
    tracker_settings.install(FIXTURE)
