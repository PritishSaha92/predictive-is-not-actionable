<div class="opening" markdown="1">

I gave a model a penalty for getting a maths problem wrong. When I went back through the saved solutions, **32 of the 650 wrong answers I penalized still got a positive advantage**.

The arithmetic is simple. Imagine four rewards of 1, 1, −0.25 and −3.75. Their mean is −0.5. The third answer is wrong, but its reward is above average. Once GRPO subtracts the mean, that answer gets a positive weight in the update. Whether its probability actually rises depends on the other answers too.

What I wanted to know was whether I’d given that extra credit to the right mistakes. I could trace the weights through a maths model’s gradient. To see how the choice plays out over many updates, I also trained two small policies on a puzzle with just 16 possible answers.

</div>

## How I scored a wrong answer {#reward}

For my bachelor’s thesis, I trained Qwen2.5-Math-7B with LoRA and group-relative policy optimization (GRPO). For each training prompt, the model sampled 16 solutions. An answer verifier supplied binary correctness. A frozen variational autoencoder encoded aggregated hidden states from each reasoning span; a learned projection and Mahalanobis metric supplied distances.

Correct solutions in the group became references. Each incorrect solution received a penalty based on its distance to the nearest correct reference. On a **mixed group**, containing both outcomes, the rule was

\[
r'_i=R_i-\beta(1-R_i)d_i,
\qquad R_i\in\{0,1\},\quad d_i\geq0.
\]

The experiment used \(\beta=0.1\). Correct solutions kept reward 1. Groups with no correct solution had no reference, so shaping was inactive. All-correct groups also received no penalty.

<!-- FIGURE:shaping-path -->

The score was trained to pull correct solutions together and push incorrect ones away. I then asked it to do something harder. Given two wrong solutions, which one should the model be more likely to produce next time? The training objective never supplied a target for that choice.

Even making the choice requires a correct reference and at least two failures. Of 2,000 logged training groups, 1,570 contained both right and wrong answers. Removing the 209 groups with just one failure leaves **1,361 groups (68.05%)** where the penalty could distinguish failures. The logs tell me how often the opportunity arose, but they don’t preserve the individual advantages.

<aside class="sidenote">Training used 16 solutions per prompt. The later audit used eight solutions on each of 500 test prompts. Mean completion accuracy averages the fraction correct; pass@8 counts prompts with at least one correct answer.</aside>

## What survives normalization {#normalization}

GRPO assigns relative credit within a prompt. In the convention studied here, it subtracts the group mean and divides by population standard deviation plus a small numerical stabilizer:

\[
A_i=\frac{R_i-\bar R}{\operatorname{sd}_{\rm pop}(R)+\epsilon}.
\]

Start with four solutions, \(R=[1,1,0,0]\), and temporarily set \(\epsilon=0\). Their advantages are \([1,1,-1,-1]\). Penalize the two failures equally, producing rewards \([1,1,-2,-2]\). Both the mean and standard deviation change. The normalized advantages are still \([1,1,-1,-1]\).

Now change the two penalties from 2 and 2 to 1 and 3. The total penalty stays the same. The rewards \([1,1,-1,-3]\) give advantages \([3,3,-1,-5]/\sqrt{11}\). Look at the **correct** answers. Their rewards are still 1, but their advantages have fallen from 1 to about 0.905. With ideal standardization the sum of squared advantages stays fixed, and some of it now goes toward distinguishing the two failures.

To reproduce the opening example, choose **Above the mean** below. As you increase the spread, the last answer’s penalty rises and the third answer’s penalty falls. Watch the third advantage cross zero.

<!-- FIGURE:normalization -->

<p class="visual-takeaway">Equal penalties cancel under ideal standardization. Unequal penalties can leave a wrong answer above the mean.</p>

That small example extends to any additive shaping vector \(g\). Write \(p=\bar R\), and let \(\mu_r(g)\) be its mean among completions with outcome \(r\). Then

