---
name: sisw-benchmark
description: Use to validate E8 x E8 root-system mathematics, test self-indexing invariants, or plan and evaluate retrieval benchmarks for SISW.
---
# Benchmark and validation
Read references/protocol.md. Run references/e8_check.py when a Python executor is available; do not claim execution otherwise. Use doubled integral coordinates for exact arithmetic. Treat E8 augmentation as an experimental hypothesis, not a proven semantic advantage. Compare graph-only, graph plus embedding, graph plus embedding and lattice features, and a matched random-lattice or shuffled-coordinate negative control. Use identical records, query sets, relevance labels, retrieval budget and hardware. Tune only on training/validation splits; freeze configurations before held-out evaluation. Report paired bootstrap intervals, latency distribution, index storage and reconstruction hashes; no metric may be invented. Separate mathematical invariants from product metrics. If corpus/labels unavailable, deliver an executable mathematical check and a benchmark protocol, not fabricated retrieval results.
