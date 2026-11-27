# Audit grouped rewards before another training run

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
