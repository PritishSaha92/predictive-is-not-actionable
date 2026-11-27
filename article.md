<div class="research-overview" role="region" aria-label="Three research questions">
<p class="overview-intro">Three questions guide this investigation. Each needs different evidence.</p>
<dl>
<div><dt>Does the score distinguish correct answers?</dt><dd>It separated outcomes in a diagnostic that used known correct solutions as references.</dd></div>
<div><dt>What changes after normalization?</dt><dd>The algebra identifies surviving variation; the audit measures its effect on advantages and gradients.</dd></div>
<div><dt>Does that assignment improve learning?</dt><dd>This remains open. The replay measures gradients; testing learning requires further training and evaluation.</dd></div>
</dl>
<p class="overview-links"><a href="assets/paper/grpo-reward-shaping.pdf">Paper</a> &middot; <a href="https://github.com/PritishSaha92/grpo-reward-shaping">Code</a></p>
</div>

## A score that worked, a result that didn't improve {#result}

In my bachelor's thesis, I tried to give a mathematical reasoning model more feedback than “right” or “wrong.” The idea was to measure how close a generated solution was to correct solutions in a learned latent space, then subtract that distance from its reward.

The score could distinguish outcomes. In a later diagnostic, its pooled AUROC was 0.711; comparing solutions to the same prompt gave 0.618. Yet adding it to GRPO training did not produce a detectable improvement in the single-seed comparison.

| Training method | Mean completion accuracy |
|---|---:|
| Binary-reward GRPO | 74.88% |
| Learned-distance shaping | 73.85% |
| Nearest-expert MSE, with Oracle-augmented references | 79.58% |

<p class="table-note">500 MATH-500 prompts, eight completions each; one training seed per method. Learned shaping minus GRPO: −1.03 percentage points, with a paired-prompt-bootstrap 95% interval of [−4.35, +2.30]. This interval describes evaluation-prompt uncertainty, not variation across training seeds. The nearest-expert method also changes the reference pool and training route. <a href="evidence.html#performance">Comparison details</a>.</p>

The original evaluation and reporting rule were fixed before seeing the result. The mechanism analysis came afterward, as I followed the score from rewards to advantages and then to gradients.

The first diagnostic also used correctness labels to select reference solutions. That is what “oracle-conditioned” means here: it was not a label-free scorer ready to choose an answer at inference time. The more useful question was what the score added once binary correctness was already available.

## Where the reward entered {#reward}

I trained Qwen2.5-Math-7B with LoRA and GRPO. For each training prompt, the model sampled 16 solutions. An answer verifier supplied binary correctness. A frozen variational autoencoder encoded aggregated hidden states from each reasoning span; a learned projection and Mahalanobis metric supplied distances.

Correct solutions in the group became references. Each incorrect solution received a penalty based on its distance to the nearest correct reference. On a **mixed group**, containing both outcomes, the rule was

\[
r'_i=R_i-\beta(1-R_i)d_i,
\qquad R_i\in\{0,1\},\quad d_i\geq0.
\]

The experiment used \(\beta=0.1\). Correct solutions kept reward 1. Groups with no correct solution had no reference, so shaping was inactive. All-correct groups also received no penalty.

<!-- FIGURE:shaping-path -->

This was a continuous, outcome-conditioned **rollout reward**, with no supervision of individual reasoning steps. Its reference requirement immediately limits its reach: it cannot supply missing task-reward credit when every attempt is wrong.

Of the 2,000 recorded training groups, 1,570 were mixed. Reconstructing the rule makes 35.18% of the 32,000 rollouts eligible for a direct penalty. That is different from the fraction whose advantages can change: group normalization can also change a correct solution's advantage without changing its raw reward.

<aside class="sidenote">Training used 16 solutions per prompt. The later audit used eight solutions on each of 500 test prompts. Mean completion accuracy averages the fraction correct; pass@8 counts prompts with at least one correct answer.</aside>

## What survives normalization {#normalization}

GRPO assigns relative credit within a prompt. In the convention studied here, it subtracts the group mean and divides by population standard deviation plus a small numerical stabilizer:

\[
A_i=\frac{R_i-\bar R}{\operatorname{sd}_{\rm pop}(R)+\epsilon}.
\]

Start with four solutions, \(R=[1,1,0,0]\), and temporarily set \(\epsilon=0\). Their advantages are \([1,1,-1,-1]\). Penalize the two failures equally, producing rewards \([1,1,-2,-2]\). Both the mean and standard deviation change. The normalized advantages are still \([1,1,-1,-1]\).

