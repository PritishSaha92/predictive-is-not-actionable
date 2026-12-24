# Evidence verification

Historical records checked by this command. The complete 185-group replay and four-bit experiment are documented separately in [Methods and data](../evidence.html). Command: `python -B tools/verify_evidence.py`.

## Passed CPU checks

- All 16 bundled input/estimator hashes match the snapshot.
- 500 groups, 4,000 rollout records, 185 mixed groups; unique contiguous sample IDs and reward-gate semantics.
- Historical geometry, AUROC, ordering, coverage, and all stored 20,000-draw prompt-bootstrap intervals reproduced (relative tolerance 1e-10).
- Two independent calls to the historical paired-bootstrap estimator, each 20,000 draws / seed 0, reproduce G7–GRPO and Oracle-nearest-MSE–GRPO results. Exact McNemar computations also recomputed.
- Training windows, active-group auxiliary loss, skip counts, and coverage reconstruction reproduce the stored report.
- Locked/re-decode correctness distributions, exact parsed-answer uniqueness, and pass transitions reproduce their recorded values.
- Separately implemented generic companion matches global historical advantage geometry to tolerance 1e-10.
- Equal/unequal examples, homogeneous vectors, analytic decomposition across group sizes 3–17, both stabilizer settings, and malformed-input rejection pass.
- Inspector default `test/precalculus/1291.json` is chosen by nearest-to-median energy, then lexical group ID.

## Reproducibility boundary

These are CPU recomputations from saved or field-projected records. No model, VAE, distance extraction, or training was rerun. This file covers the historical pilot. The pilot gradient replay is an imported result; its extraction-record hash and 32 selected group IDs match, but its model gradient was not replayed. The original on-policy label is qualified in [the scope correction](replay_scope_note.md): the sampling summary records temperature 0.6, while the estimator differentiates untempered logits. The recorded null checkpoint/VAE hashes and unpinned model revision are preserved, not filled in. The locked evaluation has no raw completions/token IDs, so the decode analysis concerns correctness counts and parsed answers only. The intermediate greedy curve is excluded. No new claim of cross-seed replication is made.

## Files

See [input hashes](input_hashes.json), [claim map](claim_map.json), [geometry](derived/coverage_advantage.json), [paired results](derived/paired_results.json), [training](derived/training_coverage.json), [decoder comparison](derived/decode_discrepancy.json), [groups](derived/groups.json), and [recorded replay](recorded/gradient_replay.json).

Dependencies used: Python 3.12.14, NumPy 1.26.4.
