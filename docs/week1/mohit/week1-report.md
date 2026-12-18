# Week 1 Report — Hash and Signature Verifier

**Student:** Mohit Singh Rathore
**Project:** PGCP-ITISS-007, Supply Chain Dependency Auditor (PGCP-ITISS, C-DAC)
**My module:** Hash and signature verifier (SRS FR-07)
**Shared task:** Docker set-up and one-command install script
**Practical checks run:** PyPI 2026-12-13T17:11:04.915682+00:00; npm registry 2026-12-13T17:11:06.152349+00:00; npm audit signatures 2026-12-13T17:39:12.667847+00:00 (UTC)

## 1. What I had to do

Study npm integrity, PyPI digests, Sigstore, npm provenance and PEP 740; do the
PyPI hash practical, the npm part of Exercise 1, `npm audit signatures`, and a
registry hash check; plan my module; and start Docker. Week 1 does not need the full project
code. This package is honest Week 1 progress, not a claim that every exercise
in the study paper or the Docker build is finished.

## 2. What I learned, in easy words

A hash is a fingerprint of a file. One byte changes, the hash changes completely.
npm records a SHA-512 `integrity` value for each tarball. PyPI publishes a
SHA-256 digest for each file. A builder or workflow signs a statement about
where software came from using short-life Sigstore credentials, with public
transparency-log evidence. npm provenance and PyPI PEP 740 attestations use
this idea; what they show (for example repository, commit or workflow) depends
on the attestation that was actually published.

**Hashes prove integrity. Signatures prove origin. Neither proves safety.**
If a maintainer account is hacked, bad code can have a correct hash. Missing
provenance is not proof of malware; many good old packages have none.

Safety rule for my auditor: never install, unpack or run a checked package.
The one learning exception was the prescribed throwaway npm sample, installed
with `--ignore-scripts`; its code was never run and it was deleted after.

Full notes: `notes/study-notes.md`.

## 3. PyPI practical — real result

Package: **requests 2.32.3**, file `requests-2.32.3-py3-none-any.whl` (64928 bytes).
Official data: https://pypi.org/pypi/requests/2.32.3/json

- Official SHA-256: `70761cfe03c773ceb22aa2f671b4757976145175cdfca038c02654d061d6dcc6`
- My calculated SHA-256: `70761cfe03c773ceb22aa2f671b4757976145175cdfca038c02654d061d6dcc6`
- **Original file result: match**
- Then exactly one byte was changed in a copy (byte 32464, value 206 to 207).
- Changed copy SHA-256: `b2f9461f86d63535d60bfea371f900ccf8e37d872818df88ad1dacb6757e88d6`
- **Changed file result: mismatch**

This is exactly the AC-05 idea: unchanged = match, one byte changed = mismatch.
Script: `../../../scripts/week1/pypi_practical.py`. Evidence: `evidence/pypi-evidence.json`.
The wheel was not installed, unpacked or run, and the temporary files were deleted.

## 4. npm practical — real result

Hash check: **lodash 4.17.21** (published 2021-02-20T15:42:16.891Z).
Resolved URL: https://registry.npmjs.org/lodash/-/lodash-4.17.21.tgz

- Registry integrity: `sha512-v2kDEe57lecTulaDIuNTPy3Ry4gLGJ6Z1O3vE1krgXZNrsQ+LFTGHVxVjcXPs17LhbZVGedAJv8XZ1tvj5FvSg==`
- My calculated integrity: `sha512-v2kDEe57lecTulaDIuNTPy3Ry4gLGJ6Z1O3vE1krgXZNrsQ+LFTGHVxVjcXPs17LhbZVGedAJv8XZ1tvj5FvSg==`
- **Hash result: match** (tarball 318961 bytes, hashed in temp, then deleted)
- Registry signatures present: yes
- Attestations/provenance present: no — this is my example **without** provenance. That alone does not make it malicious.

Example **with** provenance: **sigstore 5.0.2** (published 2026-12-09T18:45:26.173Z).
Attestations present: yes. Attestations URL: https://registry.npmjs.org/-/npm/v1/attestations/sigstore@5.0.2
Provenance type: https://slsa.dev/provenance/v1

Honest limit of my own registry script: it checked that attestation records
exist; it does not implement full Sigstore bundle verification. That is later
module work. Script: `../../../scripts/week1/npm_practical.py`. Evidence:
`evidence/npm-evidence.json`.

### Exercise 1 npm project and `npm audit signatures` — now actually run

This command practical was **not** done in the first version of this package.
It was then run on 2026-12-13T17:39:12.667847+00:00 (UTC), with Node
v24.22.1 and npm 10.9.4, in a throwaway temporary folder:

```bash
npm init -y
npm install express --ignore-scripts
npm ls --all
npm audit signatures
```

Important: `--ignore-scripts` belongs on the **install** command, so package
install scripts do not run. `npm audit signatures` is a separate command after
that. Installed package code was never run, and the temporary project,
`node_modules` and npm cache were deleted after the evidence was saved.