Now make the penalties unequal: \([1,1,-1,-3]\). The advantages become \([3,3,-1,-5]/\sqrt{11}\). One failure receives less negative credit than the other.

<!-- FIGURE:normalization -->

<p class="visual-takeaway">With equal penalties and ideal standardization, the reward gap grows while normalized credit stays the same.</p>

That small example extends to any additive shaping vector \(g\). Write \(p=\bar R\), and let \(\mu_r(g)\) be its mean among completions with outcome \(r\). Then

\[
r'-\bar r'=s(R-p)+w,
\qquad s=1+\mu_1(g)-\mu_0(g),
\qquad w_i=g_i-\mu_{R_i}(g).
\]

The residual \(w\) sums to zero within each outcome class, so it is orthogonal to centered correctness. **Class means set the outcome-aligned component; variation within a class supplies the orthogonal component.** This is the ordinary between/within-class variance decomposition applied to the reward transformation.

For incorrect-only penalties \(q=\beta d\), the angle has a particularly readable form:

\[
\cos^2(B,A)=\frac{p}{p+\tau_0^2},
\qquad \tau_0=\frac{\sigma_0(q)}{1+\mu_0(q)}.
\]

Here \(B\) is the shaped advantage, and \(\sigma_0\) is population SD among incorrect completions. A constant penalty gives \(\tau_0=0\). So does a group containing just one incorrect solution: there is no second failure to distinguish.

<aside class="sidenote">The recorded calculation uses ε = 10⁻⁴. This slightly changes magnitudes under reward rescaling, but leaves each nonzero group's angle unchanged. Across prompts, different normalizing factors can change their relative weights.</aside>

Increasing penalty strength has a limit. With fixed nonnegative distances of positive mean,

\[
\cos^2(B,A)\geq\frac{p}{p+\mathrm{CV}_0(d)^2},
\qquad \mathrm{CV}_0(d)=\frac{\sigma_0(d)}{\mu_0(d)}.
\]

No choice of coefficient can rotate the advantage beyond this floor. Increasing \(\beta\) moves toward it; increasing the mean penalty at fixed spread instead raises alignment. These are different interventions, as the paper's figure shows.

<!-- FIGURE:interventions -->

<details markdown="1">
<summary>The general formula, and its boundaries</summary>

For any finite additive shaping in a mixed group, orthogonality gives

\[
\cos^2(B,A)=\frac{s^2p(1-p)}{s^2p(1-p)+p\sigma_1(g)^2+(1-p)\sigma_0(g)^2}.
\]

The cosine has the sign of \(s\); it is undefined if the shaped centered vector vanishes. Equivalently, it is the within-group correlation between shaped reward and correctness. Class means can rescale, erase, or reverse the correctness direction. When a residual is present, they also affect its relative size. Positive class-constant reshaping leaves advantages identical only under ideal standardization.

Correct-only bonuses instead give \(\cos^2(B,A)=(1-p)/[(1-p)+\tau_1^2]\), where \(\tau_1=\sigma_1(b)/(1+\mu_1(b))\). Their new credit distinguishes successes. For incorrect-only penalties, the floor follows from \(\beta\sigma_0(d)/(1+\beta\mu_0(d))\leq\mathrm{CV}_0(d)\). A zero mean nonnegative distance means all distances are zero. These are fixed-score advantage identities, not bounds on model gradients or on scores changing during training.

</details>

## What the saved solutions show {#audit}

The offline audit uses a fresh generation pass from the final learned-shaping checkpoint: 500 MATH-500 test prompts and 4,000 completions. It contains 47 all-wrong, 185 mixed and 268 all-correct groups. Of the mixed groups, 53 have just one wrong answer. Thus **132 of 500 prompts (26.4%) permit a new within-incorrect direction** under this rule.

I compared the learned penalty with two controls: its mean penalty within each group, and a token-length penalty. Length used one global coefficient chosen to match the total learned penalty, not a separate fit for each prompt.

| Penalty | Cosine with binary advantages | Relative advantage change |
|---|---:|---:|
| Learned distance | 0.9786 | 20.67% |
| Group constant | 1.0000 | 0.009% |
| Token length | 0.9794 | 20.28% |

High cosine does not mean identical vectors. The learned and binary advantage norms are nearly equal, so the cosine and 20.67% relative change are related views of the same comparison. Orthogonal energy, \(1-\cos^2(B,A)\), is the fraction of the shaped vector's squared norm outside the binary direction. It is not a fraction of useful learning.

