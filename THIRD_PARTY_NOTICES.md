# Attribution and bundled notices

## Original material

The article, explanatory diagrams, calculator, and group inspector were made for this note. The page's warm background, typography, margin notes, and source/export approach build on Pritish Saha's Muse serving notebook. External blogs informed presentation choices; their figures, prose, and interaction code are not copied into this release. Those references are credited in `sources.html`.

The MIT license in `LICENSE` applies to original site, build, and companion code. Article text and original diagrams are copyright 2026 Pritish Saha. Historical research artifacts, numerical records, and estimator snapshots are provided with source paths, hashes, and scope in `evidence/input_hashes.json`; the site code license does not replace any rights or attribution belonging to their original authors or sources. The research is credited to LaViDA at IIT Kharagpur under Prof. Pawan Goyal.

## Runtime/build assets distributed with the site

| Component | Version/source | Notice |
|---|---|---|
| KaTeX | 0.16.22; local distribution | MIT, `assets/vendor/katex/LICENSE` |
| KaTeX mathematical fonts | Included with that distribution | Covered by its distributed notices |
| Lora | Existing local Muse font assets | SIL Open Font License, `assets/fonts/lora-OFL.txt` |
| DM Sans | Existing local Muse font assets | SIL Open Font License, `assets/fonts/dmsans-OFL.txt` |
| Kalam | Preserved Muse drawing font assets | SIL Open Font License, `assets/fonts/kalam-OFL.txt` |
| DejaVu Sans | Matplotlib's bundled font used in vector figures | `assets/diagrams/LICENSE_DEJAVU.txt`; embedded in figure PDFs |

The live page uses Lora and DM Sans. Diagrams use DejaVu Sans/Arial fallbacks in SVG and embedded DejaVu in PDF. No Google Fonts or other font CDN is contacted while reading.

Python build dependencies are pinned in `requirements.txt`; Node development dependencies are pinned in `package-lock.json`. Installed dependency trees are not included in the public ZIP. Their upstream licenses remain applicable when installed. Neither a dependency nor a presentation reference endorses this research.
