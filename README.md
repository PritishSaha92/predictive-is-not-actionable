# Which Wrong Answers Get Rewarded?

An illustrated research note by Pritish Saha about reward shaping in GRPO: what a score predicts, what survives normalization, and which completions receive credit.

[Read the article](https://pritishsaha92.github.io/predictive-is-not-actionable/) | [Paper](assets/paper/grpo-reward-shaping.pdf) | [Research code and results](https://github.com/PritishSaha92/grpo-reward-shaping) | [Methods and data](https://pritishsaha92.github.io/predictive-is-not-actionable/evidence.html)

The article accompanies **What Survives Group Normalization? A Credit-Assignment Audit of Reward Shaping in GRPO**. A four-completion calculator and a penalty-swap example explain the mathematics. The record inspectors let readers explore the saved advantages and the complete 185-group model-gradient replay.

The saved Qwen replay measures how reassigning penalties changes gradients. A separate CPU experiment compares learning under four reward rules on a four-bit task. It leaves the effect of the learned distance on mathematical reasoning open.

## Preview

Open `index.html`, or serve the site locally:

```sh
node tools/server.cjs
```

Visit `http://127.0.0.1:8080/`. The published pages include their equations, fonts and scripts, so reading the article needs no build step. The site can be hosted from the repository root with GitHub Pages.

## Edit and rebuild

Python 3.12 and Node 18 or later were used to build the site.

```sh
python -m pip install -r requirements.txt
npm ci
python tools/build_figures.py
python tools/package_figures.py
python tools/build_site.py
```

| Path | Contents |
|---|---|
| `article.md` | Article text |
| `evidence.md` | Methods and data notes |
| `site.json` | Publication metadata and links |
| `assets/style.css`, `assets/interactives.css` | Page layout and interactive styles |
| `assets/diagrams/` | Figures and editable diagram sources |
| `assets/paper/` | Manuscript and paper figures |
| `evidence/` | Saved inputs, derived results and scientific evidence package |
| `companion/` | CPU tool for analyzing grouped rewards |
| `tools/` | Build scripts and checks |

Edit the Markdown sources and rebuild the HTML. Figure generators are in `tools/build_figures.py` and `tools/build_revision_figures.py`; use them to keep the exported figures consistent.

## Check changes

```sh
python -B tools/verify_evidence.py
python -B tools/check_math.py
python -B tools/verify_revision.py
python -B tools/check_site.py
node tools/qa.cjs
node tools/qa_interactions.cjs
```

These checks recompute saved-record analyses, validate the mathematics and local links, and exercise the interactive figures. Browser checks cover mobile and desktop layouts, keyboard controls, reduced motion, printing and reading without JavaScript. They use installed Chrome on Windows; elsewhere, install Playwright Chromium or set `CHROME_PATH`. Reports are written to `.preview/`.

Rebuilding the site does not rerun model training or GPU backpropagation. See [Methods and data](https://pritishsaha92.github.io/predictive-is-not-actionable/evidence.html) for sample definitions, reconstructed-prompt limitations and the original head-optimization issue. The research repository provides the [reproduction instructions](https://github.com/PritishSaha92/grpo-reward-shaping/blob/main/docs/REPRODUCING.md).

## Citation and acknowledgments

`citation.bib` contains the blog citation. For the research results, cite the accompanying paper using the entry in the [research repository](https://github.com/PritishSaha92/grpo-reward-shaping#citation).

This work began in my bachelor's thesis at IIT Kharagpur. I thank Prof. Pawan Goyal for supervising the thesis and for his guidance.

Original site, build and companion code is [MIT licensed](LICENSE). Article text and original figures are copyright 2026 Pritish Saha. See [third-party notices](THIRD_PARTY_NOTICES.md) for bundled fonts, libraries and research artifacts.
