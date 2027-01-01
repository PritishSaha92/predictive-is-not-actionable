# Methods and data

These notes give the sample definitions, calculations and experimental details behind the article. The [research repository](https://github.com/PritishSaha92/grpo-reward-shaping) contains the code, numerical records and verification reports.

To reproduce the saved calculations, follow the repository's [CPU quickstart](https://github.com/PritishSaha92/grpo-reward-shaping#readme). It checks input hashes, reruns the analyses and compares the resulting data with explicit numerical tolerances, allowing Windows and Unix line endings. This requires neither a GPU nor model weights. [Repeating the model replay](https://github.com/PritishSaha92/grpo-reward-shaping/blob/main/docs/MODEL_REPLAY.md) is a separate task requiring access to the pinned checkpoint; the guide gives its location and access limits.

## Historical task comparison {#performance}

The main table uses the locked seed-0 MATH-500 evaluation: 500 aligned prompts and eight samples per prompt. Mean correctness is the average of each prompt's fraction correct. Empirical pass@8 is the fraction with at least one correct sample; these are not interchangeable metrics.

| Arm | n=8 mean correctness | Empirical pass@8 |
|---|---:|---:|
| GRPO | 74.88% | 75.80% |
| Learned-distance shaping | 73.85% | 74.60% |
| Oracle-augmented nearest-MSE | 79.58% | 80.20% |

Learned shaping minus GRPO is −1.03 percentage points, with a recorded paired-prompt-bootstrap 95% interval of [−4.35,+2.30] pp. The historical analysis uses 20,000 resamples and seed 0. Paired intervals account for variation across prompts conditional on the trained checkpoints; they do not estimate uncertainty across training seeds. A failure to reject a difference is not an equivalence test.

Nearest-MSE differs in objective, reference source, query/gating details, and where its loss enters training. Its offline pool is Oracle-augmented. The table cannot isolate the value of the MSE objective or establish that all simpler methods outperform learned shaping.

The preregistered learned-shaping hypothesis and decision rule concern the original experiment. Coverage, advantage geometry, diagnostic AUROC, and gradient replay are retrospective analyses; they must not be described as preregistered mechanism tests.

## Post-hoc reward and advantage geometry {#geometry}

The re-decode has 500 groups of eight rollouts, with 185 mixed, 47 all-wrong, and 268 all-correct groups. For the deployed rule, correct and homogeneous-group rollouts have zero operational penalty. Incorrect members of mixed groups use distance to the nearest in-group correct reference. The audit uses β=0.1 and population standard deviation plus 10⁻⁴ for each prompt.

| Quantity | Point estimate | Prompt-bootstrap 95% interval |
|---|---:|---:|
| Concatenated advantage cosine | 0.978646 | [0.973395, 0.983387] |
| Global orthogonal energy | 4.2252% | [3.2950%, 5.2501%] |
| Relative advantage change | 20.6669% | [18.2286%, 23.0682%] |
| Advantage norm ratio | 1.000092 | [1.000087, 1.000097] |
| Median per-mixed-group energy | 1.3460% | Not estimated in the saved audit |

Global energy is one minus the squared cosine between the concatenated vectors. It is not the mean of per-group energies. The chart's 185 values each compare one mixed group's binary and shaped advantages. Homogeneous groups have undefined per-group cosine; their zero blocks can remain in the concatenated computation without changing its value.

The data inspector reconstructs rewards and advantages from derived records. It does not display raw completions. Its default is the eligible group closest to median per-group energy, with lexical group ID breaking ties. Every eligible group is selectable; the default was not selected for an especially persuasive example.

Strict correct–incorrect reward-order reversal is impossible under nonnegative learned-distance penalties: correct reward is 1 and incorrect reward is at most 0. Breaking ties among incorrect solutions, changing an advantage's sign, and reversing cross-outcome reward order are different events.

### Positive advantages on incorrect answers

In a mixed group the mean shaped reward is \(p-\beta(1-p)\mu_0(d)\). Subtract this from the reward \(-\beta d_i\) of each failure. The sign is unchanged by division by a positive scale. At \(\beta=0.1\), 32 of 650 failures were above the mean across 16 prompts. Of these, 27 came from groups with one success and five from groups with two successes. The first set lacks a second correct reference. With distances fixed, only 63 of 185 groups could ever give a failure positive advantage as the coefficient increases.

[Sign changes by prompt and sample](evidence/paper-v2/audit.json) also reports the coverage reconstruction and distances between permutations.

### What AUROC means here

Pooled AUROC of negative diagnostic distance is 0.710796 on 1,460 scorable rollouts. Pair-weighted within-prompt AUROC is 0.618313, with interval [0.570760,0.666364], over 1,944 positive–negative pairs across 165 eligible prompts.

Diagnostic distance and deployed distance are different fields. Correct rollouts receive no deployed penalty, but can have a diagnostic distance to another correct rollout. A lone correct rollout has no such other correct reference, so those groups cannot enter the within-prompt AUROC. Missing diagnostic values must never be replaced with deployed zeros when computing discrimination.

Both AUROCs use correctness labels to construct the reference set. They do not measure label-free reranking performance, independent held-out scorer accuracy, or the utility of preferences among incorrect solutions. The 165 pair-eligible prompts should not be confused with the 185 mixed groups used for advantage geometry.

## Full mixed-group model-gradient replay {#replay}

The completed replay covers every mixed group in the saved test sample: **185 groups, 1,480 completions**. The model's LoRA score gradients are evaluated once per completion and reused for binary, learned, group-constant and length weighting, plus 32 within-incorrect permutations of the learned penalties. There are no sampled length permutations.

| Comparison | Cosine | Norm ratio | Relative difference |
|---|---:|---:|---:|
| Learned / binary | 0.984407 | 0.985736 | 17.5912% |
| Constant / binary | 1.000000 | 1.000093 | 0.0097% |
| Length / binary | 0.971339 | 0.956824 | 23.8141% |
| Length / learned | 0.956665 | 0.970669 | 29.1526% |

Learned and length residual norms are respectively 17.4828% and 22.3424% of the binary norm. Their residual cosine is -0.002558. The learned residual's cosine with the binary gradient is -0.077740: orthogonality in advantage space does not imply orthogonality after applying completion gradients.

The repository retains the full-precision summary, 32-draw ledger and aggregate result. Every plotted gray point comes from that ledger. The full [reproduction package](evidence/paper-v2/paper-evidence.zip) includes protocols, estimator, input manifests, validation and analysis scripts.

### Exact reference and sampled draws

| Rule | Observed squared residual norm | Exact expectation | Observed / expectation |
|---|---:|---:|---:|
| Learned | 3.263727e-6 | 3.015403e-6 | 1.082352 |
| Length | 5.330264e-6 | 2.296266e-6 | 2.321275 |

For learned penalties, the 32 sampled squared norms span 0.8994–1.1500 times the exact expectation; four exceed the observed norm. Their mean is 0.996807 times the exact value. The median full-gradient difference from learned is 24.8318%, with range 22.2634–26.2627%. These are descriptive summaries, not significance tests or statements of equivalence to random assignment.

Length uses a different penalty multiset and therefore a different exact expectation. Its observed ratio does not establish beneficial alignment or statistical exceptionalness. Length also determines the denominator of each sequence-mean gradient. The exact reference conditions on those same gradients; the replay does not isolate the contribution of this coupling. Observed within-group residual-gradient norms were not retained, so an observed within/cross-prompt norm split cannot be recovered from the scalar scatter records.

For scale, take all 496 unordered pairs of the 32 shuffled gradients. Divide each difference norm by the same full learned-gradient norm. Their median is 23.88%. The pairs reuse the draws. For independent uniform permutations, expected squared distance is twice the expected squared residual norm, since each residual has mean zero. This gives an exact root mean square of 24.11% versus 24.60% from the observed assignment to a shuffle. This calculation conditions on the same sampled completions throughout.

### What the estimator includes

The estimator differentiates untempered logits, averages valid completion-token score gradients within each completion, and uses a common batch divisor of 1,480. It measures 392 LoRA tensors, containing 161,480,704 parameters. It excludes KL, head-loss gradients, historical policy ratios, clipping and optimizer state. No model update or fresh generation is performed.

The decoded samples were generated at temperature 0.6. Without a sampling correction, this is not an unbiased on-policy estimate. The recovered adapter, base-model revision and tokenizer are pinned for the replay; a generation-time adapter hash was not recorded. Original prompt token IDs were missing, so prompts were reconstructed using the documented template. For 28 completions across 17 prompts, one leftmost prompt token was removed to fit context. All stored completion tokens were preserved. These limits accompany the replay, rather than being repaired by the later provenance checks.

### Earlier subsets

The first recorded 32-group result (cosine 0.981253, without a verified checkpoint hash) is retained only as a historical artifact. A subsequent pinned 32-group pilot preceded the complete replay. Neither subset supplies the main blog results. In particular, the pilot's 20.05% residual norm and 31/32 ranking are superseded for the full sample by 17.48% and 4/32. The paper's Appendix G gives the subset comparison. Full coverage within this saved sample is not independent replication.

## Training history and lifecycle {#training}

The training history contains 2,000 group-level rows, corresponding to groups of 16 rollouts. It preserves binary mean correctness, aggregate penalty/skip readouts, auxiliary loss, and the matrix's off-diagonal norm. It does not preserve rollout-level training rewards, distances, and advantages together. Training-time advantage novelty cannot be reconstructed from these rows.

| Quantity | First 100-step window | Last 100-step window |
|---|---:|---:|
| Mean training correctness reward | 0.25875 | 0.63875 |
| Number of active mixed groups | 94 | 73 |
| Mean head loss, active groups only | 2.922133 | 1.284210 |

The first and last recorded matrix off-diagonal norms are 0 and 4.200756. These are endpoint values, unlike the window averages above. Logged all-row head-loss means, 2.746805 and 0.937474, include skipped groups. The active-only version avoids that particular denominator change, but still compares different sampled groups.

Reconstructing outcomes gives 163 all-wrong, 1,570 mixed, and 267 all-correct groups. Under the deployed gate, 11,256 of 32,000 rollouts are incorrect members of mixed groups. This is rule/history reconstruction, not a direct log of each rollout's distance penalty.

The historical source audit found trainer-owned projection/metric heads in the optimizer but outside normal policy parameter clearing and clipping. Their auxiliary route was live; their update lifecycle was defective. This is why improving logged quantities are not called evidence of healthy optimization. The article does not assign a causal percentage of the task outcome to the defect.

A group of 16 needs between one and fourteen correct completions to distinguish failures with the deployed rule. Multiplying the recorded binary reward by 16 recovers that count. In consecutive blocks of 500 updates, 436, 329, 305 and 291 groups qualified. This gives 1,361 opportunities in 2,000 groups. The corresponding counts in the original evaluation and later sample are 5 and 132 out of 500 groups of eight.

The old plotting script also hard-coded greedy accuracies at steps 500, 1,000, and 2,000. Intermediate evaluation records were not independently verified for this release. That curve is therefore omitted rather than reconstructed from its plotting constants.

## Locked evaluation versus re-decode {#decode}

| Measurement | Original learned-shaping evaluation | Post-hoc re-decode |
|---|---:|---:|
| Mean correctness | 73.85% | 74.35% |
| Empirical pass@8 | 74.60% | 90.60% |
| All-wrong groups | 127 | 47 |
| Mixed groups | 10 | 185 |
| All-correct groups | 363 | 268 |
| Prompts with one unique stored parsed answer | 484 | 274 |

Prompt identities are aligned, but the count and parsed-answer distributions differ. The locked artifact lacks raw completion text and token IDs. Therefore the comparison does not establish a raw-token/rollout diversity change. The recorded vLLM stacks differ, but that difference does not identify a cause. The post-hoc geometry remains a description of its own sample, not the locked evaluation or historical training.

## The four-bit learning experiment {#four-bits}

One word, 1111, succeeds. The first policy has four independent Bernoulli logits, one per bit. The other has a categorical distribution with one logit per word. Starting at zero logits, each arm samples 16 words with replacement per update and takes one gradient ascent step of size 0.25 on the mean log-probability weighted by detached advantages. The divisor is population SD plus 0.0001. No clipping, KL term or momentum enters the update.

In mixed groups the ordered arm subtracts the number of failed checks on each wrong word. The reverse arm assigns the largest of those same penalties to words with the fewest mistakes, with random tie breaking. The shuffled arm uses a uniform permutation among failures. The binary arm rewards only success. Homogeneous groups give zero advantages. Shared sampling uniforms pair the arms within each seed, but sampled words can diverge after the first update.

For each of the 256 seeds (0–255), I subtracted the control’s exact probability of success at step 50 from the ordered policy’s. Shuffling was the primary control. I added the comparison with binary rewards after inspecting the results. Both comparisons use the same runs.

| Difference at step 50 | Shared bits (pp) | Separate words (pp) |
|---|---:|---:|
| Ordered minus shuffled | +22.76 [22.30, 23.22] | −0.99 [−1.08, −0.89] |
| Ordered minus binary | +12.97 [12.67, 13.26] | −9.31 [−9.79, −8.83] |

Entries are means in percentage points with unadjusted 95% paired Student intervals (255 degrees of freedom). The intervals measure variation across simulation seeds. The task has no held-out inputs and no variable response length.

After inspecting the primary results, I repeated the comparison on seeds 256–511. Each row changes one setting. These runs share seeds across rows. At eight words per group the total sample count is halved.

| Group size | Step size | Ordered minus shuffled, bits (pp) | Ordered minus shuffled, words (pp) |
|---|---:|---:|---:|
| 8 | 0.25 | +20.89 | −0.53 |
| 16 | 0.125 | +18.63 | −0.51 |
| 16 | 0.5 | +6.34 | −0.02 |

At step size 0.5, ordered minus binary was +3.25 points with shared bits and −0.35 with separate words. The [per-seed file](evidence/paper-v2/learning.json) includes both contrasts for every setting.

For a separate diagnostic, take each word once at initialization. The directional score measures the first-order effect on success of moving along a word’s log-probability gradient. For shared bits the score is the number of ones minus two, divided by 32. For separate words it is 15/256 for 1111 and −1/256 for every failure. The advantages sum to zero, so the success slope in this group is the winning advantage divided by 256. It falls from 0.01512 with binary rewards to 0.01003 under each shaped rule. Appendix H derives the slopes. [Protocol](evidence/paper-v2/PROTOCOL.md) · [Per-seed results](evidence/paper-v2/learning.json).

## What can be reproduced {#reproduction}

| Level | Release scope |
|---|---|
| Algebra and browser illustrations | Locally recomputable, including permutation and zero-vector cases |
| Saved rewards and distances | CPU audit with bundled records, conventions and source hashes |
| Full replay arithmetic | CPU analysis of completed GPU outputs; all 185 mixed groups |
| Model gradients | Completed fixed-checkpoint replay; reproducing requires model weights, stated runtime and GPU |
| Original extraction and training | Not independently reproduced by rebuilding this website |
| Four-bit training | Reproduced on CPU with 256 paired seeds per policy |
| Corrected Qwen training | Future work; no completed multi-seed campaign claimed |

Download the [paper by Pritish Saha and Pawan Goyal](assets/paper/grpo-reward-shaping.pdf), [complete scientific evidence](evidence/paper-v2/paper-evidence.zip), or [bibliography](evidence/paper-v2/paper-references.bib). The [public code repository](https://github.com/PritishSaha92/grpo-reward-shaping) is the research artifact; this website supplies the narrative and interactive illustrations.

The original CPU verification report and original claim map describe the first audit snapshot, including its then-recorded-only replay. The version 2 verification and current claim map cover this revision. The original records remain unchanged. Website checks recompute arithmetic from saved outputs; they do not rerun a GPU experiment.

## Direct comparisons and prompt weighting {#pooling}

The length coefficient is one global value: 418.663 / 549,283, approximately 0.000762199, matching the total learned penalty over 650 eligible incorrect completions. Token counts include stored special tokens. Stopping reasons were unavailable, so reaching the length cap is a censoring indicator rather than proof of truncation. Sensitivity definitions and counts are retained in the paper and scientific package.

| Rule | Standardized cosine | Standardized change | Mean-only cosine | Mean-only norm ratio | Mean-only change |
|---|---:|---:|---:|---:|---:|
| Learned | 0.9786 | 20.667% | 0.9593 | 1.6734 | 76.785% |
| Constant | 1.0000 | 0.009% | 0.9837 | 1.6320 | 67.288% |
| Length | 0.9794 | 20.277% | 0.9325 | 1.7418 | 88.619% |

For each prompt write \(B_j=\alpha_j A_j+W_j\), with \(W_j\perp A_j\). Concatenate the groups and let \(\alpha=A^\top B/\|A\|^2\). The pooled split is

\[
1-\cos^2(B,A)=\frac{\sum_j\|W_j\|^2}{\|B\|^2}+\frac{\sum_j(\alpha_j-\alpha)^2\|A_j\|^2}{\|B\|^2}.
\]

The first term measures within-group change; the second measures prompt reweighting. Learned shaping's standardized split is 4.103 + 0.122 = 4.225 percentage points. Under mean-only centering it is 4.886 + 3.083 = 7.969. The per-group angles stay fixed while the squared-norm weights change. The constant control's mean-only total is 3.241%, all from reweighting.

![Energy split from the paper](assets/paper/figures/energy_accounting.svg)

[Original vector PDF](assets/paper/figures/energy_accounting.pdf). The raw six-row table is geometry.csv.

### Learned versus length assignment

Direct standardized shaped-advantage cosine is 0.968444; direct within-group residual cosine is 0.230343. Residuals are constructed per prompt before concatenation. There are 131 defined per-group residual cosines; 54 are undefined (53 single-incorrect groups and one with constant length). No undefined case is assigned a zero cosine.

Among the 132 groups with at least two incorrect completions, learned energy quartiles are approximately [1.05%, 3.05%, 7.46%], and length quartiles [0.34%, 1.32%, 4.62%]. Their maxima are 35.51% and 49.15%. The distributions retain constant scores within this eligible subset. Across all mixed groups, the median coefficient-independent cosine floors are 0.9519 and 0.9731. These post-hoc identities and descriptive comparisons add no significance tests.

Per-group ledger · Complete assignment summary

## What the distance head learned {#objective}

The documented implementation encodes reasoning-span hidden-state features into a 256-dimensional frozen VAE latent, then applies a learned 256 → 512 → 256 projection with GELU and LayerNorm. A factor \(M\) defines the positive-semidefinite metric \(MM^\top\). The distance is **unsquared**:

\[
\mathcal D(a,b)=\sqrt{\max((a-b)^\top MM^\top(a-b),0)+10^{-6}}.
\]

For a correct anchor \(a\), the positive distance \(\mathcal D_a^+\) is to the nearest other correct completion. Incorrect completions supply negative examples:

\[
\ell_a=-\log\frac{\exp(-\mathcal D_a^+)}{\exp(-\mathcal D_a^+)+\sum_{n\in I_a}\exp(-\mathcal D(a,n))}.
\]

A lone correct anchor uses positive distance zero. Negative examples are padded with duplicates to the configured count of 16. Negative distances are logits without a further temperature division. Included anchor losses are averaged and weighted by 0.01. Latents, labels and pair selection are detached; gradients reach the projection and metric head. Uniform-outcome groups are skipped.

This describes recovered historical source, including commit 2ebc58a. Recovering that source does not prove the exact executed snapshot or a correct optimizer lifecycle. The objective supervises correct-versus-incorrect separation; it does not label which failure is a better direction for learning. Appendix D of the paper records architecture, selection and provenance in detail.

## Trying the calculation on your own records {#try-it}

The [research repository](https://github.com/PritishSaha92/grpo-reward-shaping) contains the experiment code and evidence. A small CPU-only utility is also bundled with this note. It accepts grouped rewards or logged advantages; no model is needed.

<details markdown="1">
<summary>Input format and commands</summary>


This small CPU tool compares binary and shaped advantages. It does not require a language model, GPU, or an online service. NumPy is the only external dependency.

From the repository root:

```sh
python companion/audit_rewards.py companion/sample_records.json --output evidence/derived/toy_audit.json
python companion/audit_rewards.py evidence/derived/companion_input.json --output evidence/derived/companion_results.json
```

The first command runs the four-rollout equal/unequal examples and an all-wrong group. The second checks the bundled historical re-decode values. To regenerate the full historical audit, including 20,000-draw prompt bootstrap and paired comparisons, run `python tools/verify_evidence.py`.

## Input

Provide a JSON object with `metadata` and `records`:

```json
{
  "metadata": {"normalization": "group", "epsilon": 0.0001, "ddof": 0},
  "records": [
    {"group_id": "prompt-1", "sample_idx": 0, "R": 1, "shaped_reward": 1},
    {"group_id": "prompt-1", "sample_idx": 1, "R": 0, "shaped_reward": -0.2}
  ]
}
```

`sample_idx` must be contiguous from zero within each group. `R` must be binary. Required numerical fields must be finite. Do not mix prompts, training steps, or sampling cohorts under the same group ID. No string-to-bool coercion is performed on correctness.

If you logged the actual advantages, supply `binary_advantage` and `shaped_advantage` for **every** row instead. This bypasses reward normalization and is preferable for trainers using batch scaling, masking, or another rule. `shaped_reward` becomes optional; reward-change and pair-order diagnostics are available only for supplied reward values. Never mix recorded and reconstructed advantages in one input.

With rewards only, the tool requires explicit group normalization, epsilon, and standard-deviation convention (`ddof=0` population; `ddof=1` sample). Constant reward groups return zero task-reward advantages. Epsilon is added **after** the standard deviation, not under the square root. For another normalization scheme, use recorded advantages rather than treating this implementation as universal.

The optional Boolean `score_available` field must describe your scorer's actual availability criterion. Omission means unknown. A zero penalty is not evidence that the score was unavailable. In the supplied historical adapter, availability denotes the G7 deployed incorrect-in-mixed eligibility, not the larger oracle-conditioned diagnostic scoring set.

## Output and limits

The output includes composition, direct reward changes, explicitly logged availability, per-group/global cosine, orthogonal energy (`1-cos²`), norm ratio, relative vector change, advantage-sign changes, within-outcome tie-breaking, and strict cross-outcome reward reversals. Undefined zero-norm comparisons are `null`, with explicit counts.

Global metrics use concatenated vectors; global energy is not the mean group energy. Only cosine/energy require both norms nonzero; norm ratio/relative difference require a nonzero binary norm. Ordering counts have their own denominators, and availability has its own observed denominator. These quantities are not percentages of useful learning.

This tool does **not** infer policy-gradient cosine from rewards, establish that a residual preference helps, detect reward hacking, or certify the learned module's gradient/optimizer lifecycle. A frozen reward model need not receive policy gradients. KL and other auxiliaries may still produce updates when task-reward advantages are zero.

The full 185-group replay is supplied separately in the scientific evidence archive. The CPU companion does not run it. Reproducing arithmetic from records does not reproduce their model/VAE extraction or replicate training.


</details>