<!-- FIGURE:advantage-novelty -->

Learned shaping has 4.23% global orthogonal energy and a 1.35% median across mixed groups. Restricting to the 132 groups that can distinguish failures raises the median to 3.05%; length gives 1.32% on that same subset. Constant-score groups remain included in this conditional view.

The similar learned and length cosines conceal different assignments. Their shaped advantages have direct cosine 0.9684, but their **within-group residuals have cosine 0.2303**. Removing the binary direction separately in each prompt makes that distinction visible. Their within-prompt rank correlation has median zero, with coarse values because there are only two to seven failures per eligible group.

<aside class="sidenote">The record inspector includes all 185 mixed groups. Its initial group is nearest the median learned energy, with ties broken by group ID. It shows stored numerical fields and reconstructed advantages, not completion text.</aside>

If we only subtract the mean, the story gains another component: prompt reweighting. Even the constant control scales different prompts differently, producing 3.24% global orthogonal energy with no within-group rotation. Learned shaping's norm grows to 1.6734 times the binary norm. Per-group angles alone miss this change in batch weighting. [Full comparison and energy split](evidence.html#pooling).

## Same geometry, different credit {#assignment}

There is a stronger reason not to judge a score by these angles alone. Swap the penalties between two incorrect completions. Their class mean and spread stay fixed. So do the advantage norm, cosine with binary rewards, relative change and both pooled energy components. But the model is now encouraged toward a different completion.

<!-- FIGURE:assignment -->

<p class="visual-takeaway">Swapping the penalties keeps the geometry statistics fixed while changing which failure receives more credit.</p>

The missing link is each completion's **score gradient**: the change in model parameters that increases its log-probability. Write it as \(h_i\). At policy ratio one, with fixed samples and token weights, the reward-surrogate gradient is linear in the advantages:

\[
G(B)=\frac1N\sum_i B_i h_i.
\]

The local PPO clipping boundary is inactive there. A shared KL term cancels when comparing reward weightings. For each prompt, project \(B_j\) onto its binary advantage \(A_j\), leaving \(W_j\). The residual gradient is

\[
S=\frac1N\sum_j\sum_i W_{ji}h_{ji}.
\]

Since the weights sum to zero within each outcome class, this component acts through differences among same-outcome completion gradients. Permuting the weights can change that sum while preserving every geometry statistic above.

The AUROC diagnostic asks whether correct solutions outrank incorrect ones. It does not assess this preference among failures. A large residual could encode a useful distinction, a harmful one, or noise; its size cannot decide which.

## Following the residual into the model {#replay}

I replayed **all 185 mixed groups**, comprising 1,480 completions, at the recovered checkpoint. Every control reused the same completion-mean LoRA score gradients. No policy update was performed. Prompt tokens had to be reconstructed because the original prompt IDs were not saved; this is a fixed-sample comparison, not a reconstruction of training updates.

The learned residual's norm was **17.48% of the binary-gradient norm**. Its cosine with the binary gradient was −0.0777. Thus a residual orthogonal to correctness in advantage space need not remain orthogonal in parameter space. The full learned gradient had cosine 0.9844 with binary weighting and a relative difference of 17.59%.

I then reassigned the learned penalties within each prompt's incorrect completions in 32 draws. The advantage statistics stayed fixed. The full gradient changed by a median **24.83% of the learned-gradient norm**. This demonstrates assignment sensitivity on the saved sample; it does not rank the assignments by learning quality.

<!-- FIGURE:replay -->

There is an exact reference for the residual's squared norm under uniform, independent within-prompt permutations. It combines residual-weight energy with gradient variation among failures. This lets us compare an observed assignment with the average over all such reassignments, rather than treating 32 draws as the reference itself.

| Rule | Observed squared residual norm / its exact expectation |
|---|---:|
| Learned distance | 1.0824× |
| Token length | 2.3213× |

The learned value lies within the 32-draw range of 0.8994–1.1500×; four draws have a larger residual norm. Length's ratio uses its own penalty multiset and exact expectation. No length-shuffle distribution was sampled. Length also enters the sequence-mean gradient weighting; the reference holds those gradients fixed, but does not isolate that interaction. Neither ratio measures significance or beneficial learning.

The learned and length residual gradients have cosine −0.0026, despite their similar alignment to binary advantages earlier. **How much credit changes and which completions receive it are separate properties.** The replay makes that separation measurable in the model.

<details markdown="1">
<summary>The exact permutation reference</summary>