\[
r'-\bar r'=s(R-p)+w,
\qquad s=1+\mu_1(g)-\mu_0(g),
\qquad w_i=g_i-\mu_{R_i}(g).
\]

The residual \(w\) sums to zero separately for correct and incorrect answers. Class means set the component along correctness. Variation within each class supplies the perpendicular component.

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

In 95 of the 185 groups containing both outcomes in my later sample, even unlimited scaling would leave less than 10% of the squared advantage norm outside the correctness direction. That’s an illustrative threshold. If I wanted more rotation in those groups, I’d have to change the score itself. The figure shows why scaling the penalties and adding the same amount to each have different effects.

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

## Which answers crossed zero? {#audit}

The 32 cases in the opening come from a later generation pass on 500 MATH-500 problems, with eight solutions each. There were 47 groups with no correct answers, 268 with all answers correct, and 185 with both. Remove 53 groups with just one failure and **132 of 500 prompts (26.4%)** could distinguish failures. The training groups above had twice as many solutions and came from a different population.

For an incorrect answer, subtracting the group mean gives a quick test for a positive advantage. Here \(p\) is the fraction correct and \(\mu_0(d)\) is the mean distance among failures.

\[
B_i>0 \quad\Longleftrightarrow\quad \beta[(1-p)\mu_0(d)-d_i]>p.
\]

At the recorded penalty strength, 32 failures crossed zero in 16 groups. **27 of those 32 came from groups with just one correct solution.** That one solution could serve as the reference for all seven failures. But to score the correct solution itself, I needed a second correct reference.

That matters for a number I’d been using to judge the score. With known correct references, the pooled AUROC was 0.711. Comparing right and wrong answers to the same problem gave 0.618 across 1,944 pairs. The second comparison left out precisely those single-success groups. And even where I could compute it, AUROC never compared two wrong answers.

### Would length give the same credit?

I compared the learned penalty with two controls: its mean penalty within each group, and a token-length penalty. Length used one global coefficient chosen to match the total learned penalty, not a separate fit for each prompt.

| Penalty | Cosine with binary advantages | Relative advantage change |
|---|---:|---:|
| Learned distance | 0.9786 | 20.67% |
| Group constant | 1.0000 | 0.009% |
| Token length | 0.9794 | 20.28% |

High cosine does not mean identical vectors. The learned and binary advantage norms are nearly equal, so the cosine and 20.67% relative change are related views of the same comparison. Orthogonal energy, \(1-\cos^2(B,A)\), is the fraction of the shaped vector's squared norm outside the binary direction. It is not a fraction of useful learning.

<!-- FIGURE:advantage-novelty -->

Learned shaping has 4.23% global orthogonal energy and a 1.35% median across mixed groups. Restricting to the 132 groups that can distinguish failures raises the median to 3.05%; length gives 1.32% on that same subset. I kept groups where the scores happened to tie.

The similar learned and length cosines conceal different assignments. Their shaped advantages have direct cosine 0.9684, but their **within-group residuals have cosine 0.2303**. Removing the binary direction separately in each prompt makes that distinction visible. Their within-prompt rank correlation has median zero, with coarse values because there are only two to seven failures per eligible group.

<aside class="sidenote">The record inspector includes all 185 mixed groups. Its initial group is nearest the median learned energy, with ties broken by group ID. Choose “Next positive failure” to cycle through the 16 groups in the opening. The table shows the recorded scores and reconstructed advantages.</aside>

If we only subtract the mean, the story gains another component: prompt reweighting. Even the constant control scales different prompts differently, producing 3.24% global orthogonal energy with no within-group rotation. Learned shaping's norm grows to 1.6734 times the binary norm. Per-group angles alone miss this change in batch weighting. [Full comparison and energy split](evidence.html#pooling).

## Same geometry, different credit {#assignment}

There is a stronger reason not to judge a score by these angles alone. Swap the penalties between two incorrect completions. Their class mean and spread stay fixed. So do the advantage norm, cosine with binary rewards, relative change and both pooled energy components. The two failures have traded places in the update.

