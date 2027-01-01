"""Offline static build; equations are rendered with the bundled KaTeX."""
from pathlib import Path
import re,json,html,subprocess,shutil,os
from datetime import date
import revision_components as revision
import markdown
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
CFG=json.loads((ROOT/'site.json').read_text(encoding='utf-8'))
def node():
    p=os.environ.get('NODE_PATH_EXE') or shutil.which('node')
    if not p and Path('C:/Program Files/nodejs/node.exe').exists():p='C:/Program Files/nodejs/node.exe'
    if not p:raise RuntimeError('Node.js is required to rebuild math. The generated site needs no Node.js.')
    return p
def md(source):
    maths=[]
    def stash(m,display):
        i=len(maths);maths.append({'tex':m.group(1),'display':display});return f'MATHRENDERTOKEN{i:04d}'
    source=re.sub(r'\\\[(.*?)\\\]',lambda m:stash(m,True),source,flags=re.S)
    source=re.sub(r'\\\((.*?)\\\)',lambda m:stash(m,False),source,flags=re.S)
    out=markdown.markdown(source,extensions=['tables','fenced_code','attr_list','md_in_html'])
    if maths:
        result=subprocess.run([node(),str(ROOT/'tools/render_math.cjs')],input=json.dumps(maths),text=True,encoding='utf-8',capture_output=True,check=True)
        for i,(m,rendered) in enumerate(zip(maths,json.loads(result.stdout))):
            token=f'MATHRENDERTOKEN{i:04d}'
            if m['display']:out=out.replace('<p>'+token+'</p>','<div class="math-display">'+rendered+'</div>')
            else:out=out.replace(token,rendered)
    return out
def picture(name,alt):
    def dimensions(suffix):
        svg=(ROOT/f'assets/diagrams/{name}{suffix}.svg').read_text(encoding='utf-8')
        return re.search(r'viewBox="([^"]+)"',svg).group(1).split()[-2:]
    w,h=dimensions('');mw,mh=dimensions('-mobile')
    return f'<picture style="--figure-aspect:{w}/{h};--mobile-aspect:{mw}/{mh}"><source media="(max-width:600px)" width="{mw}" height="{mh}" srcset="assets/diagrams/{name}-mobile.svg"><img src="assets/diagrams/{name}.svg" width="{w}" height="{h}" alt="{html.escape(alt)}" loading="lazy"></picture>'
def figure(name,label,caption,alt):
    return f'<figure id="fig-{name}"><span class="figure-label">{label}</span>{picture(name,alt)}<figcaption>{caption}</figcaption></figure>'

