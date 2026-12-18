# Viva Questions and Easy Answers — Mohit

**Q1. What is a hash?**
A fingerprint of a file. Same file, same hash. One byte changes, the hash
changes completely.

**Q2. Which hashes do npm and PyPI use?**
npm integrity is normally SHA-512 of the tarball. PyPI publishes SHA-256
digests for each file in its JSON API.

**Q3. If the hash matches, is the package safe?**
No. It only proves the file is the same file the registry published. If a
maintainer account is hacked, bad code can have a correct hash, like
event-stream. Hashes prove integrity, not safety.

**Q4. Hash vs signature — what is the difference?**
A hash proves the file did not change. A signature helps prove who or what
system produced it. Neither proves good intent.

**Q5. What is provenance?**
A signed record of where a package came from: repository, commit and build
workflow. npm calls it provenance; PyPI uses PEP 740 attestations.

**Q6. What is Sigstore?**
A public signing system with short-life certificates and a public transparency
log, so others can check a signature without trusting a private key kept by
one person.

**Q7. A package has no provenance. Is it malicious?**
No. Many old, good packages have none. We report "not available". My example:
lodash 4.17.21 has no attestations.

**Q8. Why do you never install the package you check?**
Bad packages often attack at install time. We download the file to a temporary
folder, hash it without unpacking or running it, then delete it.

**Q9. What if the internet or API fails?**
Result is "not_checked" with the error saved. We never call it clean, and one
failure does not stop the whole scan.

**Q10. What is your acceptance test AC-05?**
Unchanged file shows match, one-byte-changed file shows mismatch, and
signature/provenance are reported separately from the hash result.

**Q11. Did you use `npm audit signatures` in Week 1?**
It was missing in the first package version, then I ran it properly. First
`npm install express --ignore-scripts` — the flag is on install, so install
scripts do not run — then `npm ls --all`, then separately
`npm audit signatures`. Express 5.3.0 had 1 direct and 64 transitive packages.
npm reported 65 verified registry signatures and 6 verified attestations.
Package code was never run and the temporary project was deleted. The final
auditor should still not install packages it checks.

**Q12. What does your module give to the dashboard?**
One JSON result per package: hash status with expected and calculated values,
separate signature and provenance status, source URL, dependency path, time,
and error if any.

**Q13. Why Docker?**
One ready environment with Python, Node.js, npm, SQLite and Streamlit, so a
new user runs one command instead of installing everything by hand.

**Q14. What is still not done after Week 1?**
My own full Sigstore bundle verification in FR-07 (npm's tool checked the learning sample), integration with Charvi's and Debapriya's
real data, SQLite caching, and build-testing Docker with the real team app.
Week 1 proves the method with real packages and proposes the design.