Let \(I_j\) contain the \(m_j\) incorrect completions in prompt \(j\), with zero-sum residual weights \(W_j\). Let \(\varsigma_j\) be an independent uniform permutation in each prompt, and \(\bar h_j\) the mean incorrect-completion gradient. With \(h\) defined before batch averaging,

\[
\mathbb E\|S^{\varsigma}\|^2=\frac1{N^2}\sum_{j:m_j\geq2}\frac{\|W_j\|^2}{m_j-1}\sum_{i\in I_j}\|h_{ji}-\bar h_j\|^2.
\]

Single-incorrect groups contribute zero. The formula follows from standard permutation covariance: permuted weights have zero mean, equal second moments, and negative pairwise covariance. Independent groups have zero expected cross terms. Also,

\[
\mathbb E\|S^{\varsigma}-S\|^2=\mathbb E\|S^{\varsigma}\|^2+\|S\|^2.
\]

A zero expected vector gives zero expected dot product with a fixed direction, **not** zero expected cosine: the random norm remains in the denominator. The paper supplies the proof and a counterexample. The replay computes the reference from per-class gradient scatter; it does not need a full completion-gradient Gram matrix. [Estimator and numeric checks](evidence.html#replay).

</details>

## What actually trained {#trainability}

The learned head has its own interface to check. GRPO detaches advantages: they weight policy log-probabilities but do not send gradients back through the reward. The distance head therefore used a separate contrastive auxiliary. Correct anchors were pulled toward another correct solution and away from incorrect negatives, with detached latent inputs. Its exact objective is in the [methods notes](evidence.html#objective).

<!-- FIGURE:gradient-path -->

A later source audit found that the head was in the optimizer but outside the policy's normal gradient-clearing and clipping path. Its gradients could accumulate across steps. That defect limits what the original training result can tell us about the intended method, even though the offline calculations remain valid for the recorded scores.

<div class="readout-box" markdown="1">

### What the training curves did—and didn't—tell me

| Readout | Recorded change |
|---|---:|
| Training correctness, first/last 100-step means | 0.259 → 0.639 |
| Auxiliary loss on active groups in those windows | 2.92 → 1.28 |
| Metric off-diagonal norm, first/last recorded values | 0 → 4.20 |

These show activity, not a verified update lifecycle or better benchmark performance. The loss averages exclude skipped groups and still compare different sampled inputs. Nonzero gradients leave optimizer membership, clearing, accumulation and clipping unchecked. [Training records](evidence.html#training).

</div>

There is also an unresolved sample discrepancy. Original and fresh mean accuracy were close—73.85% and 74.35%—while pass@8 changed from 74.6% to 90.6%, and mixed groups from 10 to 185. The original record had one distinct parsed answer on 484 of 500 prompts. That shows little answer-level diversity; missing raw completions prevent checking token-level diversity or determining the cause. The audit describes the fresh sample.

## What I would check before another run {#next}

The practical lesson is to inspect the whole route from a score to an update.

| Check | What I would save or measure |
|---|---|
| Coverage | Scores and eligibility by outcome composition; distinguish direct penalties from changed advantages. |
| Surviving variation | Actual advantages, within-class residuals and the coefficient-independent floor. |
| Prompt weighting | Norms and the pooled split between within-group change and reweighting. |
| Assignment | Completion-gradient comparisons and within-class permutations, with an independent criterion for learning quality. |
| Trainability | The head's objective and two consecutive optimizer cycles, including gradient clearing and updates. |

The [accompanying code](https://github.com/PritishSaha92/grpo-reward-shaping) computes the reward/advantage checks. The [supporting material](evidence.html#reproduction) provides the gradient estimator, exact reference and completed replay. Rewards alone cannot recover model-gradient geometry.

This applies as a design question to format rewards, length penalties, and judges supplying training rewards. The exact equations concern the stated group normalization; other pipelines need their own analysis. A frozen judge does not need a gradient from policy training. If a scorer is learned, its supervision should serve the role it actually plays. Here, teaching separation between successes and failures did not directly supervise a useful ordering among failures.

The next learning experiment would compare binary rewards, corrected learned shaping, shuffled learned shaping and fixed squared-Euclidean shaping with the same references and eligibility rule. Matched training seeds and independent task evaluation would test which assignment helps. Checkpoint and group-size studies would test how the opportunity changes during learning. Those experiments remain future work.

Predictive scores can be actionable. Prediction alone simply does not tell us that they are. Before another training run, I would want to know what distinction survives normalization—and why the particular completion receiving that credit deserves it.