Real result: `express` resolved to **5.3.0**. `package-lock.json` (lockfile
version 3) had **65 installed package entries** excluding the root project:
**1 direct** package (express) and **64 transitive** entries, also 65 unique
name/version pairs. One transitive package from the lock file was
**accepts 2.0.0**, resolved
https://registry.npmjs.org/accepts/-/accepts-2.0.0.tgz , integrity
`sha512-5cvg6CtKwfgdmVqY1WIiXKc3Q1bkRqGLi+2W/6ao+6Y7gu/RCwRuAhGEzh5B4KlszSuTLgZYuqFqo5bImjNKng==`.

`npm audit signatures` finished with exit code 0 and reported:

```text
audited 65 packages in 19s

65 packages have verified registry signatures

6 packages have verified attestations
```

The 6 packages with provenance/attestations in the express tree were
body-parser 2.4.0, encodeurl 2.0.3, express 5.3.0, on-finished 2.4.2,
proxy-addr 2.0.8 and router 2.3.0. Example **without** provenance:
accepts 2.0.0 (it still had a registry signature; missing provenance alone is
not proof of malware). No separate sample was needed.

Easy meaning: npm's own tool verified the registry signatures and the
provenance attestations that were present in this installed learning sample.
I have not yet written my own full Sigstore bundle, certificate-identity and
transparency-log verification for FR-07, and the final auditor should not
install the packages it checks. Script: `../../../scripts/week1/npm_audit_signatures.py`.
Evidence: `evidence/npm-audit-signatures.json` and
`evidence/npm-audit-signatures.txt`. This completes the npm part of Exercise 1
and the `npm audit signatures` part of Exercise 4; it does not claim the pip
repeat in Exercise 1 or Exercises 2, 3 and 5.

## 5. My module plan (FR-07)

Input (proposed) from Charvi's npm module and Debapriya's pip module: name,
version, download URL, lock/resolver hash and registry hash (separately), dependency path. Process: safe temporary
download, hash, compare, then separately check signature/provenance, delete temp
file. Output: one JSON result per package for Samruddhi's dashboard and reports,
with hash, signature and provenance as separate fields. Statuses include match,
mismatch, not_checked, not_available. A failed check is never called clean.

Full design, JSON example, error table and test cases: `notes/module-design-FR07.md`.
**The exact data contract still must be confirmed with the team and mentor.**

## 6. Docker starter

`../../../docker-starter/` has a Dockerfile (Python 3.12, pip 22.2+, Node.js 22 LTS/npm,
SQLite, Streamlit placeholder requirements), `.dockerignore`, `run.sh`, `run.bat`
and a README. No secrets. No fake app: if the real entry point is missing, it
prints a clear error.

**Honest status: not build-tested.** Docker was not available in the environment
where this was prepared; only `bash -n run.sh` syntax was checked. First test:
`docker build -t pgcp-itiss-007 .` from `docker-starter/` at the repository root. For the real app,
the Docker files must move to the repository root, because the build context
must contain the app itself.

## 7. Checklist

- [x] Study notes: hashes, npm integrity, PyPI digests, Sigstore, npm provenance, PEP 740
- [x] PyPI practical: match and one-byte mismatch, with evidence and script
- [x] npm registry practical: SHA-512 match; one package with and one without provenance
- [x] Exercise 1 npm project (express 5.3.0, 1 direct + 64 transitive) and `npm audit signatures`: 65 verified registry signatures, 6 verified attestations
- [ ] Pip repeat in Exercise 1 and Exercises 2, 3, 5 / full self-check, if the mentor requires them for everyone
- [x] FR-07 module design note with AC-05 test cases
- [x] Docker starter and one-command scripts (not build-tested, stated clearly)
- [x] Viva questions and easy answers (`notes/viva-questions.md`)
- [ ] Confirm repo structure and app entry point with Charvi
- [ ] Confirm exact data contract with Charvi, Debapriya, Samruddhi and Dipak Upase (draft data contract; SRS spells the name Deepak Upase — team to confirm), and the SQLite schema with Divyajothi S
- [ ] Build-test Docker on Windows/Ubuntu with the real app
- [ ] Later weeks: full Sigstore bundle verification, SQLite caching, integration

## 8. How to rerun my practicals

```bash
python3 scripts/week1/pypi_practical.py docs/week1/mohit/evidence/pypi-evidence.json
python3 scripts/week1/npm_practical.py docs/week1/mohit/evidence/npm-evidence.json
python3 scripts/week1/npm_audit_signatures.py docs/week1/mohit/evidence/npm-audit-signatures.json
```

On Windows use `python` or `py` instead of `python3` if needed, from the
package root folder. The first two scripts are HTTPS-only with a timeout and size limit, download
only to a temporary folder for hashing, and delete the package files. The audit
script makes a throwaway express project with `--ignore-scripts`, never runs
package code, and deletes the project and cache. Rerunning overwrites evidence
and changes its date/time; because `express` is not pinned in the exercise,
a later rerun may resolve a newer version and different counts. Long hashes may wrap in the PDF — the
JSON and Markdown files are the exact, canonical values.
