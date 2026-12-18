# Verification Report — Mohit's Week 1, Three Angles

Checked on 2026-12-13. Three independent checks were done, then clear errors
were fixed and the package was rebuilt.

## Overall verdict

**Ready to show the mentor, with clear limitations.** The hash work is real and
reproduced exactly. Update after verification: the prescribed npm Exercise 1
project and `npm audit signatures` have now actually been run (details below).
It is still not honest to say every Week 1 item is finished: my own full
FR-07 signature verification, a Docker build test, team confirmation, and
possibly the pip repeat / Exercises 2, 3, 5 are still open.

## Angle 1 — Requirements / mentor: 5 pass, 14 partial, 3 fail (22 checked, before fixes)

Pass: correct member/module, npm integrity, PyPI digests, safety rules
(never run package code, failed check is not clean), easy language and viva.

Partial: Sigstore, npm provenance and PEP 740 were studied but not deeply;
Exercise 4 PyPI part done with Python instead of `sha256sum`; provenance
examples found by metadata; FR-07/AC-05 method shown, not an integrated
module; Docker scripts exist but do not yet run the real app; team contract
unconfirmed.

Fail: `npm audit signatures` not run in an Exercise 1 project; Docker not
build-tested; no evidence for study-paper Exercises 1, 2, 3, 5 or the full
self-check (mentor must say if those were required for everyone).

Important correction: Exercise 1/4 actually prescribe a sample project
installed with `--ignore-scripts`. Reading registry metadata is a good
substitute for our auditor, but it was not the same as finishing that exercise.
That gap has now been closed; see the update below. The counts above are the
historical before-fix verification counts.

## Angle 2 — Technical reproducibility: 13 pass, 3 partial, 0 fail (16 checked)

Actually re-run safely (temporary download, hash, delete; never installed,
unpacked or run), plus both package scripts re-run:

- PyPI requests 2.32.3 wheel: official and calculated SHA-256 equal — match.
- Exactly one byte changed (byte 32464, 206 to 207), counted directly — mismatch.
- npm lodash 4.17.21: calculated SHA-512 equals registry integrity — match;
  signatures present, no attestations.
- sigstore 5.0.2: attestations present, SLSA provenance v1; its tarball hash
  was also independently checked and matched.
- No false or hard-coded hashes. JSON, Markdown, HTML, PDF and ZIP agreed.

Partial: signature/provenance presence only, no cryptographic bundle
verification; timestamp wording (now fixed); scripts needed hardening
(now improved, see fixes).

## Angle 3 — Quality / safety / usability: 5 pass, 6 partial, 0 fail (11 areas, before fixes)

Pass: ZIP integrity and contents matched the folder file by file, hidden
`.dockerignore` included, no downloaded packages or secret patterns found,
honest placeholder wording, viva, local paths.

Partial: PDF spacing and wrapping, HTML quality, missing references, script
timeout/size limits, Docker build-context and `APP_ENTRY` problems,
`.env.local` not ignored, no SQLite volume, unpinned placeholder requirements.
Docker is not installed in this environment, so nothing was build-tested.

## Fixes made after verification

- Exercise 4 wording corrected everywhere; unticked checklist item added.
- Both practical timestamps shown; scripts re-run after hardening, same hashes.
- Scripts: HTTPS only, 30-second timeout, 50 MB limit, fixed temporary file
  names, exact wheel name, output folder created if missing.
- Design: lock hash and registry hash separated, disagreement status, HTTPS
  and SSRF guard, defined `valid`/`invalid`, consistent dependency path,
  Dipak Upase and Divyajothi S added.
- Study notes: full pip safety flags, registry vs lock-file hash, what real
  signature verification needs, official references.
- Docker: `.env.*` and nested cache/db ignores, `APP_ENTRY` passed by both run
  scripts, friendly Docker-not-running errors, Plotly placeholder, clear
  instruction to move Docker files to the repository root, CRLF `run.bat`.
- Report HTML/PDF regenerated; ZIP rebuilt with this verification report.

## Update — npm audit signatures now actually run

It was not done before. On 2026-12-13T17:39:12.667847+00:00 (UTC), Node
v24.22.1 and npm 10.9.4, in a throwaway temporary folder, these commands ran:
`npm init -y`, `npm install express --ignore-scripts`, `npm ls --all`, then
separately `npm audit signatures`. `--ignore-scripts` belongs on install.
Express resolved to 5.3.0; package-lock.json had 65 installed entries
excluding root (1 direct, 64 transitive). One transitive example: accepts
2.0.0 with its resolved URL and SHA-512 integrity saved in evidence.
`npm audit signatures` exit code 0: audited 65 packages, 65 verified registry
signatures, 6 verified attestations. With provenance: body-parser 2.4.0,
encodeurl 2.0.3, express 5.3.0, on-finished 2.4.2, proxy-addr 2.0.8,
router 2.3.0. Without: accepts 2.0.0. Installed code was never run; temporary
project, node_modules and cache were deleted. Evidence:
`evidence/npm-audit-signatures.json` and `.txt`; rerun script:
`../../../scripts/week1/npm_audit_signatures.py`. npm's tool verified this learning sample;
my own full FR-07 Sigstore verification is still later work, and the final
auditor should not install checked packages.

## Still to do (Mohit / team)

1. Ask if the pip repeat in Exercise 1, Exercises 2, 3, 5 and the full
   self-check are required for everyone.
2. Confirm Charvi's repo structure and real Streamlit entry point; confirm the
   data contract with Charvi, Debapriya, Samruddhi and Dipak Upase, and the
   SQLite schema with Divyajothi S. Confirm Dipak/Deepak spelling.
3. Move Docker files to the repo root, use real pinned requirements, decide
   the SQLite volume, then build-test on Windows/Ubuntu:
   `docker build -t pgcp-itiss-007 .` and check python, node, npm and sqlite3
   versions and http://localhost:8501. Record the result.
4. Later weeks: my own full Sigstore/PEP 740/npm signature verification, caching,
   integration, and final AC-05 on the real module.
