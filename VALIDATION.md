# Validation

## 29 November 2026 referee rerun

Source commit: 96d69c05c106cd169bdeed3bcc20857e29d158e5.
GitHub files were reconstructed locally because direct git network access was unavailable. All four Git blob hashes matched the fetched repository blobs exactly.

```text
$ node --version
v22.16.0
$ npm --version
10.9.2
$ git hash-object <each file>
7d21ad3db8ba57d48c183df2d58d87b07fdbf459 package.json
55e50328eee585e8cdc32a95034c2a571b8ddccf src/sisw.mjs
8291d1d8abf78a427f094e2e21a06a803244adf5 tests/check.mjs
5e056cdf0b0baaae73e53e05d971b9a55b31d7a7 plugins/sisw-agent-lab/skills/sisw-benchmark/references/e8_check.py
$ npm test
> sisw-agent-lab@0.1.0 test
> node tests/check.mjs
{
  "checks": 17,
  "reflections": 57600,
  "failures": 0
}
$ python3 plugins/sisw-agent-lab/skills/sisw-benchmark/references/e8_check.py
{
  "roots_per_factor": 240,
  "product_roots": 480,
  "mixed_vectors": 57600,
  "reflection_checks": 57600,
  "reflection_failures": 0,
  "coordinate_scale": 2
}
```

Both commands exited 0. A CI workflow runs these checks on pushes and pull requests; its execution status must be verified separately. No semantic retrieval benchmark, runtime deployment, or demo execution is claimed. No new mathematical theory is introduced.
