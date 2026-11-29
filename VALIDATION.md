# Validation

Exact JavaScript function bodies were executed in a V8 isolate before this commit: 17 assertion groups, 57600 root-pair reflection checks, zero failures. The same function bodies and check runner are included for Node.js (`npm test`); the Node CLI/module packaging and demo were not executed in that isolate. Python root verification is separately reproducible via the bundled script. CI and semantic retrieval benchmarks have not been run. No personal corpus is included.
