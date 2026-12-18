#!/usr/bin/env python3
"""Tiny AC-05 starter for Mohit's FR-07 verifier (PGCP-ITISS-007).

What this DOES:
  - Calculates a SHA-256 hash of a local file (reads it, never runs it).
  - Compares it with an expected hash: match / mismatch / not_checked.
  - Reports hash, signature and provenance as SEPARATE fields (AC-05).

What this does NOT do (honest limits):
  - It does not download anything, and does not install/unpack/run packages.
  - It does not cryptographically verify a signature or provenance bundle.
    Signature/provenance here are only labels passed in by the caller:
    present / not_available / not_checked. Never "valid" from this file.
  - A hash match does not prove a package is safe. Missing provenance
    does not prove a package is malicious.
  - The JSON shape is the Week 1 proposal; confirm it with Samruddhi,
    Charvi and Debapriya before treating it as the team contract.

Run the built-in test (no internet needed):
    python3 verifier.py --self-test

Check one file yourself:
    python3 verifier.py myfile.whl --expected-sha256 <64 hex characters>
"""
import argparse
import hashlib
import json
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ALLOWED_LABELS = {"present", "not_available", "not_checked"}
HEX64 = re.compile(r"^[0-9a-fA-F]{64}$")


def sha256_of(path: Path) -> str:
    """Hash a file in small chunks, so a big file does not fill memory."""
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify(path, expected_sha256=None, registry_sha256=None,
           signature="not_checked", provenance="not_checked"):
    """Return one result dict with hash/signature/provenance kept separate."""
    if signature not in ALLOWED_LABELS or provenance not in ALLOWED_LABELS:
        raise ValueError(f"signature/provenance must be one of {sorted(ALLOWED_LABELS)}")

    result = {
        "file": str(path),
        "hash": {"status": "not_checked", "algorithm": "sha256",
                 "expected": expected_sha256, "calculated": None},
        "signature": {"status": signature,
                      "detail": "label only; bundle not verified by this starter"},
        "provenance": {"status": provenance,
                       "detail": "label only; bundle not verified by this starter"},
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "error": None,
    }

    # Lock hash and registry hash disagreeing is its own finding.
    if (expected_sha256 and registry_sha256
            and expected_sha256.lower() != registry_sha256.lower()):
        result["hash"]["status"] = "lock_registry_disagreement"
        result["hash"]["registry_expected"] = registry_sha256
        return result

    # No expected hash, or a badly formed one: not_checked, never "safe".
    if not expected_sha256 or not HEX64.match(expected_sha256):
        result["error"] = "expected SHA-256 missing or not 64 hex characters"
        return result

    try:
        calculated = sha256_of(Path(path))
    except OSError as exc:
        result["error"] = f"could not read file: {exc}"
        return result

    result["hash"]["calculated"] = calculated
    result["hash"]["status"] = (
        "match" if calculated == expected_sha256.lower() else "mismatch"
    )
    return result


def self_test() -> int:
    """AC-05 in miniature: unchanged = match, one byte changed = mismatch."""
    checks = []
    with tempfile.TemporaryDirectory(prefix="mohit-ac05-") as td:
        original = Path(td) / "package.bin"
        original.write_bytes(b"hello supply chain" * 100)
        expected = sha256_of(original)

        r1 = verify(original, expected, provenance="not_available")
        checks.append(("unchanged file -> match",
                       r1["hash"]["status"] == "match"
                       and r1["provenance"]["status"] == "not_available"))

        data = bytearray(original.read_bytes())
        data[len(data) // 2] ^= 0x01  # exactly one byte changed
        changed = Path(td) / "changed.bin"
        changed.write_bytes(bytes(data))
        r2 = verify(changed, expected, provenance="not_available")
        checks.append(("one byte changed -> mismatch",
                       r2["hash"]["status"] == "mismatch"))

        r3 = verify(original, expected_sha256=None)
        checks.append(("missing hash -> not_checked (never safe)",
                       r3["hash"]["status"] == "not_checked"))

        r4 = verify(original, expected, registry_sha256="0" * 64)
        checks.append(("lock vs registry differ -> disagreement reported",
                       r4["hash"]["status"] == "lock_registry_disagreement"))

    for name, ok in checks:
        print(f"{'PASS' if ok else 'FAIL'}  {name}")
    print("\nExample result (note the three separate fields):")
    print(json.dumps(r1, indent=2))
    return 0 if all(ok for _, ok in checks) else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("file", nargs="?", help="local file to hash (never run)")
    parser.add_argument("--expected-sha256", help="expected hash, 64 hex characters")
    parser.add_argument("--registry-sha256", help="optional second expected hash")
    parser.add_argument("--signature", default="not_checked", choices=sorted(ALLOWED_LABELS))
    parser.add_argument("--provenance", default="not_checked", choices=sorted(ALLOWED_LABELS))
    parser.add_argument("--self-test", action="store_true", help="run the AC-05 mini test")
    args = parser.parse_args()

    if args.self_test:
        return self_test()
    if not args.file:
        parser.error("give a file, or use --self-test")
    print(json.dumps(verify(args.file, args.expected_sha256, args.registry_sha256,
                            args.signature, args.provenance), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
