# Version 2.5 validation

The November 28 final polish synchronizes the revised paper, explains the
research repository's portable CPU comparisons on the methods page, and aligns
the blog citation with its displayed title and subtitle. The paper and blog
retain their separate titles. Scientific values and interactive calculations
are unchanged. The repository documents exact input hashes, numerical output
tolerances and checkpoint access separately.

Updated 28 November 2026. This revision incorporates the final paper and the completed 185-group model-gradient replay. It does not rerun GPU computation or training.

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
- Relative links, legacy redirects, bibliography and math assets passed the local link checker. The article has no figure-download catalogue, raw-data links or BibTeX download link; its copyable citation is collapsed by default.

Browser reports and screenshots live in `.preview/`; they are not needed by the deployed site. Original paper figures and the adapted blog figures are both available.

## Release boundaries

The release uses an explicit file allowlist and verifies every archived file against a SHA256 manifest. Research working folders, environment files, dependency installations, previews, operational logs and planning documents are excluded. The separate scientific archive was tested for ZIP integrity.

The existing public blog and research repository returned HTTP 200 without authentication on 28 November 2026. The canonical URL and revision date are configured. This revised build remains local until the author pushes it; the original publication date is not invented.

## Scientific limits retained

The original task comparison has one training seed and a confounded nearest-expert comparator. The later sample is a fresh generation pass rather than the original evaluation; answer-level diversity differs and the cause is unresolved. The head-gradient lifecycle defect remains disclosed.

The full replay uses reconstructed prompts, fixed completion-mean LoRA score gradients and untempered logits on temperature-0.6 samples. It is not an unbiased on-policy estimate or a reconstruction of historical optimizer updates. No length-permutation distribution or corrected multi-seed learning study is claimed. Geometry and gradient differences do not establish useful credit assignment.

## Version 2.1 presentation checks

Repeated figure download rows and the opening CPU-tool link were removed from the reading flow. All files remain available in one collapsed resources section. Public GitHub links replace anonymous links in reader-facing pages. Guided normalization playback and selectable recorded-gradient plots supplement the existing interactions. The paper and numerical evidence are unchanged.

The version 2.1 focused browser checks passed playback start/pause/resume/completion, interruption by manual controls, offscreen pause and reduced-motion rendering. Every selected point for the 32 recorded draws matches coordinates independently calculated from the saved numbers. Both public URLs were checked without authentication.

## Version 2.4 manuscript synchronization

The paper download is the current sixteen-page manuscript, including the assignment-swap diagram. Its SHA256 is recorded in `assets/paper/manifest.json` and checked by `tools/verify_revision.py`. All nine original paper figure exports are available in the assets; the article retains its seven explanatory figure families and existing interactive assignment example.

The scientific records passed their hash and numerical checks. Browser checks passed at 360, 390, 768 and 1440 pixels, including equations, controls, all 185 selectable groups, print, no-JavaScript, local-file and repository-subpath reading. Playback, reduced motion and all 32 selected replay-point coordinates also passed. The paper copy and updated website remain local until the author pushes them.

## Version 2.5 editorial polish

The opening summary now presents three separate research questions, with questions and answers side-by-side on desktop and stacked on mobile. Two short takeaways follow the normalization and assignment examples. The first explicitly assumes equal penalties and ideal standardization; the second describes the within-incorrect swap. The existing figures, interactions, paper PDF and scientific records are unchanged.

A transcription error in the methods note was corrected: the conditional length-energy upper quartile is 4.62%, matching the saved summary and manuscript, rather than 4.04%. The numerical check now recomputes both quartiles as well as medians for each cohort.

Desktop/mobile browser checks passed at 360, 390, 768 and 1440 pixels, with direct visual inspection of the new overview. Checks also covered all existing controls, no-JavaScript and print reading, local-file and subpath hosting, playback, reduced motion and all 32 selected replay-point coordinates. The release remains prepared for a manual push.
