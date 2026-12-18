# Evidence

Real outputs of the scripts in `../../../../scripts/week1/`, PyPI run 2026-12-13T17:11:04.915682+00:00, npm run 2026-12-13T17:11:06.152349+00:00 (UTC).

- `pypi-evidence.json`: requests 2.32.3, original match, one-byte-changed mismatch.
- `npm-evidence.json`: lodash 4.17.21 SHA-512 match, no attestations; sigstore 5.0.2 with attestations.
- `npm-audit-signatures.json` / `.txt`: run 2026-12-13T17:39:12.667847+00:00; express 5.3.0, 1 direct + 64 transitive, `npm audit signatures` exit 0, 65 verified registry signatures, 6 verified attestations. `--ignore-scripts` was on the install command.

No downloaded package files or node_modules are kept here. Temporary files, projects and caches were deleted; installed sample code was never run.
