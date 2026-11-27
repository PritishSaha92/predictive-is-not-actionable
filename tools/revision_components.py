"""HTML components for the assignment and replay additions."""
import csv,json

def assignment():
    return '''<div class="calculator" id="assignment-demo" hidden><span class="badge">Illustration · fixed solutions and score gradients</span><h3>Same penalties. Different assignments.</h3><p class="small">Read the two arrangements together. Only the penalties assigned to the failures change; each solution and its score gradient stay in place.</p><div class="assignment-comparison"><section class="assignment-panel" id="assignment-original" aria-label="Original assignment"></section><section class="assignment-panel" id="assignment-alternative" aria-label="Comparison assignment"></section></div><div class="assignment-summary"><p><strong>Unchanged</strong> <span id="assignment-readout"></span></p><p><strong>Changed</strong> Which failure receives the smaller penalty—and its contribution to the residual gradient.</p></div><button type="button" aria-pressed="true">Restore original assignment in the second panel</button><p id="assignment-state" aria-live="polite"></p><details class="assignment-note"><summary>About this example</summary><p class="small">Ideal population standardization, with N = 4. The fixed synthetic score gradients are h₃ = (1, 0) and h₄ = (0, 1). The residual is what remains after projecting the shaped advantages onto binary advantages. It is zero for the correct solutions here. A positive residual does not make a failure's full advantage positive. Only the residual gradient reverses in this example; this is not a claim about every permutation or the full policy gradient.</p></details></div>'''

def replay():
    return '''<div class="inspector" id="replay-inspector" hidden><span class="badge">185 prompt groups · fixed checkpoint</span><h3>Where does each assignment land?</h3><p class="small">Choose a rule or one of the 32 recorded shuffles. The ring marks your selection; the other points stay in place.</p><label for="replay-choice">Assignment<select id="replay-choice"></select></label><p class="replay-legend"><span class="learned-key">Learned</span><span class="length-key">Length</span><span class="shuffle-key">Shuffles</span></p><div class="replay-plots"><div id="replay-scale"></div><div id="replay-reference"></div></div><dl class="metrics replay-metrics" id="replay-values"></dl><p id="replay-state" aria-live="polite"></p></div>'''


def data(root):
    e=root/'evidence/paper-v2'
    rows=[{k:float(v) if k!='draw' else int(v) for k,v in r.items()} for r in csv.DictReader((e/'permutation_draws.csv').open())]
    return '<script type="application/json" id="replay-data">'+json.dumps({'summary':json.loads((e/'replay_summary.json').read_text()),'draws':rows},separators=(',',':')).replace('<','\\u003c')+'</script>'
