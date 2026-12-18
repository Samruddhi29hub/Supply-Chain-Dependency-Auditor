# Friday AC-05 starter — built and tested for Mohit

This is a new kind of help from me: I wrote the code here, ran its test
here, and only then sent it to you. You do not have to trust my word —
run the same one command on your laptop and see the same result.

## Run it (30 seconds, no internet)

```bash
python3 verifier.py --self-test
```

You should see 4 PASS lines:

1. Unchanged file -> `match`
2. Exactly one byte changed -> `mismatch`
3. Missing hash -> `not_checked` (never "safe")
4. Lock hash and registry hash differ -> `lock_registry_disagreement`

That is acceptance test AC-05 in miniature, plus two error cases from
your FR-07 design note.

## The one idea to be able to explain

The result JSON always has **three separate fields** — `hash`,
`signature`, `provenance`. A file can have hash `match` and provenance
`not_available` at the same time. Those are different questions:
"is this the file we expected?" is not the same as "who built it?",
and neither one alone proves a package is safe.

## Honest limits — done / not done

- **Done and tested here (2026-12-18):** SHA-256 of a local file,
  match/mismatch/not_checked, lock-vs-registry disagreement, separate
  signature/provenance fields. The file is only read, never run.
- **Not done in this starter:** downloading from npm/PyPI, npm SHA-512
  integrity, and real cryptographic checking of Sigstore / PEP 740
  bundles. Here signature/provenance are labels only (`present`,
  `not_available`, `not_checked`) — this code never says `valid`.
- **Still needs your team:** the exact JSON contract (Samruddhi for the
  dashboard, Charvi for npm data, Debapriya for pip data) and your
  mentor's go-ahead before this grows into the real FR-07 module.
- **Still only you can do:** run it on your laptop, and be able to
  explain the three-separate-fields idea without reading.

## Try explaining it back

In your own words: why must a missing hash say `not_checked` and not
`match`? If you can answer that in one line, you own this piece.
