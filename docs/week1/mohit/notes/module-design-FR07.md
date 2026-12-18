# Module Design Note — FR-07 Hash and Signature Verifier

Mohit Singh Rathore, PGCP-ITISS-007. Week 1 design proposal.
**Status: proposal only. The exact data contract must be confirmed with Charvi,
Debapriya, Samruddhi, Dipak Upase (draft data contract; SRS: Deepak Upase),
Divyajothi S (SQLite schema) and the mentor. No coordination is claimed.**

## Goal (SRS FR-07, high priority)

Compare file hashes, verify available signatures, and report provenance.
Acceptance test AC-05: an unchanged file shows "match", a file with one byte
changed shows "mismatch", and signature/provenance results are reported
separately from the hash result.

## Input (proposed)

From Charvi (npm): name, version, resolved URL, integrity (sha512-...),
dependency path, direct/transitive flag.
From Debapriya (pip): name, version, download URL, SHA-256 digest if known,
dependency path, direct/transitive flag.

```json
{
  "ecosystem": "npm | pip",
  "name": "lodash",
  "version": "4.17.21",
  "download_url": "https://registry.npmjs.org/lodash/-/lodash-4.17.21.tgz",
  "lock_hash": {"algorithm": "sha512", "value": "sha512-...", "source": "package-lock.json integrity"},
  "registry_hash": {"algorithm": "sha512", "value": "sha512-...", "source": "npm registry dist.integrity"},
  "dependency_path": ["my-app", "express", "lodash"],
  "direct": false
}
```

If a hash or the URL is missing, the verifier may look it up from the
npm registry or PyPI JSON API. If it still cannot be found, result is
`not_checked`, never clean.

## Process

1. Validate input; HTTPS download URLs only, check redirects stay HTTPS and do not go to private/internal addresses (SSRF guard), and prefer expected registry hosts.
2. Download to a temporary folder with a 30-second timeout and a size limit (Week 1 scripts: 50 MB; final value to confirm with the team).
   Do not install, unpack, or run it.
3. Calculate SHA-512 for npm, SHA-256 for PyPI (stream the file in chunks).
4. Compare separately with the lock/resolver hash and the registry hash: `match`, `mismatch`, or `lock_registry_disagreement` if those two expected values differ.
5. Separately read registry signature/attestation metadata:
   npm `dist.signatures` and `dist.attestations`; PyPI PEP 740 attestations.
   Later weeks: verify the Sigstore bundle itself, not only its presence.
6. Delete the temporary file in all cases (even after an error).
7. Return one JSON result with evidence. One failed package must not stop
   the whole scan (FR-11).

## Output (proposed, for Samruddhi's dashboard/reports)

```json
{
  "ecosystem": "npm",
  "name": "lodash",
  "version": "4.17.21",
  "dependency_path": ["my-app", "express", "lodash"],
  "hash": {
    "status": "match",
    "algorithm": "sha512",
    "expected": "sha512-v2kDEe57lecTulaDIuNTPy3Ry4gLGJ6Z1O3vE1krgXZNrsQ+LFTGHVxVjcXPs17LhbZVGedAJv8XZ1tvj5FvSg==",
    "calculated": "sha512-v2kDEe57lecTulaDIuNTPy3Ry4gLGJ6Z1O3vE1krgXZNrsQ+LFTGHVxVjcXPs17LhbZVGedAJv8XZ1tvj5FvSg==",
    "source": "https://registry.npmjs.org/lodash/4.17.21"
  },
  "signature": {"status": "present", "detail": "npm registry signature present"},
  "provenance": {"status": "not_available", "detail": "no attestations in registry metadata"},
  "checked_at_utc": "2026-12-13T17:11:06.152349+00:00",
  "error": null
}
```

Hash, signature and provenance are always separate fields, as AC-05 needs.

## Statuses

- Hash: `match`, `mismatch`, `not_checked`
- Signature: `valid`, `invalid`, `present` (seen but bundle not yet verified),
  `not_available`, `not_checked`
- Provenance: `available`, `not_available`, `not_checked`

Rule: missing provenance is not proof of malware. A failed check is
`not_checked`, not safe. `valid` may only be used after cryptographic checks
pass: bundle and certificate identity, expected repository/workflow,
transparency-log entry, and signed subject digest equal to our calculated
hash (npm registry signatures: checked with npm's published key for the key
ID; PEP 740: same identity and digest checks on the PyPI attestation).
`invalid` means a check was done and failed; `present` means seen, not verified.
Also record scan time and package count (NFR-01), take versions from lock or
resolver data where available (NFR-08), and leave severity/suggested action
to the risk module's agreed interface.

## Error handling

| Case | Result |
|---|---|
| No internet / DNS / timeout | hash `not_checked`, error message saved, scan continues |
| Download 404 or too large | `not_checked` with reason |
| A hash missing | try registry/API; else `not_checked` for that comparison |
| Lock and registry hashes disagree | `lock_registry_disagreement`, show both values and sources |
| Hash format wrong | `not_checked`, do not guess |
| No provenance | `not_available`, no danger claim |
| API rate limit (429) | stop calls to that API for this scan, mark rest `not_checked` |
| Interrupted scan | never show success (NFR-03) |

## Safety and privacy

Never install/unpack/run checked packages; temp file deleted after hashing;
source code stays on the user's laptop (NFR-05); no passwords or tokens in
reports/logs (NFR-06); every finding shows evidence, source and path (NFR-07).

## Caching and offline (FR-10, with team schema)

Cache registry metadata and results in SQLite with a checked-at time.
Offline: use cached metadata, mark results stale, and mark anything not in
cache as `not_checked`. A cached hash result must say when it was checked.
Exact SQLite schema belongs to the team data contract — to be confirmed.

## AC-05 and extra test cases

1. Unchanged PyPI wheel -> `match` (done in Week 1 practical).
2. Same file, exactly one byte changed -> `mismatch` (done in Week 1).
3. npm tarball SHA-512 equals integrity -> `match` (done in Week 1).
4. Package with attestations -> provenance `available`, separate from hash.
5. Package without attestations -> `not_available`, not malicious.
6. Missing hash -> `not_checked`; lock vs registry disagreement -> reported separately.
7. Failed download / no internet -> `not_checked`, scan continues.
8. Wrong hash format -> `not_checked` with clear error.
9. Temp file is deleted after success and after failure.
10. No token or password appears in output JSON.
