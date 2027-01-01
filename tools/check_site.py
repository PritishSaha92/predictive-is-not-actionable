"""Validate the generated static pages and every local asset/link they use."""
from pathlib import Path
from urllib.parse import urlsplit, unquote
import json, re
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]

def check(root=ROOT):
    root = root.resolve()
    checked = 0
    def target(source, url):
        nonlocal checked
        parts = urlsplit(url)
        if parts.scheme in ('http','https','mailto','data') or not url: return
        assert not parts.scheme and not parts.netloc, (source, url)
        dest = (source.parent / unquote(parts.path)).resolve() if parts.path else source
        assert dest.is_relative_to(root) and dest.exists(), (str(source), url, 'missing/outside root')
        if dest.is_dir(): dest = dest / 'index.html'
        if parts.fragment and dest.suffix == '.html':
            parsed = BeautifulSoup(dest.read_text(encoding='utf-8'), 'html.parser')
            assert parsed.find(id=unquote(parts.fragment)), (dest.name, parts.fragment)
        checked += 1

    for name in ['index','evidence']:
        source = root / (name+'.html')
        content = source.read_text(encoding='utf-8')
        assert '\u00e2\u20ac' not in content and '\ufffd' not in content and 'MATHRENDERTOKEN' not in content and '<!-- FIGURE:' not in content
        soup = BeautifulSoup(content, 'html.parser')
        assert soup.html['lang']=='en' and len(soup.select('h1'))==1
        ids = [x['id'] for x in soup.select('[id]')]
        assert len(ids)==len(set(ids)), (name, 'duplicate IDs')
        assert soup.select_one('meta[name="viewport"]')
        for tag in soup.find_all(True):
            for attr in ['href','src']:
                if tag.has_attr(attr): target(source, tag[attr])
            if tag.has_attr('srcset'):
                for item in tag['srcset'].split(','): target(source, item.strip().split()[0])
        if name=='index':
            assert [h['id'] for h in soup.select('article > h2')]==['reward','normalization','audit','assignment','replay','result','learning','next']
            assert soup.select_one('#positive-group') and soup.select_one('[data-preset="above"]')
            assert '79.58%' not in content.split('id="group-data"')[0]
            assert len(soup.select('article > figure'))==7
            assert not soup.select('.figure-downloads')
            assert not soup.select('a[href="companion.html"]')
            assert 'anonymous.4open.science' not in content
            assert not soup.select_one('.resources')
            assert soup.select_one('#references')
            paper_credit = soup.select_one('.paper-credit')
            assert paper_credit and 'Pritish Saha and Pawan Goyal' in paper_credit.get_text()
            assert paper_credit.select_one('a[href="assets/paper/grpo-reward-shaping.pdf"]')
            assert 'Saha and Goyal (2026)' in soup.select_one('#references').get_text()
            assert not soup.select('a[href="sources.html"], a[href="citation.bib"], a[href="article.md"]')
            assert 'Visual and editorial references' not in content and 'Reusable figures' not in content
            assert soup.select_one('#cite .citation-card #citation-text')
            assert soup.select_one('#copy-citation')
            assert len(soup.select('.opening > p')) == 3
            assert not soup.select('.research-overview, .hero .eyebrow, .hero h1 br')
            assert [f.get_text().split(' ')[1] for f in soup.select('figure > .figure-label')]==[str(i) for i in range(1,8)]
            assert len(soup.select('.katex'))>12 and not soup.select('.katex-error')
            assert len(soup.select('aside.margin-note'))==3
            assert soup.select_one('.readout-box table') and soup.select_one('#citation-text')
            for f in soup.select('figure'):
                assert f.select_one('figcaption') and not f.select('h2')
            data=json.loads(soup.select_one('#group-data').string)
            assert len(data['groups'])==500
            cfg=json.loads((root/'site.json').read_text(encoding='utf-8'))
            canon=soup.select_one('link[rel="canonical"]')
            if cfg.get('publication_date') or cfg.get('public_url_verified'):
                assert canon and canon['href']==cfg['canonical_url']
                assert cfg['canonical_url'] in (root/'citation.bib').read_text(encoding='utf-8')
            else:
                assert not canon
        for script in soup.select('script[src]'):
            assert not urlsplit(script['src']).scheme, 'Unexpected runtime external script'
    assert 'index.html#references' in (root/'sources.html').read_text(encoding='utf-8')
    assert 'evidence.html#try-it' in (root/'companion.html').read_text(encoding='utf-8')
    for css in (root/'assets').rglob('*.css'):
        for ref in re.findall(r'url\([\s\'"]*([^\)\'"\s]+)',css.read_text(encoding='utf-8')):
            target(css,ref)
    print(f'Site check PASS: article and methods page, legacy redirects, seven figures, local math, metadata, {checked} links/assets.')
    return checked

if __name__=='__main__':
    check()
