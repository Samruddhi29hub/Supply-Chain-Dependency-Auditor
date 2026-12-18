#!/usr/bin/env python3
"""Week 1 npm practical: registry integrity + provenance, safely.
Reads npm registry metadata. Downloads ONE lodash tarball to a temp
folder only to hash it (SHA-512). Does NOT install, unpack or run it,
then deletes it. Also records one version with attestations
(sigstore) and one without (lodash 4.17.21).
This registry script does not run npm audit signatures. That prescribed
Exercise 1/4 command practical is in the separate
npm_audit_signatures.py script, with its own evidence file.
Usage: python3 npm_practical.py [output.json]
"""
import base64, hashlib, json, sys, tempfile, urllib.request
from datetime import datetime, timezone
from pathlib import Path

def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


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

def info(name, version):
    url = f"https://registry.npmjs.org/{name}"
    doc = get(url)
    dist = doc["versions"][version]["dist"]
    att = dist.get("attestations")
    return {
        "package": name, "version": version, "registry_url": url,
        "version_url": f"{url}/{version}",
        "published_at": doc.get("time", {}).get(version),
        "resolved_tarball_url": dist["tarball"],
        "integrity": dist.get("integrity"), "shasum_sha1_legacy": dist.get("shasum"),
        "registry_signatures_present": bool(dist.get("signatures")),
        "registry_signature_keyids": [s.get("keyid") for s in dist.get("signatures", [])],
        "attestations_present": bool(att),
        "attestations_url": (att or {}).get("url"),
        "provenance_predicate_type": ((att or {}).get("provenance") or {}).get("predicateType"),
    }

def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("npm-evidence.json")
    lodash = info("lodash", "4.17.21")      # no attestations
    sigstore = info("sigstore", "5.0.2")    # with attestations/provenance
    with tempfile.TemporaryDirectory(prefix="mohit-week1-npm-") as td:
        tarball = Path(td) / "lodash-4.17.21.tgz"
        download_https(lodash["resolved_tarball_url"], tarball)
        digest = hashlib.sha512(tarball.read_bytes()).digest()
        calculated = "sha512-" + base64.b64encode(digest).decode()
        size = tarball.stat().st_size
    # temp tarball deleted here
    lodash.update({"downloaded_size_bytes": size,
                   "calculated_integrity": calculated,
                   "hash_result": "match" if calculated == lodash["integrity"] else "mismatch"})
    evidence = {
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "hash_verified_package": lodash,
        "with_provenance": sigstore,
        "without_provenance": {"package": "lodash", "version": "4.17.21",
                               "attestations_present": lodash["attestations_present"]},
        "npm_audit_signatures": "separate practical: see scripts/npm_audit_signatures.py and evidence/npm-audit-signatures.json",
        "safety": "Tarball downloaded to temp only for hashing; not installed, not unpacked, not run; deleted after hashing.",
        "note": "Attestations present means a provenance record exists in registry metadata. Full Sigstore bundle verification is module work for a later week, not claimed here.",
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(evidence, indent=2) + "\n")
    print(json.dumps(evidence, indent=2))

if __name__ == "__main__":
    main()