<!-- FIGURE:assignment -->

<p class="visual-takeaway">Swapping the penalties keeps the geometry statistics fixed while changing which failure receives more credit.</p>

Each completion also has a **score gradient**, the gradient of its mean token log-probability with respect to the trainable parameters. Write it as \(h_i\). At policy ratio one, with fixed samples and token weights, the reward-surrogate gradient is linear in the advantages:

\[
G(B)=\frac1N\sum_i B_i h_i.
\]

The local PPO clipping boundary is inactive there. A shared KL term cancels when comparing reward weightings. For each prompt, project \(B_j\) onto its binary advantage \(A_j\), leaving \(W_j\). The residual gradient is

\[
S=\frac1N\sum_j\sum_i W_{ji}h_{ji}.
\]

Since the weights sum to zero within each outcome class, this component acts through differences among same-outcome completion gradients. Permuting the weights can change that sum while preserving every geometry statistic above.

If two failures have identical score gradients, swapping their weights changes nothing in the sum. How different were the gradients in the saved sample?

## How large is a shuffle? {#replay}

I replayed **all 185 mixed groups**, comprising 1,480 completions, at the recovered checkpoint. Every control reused the same completion-mean LoRA score gradients. No policy update was performed. I had to reconstruct the missing prompt tokens. Without an adapter hash from generation time, I also couldn’t verify an exact checkpoint match. The replay uses untempered scores on samples drawn at temperature 0.6.

The learned residual's norm was 17.48% of the binary-gradient norm. Its cosine with the binary gradient was −0.0777. Thus a residual orthogonal to correctness in advantage space need not remain orthogonal in parameter space. The full learned gradient had cosine 0.9844 with binary weighting and a relative difference of 17.59%.

I shuffled the penalties among failures on each problem 32 times. How big was the change? I used the same denominator for both comparisons below, the norm of the full gradient with the learned assignment.

| Assignments compared | Median gradient distance |
|---|---:|
| Learned vs. shuffled (32 draws) | 24.83% |
| Shuffled vs. another shuffle (496 pairs) | 23.88% |

Two random assignments were almost as far apart as the learned assignment and a shuffle. The pairs reuse the same 32 draws. This gives the distance a scale, without telling us which update would help the model solve more problems.

<!-- FIGURE:replay -->

There is an exact reference for the residual's squared norm under uniform, independent within-prompt permutations. It combines residual-weight energy with gradient variation among failures. This lets us compare an observed assignment with the average over all such reassignments, rather than treating 32 draws as the reference itself.

| Rule | Observed squared residual norm / its exact expectation |
|---|---:|
| Learned distance | 1.0824× |
| Token length | 2.3213× |

Four of the 32 shuffled residuals were larger than the learned one. In an earlier pilot on 32 groups, 31 of 32 were larger. I’d have come away with a very different impression from that subset alone. Length's ratio uses its own penalty multiset and exact expectation. No length-shuffle distribution was sampled. Length also enters the sequence-mean gradient weighting; the reference holds those gradients fixed, but does not isolate that interaction. Neither ratio measures significance or beneficial learning.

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

With two independent shuffles, the expected squared distance is twice the expected squared residual norm. Taking square roots *after* averaging gives 24.60% for learned versus shuffled and 24.11% for shuffled versus shuffled. These root mean squares use the exact reference. The table above reports sample medians.

