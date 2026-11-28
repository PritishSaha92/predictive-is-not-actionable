# Validation

Presentation checked 29 November 2026. The opening now leads with the experiment, followed by the contents list. The title is more compact, and the closing section groups acknowledgments, an open copyable citation, and references. Short notes remain beside their passages on wide screens and below them on smaller screens.

Browser and local-link checks were rerun for this revision. The paper, numerical evidence, figure assets and interactive calculations are unchanged; the scientific checks below describe the previously verified evidence.

## Scientific checks

- The bundled final manuscript is copied byte-for-byte; its SHA256 is recorded in `assets/paper/manifest.json`.
- Original saved-record CPU analysis was rerun: geometry, diagnostic AUROC, coverage, training windows, decode comparison, 20,000-draw prompt bootstrap and paired comparisons.
- Version 2 inputs are hash-checked against `evidence/paper-v2/manifest.json`.
- Gradient cosine, norm ratio and relative differences were independently reconstructed from the saved aggregate Gram matrix for learned, constant and length rules.
- All 32 shuffled assignments were checked against that matrix, including residual cosine, squared norm and the equality of full-gradient and residual-gradient difference vectors.
- Learned and length squared-norm ratios use their respective exact expectations.
- Both conditional energy medians were recomputed from the per-group ledger. All 185 mixed groups and the 132-group opportunity subset are accounted for.
- The pooled geometry identities were checked under both normalization conventions.
- The permutation-reference identity was checked by exhaustive small-example enumeration.
- The actual assignment JavaScript was checked against independent matrix arithmetic. The two states preserve geometry and reverse the synthetic residual gradient.
- The existing calculator passed 48 numerical cases, SVG-coordinate checks and zero-norm cases.

Current outputs: `evidence/paper-v2/verification.json` and `claims.json`. The original `evidence/verification_report.md` remains explicitly scoped to its earlier snapshot; it does not replace the current replay record.

## Rendering and interaction

- Article with an inline reference list and an optional methods page. The old sources and companion URLs redirect to their new destinations.
- Seven numbered main figures, each with desktop/mobile SVG and PDF exports. Three conceptual diagrams also have editable Excalidraw scenes.
- Browser checks at 360, 390, 768 and 1440 pixels: no document overflow, missing images, failed requests, runtime errors or unresolved math.
- Calculator presets, stabilizer, sliders and keyboard controls checked.
- Every recorded mixed group can be inspected; all 185 plotted groups match their embedded numerical records.
- Assignment swap checked with mouse and keyboard. Both assignments are visible together by default, with stacked panels on phones. Solution identities and score gradients stay fixed while the penalty labels move; invariant statistics remain fixed.
- Replay selector checked for learned, length and all 32 stored permutations.
- No-JavaScript, reduced-motion, print, local-file and repository-subpath reading checked.
- Original and added conceptual/empirical figures were visually inspected in desktop and mobile screenshots. Scientific plots remain quantitative rather than hand-drawn.
- The self-contained Overleaf figure ZIP compiled with pdfLaTeX to eight pages, without missing files or overfull-box warnings. All pages were rendered and inspected.
- Relative links, legacy redirects, bibliography and math assets passed the local link checker. The article has no figure-download catalogue, raw-data links or BibTeX download link; its BibTeX citation is visible with a copy button.

Browser reports and screenshots live in `.preview/`; they are not needed by the deployed site. Original paper figures and the adapted blog figures are both available.

## Release boundaries

The release uses an explicit file allowlist and verifies every archived file against a SHA256 manifest. Research working folders, environment files, dependency installations, previews, operational logs and planning documents are excluded. The separate scientific archive was tested for ZIP integrity.

The existing public blog and research repository returned HTTP 200 without authentication on 28 November 2026. The canonical URL and revision date are configured. This revised build remains local until the author pushes it; the original publication date is not invented.

## Scientific limits retained

The original task comparison has one training seed and a confounded nearest-expert comparator. The later sample is a fresh generation pass rather than the original evaluation; answer-level diversity differs and the cause is unresolved. The head-gradient lifecycle defect remains disclosed.

The full replay uses reconstructed prompts, fixed completion-mean LoRA score gradients and untempered logits on temperature-0.6 samples. It is not an unbiased on-policy estimate or a reconstruction of historical optimizer updates. No length-permutation distribution or corrected multi-seed learning study is claimed. Geometry and gradient differences do not establish useful credit assignment.
