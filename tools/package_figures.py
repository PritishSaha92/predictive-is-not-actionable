"""Create a self-contained Overleaf figure collection from final vector PDFs."""
from pathlib import Path
import zipfile,hashlib,json
ROOT=Path(__file__).resolve().parents[1]
FIGURES=[
('shaping-path','Correct solutions supply references. Only incorrect solutions in mixed groups receive direct penalties. The lower panels describe recorded training groups of size 16.'),
('normalization-static','Four illustrative completions under ideal population standardization. Equal penalties reproduce binary advantages; unequal penalties distinguish the two failures.'),
('interventions','Exact analytic curves adapted from the paper. Scaling fixed distances approaches a coefficient-independent floor. Shifting penalties at fixed spread increases alignment. Axes start at 0.8.'),
('advantage-novelty','Empirical cumulative energy distributions. Left: all 185 mixed groups. Right: the 132 groups containing at least two incorrect completions. Constant-score cases remain included.'),
('assignment-static','Synthetic score gradients illustrate permutation invariance: fixed solutions swap penalties, preserving advantage geometry while reversing the residual gradient.'),
('replay','Completed 185-group replay. Gray points are all 32 learned-penalty permutations. Each rule uses its own exact squared-norm reference; no length-shuffle distribution was collected.'),
('gradient-path','Detached advantages weight the policy loss. The separate auxiliary trains the distance head. The documented clearing and clipping defect limits interpretation of the original training outcome.')]
def main():
    dest=ROOT/'assets/paper/blog-figures-overleaf.zip'
    tex=r'''\documentclass[11pt]{article}
\usepackage[margin=20mm]{geometry}
\usepackage{graphicx}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage{caption}
\title{Which Wrong Answers Get Rewarded?\\Figure Collection}
\author{Pritish Saha}
\date{Version 2.0}
\begin{document}
\maketitle
Vector figures accompanying the illustrated research note and the paper
\emph{What Survives Group Normalization? A Credit-Assignment Audit of Reward Shaping in GRPO} by Pritish Saha and Pawan Goyal.
These are illustrations or fixed-sample measurements as identified in each caption.
'''
    for name,cap in FIGURES:
        tex+='\n\\clearpage\n\\begin{figure}[ht]\n\\centering\n\\includegraphics[width=\\linewidth,height=.75\\textheight,keepaspectratio]{figures/'+name+'.pdf}\n\\caption{'+cap+'}\n\\end{figure}\n'
    tex+='\\end{document}\n'
    tex=tex.replace('Version 2.0','Version '+json.loads((ROOT/'site.json').read_text(encoding='utf-8'))['version'])
    with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('main.tex',tex)
        z.writestr('README.md','# Figure collection\n\nUpload this ZIP to Overleaf and compile main.tex with pdfLaTeX. All figure PDFs are included; no shell escape, external downloads or custom fonts are required. Editable SVG/Excalidraw and Python sources are in the website release. Figures preserve the scope in their captions; they do not demonstrate task improvement.\n')
        for name,_ in FIGURES:z.write(ROOT/f'assets/diagrams/{name}.pdf',f'figures/{name}.pdf')
    with zipfile.ZipFile(dest) as z:assert z.testzip() is None
    print('Built self-contained seven-figure Overleaf ZIP.')
if __name__=='__main__':main()
