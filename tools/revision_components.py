"""HTML components for the assignment and replay additions."""
import csv,json

def assignment():
    return '''<div class="calculator" id="assignment-demo" hidden><span class="badge">Illustration · synthetic score gradients</span><h3>Same solutions. A different assignment.</h3><p class="small">The first two solutions are correct. The two failures have fixed score gradients h₃ = (1, 0) and h₄ = (0, 1). Ideal population standardization; batch divisor N = 4.</p><button type="button" aria-pressed="false">Swap penalties between failures</button><div class="assignment-grid"><div><div class="table-wrap"><table><thead><tr><th>Solution</th><th>Penalty</th><th>Advantage</th><th>Residual</th></tr></thead><tbody></tbody></table></div><p id="assignment-readout" class="small"></p></div><div id="assignment-vector"></div></div><p id="assignment-state" aria-live="polite"></p><p class="small">The arrows live in an illustrative parameter space. They are not embeddings, measured gradients or a training simulation. Positive residual credit is relative to the outcome-aligned component; the failure's full advantage can still be negative.</p></div>'''

def replay():
    return '''<div class="inspector" id="replay-inspector" hidden><span class="badge">185 prompt groups · fixed checkpoint</span><h3>Where does each assignment land?</h3><p class="small">Choose a rule or one of the 32 recorded shuffles. The ring marks your selection; the other points stay in place.</p><label for="replay-choice">Assignment<select id="replay-choice"></select></label><p class="replay-legend"><span class="learned-key">Learned</span><span class="length-key">Length</span><span class="shuffle-key">Shuffles</span></p><div class="replay-plots"><div id="replay-scale"></div><div id="replay-reference"></div></div><dl class="metrics replay-metrics" id="replay-values"></dl><p id="replay-state" aria-live="polite"></p></div>'''

def resources():
    figures=[('shaping-path','Where shaping enters'),('normalization-static','The four-solution example'),('interventions','Strength and spread'),('advantage-novelty','Recorded advantage geometry'),('assignment-static','Swapping the penalties'),('replay','Full-sample gradient replay'),('gradient-path','The head’s gradient path')]
    rows=''
    for name,label in figures:
        scene=f' · <a href="assets/diagrams/{name}.excalidraw" download>Excalidraw</a>' if name in ['shaping-path','assignment-static','gradient-path'] else ''
        rows+=f'<tr><th>{label}</th><td><a href="assets/diagrams/{name}.svg">SVG</a> · <a href="assets/diagrams/{name}.pdf">PDF</a>{scene}</td></tr>'
    return '<details class="resources"><summary>Figures, data and code</summary><p>The <a href="https://github.com/PritishSaha92/grpo-reward-shaping">research repository</a> contains the experiment code and evidence. The <a href="evidence.html">supporting notes</a> describe the samples and calculations.</p><div class="table-wrap"><table><thead><tr><th>Figure</th><th>Files</th></tr></thead><tbody>'+rows+'</tbody></table></div><p><a href="assets/paper/blog-figures-overleaf.zip">Overleaf figure collection</a> · <a href="evidence/paper-v2/paper-evidence.zip">Scientific evidence</a> · <a href="evidence/derived/groups.json">Group records</a> · <a href="evidence/paper-v2/permutation_draws.csv">Recorded shuffles</a></p><p><a href="evidence.html#try-it">Try the calculation on your own records</a>.</p></details>'

def data(root):
    e=root/'evidence/paper-v2'
    rows=[{k:float(v) if k!='draw' else int(v) for k,v in r.items()} for r in csv.DictReader((e/'permutation_draws.csv').open())]
    return '<script type="application/json" id="replay-data">'+json.dumps({'summary':json.loads((e/'replay_summary.json').read_text()),'draws':rows},separators=(',',':')).replace('<','\\u003c')+'</script>'
