"""Tracker identity: the GitHub repository and Project the tracking tools manage.

The identity is read from ``tracker-settings.json`` at the repository root when present.

* Generators call :func:`read` on every run. With settings they link issue
  references and source files to the tracked repository; without them they
  render plain ``#N`` text and relative paths.
* Tracker tools use the in-process :data:`SETTINGS`, :data:`TARGET` and
  :data:`PROJECT` dictionaries, filled from the file at import, and call
  :func:`require` before any GitHub access. Tests call :func:`install` with a
  fixture identity; the dictionaries are updated in place so every importer sees it.
"""
from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
FILENAME = "tracker-settings.json"
VISIBILITIES = ("public", "private")
TARGET_KEYS = ("repository", "owner", "number", "id")
PROJECT_KEYS = ("owner", "number", "url", "id", "repository")

SETTINGS: dict = {}
TARGET: dict = {}
PROJECT: dict = {}
_LOAD_ERROR: list = []


class SettingsError(ValueError):
    """Missing or malformed tracker identity."""


def validate(data):
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        raise SettingsError(f"{FILENAME} must be a JSON object with schema_version 1")
    repository, owner = data.get("repository"), data.get("owner")
    if not (isinstance(owner, str) and owner and isinstance(repository, str)
            and repository.count("/") == 1 and repository.split("/")[0] and repository.split("/")[1]):
        raise SettingsError(f"{FILENAME} needs owner and an owner/name repository")
    if type(data.get("number")) is not int or data["number"] <= 0:
        raise SettingsError(f"{FILENAME} needs a positive Project number")
    for key in ("id", "url"):
        if not (isinstance(data.get(key), str) and data[key]):
            raise SettingsError(f"{FILENAME} needs the Project {key}")
    if data.get("repository_visibility") not in VISIBILITIES:
        raise SettingsError(f"{FILENAME} must set repository_visibility to one of {', '.join(VISIBILITIES)}")
    return data


def read(root=ROOT):
    """Return validated settings from ``root``, or None when the file is absent."""
    path = Path(root) / FILENAME
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        raise SettingsError(f"Cannot read {FILENAME}: {exc}") from exc
    return validate(data)


def install(data):
    """Replace the in-process identity (in place) with validated ``data``."""
    data = validate(dict(data))
    for target, keys in ((SETTINGS, None), (TARGET, TARGET_KEYS), (PROJECT, PROJECT_KEYS)):
        target.clear()
        target.update(data if keys is None else {key: data[key] for key in keys})
    _LOAD_ERROR.clear()


def require():
    """Fail clearly when no tracker identity is configured."""
    if not SETTINGS:
        reason = _LOAD_ERROR[0] if _LOAD_ERROR else f"{FILENAME} is missing"
        raise SettingsError(f"Tracker identity unavailable: {reason}. The tracking tools run only in the "
                            f"working repository that holds {FILENAME}.")
    return SETTINGS


def issue_url(settings, number):
    return f"https://github.com/{settings['repository']}/issues/{number}"


def blob_url(settings, path, anchor=""):
    return (f"https://github.com/{settings['repository']}/blob/main/" + quote(path, safe="/")
            + ("#" + anchor if anchor else ""))


def issue_ref(settings, number):
    """Markdown issue reference: a link with settings, plain ``#N`` without."""
    return f"[#{number}]({issue_url(settings, number)})" if settings else f"#{number}"


try:
    _initial = read()
except SettingsError as _exc:
    _LOAD_ERROR.append(str(_exc))
else:
    if _initial:
        install(_initial)
