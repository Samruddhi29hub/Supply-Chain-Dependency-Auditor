#!/usr/bin/env python3
"""Week 1 Exercise 4 (PyPI): hash one wheel safely.
Downloads ONE wheel to a temp folder, does NOT install/unpack/run it,
compares SHA-256 with PyPI, changes exactly one byte in a copy,
hashes again, then deletes both package files.
Usage: python3 pypi_practical.py [output.json]
"""
import hashlib, json, sys, tempfile, urllib.request
from datetime import datetime, timezone
from pathlib import Path

PACKAGE, VERSION = "requests", "2.32.3"
API = f"https://pypi.org/pypi/{PACKAGE}/{VERSION}/json"

def sha256(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def download_https(url, dest, limit=50*1024*1024):
    """HTTPS-only download with timeout and size limit; never installs/runs."""
    if not url.startswith("https://"):
        raise ValueError(f"Refusing non-HTTPS URL: {url}")
    total=0
    with urllib.request.urlopen(url, timeout=30) as r, open(dest,"wb") as f:
        while True:
            chunk=r.read(65536)
            if not chunk: break
            total+=len(chunk)
            if total>limit: raise ValueError("Download larger than size limit")
            f.write(chunk)

def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("pypi-evidence.json")
    with urllib.request.urlopen(API, timeout=30) as r:
        meta = json.load(r)
    wheel = next(f for f in meta["urls"] if f["filename"] == "requests-2.32.3-py3-none-any.whl")
    official = wheel["digests"]["sha256"]
    with tempfile.TemporaryDirectory(prefix="mohit-week1-pypi-") as td:
        original = Path(td) / "package.whl"  # fixed name, never trust metadata as a path
        download_https(wheel["url"], original)  # download only
        calculated = sha256(original)
        data = bytearray(original.read_bytes())
        changed_index = len(data) // 2
        old = data[changed_index]
        data[changed_index] ^= 0x01  # flip one bit = exactly one byte changed
        changed = Path(td) / "changed-package.whl"
        changed.write_bytes(bytes(data))
        changed_hash = sha256(changed)
        size = original.stat().st_size
    # TemporaryDirectory has now deleted both package files
    evidence = {
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "package": PACKAGE, "version": VERSION, "filename": wheel["filename"],
        "pypi_json_url": API, "download_url": wheel["url"],
        "file_size_bytes": size, "official_sha256": official,
        "calculated_sha256": calculated,
        "original_result": "match" if calculated == official else "mismatch",
        "changed_byte_index_zero_based": changed_index,
        "changed_byte_old_value": old, "changed_byte_new_value": old ^ 0x01,
        "changed_copy_sha256": changed_hash,
        "changed_result": "match" if changed_hash == official else "mismatch",
        "safety": "Downloaded to temp only; not installed, not unpacked, not run; temp files deleted.",
        "upload_time": wheel.get("upload_time_iso_8601") or wheel.get("upload_time"),
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(evidence, indent=2) + "\n")
    print(json.dumps(evidence, indent=2))

if __name__ == "__main__":
    main()