def calculator():return '''<div id="calculator" class="calculator" hidden><span class="badge">Four solutions, one prompt</span><h3>What changes after normalization?</h3><p class="small">Try equal penalties first, then unequal ones. The lighter bars show binary rewards; the darker bars show shaping. Follow each row or play the three steps below.</p><div class="preset-row" role="group" aria-label="Example"><button data-preset="equal" aria-pressed="true">Equal distances</button><button data-preset="unequal" aria-pressed="false">Unequal distances</button><button data-preset="above" aria-pressed="false">Above the mean</button><button data-preset="wrong" aria-pressed="false">All wrong</button></div><div class="control-grid"><label for="beta">Penalty strength β <output id="beta-value">1.00</output><input id="beta" type="range" min="0" max="2" step="0.05" value="1"></label><label for="spread">Incorrect-distance spread <output id="spread-value">0.00</output><input id="spread" type="range" min="0" max="2" step="0.05" value="0"></label></div><p id="distance-values" class="small"></p><label class="epsilon-label"><input type="checkbox" id="stabilizer">Use the recorded audit’s ε = 0.0001</label><div class="plot-legend"><span><i class="swatch"></i>Binary</span><span><i class="swatch shaped"></i>Shaped</span><span>✓ correct · × incorrect</span></div><div class="chart-stage"><div class="stage-name">Raw rewards<span>Before centering</span></div><div class="bars" id="raw-rewards"></div></div><div class="chart-stage"><div class="stage-name">Centered rewards<span>Subtract each mean</span></div><div class="bars" id="centered-rewards"></div></div><div class="chart-stage"><div class="stage-name">Advantages<span>Divide by std + ε</span></div><div class="bars" id="advantages"></div></div><dl class="metrics"><div><dt>Advantage cosine</dt><dd id="cosine-value"></dd></div><div><dt>Orthogonal energy</dt><dd id="energy-value"></dd></div><div><dt>Relative change</dt><dd id="change-value"></dd></div></dl><div class="geometry-row"><div id="geometry"></div><p id="state-note" aria-live="polite"></p></div><p class="small">The inset shows two orthogonal components of centered reward, not latent embeddings or policy gradients. Toy β defaults to 1; the recorded audit used 0.1.</p><button id="reset-calculator">Reset example</button></div>'''
def inspector():return '''<div class="inspector" id="inspector" hidden><span class="badge">Recorded re-decode · reconstructed advantages</span><h3>Inspect one of the 185 groups</h3><p>The initial group is nearest the median energy, with ties broken by group ID. Browse by energy or jump to a group where a wrong answer received a positive advantage.</p><label for="group-choice">Prompt group and orthogonal energy<select id="group-choice"></select></label><div class="preset-row"><button id="previous-group">Previous</button><button id="next-group">Next</button><button id="median-group">Median example</button><button id="positive-group">Next positive failure</button></div><p id="group-identity"></p><p id="group-description" aria-live="polite"></p><div class="plot-legend"><span><i class="swatch"></i>Binary (upper)</span><span><i class="swatch shaped"></i>Shaped (lower)</span></div><p class="small">Normalized advantages, on the same −3 to +3 scale for every group. ✓ correct; × incorrect.</p><div id="group-advantages"></div><details class="record-table"><summary>Eight numerical rollout records</summary><div class="table-wrap" tabindex="0" role="region" aria-label="Eight rollout records; scroll horizontally on narrow screens"><table><thead><tr><th>Rollout</th><th>Binary R</th><th>Deployed d</th><th>Shaped r</th><th>Binary A</th><th>Shaped A</th></tr></thead><tbody></tbody></table></div></details><p>β = 0.1 · population std + 0.0001. A zero deployed distance on correct rollouts means no penalty; it is not a claim about their latent proximity. The table contains derived numbers, not completion text.</p></div>'''
def notes(body):
    soup=BeautifulSoup(body,'html.parser')
    for i,note in enumerate(soup.select('aside.sidenote'),1):
        p=note.find_previous_sibling('p')
        if not p:raise ValueError('Sidenote must follow a paragraph')
        row=soup.new_tag('div',attrs={'class':'annotation-row'});p.insert_before(row)
        prose=soup.new_tag('div',attrs={'class':'note-prose'});prose.append(p.extract());row.append(prose)
        marker=soup.new_tag('sup',attrs={'class':'note-marker','id':f'note-ref-{i}'})
        a=soup.new_tag('a',href=f'#note-{i}',attrs={'aria-label':f'Note {i}'});a.string=str(i);marker.append(a);p.append(marker)
        note.extract();note['class']='margin-note';note['id']=f'note-{i}'
        back=soup.new_tag('a',href=f'#note-ref-{i}',attrs={'class':'note-number','aria-label':f'Back to passage {i}'});back.string=f'{i}.';note.insert(0,back);row.append(note)
    for t in soup.find_all('table'):
        if t.parent.get('class')==['table-wrap']:continue
        wrap=soup.new_tag('div',attrs={'class':'table-wrap','tabindex':'0','role':'region','aria-label':'Data table'});t.wrap(wrap)
    return str(soup)
