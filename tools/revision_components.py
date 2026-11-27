"""HTML components for the assignment and replay additions."""
import csv,json

def assignment():
    return '''<div class="calculator" id="assignment-demo" hidden><span class="badge">Illustration · synthetic score gradients</span><h3>Same solutions. A different assignment.</h3><p class="small">The first two solutions are correct. The two failures have fixed score gradients h₃ = (1, 0) and h₄ = (0, 1). Ideal population standardization; batch divisor N = 4.</p><button type="button" aria-pressed="false">Swap penalties between failures</button><div class="assignment-grid"><div><div class="table-wrap"><table><thead><tr><th>Solution</th><th>Penalty</th><th>Advantage</th><th>Residual</th></tr></thead><tbody></tbody></table></div><p id="assignment-readout" class="small"></p></div><div id="assignment-vector"></div></div><p id="assignment-state" aria-live="polite"></p><p class="small">The arrows live in an illustrative parameter space. They are not embeddings, measured gradients or a training simulation. Positive residual credit is relative to the outcome-aligned component; the failure's full advantage can still be negative.</p></div>'''

def replay():
    return '''<div class="inspector" id="replay-inspector" hidden><span class="badge">Measured · 185 groups · fixed checkpoint</span><h3>Inspect the assignments</h3><label for="replay-choice">Observed rule or recorded draw<select id="replay-choice"></select></label><dl class="metrics replay-metrics" id="replay-values"></dl><p id="replay-state" aria-live="polite"></p><p class="small">These are recorded values. Selecting an entry neither launches a model nor draws a new permutation. All comparisons use the same 1,480 completion gradients.</p><a href="evidence/paper-v2/permutation_draws.csv" download>Download the 32 draws</a></div>'''

def data(root):
    e=root/'evidence/paper-v2'
    rows=[{k:float(v) if k!='draw' else int(v) for k,v in r.items()} for r in csv.DictReader((e/'permutation_draws.csv').open())]
    return '<script type="application/json" id="replay-data">'+json.dumps({'summary':json.loads((e/'replay_summary.json').read_text()),'draws':rows},separators=(',',':')).replace('<','\\u003c')+'</script>'
