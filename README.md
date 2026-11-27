# Predictive Is Not Actionable

An illustrated research note by Pritish Saha, accompanying **What Survives Group Normalization? A Credit-Assignment Audit of Reward Shaping in GRPO**.

Open `index.html` directly, or serve the folder. The finished site needs no API, GPU, build server or runtime CDN. Version 2.1 follows the final paper through outcome separation, surviving advantage variation, assignment-sensitive gradients, and the complete 185-group replay.

## Read and explore

- Eight short sections, with optional technical detail and a separate evidence page.
- Seven figure families with desktop/mobile SVG and PDF exports; three editable Excalidraw diagrams.
- Reward-normalization calculator with guided playback, animated penalty-assignment example, 185-group record inspector and selectable measured plots for all 32 shuffles.
- Locally rendered LaTeX equations, HTML/MathML, local fonts, static fallbacks and print styles.
- Final paper PDF, complete scientific evidence archive, CPU companion, and a self-contained Overleaf figure collection.

All numerical browser controls operate locally. The assignment example is synthetic; the inspectors display saved observations. There are no hidden model calls or simulated training results.

## Preview

```sh
node tools/server.cjs
```

Visit `http://127.0.0.1:8080/`. Stop with Ctrl+C. The server listens only on localhost and also supports `/grpo-mechanism-audit/` to check subpath hosting. Opening `index.html` directly works too.

## Push and host

Use the contents of `release/grpo-mechanism-audit.zip` as the new website repository. **Do not push the research working directory**: its `analysis/` folder contains private working material and large experiment files. The release ZIP uses an explicit allowlist.

1. Choose the actual hosting URL and publication date. Before publication, the byline correctly says “Prepared”; no live canonical URL is claimed. Set the final metadata with:

   ```sh
   python tools/prepare_release.py --url https://YOUR-SITE/YOUR-PATH/ --date YYYY-MM-DD
   ```

   Substitute the real values. This refreshes the byline, canonical URL, citation and release ZIP. It does not publish anything.

2. Extract the ZIP into a new repository, preserving `index.html`, `.nojekyll`, `assets/`, `evidence/`, `companion/` and their relative paths. Commit and push manually.
3. For GitHub Pages, publish the branch root. Alternatively copy the extracted site under a path on an existing static website. No server-side build is required.
4. After hosting, test the calculator, assignment swap, both record selectors, an equation, paper/figure downloads and citation URL at the public address.

Once the blog is live, its URL can be added to the research repository README and optionally the paper. A local change does not refresh an anonymous repository: push the source repository, then verify the anonymous service's current snapshot.

## Rebuild

Python 3.12 and Node 18 or later were used for this build. Install dependencies only to edit, rebuild or test; the generated pages need neither runtime.

```sh
python -m pip install -r requirements.txt
npm ci
python tools/build_figures.py
python tools/package_figures.py
python tools/build_site.py
```

`article.md` is the prose source. `site.json` contains publication metadata. `assets/style.css` and `assets/interactives.css` control presentation. `tools/build_figures.py` creates the original conceptual scenes and calls `build_revision_figures.py` for the paper additions. Editing generated SVGs or Excalidraw scenes directly requires keeping their generator/export versions consistent.

Math uses `\(...\)` and `\[...\]`, rendered locally by bundled KaTeX. Figure data live in `evidence/paper-v2/`; full scientific reproduction scripts are in the accompanying `paper-evidence.zip`. The Overleaf ZIP contains `main.tex`, captions and seven vector PDFs; compile with pdfLaTeX, without shell escape.

| Path | Contents |
|---|---|
| `index.html`, `article.md` | Article and editable source |
| `evidence.html`, `sources.html` | Cohorts, methods, limitations and attribution |
| `companion/` | Generic grouped-reward CPU tool; guide is in supporting notes |
| `assets/diagrams/` | Desktop/mobile figures and editable scenes |
| `assets/paper/` | Final manuscript, original paper figure exports and Overleaf collection |
| `assets/assignment.js` | Exact synthetic permutation example |
| `assets/replay-inspector.js` | Recorded full-replay assignment selector |
| `evidence/paper-v2/` | Latest compact inputs, hashes, claim map and verification |
| `evidence/inputs/`, `evidence/derived/` | Original audit inputs and reproduced summaries |
| `tools/` | Build, verification, local preview and release scripts |

## Verify

```sh
python -B tools/verify_evidence.py
python -B tools/check_math.py
python -B tools/verify_revision.py
python -B tools/check_site.py
node tools/qa.cjs
node tools/qa_interactions.cjs
python tools/package_site.py
```

The first command reruns the original saved-record CPU audit, including bootstrap comparisons. It retains that snapshot's historical claim map. `verify_revision.py` checks the current full-replay arithmetic directly against its saved Gram matrix, every permutation draw, conditional energy medians and the actual assignment JavaScript. It writes the current claim map and verification report separately.

Browser QA covers 360, 390, 768 and 1440 pixels; keyboard operation; all recorded selectors; no JavaScript; reduced motion; local files; subpath hosting; and print. It uses installed Chrome on Windows. Elsewhere, install Playwright Chromium or set `CHROME_PATH`. `NODE_PATH_EXE` can supply Node for the math build. Screenshots and reports go to `.preview/`, outside the release.

## Scientific scope

The full replay was completed on all 185 mixed groups in one saved test sample. Rebuilding this site checks saved outputs; it does not run a GPU replay, reproduce the original latent extraction, or replicate training. Prompt tokens were reconstructed, generation-time model provenance is incomplete, and the historical head-gradient lifecycle was defective. These limitations remain visible in the article and evidence page.

The learned squared residual norm is 1.0824 times its exact permutation expectation, inside the sampled learned-shuffle range. Length's ratio is 2.3213, with no sampled length-shuffle distribution. Neither ratio establishes statistical significance or better learning. Corrected matched training remains future work.

## Attribution

The work began in Pritish Saha's bachelor's thesis under Prof. Pawan Goyal at IIT Kharagpur. `citation.bib` cites the blog; the manuscript and its bibliography are separately available. Original code is MIT licensed. Text and original figures are copyright 2026 Pritish Saha; the code license does not relicense other research artifacts. See `LICENSE` and `THIRD_PARTY_NOTICES.md`.

## Reading-page refinement (version 2.1)

Paper and Code are the opening links. Figure downloads are consolidated under a collapsed Figures, data and code section at the end. The CPU guide is part of the supporting notes; companion.html forwards old links there. Playback is reader-initiated, pauses offscreen or in a hidden tab, and respects reduced-motion preferences. The seven scientific figures are unchanged; the replay plots now highlight recorded assignments without sampling new values. All visible research-code links use the public GitHub repository.

The established hosting path is https://pritishsaha92.github.io/predictive-is-not-actionable/. The URL was verified publicly accessible on 28 November 2026. The revision date and canonical citation URL are configured; no original publication date is invented.