def template(body,title,aux=False):
    headings=BeautifulSoup(body,'html.parser').select('h2[id]')
    toc=''.join(f'<li><a href="#{h["id"]}">{h.get_text()}</a></li>' for h in headings)
    hero=f'<h1>{html.escape(title)}</h1>'
    contents=f'<nav class="contents" aria-label="Article sections"><details><summary>Contents</summary><ol>{toc}</ol></details></nav>'
    if not aux:
        body=body.replace('<h2 id="reward">',contents+'<h2 id="reward">',1)
        contents=''
    canonical=('<link rel="canonical" href="'+html.escape(CFG['canonical_url'])+'"><meta property="og:url" content="'+html.escape(CFG['canonical_url'])+'">') if (CFG.get('publication_date') or CFG.get('public_url_verified')) and not aux else ''
    stamp=CFG.get('updated_date') or CFG.get('publication_date') or CFG['prepared_date']
    date_label=('Updated ' if CFG.get('updated_date') else 'Published ' if CFG.get('publication_date') else 'Prepared ')+date.fromisoformat(stamp).strftime('%d %B %Y').lstrip('0')
    data=''
    if not aux:
        payload=json.loads((ROOT/'evidence/derived/groups.json').read_text())
        data='<script type="application/json" id="group-data">'+json.dumps(payload,allow_nan=False,separators=(',',':')).replace('<','\\u003c')+'</script>'
    if not aux: data+=revision.data(ROOT)
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{html.escape(CFG['description'])}"><meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(CFG['description'])}"><meta name="theme-color" content="#fffff8"><title>{html.escape(title)} · Pritish Saha</title>{canonical}<link rel="icon" href="assets/favicon.svg"><link rel="stylesheet" href="assets/style.css"><link rel="stylesheet" href="assets/interactives.css"><link rel="stylesheet" href="assets/vendor/katex/katex.min.css"><script src="assets/normalization.js" defer></script><script src="assets/group-inspector.js" defer></script><script src="assets/reader.js" defer></script><script src="assets/assignment.js" defer></script><script src="assets/replay-inspector.js" defer></script><script src="assets/walkthrough.js" defer></script></head><body class="{'auxiliary' if aux else ''}" id="top"><a class="skip" href="#article">Skip to article</a><header class="masthead"><a class="brand" href="{CFG['home']}">Pritish Saha</a><nav aria-label="Site navigation"><a href="{'index.html' if aux else 'assets/paper/grpo-reward-shaping.pdf'}">{'Article' if aux else 'Paper'}</a><a href="https://github.com/PritishSaha92/grpo-reward-shaping">Code</a></nav></header><main><div class="hero">{hero}<p class="subtitle">{html.escape(CFG['subtitle']) if not aux else 'Samples, calculations and experimental details.'}</p><p class="byline"><span>Pritish Saha · IIT Kharagpur</span><span>{date_label}</span></p></div>{contents}<div class="layout"><article class="article" id="article">{body}</article></div></main><footer><span>Pritish Saha</span><span><a href="evidence.html">Methods and data</a> · <a href="https://github.com/PritishSaha92/grpo-reward-shaping">Code</a> · <a href="#top">Back to top</a></span></footer>{data}</body></html>'''
def paper_credit():
    return '<div class="paper-credit"><h3>Accompanying paper</h3><p>Pritish Saha and Pawan Goyal. <a href="assets/paper/grpo-reward-shaping.pdf">What Survives Group Normalization? A Credit-Assignment Audit of Reward Shaping in GRPO</a>.</p></div>'

def references():
    source=(ROOT/'sources.md').read_text(encoding='utf-8')
    source=re.sub(r'^# [^\n]+\n','',source,count=1)
    return '<section class="references" id="references"><h2>References</h2>'+md(source)+'</section>'

def citation():
    year=(CFG.get('publication_date') or CFG['prepared_date'])[:4]
    pubdate=CFG.get('publication_date') or CFG.get('public_url_verified')
    citation_title=CFG['title']
    bib='@misc{saha'+year+'predictive,\n  author = {Saha, Pritish},\n  title = {'+citation_title.replace('GRPO','{GRPO}')+'},\n  year = {'+year+'},\n  howpublished = {Technical research note},\n'+('  url = {'+CFG['canonical_url']+'},\n' if pubdate else '')+'  note = {Version '+CFG['version']+('}' if pubdate else '; prepared November 2026}')+'\n}\n'
    (ROOT/'citation.bib').write_text(bib,encoding='utf-8')
    return '<section class="citation" id="cite" aria-labelledby="citation-heading"><h3 id="citation-heading">Cite this article</h3><p class="small">Pritish Saha. <em>'+html.escape(citation_title)+'</em> '+year+'.</p><div class="citation-card"><div class="citation-toolbar"><span>BibTeX</span><button id="copy-citation" aria-label="Copy BibTeX citation">Copy</button></div><pre id="citation-text">'+html.escape(bib)+'</pre></div></section>'

def main():
    source=(ROOT/'article.md').read_text(encoding='utf-8')
    figs={
      'shaping-path':figure('shaping-path','Figure 1 · The deployed rule','Correct solutions provide references; only incorrect solutions in mixed groups receive a direct penalty. Normalization can also change the advantages of unpenalized solutions. Training proportions are reconstructed from the recorded history.','The learned-distance reward path with correct references, incorrect queries, and all-wrong, mixed, and all-correct cases.'),
      'normalization':'<figure id="fig-normalization"><span class="figure-label">Figure 2 · What survives normalization</span><div id="normalization-fallback">'+picture('normalization-static','Equal incorrect penalties leave ideal normalized advantages unchanged; unequal penalties create within-incorrect credit.')+'</div>'+calculator()+'<figcaption>An illustrative calculation, not a training simulation. The default uses population standard deviation and ε = 0. A changed preference between incorrect solutions may help or hurt.</figcaption></figure>',
      'advantage-novelty':figure('advantage-novelty','Figure 4 \u00b7 Recorded advantage geometry','Each curve is the fraction of groups at or below an energy value. First: all 185 mixed groups. Second: the 132 with at least two incorrect completions. Constant-score cases remain included. The axis contains the observed range; energy can reach 100%. Global concatenated energy is a separate statistic.','Learned and length orthogonal-energy distributions across all mixed groups and the structural-opportunity subset.')+inspector(),
      'gradient-path':figure('gradient-path','Figure 7 · Which module learns?','Detached advantages weight the policy loss but do not train the reward head through that path. A separate auxiliary trains the head. The historical lifecycle omitted the trainer-owned heads from normal clearing and clipping.','Forward reward computation, detached advantages, policy gradient, separate head auxiliary, and gradient lifecycle.')}
    figs['interventions']=figure('interventions','Figure 3 · Two ways to increase a penalty','Adapted from the paper: fixed-distance scaling approaches a floor; adding the same shift at fixed spread increases alignment. Orange points mark the same baseline. Analytic illustrations; both vertical axes start at 0.8.','Two exact cosine curves for coefficient scaling and a constant shift.')
    figs['assignment']='<figure id="fig-assignment"><span class="figure-label">Figure 5 · Geometry cannot identify an assignment</span><div id="assignment-fallback">'+picture('assignment-static','Swapping penalties between two failures leaves advantage geometry unchanged and reverses the synthetic residual gradient.')+'</div>'+revision.assignment()+'<figcaption>Fixed four-rollout example. Only the assignment changes; the penalty multiset, class means and variances remain fixed.</figcaption></figure>'
    figs['replay']=figure('replay','Figure 6 · Full-sample gradient replay','First panel: residual scale and alignment with the learned residual. Gray dots are all 32 learned-penalty shuffles; the dashed line is the learned root expected squared norm relative to the binary norm. Second panel: each rule uses its own exact squared-norm expectation. Vertical staggering only separates dots. These plots do not measure task improvement.','Residual-gradient scale and alignment, and observed squared norms relative to exact random-assignment expectations.')+revision.replay()
    replay_plot=figs['replay'].split('</figure>')[0]
    replay_plot=replay_plot.replace('<picture ', '<div id="replay-fallback"><picture ',1).replace('</picture>','</picture></div>'+revision.replay(),1)
    figs['replay']=replay_plot+'</figure>'
    for name,f in figs.items():
        marker='<!-- FIGURE:'+name+' -->'
        assert marker in source,marker
        source=source.replace(marker,f)
    body=notes(md(source))+paper_credit()+citation()+references()
    (ROOT/'index.html').write_text(template(body,CFG['title']),encoding='utf-8')
    text=(ROOT/'evidence.md').read_text(encoding='utf-8');text=re.sub(r'^# [^\n]+\n','',text,count=1)
    (ROOT/'evidence.html').write_text(template(notes(md(text)),'Methods and data',True),encoding='utf-8')
    (ROOT/'sources.html').write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="refresh" content="0;url=index.html#references"><meta name="robots" content="noindex"><title>References</title></head><body><p>The references are now <a href="index.html#references">at the end of the article</a>.</p></body></html>',encoding='utf-8')
    (ROOT/'companion.html').write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="refresh" content="0;url=evidence.html#try-it"><meta name="robots" content="noindex"><title>Code and methods</title></head><body><p>The code guide is now part of the <a href="evidence.html#try-it">supporting notes</a>.</p></body></html>',encoding='utf-8')
    print('Built article with references, methods page, legacy redirects and citation.')
if __name__=='__main__':main()