A zero expected vector gives zero expected dot product with a fixed direction, **not** zero expected cosine: the random norm remains in the denominator. The paper supplies the proof and a counterexample. The replay computes the reference from per-class gradient scatter; it does not need a full completion-gradient Gram matrix. [Estimator and numeric checks](evidence.html#replay).

</details>

## What happened in the original training run? {#result}

| Training method | Mean completion accuracy |
|---|---:|
| Binary-reward GRPO | 74.88% |
| Learned-distance shaping | 73.85% |

I saw no detectable improvement. The difference was −1.03 percentage points, with a 95% paired bootstrap interval of [−4.35, +2.30]. This was one training seed per method. The interval reflects uncertainty across the 500 evaluation prompts alone.

The original evaluation and later audit of the shaped model had similar mean accuracy (73.85% and 74.35%). Yet the original evaluation produced just 10 mixed groups, compared with 185 later. Only **5 versus 132** groups could distinguish failures. On 484 versus 274 problems, all eight samples gave the same parsed answer. Pass@8 moved from 74.6% to 90.6%. I don’t have the original completion tokens to explain the discrepancy. [Evaluation records](evidence.html#decode).

### How the score was trained {#trainability}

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

## Does the order help learning? {#learning}

I wanted a case where I could change the assignment and measure success exactly. Imagine a four-bit lock. Only **1111** opens it. Both 1110 and 0000 fail. Should the model get more credit for 1110?

I trained two policies from the same uniform distribution. One chooses each bit independently, so raising the probability of a 1 in the first position helps every word that starts with 1, holding the other bits fixed. The other gives each of the 16 words its own score. Raising the score of 1110 gives no special advantage to 1111.

Each update used 16 sampled words. In groups with a mix of successes and failures, I subtracted one point per failed bit. I also shuffled the same penalties among failures or reversed their ranking. The binary control only rewarded 1111.

| Reward rule | Four bit logits | 16 word logits |
|---|---:|---:|
| Binary | 54.57% | **88.37%** |
| Fewer failed checks preferred | **67.54%** | 79.06% |
| Shuffled penalties | 44.78% | 80.05% |
| Reverse ranking | 6.69% | 79.92% |

<p class="table-note">Probability of opening the lock after 50 updates, averaged over 256 paired seeds. All arms started at 6.25%. Compare rows within a column. <a href="evidence.html#four-bits">Protocol and uncertainty</a>.</p>

With shared bits, rewarding near misses beat shuffling by **22.76 percentage points**. How much did I gain over just rewarding 1111? **12.97 points.** The rest of the gap came from shuffling doing 9.79 points worse than binary rewards.

With a separate score for each word, ordering trailed shuffling by just 0.99 points. That small gap hides the bigger result. **Binary rewards won by 8.32 to 9.31 points** against all three ways of assigning penalties.

The drop from 1 to 0.905 in the earlier example matters here. At the start, pushing up 1110 helps the shared bits that 1111 needs. With separate word scores, every failure has the same first-order effect on success. Giving less weight to the winning word then means a smaller initial push toward it. That explains the first step. It can’t tell us how far apart the policies will be after 50 updates.

The size of the gap depends on the step size. When I doubled it from 0.25 to 0.5, ordered penalties trailed binary rewards by only 0.35 points with separate word scores. [Paired intervals and sensitivity checks](evidence.html#four-bits).

The puzzle gives me the useful features by construction. I still don’t know whether being close to a correct solution in the maths model’s latent space picks out the parts of a wrong solution worth repeating.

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

This applies as a design question to format rewards, length penalties, and judges supplying training rewards. The exact equations concern the stated group normalization; other pipelines need their own analysis. In direct RLAIF, a fixed language model supplies rewards during training ([Lee et al., 2024](https://arxiv.org/abs/2309.00267)). That judge needs no gradient from the policy update. If a scorer is learned, its supervision should serve the role it actually plays. Here, teaching separation between successes and failures did not directly supervise a useful ordering among failures.

For the maths model, I’d compare binary GRPO with a corrected distance head and a run that shuffles its penalties among failures. The shuffle holds the geometry fixed on the same solutions. Once the policies start sampling different solutions, I’d compare held-out accuracy and answer length across matched seeds and compute budgets.

The surprise for me was how much the word “wrong” concealed. The verifier could tell me that 1110 failed. Whether it was worth learning from depended on what the policy could carry over to 1111.
