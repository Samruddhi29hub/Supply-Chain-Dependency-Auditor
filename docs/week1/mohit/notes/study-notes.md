# Week 1 Study Notes — Mohit Singh Rathore

Project: PGCP-ITISS-007, Supply Chain Dependency Auditor
My module: Hash and signature verifier (FR-07)

## The one line to remember

**Hashes prove integrity. Signatures prove origin. Neither proves safety.**

In easy words: a hash tells us "the file did not change". A signature helps tell us
"where the file came from". Neither one can tell us "this file is good and safe".

## 1. What is a hash?

A hash is like a fingerprint of a file. The same file always gives the same hash.
If even one byte changes, the hash changes completely. SHA-256 and SHA-512 are
common hash methods. We cannot practically make a different file with the same hash.

A hash match proves the file in our hand is byte-for-byte the file the registry
published. It does not prove the published file is safe. If a real maintainer
account is hacked, the attacker can publish bad code with a perfectly correct hash.
The Week 1 material gives event-stream (2018) and xz-utils (2024) as examples.

## 2. npm integrity

For npm packages, the registry records a SHA-512 hash of the package tarball
(the .tgz file). In `package-lock.json` this is copied as the `integrity` field,
for example `sha512-...` (base64 text). The lock file also has `resolved`, the
exact download URL. So my module can: take the resolved URL, download the tarball
to a temporary folder, calculate SHA-512, and compare it with `integrity`.

npm also has an old SHA-1 `shasum`. SHA-1 is weak, so we use SHA-512 integrity.

## 3. PyPI digests

PyPI publishes a SHA-256 digest for every uploaded file through its JSON API,
for example `https://pypi.org/pypi/requests/2.32.3/json`. Each file entry has a
filename, a download URL, and `digests.sha256`. pip's dry-run installation report
can also give the download URL and hash. My module downloads the wheel only for
hashing, compares SHA-256, and deletes the temporary file.

## 4. Sigstore

Sigstore is a public system for signing software. A build system can sign a
statement like "this file was built from this repository, this commit, by this
workflow". Other people can check that signature publicly. The builder does not
need to keep a long-life private key; Sigstore uses short-life certificates and a
public transparency log (Rekor). npm provenance and PyPI attestations both use
Sigstore ideas.

## 5. npm provenance

npm provenance is a signed record showing where an npm package came from: source
repository, commit, and build workflow. In registry metadata it appears under
`dist.attestations`, with an attestations URL and a provenance predicate type
(for example `https://slsa.dev/provenance/v1`). npm also adds its own registry
signatures under `dist.signatures`. The command `npm audit signatures` checks
signatures and attestations in an installed project. The study material
Exercise 1/4 prescribe a sample project installed with `--ignore-scripts`
for that exercise. Our future auditor must not execute package code, so the
module itself should read registry metadata and attestation data directly.
That prescribed exercise was missing in the first package version and was
then actually run on 2026-12-13: `npm install express --ignore-scripts`,
then separately `npm audit signatures`. npm reported 65 packages with verified
registry signatures and 6 with verified attestations. `--ignore-scripts`
belongs on the install command. See `../evidence/npm-audit-signatures.json`.

## 6. PEP 740

PEP 740 is the Python standard for digital attestations on PyPI. A publisher or
build system can upload a signed attestation with the package file. This helps
prove which repository and workflow produced the file. Not every PyPI package
has attestations yet.

## 7. Missing provenance is not proof of malware

Many old and good packages have no provenance at all. Example from my practical:
lodash 4.17.21 (2021) has no attestations, but that alone does not make it
malicious. My report must say "provenance: not available", not "dangerous".

## 8. Safe handling rules

- Never install a package being checked.
- Never unpack and run its code or install scripts.
- For npm commands that fetch packages, use `--ignore-scripts`.
- For pip resolution, use `--dry-run --ignore-installed --only-binary=:all: --report`; do not build source packages.
- If a file is downloaded for hashing: temporary folder, hash it, delete it.
- Never publish a test package to a public registry.
- Passwords and registry tokens must never appear in reports, logs, or the repo.
- A failed check is "not checked". It is never "clean" or "safe".

## 9. Where my module fits

Charvi's npm module and Debapriya's pip module will give package information.
My module checks hashes and signature/provenance. Samruddhi's dashboard and
reports will show my result with the other checks. Dipak Upase owns the draft
data contract (SRS spells it Deepak Upase — team to confirm) and Divyajothi S
owns the SQLite cache schema. This coordination still has to be confirmed with
the team; Week 1 only proposes the data format.

## 10. Registry hash vs lock-file hash

Matching the registry hash proves the file is what the registry publishes now.
Matching the lock-file hash proves it is the same file that was locked when the
lock file was made. Neither proves the file was ever safe. If lock and registry
hashes disagree, that disagreement must be reported, not hidden.

## 11. What real signature verification will need (later weeks)

Presence is not verification. Later work must check the attestation bundle,
the short-life certificate and its identity, the expected repository/workflow,
the transparency-log entry, and that the signed subject digest equals the file
we hashed. For npm registry signatures, the signature must be checked with
npm's published public key for that key ID. PEP 740 attestations are served by
PyPI with the file's provenance data and need the same identity and digest
checks. npm's own `npm audit signatures` verified the signatures/attestations in the learning sample, but my own FR-07 implementation of this verification is not claimed in Week 1.

## References

- Week 1 study material, Sections 6 and 9; SRS PGCP-ITISS-007, FR-07 and AC-05
- npm docs, provenance: https://docs.npmjs.com/generating-provenance-statements
- npm registry API: https://github.com/npm/registry/blob/main/docs/REGISTRY-API.md
- PyPI JSON API: https://docs.pypi.org/api/json/
- PEP 740: https://peps.python.org/pep-0740/
- Sigstore: https://docs.sigstore.dev/
- SLSA provenance: https://slsa.dev/spec/v1.2/
