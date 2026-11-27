# Sources and reading notes

This page records what supports the article's explanation and what informed its presentation. The experiment's numerical evidence is documented separately on the [evidence page](evidence.html). Primary references are used for specific statements; the article does not claim to reproduce their experiments or prove their general theorems.

## The accompanying paper {#paper}

**Pritish Saha — What Survives Group Normalization? A Credit-Assignment Audit of Reward Shaping in GRPO.** [Paper PDF](assets/paper/grpo-reward-shaping.pdf), [full bibliography](evidence/paper-v2/paper-references.bib), [research code](https://github.com/PritishSaha92/grpo-reward-shaping). The paper provides the general decomposition, coefficient-independent floor, permutation invariance, exact permutation reference, all fixed-sample comparisons and replay limitations. This blog is its illustrated companion; it does not claim workshop acceptance.

The underlying projection and permutation-covariance identities are standard mathematics. The contribution is their diagnostic use and the empirical distinction between outcome separation, surviving variation and assignment-sensitive gradients. The paper positions this against positive prompt-wise scaling, multi-reward normalization, length shaping and prediction-reward failures. Its setting fixes realized completion groups; the figures here do not reproduce other papers' experiments. See the paper's introduction for the scoped comparisons with Dr. GRPO, GDPO, CorrGRPO, Controlling Sharpening, the finite-sample analysis, correct-only rewards and The Dark Room in the Reward Channel.

## Scientific references {#scientific}

**Shao et al. — DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models (2024).** [Version 3, §4.1](https://arxiv.org/html/2402.03300v3#S4.SS1). The relevant reading covers the PPO-to-GRPO objective, outcome-supervised group normalization, and the distinction from process supervision in §§4.1.1–4.1.3. This supplies the standard GRPO background. The asymmetric reward decomposition in this article follows the deployed incorrect-only rule; it is not a theorem attributed to DeepSeekMath. The paper's pretraining experiments are not used as evidence for our result.

**Razin et al. — What Makes a Reward Model a Good Teacher? An Optimization Perspective (2025).** [Version 1, §3](https://arxiv.org/html/2503.15477v1#S3). The relevant reading covers the optimization setting, low reward variance, and the accuracy-versus-teaching distinction in §§3.1–3.3, including the statement and proof sketch of the comparison in §3.3. Its analysis concerns policy-gradient optimization and does not prove the fixed-group normalization identity or explain our historical task result. It is cited as prior work for the broader point that reward-model accuracy alone does not characterize teaching effectiveness. This citation refers to the version read; later revisions exist.

**Lee et al. — RLAIF vs. RLHF: Scaling Reinforcement Learning from Human Feedback with AI Feedback (2024).** [Version 3, §2.2](https://arxiv.org/html/2309.00267v3#S2.SS2). The relevant reading covers canonical RLAIF's learned reward model and direct-RLAIF's use of an off-the-shelf judge without training that judge during RL. It supports the conditional wording of the trainability audit. We do not transfer the paper's empirical results to our math experiment or claim all RLAIF uses GRPO.

**Hugging Face TRL — GRPO Trainer documentation.** [Computing the advantage](https://huggingface.co/docs/trl/grpo_trainer#computing-the-advantage). Consulted to distinguish current group, batch, and disabled reward scaling. These mutable library documents are not a record of the historical run's settings. The blog's calculations use population standard deviation plus 10⁻⁴, as recorded in its audit, with ε=0 only for the explicit idealized example.

The [BibTeX bibliography](references.bib) accompanies these references. A source being relevant is not a reason to reproduce an entire literature survey here. We have kept the article focused on the implemented reward route and its evidence.

## Project evidence {#project}

The historical comparison, post-hoc re-decode, training history, and local gradient replay are different artifacts. Their samples and reproduction limits are listed on the [evidence page](evidence.html). The computational examples are illustrations; the empirical distribution and group inspector use derived rollout records. Version 2 incorporates the completed 185-group model-gradient replay. Its recorded outputs are checked locally; rebuilding the website does not rerun GPU computation.

The work originated in Pritish Saha's bachelor's thesis research on LaViDA under Prof. Pawan Goyal at the Complex Networks Research Group, IIT Kharagpur. This article is a retrospective account of that work. It does not claim workshop acceptance or completion of the prospective matched replication campaign.

## Visual and editorial references {#design}

The original figures and interactions in this article use presentation ideas from the following references. Their research claims are not evidence for LaViDA.

| Reference | Presentation technique that informed this article |
|---|---|
| [Sparks of Weight-Space Programming](https://rikiyat.github.io/blog/weight-space-programming/) | Demonstrations next to their conditions and inspectable recorded traces |
| [Language model harnesses are compositional generalizers](https://alexzhang13.github.io/blog/2026/harness/) | Repeated structures that make side-by-side comparisons easy to follow |
| [GPU-accelerated Weight Teleportation](https://humansand.ai/blog/gpu-accelerated-weight-teleportation) | Following the same objects through a transformation, while separating schematics from measurements |
| [How to Optimize a CUDA Matmul Kernel](https://siboehm.com/articles/22/CUDA-MMM) | Small worked examples, explanatory diagrams, and measurements tied to particular changes |
| [Inside NVIDIA GPUs](https://www.aleksagordic.com/blog/matmul) | Moving from an overview to individual operations while preserving notation |
| [Inside TPU and GPU Clusters](https://www.aleksagordic.com/blog/collective-operations) | Stable identities across static stages and readable comparisons of alternate cases |

The review used saved articles, embedded figure assets, and available interaction source. It did not constitute a live test of every interaction on those sites. The visual language also builds on the author's Muse serving notebook. The explanatory diagrams here are original, and the measured plot is generated from this project's own derived records.

## Software {#software}

Equations use [KaTeX](https://katex.org/docs/api) with HTML and MathML output. Figures retain editable sources and vector exports. See [third-party notices](THIRD_PARTY_NOTICES.md) for the actual bundled software and font licenses, and the [README](README.md) for rebuild instructions.
