# Scope correction for the recorded gradient replay

Reviewed 26 November 2026 for the final article polish. The numerical result is unchanged.

The historical `recorded/gradient_replay.json` labels the estimator “on-policy.” The blog now describes it as an **unclipped, completion-mean score-function replay over LoRA parameters at the final checkpoint**, without asserting on-policy sampling.

The evidence for this narrower description is concrete:

- `recorded/redecode_summary.json`, field `math500_pass8.temperature`, records **0.6**, with eight samples per prompt. This is a byte-identical copy of the summary adjacent to the results file named in the replay metadata. Its original path and SHA-256 are in `input_hashes.json`.
- `estimators/estimate_g7_policy_gradient_alignment.py`, lines 559–575, obtains `outputs.logits`, selects completion logits, and differentiates their negative mean cross entropy directly. It does not apply the sampling temperature to those logits.
- Lines 579–586 accumulate the resulting score gradients with the binary/shaped advantage weights, without a sampling-distribution correction.

Sampling from the same checkpoint is insufficient to establish matching sampling and differentiated distributions when decoding transformations differ. This audit therefore does not call the result an unbiased on-policy gradient estimate. It remains a numerical comparison of two gradient sums on the same recorded samples. No causal magnitude or historical optimizer update is inferred from that comparison.

The original replay JSON and estimator are preserved verbatim for provenance, including their historical label. This note corrects the article's interpretation; it does not replace or silently edit the historical result. It also does not resolve the missing checkpoint/model provenance or rerun a GPU replay.
