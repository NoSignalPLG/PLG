import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
MANIFEST_PATH = os.path.join(HERE, "manifest.json")

_SAFE_MODE_RE = re.compile(rb"^SAFE_MODE\s*=\s*(True|False)\s*$", re.MULTILINE)
_SAFE_MODE_PLACEHOLDER = b"SAFE_MODE = <TOGGLE>"

_EXCLUDED_FILES = frozenset({"apply_update.bat", "manager.pyc", "manifest.json", "_tmp_update.zip"})
_EXCLUDED_DIRS = frozenset({".git", "__pycache__", "versions", "_update_tmp"})


def _normalize_for_hash(filename, data):
    data = data.replace(b"\r\n", b"\n")
    if filename == "roulette.py" or filename == "roulette.pyc":
        data = _SAFE_MODE_RE.sub(_SAFE_MODE_PLACEHOLDER, data)
    return data


def _compute_hashes():
    hashes = {}
    for root, dirs, files in os.walk(HERE):
        dirs[:] = [d for d in dirs if d not in _EXCLUDED_DIRS]
        for fname in files:
            if not (fname.endswith(".py") or fname.endswith(".txt") or fname.endswith(".pyc")):
                continue
            if fname in _EXCLUDED_FILES:
                continue
            full_path = os.path.join(root, fname)
            rel_path = os.path.relpath(full_path, HERE).replace("\\", "/")
            with open(full_path, "rb") as f:
                data = _normalize_for_hash(fname, f.read())
            hashes[rel_path] = hashlib.sha256(data).hexdigest()
    return hashes


def build_manifest():
    hashes = _compute_hashes()
    try:
        with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
            json.dump({"version": 1, "files": hashes}, f, indent=2)
        print(f"[integrity] wrote manifest.json ({len(hashes)} files)")
    except OSError:
        print("[integrity] ERROR: Could not write manifest.json. Is the folder read-only?")
    return hashes


def verify():
    if not os.path.exists(MANIFEST_PATH):
        print("\n================================================================")
        print("INTEGRITY CHECK FAILED")
        print("  manifest.json is missing from this copy.")
        print("  Please get a clean copy of PLG.")
        print("================================================================")
        return False

    try:
        with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
            expected = json.load(f).get("files", {})
    except (json.JSONDecodeError, OSError) as e:
        print(f"\n[integrity] could not read manifest: {e}")
        return False

    actual = _compute_hashes()
    modified = sorted(f for f in expected if f in actual and actual[f] != expected[f])
    missing = sorted(f for f in expected if f not in actual)
    extra = sorted(f for f in actual if f not in expected)

    if modified or missing:
        print("\n================================================================")
        print("INTEGRITY CHECK FAILED")
        if modified:
            print("  modified: " + ", ".join(modified))
        if missing:
            print("  missing:  " + ", ".join(missing))
        if extra:
            print("  extra:    " + ", ".join(extra))
        print("  This copy of PLG has been altered from the original.")
        print("  Please use the Revert option below or get a clean copy.")
        print("================================================================")
        return False
    return True
