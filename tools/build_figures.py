"""Build original, editable teaching diagrams and measured scientific figures.

Original scene primitives export to SVG, PDF and Excalidraw. This follows the
local Muse article's scene/export approach, with new layouts and implementation.
No screenshot or external artwork is used. Run from any working directory.
"""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path
import html
import json
import math
import random
import shutil

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/diagrams'
OUT.mkdir(parents=True, exist_ok=True)
PAPER = '#fffff8'
INK = '#26352e'
GREEN = '#24634f'
BLUE = '#316b86'
ORANGE = '#a65c25'
RED = '#a83d32'
GRAY = '#657168'
LINE = '#ccd3c8'
WASH = '#f0f4ed'
LILAC = '#f3eff6'
FONT = font_manager.findfont('DejaVu Sans')
pdfmetrics.registerFont(TTFont('BlogSans', FONT))


class Drawing:
    """Tiny deterministic renderer: one scene, three vector export formats."""
    def __init__(self, name, width, height, title, description):
        self.name, self.w, self.h = name, width, height
        self.title, self.description = title, description
        self.svg, self.elements, self.ops = [], [], []
        self.rng = random.Random(name)

    def element(self, kind, x, y, w, h, **kwargs):
        n = len(self.elements) + 1
        item = dict(id=f'{self.name}-{n}', type=kind, x=x, y=y, width=w,
                    height=h, angle=0, strokeColor=INK, backgroundColor='transparent',
                    fillStyle='solid', strokeWidth=1.6, strokeStyle='solid',
                    roughness=0.6, opacity=100, groupIds=[], frameId=None,
                    roundness=None, seed=n*8917, version=1, versionNonce=n*3923,
                    isDeleted=False, boundElements=None, updated=0,
                    link=None, locked=False)
        item.update(kwargs)
        self.elements.append(item)

    def rect(self, x, y, w, h, stroke=LINE, fill=PAPER, radius=8):
        self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>')
        self.ops.append(('rect', x,y,w,h,stroke,fill,radius))
        self.element('rectangle', x,y,w,h,strokeColor=stroke,backgroundColor=fill,roundness={'type':3} if radius else None)

    def text(self, x, y, value, size=22, color=INK, anchor='start'):
        lines = value.split('\n')
        widths = [pdfmetrics.stringWidth(t,'BlogSans',size) for t in lines]
        w = max(widths) if widths else 0
        left = x-w/2 if anchor=='middle' else x-w if anchor=='end' else x
        self.svg.append(f'<text x="{x}" y="{y+size}" fill="{color}" font-family="DejaVu Sans,Arial,sans-serif" font-size="{size}" text-anchor="{anchor}">' + ''.join(f'<tspan x="{x}" dy="{0 if i==0 else size*1.35}">{html.escape(t)}</tspan>' for i,t in enumerate(lines)) + '</text>')
        self.ops.append(('text',x,y,value,size,color,anchor))
        self.element('text',left,y,w,len(lines)*size*1.35,text=value,originalText=value,
                     fontSize=size,fontFamily=2,textAlign={'start':'left','middle':'center','end':'right'}[anchor],
                     verticalAlign='top',containerId=None,autoResize=True,lineHeight=1.35,strokeColor=color)

    def line(self, x1,y1,x2,y2,color=INK,dashed=False,arrow=False,width=1.8):
        self.svg.append(f'<path d="M{x1} {y1} L{x2} {y2}" fill="none" stroke="{color}" stroke-width="{width}"' + (' stroke-dasharray="6 5"' if dashed else '') + (f' marker-end="url(#a-{color[1:]})"' if arrow else '') + '/>')
        self.ops.append(('line',x1,y1,x2,y2,color,dashed,arrow,width))
        self.element('arrow' if arrow else 'line',x1,y1,abs(x2-x1),abs(y2-y1),
                     points=[[0,0],[x2-x1,y2-y1]],startBinding=None,endBinding=None,
                     startArrowhead=None,endArrowhead='arrow' if arrow else None,
                     elbowed=False,strokeColor=color,strokeStyle='dashed' if dashed else 'solid')

    def box(self,x,y,w,h,value,color=GREEN,size=22,fill=WASH):
        self.rect(x,y,w,h,color,fill)
        self.text(x+w/2,y+(h-size*1.35*len(value.split('\n')))/2-1,value,size,anchor='middle')

    def save(self, excalidraw=True):
        defs=''
        for c in [INK,GREEN,BLUE,ORANGE,RED,GRAY,LINE]:
            defs+=f'<marker id="a-{c[1:]}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M1 1 L8 5 L1 9" fill="none" stroke="{c}" stroke-width="1.6"/></marker>'
        svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" role="img" aria-labelledby="title desc"><title id="title">{html.escape(self.title)}</title><desc id="desc">{html.escape(self.description)}</desc><defs>{defs}</defs><rect width="{self.w}" height="{self.h}" fill="{PAPER}"/>'+''.join(self.svg)+'</svg>'
        (OUT/f'{self.name}.svg').write_text(svg,encoding='utf-8')
        if excalidraw:
            obj=dict(type='excalidraw',version=2,source='https://excalidraw.com',elements=self.elements,
                     appState=dict(viewBackgroundColor=PAPER,gridSize=None),files={})
            (OUT/f'{self.name}.excalidraw').write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        c=canvas.Canvas(str(OUT/f'{self.name}.pdf'),pagesize=(self.w,self.h))
        c.setTitle(self.title); c.setAuthor('Pritish Saha'); c.setFillColor(HexColor(PAPER)); c.rect(0,0,self.w,self.h,fill=1,stroke=0)
        for op in self.ops:
            if op[0]=='rect':
                _,x,y,w,h,stroke,fill,r=op
                c.setStrokeColor(HexColor(stroke)); c.setFillColor(HexColor(fill)); c.setLineWidth(1.6); c.setDash()
                c.roundRect(x,self.h-y-h,w,h,r,stroke=1,fill=1)
            elif op[0]=='text':
                _,x,y,value,size,color,anchor=op
                c.setFillColor(HexColor(color)); c.setFont('BlogSans',size)
                for i,t in enumerate(value.split('\n')):
                    f=c.drawCentredString if anchor=='middle' else c.drawRightString if anchor=='end' else c.drawString
                    f(x,self.h-y-size-i*size*1.35,t)
            else:
                _,x1,y1,x2,y2,color,dashed,arrow,width=op
                c.setStrokeColor(HexColor(color)); c.setLineWidth(width); c.setDash([6,5] if dashed else [])
                c.line(x1,self.h-y1,x2,self.h-y2)
                if arrow:
                    a=math.atan2(y2-y1,x2-x1); l=9; c.setDash()
                    for d in [-.5,.5]:
                        xx=x2-l*math.cos(a+d); yy=y2-l*math.sin(a+d)
                        c.line(xx,self.h-yy,x2,self.h-y2)
        c.showPage(); c.save()


def shaping(mobile=False):
    name='shaping-path'+('-mobile' if mobile else '')
    desc='Illustrative four-rollout group. Correct rollouts supply references; incorrect rollouts receive distance penalties. All-wrong and all-correct groups are skipped. Training counts are reconstructed from 2,000 groups of 16.'
    if mobile:
        d=Drawing(name,460,1000,'Where the shaping signal enters',desc)
        d.text(20,12,'A reference is required',25)
        d.text(20,48,'Illustrative group · four rollouts',18,GRAY)
        d.box(20,88,420,62,'y₁ correct   y₂ correct\ny₃ incorrect   y₄ incorrect',BLUE,21,PAPER)
        d.line(230,152,230,177,arrow=True)
        d.box(20,183,420,52,'Verifier: R = [1, 1, 0, 0]',BLUE,21,PAPER)
        d.text(230,244,'The same solutions supply features',18,GRAY,'middle')
        d.box(20,279,420,68,'Frozen VAE features\nLearned projection + metric',GREEN,21)
        d.line(230,350,230,376,arrow=True)
        d.box(20,383,420,72,'References: y₁, y₂\nQueries: y₃, y₄ → nearest reference',GREEN,20)
        d.line(230,458,230,482,arrow=True)
        d.box(20,490,420,78,'Penalty q = [0, 0, d₃, d₄]\nr′ = R − βq → normalize → policy loss',ORANGE,20,PAPER)
        d.text(20,586,'Only incorrect rewards are penalized.\nEvery advantage in the group can change.',19,GRAY)
        cases=[('All wrong','No correct reference → no shaping','163 / 2,000 groups · 8.15%',GRAY),
               ('Mixed','Correct references, incorrect queries','1,570 / 2,000 groups · 78.50%',GREEN),
               ('All correct','No incorrect query → no shaping','267 / 2,000 groups · 13.35%',GRAY)]
        for i,(head,msg,count,c) in enumerate(cases):
            y=660+i*95; d.rect(20,y,420,83,c,PAPER); d.text(35,y+5,head,21,c); d.text(35,y+33,msg,17); d.text(35,y+57,count,16,GRAY)
        d.text(20,957,'Counts: reconstructed training history, k = 16.',17,GRAY)
    else:
        d=Drawing(name,1000,655,'Where the shaping signal enters',desc)
        d.text(25,12,'A reference is required before a distance can become a reward',27)
        d.text(25,53,'Illustrative group · four rollouts, not the training group size',20,GRAY)
        d.rect(25,145,195,180,BLUE,PAPER); d.text(122,155,'Solutions',22,BLUE,'middle')
        for i,(label,c) in enumerate([('y₁  correct',GREEN),('y₂  correct',GREEN),('y₃  incorrect',ORANGE),('y₄  incorrect',ORANGE)]):
            d.text(47,190+i*29,label,21,c)
        d.box(270,86,230,46,'Verifier: R = [1,1,0,0]',BLUE,18,PAPER)
        d.line(120,144,120,110,BLUE); d.line(120,110,264,110,BLUE,arrow=True)
        d.line(503,110,645,110,BLUE);d.line(645,110,645,139,BLUE,arrow=True)
        d.rect(270,145,230,180,GREEN,WASH);d.text(385,160,'Feature route',22,GREEN,'middle')
        d.text(385,205,'Frozen VAE',23,anchor='middle');d.line(385,240,385,258,GREEN,arrow=True)
        d.text(385,270,'Learned projection\n+ metric',20,anchor='middle')
        d.rect(545,145,200,180,GREEN,PAPER); d.text(645,157,'References',22,GREEN,'middle');d.text(645,190,'y₁, y₂',24,anchor='middle')
        d.line(563,228,727,228,LINE);d.text(645,238,'Queries: y₃, y₄',20,ORANGE,'middle');d.text(645,278,'nearest reference',18,GRAY,'middle')
        d.rect(790,145,185,180,ORANGE,PAPER);d.text(882,159,'Shaped reward',21,ORANGE,'middle');d.text(882,201,'r′ = R − βq',24,anchor='middle');d.text(882,245,'q = [0,0,d₃,d₄]',18,anchor='middle');d.text(882,284,'normalize → loss',18,GRAY,'middle')
        for a,b in [(223,265),(503,540),(748,785)]:d.line(a,243,b,243,arrow=True)
        d.text(25,350,'Correct rewards stay at 1. Their normalized advantages can still change.',22)
        d.line(25,397,975,397,LINE)
        cases=[('All wrong','No correct reference.\nShaping inactive.','163 / 2,000 · 8.15%',GRAY),('Mixed','Correct references.\nIncorrect queries penalized.','1,570 / 2,000 · 78.50%',GREEN),('All correct','No incorrect query.\nShaping inactive.','267 / 2,000 · 13.35%',GRAY)]
        for i,(head,msg,count,c) in enumerate(cases):
            x=25+i*325;d.rect(x,425,300,150,c,PAPER);d.text(x+18,438,head,24,c);d.text(x+18,479,msg,19);d.text(x+18,542,count,18,GRAY)
        d.text(25,602,'Training history: 2,000 groups of 16 · composition reconstructed post hoc',20,GRAY)
    d.save()


def gradient(mobile=False):
    name='gradient-path'+('-mobile' if mobile else '')
    desc='Solid arrows carry values, dashed arrows carry gradients. Detached advantages weight policy log probabilities but block the reward-to-head backward route. A separate auxiliary trains the head. The historical head gradients were omitted from normal clearing and clipping.'
    if mobile:
        d=Drawing(name,460,1040,'A live gradient is not a verified update',desc)
        d.text(20,10,'Two different learning paths',25)
        d.text(20,51,'Schematic · not a recorded backward pass',17,GRAY)
        d.rect(20,92,420,264,LINE,PAPER)
        d.text(38,105,'Policy path',23,GREEN)
        d.box(38,157,169,67,'log πθ(y)',GREEN,23)
        d.box(250,157,170,67,'Policy loss',GREEN,22)
        d.line(210,190,245,190,arrow=True)
        d.line(330,153,330,139,GREEN,True);d.line(330,139,122,139,GREEN,True);d.line(122,139,122,153,GREEN,True,True)
        d.text(38,245,'Reward → normalize → detach A′',20,RED)
        d.line(350,246,350,229,GRAY,arrow=True)
        d.line(325,226,325,238,RED,True)
        d.line(316,240,334,240,RED,width=3)
        d.text(38,287,'A′ weights the policy gradient.\nNo reward-head gradient crosses detach.',18)
        d.rect(20,385,420,320,LINE,PAPER)
        d.text(38,398,'Head path',23,ORANGE)
        d.box(38,446,382,62,'Frozen VAE · detached latents',BLUE,20,PAPER)
        d.line(230,510,230,529,arrow=True)
        d.box(38,535,175,64,'Learned head',ORANGE,20,PAPER)
        d.box(249,535,171,64,'Auxiliary loss',ORANGE,19,PAPER)
        d.line(216,567,244,567,arrow=True)
        d.line(335,602,335,630,ORANGE,True);d.line(335,630,125,630,ORANGE,True);d.line(125,630,125,604,ORANGE,True,True)
        d.text(38,653,'Head also supplies the reward above.\nAuxiliary gradients train the head only.',18)
        d.text(20,731,'An update needs the whole lifecycle',22)
        for i,(word,c) in enumerate([('Clear',RED),('Backward',GREEN),('Clip',RED),('Step',GREEN)]):
            x=20+i*108;d.box(x,778,96,48,word,c,17,PAPER)
            if i<3:d.line(x+97,802,x+106,802,arrow=True)
        d.text(20,847,'Historical head parameters were omitted\nfrom normal gradient clearing and clipping.\nGradients could carry over across steps.',19,RED)
        d.line(20,955,70,955,GRAY,arrow=True);d.text(80,941,'forward values',17,GRAY)
        d.line(250,955,300,955,GREEN,True,True);d.text(310,941,'gradients',17,GREEN)
        d.text(20,993,'Frozen features do not learn in either path.',17,GRAY)
    else:
        d=Drawing(name,1000,690,'A live gradient is not a verified update',desc)
        d.text(25,10,'A live gradient is not a verified update',28)
        d.text(25,52,'Forward values; dashed gradients',19,GRAY)
        d.box(25,120,200,76,'Policy\nlog πθ(y)',GREEN,23)
        d.box(760,120,215,76,'Policy loss',GREEN,24)
        d.line(229,155,753,155,GRAY,arrow=True);d.text(490,119,'log probabilities',19,GRAY,'middle')
        d.line(865,117,865,94,GREEN,True);d.line(865,94,125,94,GREEN,True);d.line(125,94,125,115,GREEN,True,True)
        d.text(490,65,'policy gradient',18,GREEN,'middle')
        d.box(25,270,205,82,'Frozen VAE\nlatents detached',BLUE,21,PAPER)
        d.box(280,270,205,82,'Learned\nprojection + metric',ORANGE,20,PAPER)
        d.box(535,270,190,82,'Shaped reward\nnormalize',GRAY,20,PAPER)
        d.box(775,270,200,82,'Detached A′',RED,23,PAPER)
        for a,b in [(233,275),(488,530),(728,770)]:d.line(a,312,b,312,GRAY,arrow=True)
        d.line(895,267,895,204,GRAY,arrow=True)
        d.text(510,209,'Detached advantages block\nhead training through reward.',18,RED)
        d.line(865,201,865,228,RED,True);d.line(852,231,878,231,RED,width=3)
        d.box(280,404,205,62,'Head auxiliary',ORANGE,22,PAPER)
        d.line(350,356,350,398,GRAY,arrow=True)
        d.line(424,400,424,358,ORANGE,True,True)
        d.text(510,405,'Separate loss trains the head.\nIt does not train the frozen encoder.',20,ORANGE)
        d.line(25,503,975,503,LINE)
        d.text(25,520,'The intended update lifecycle',23)
        for i,(word,c) in enumerate([('Clear',RED),('Backward',GREEN),('Clip',RED),('Step',GREEN)]):
            x=25+i*244;d.box(x,564,215,54,word,c,21,PAPER)
            if i<3:d.line(x+219,591,x+238,591,GRAY,arrow=True)
        d.text(25,640,'Historical heads were omitted from normal clearing and clipping; gradients could accumulate.',19,RED)
    d.save()


def normalization(mobile=False):
    name='normalization-static'+('-mobile' if mobile else '')
    w,h=(460,1000) if mobile else (1000,600)
    d=Drawing(name,w,h,'Changed rewards, unchanged normalized credit', 'Illustrative calculation. Four rollouts, population standard deviation, epsilon zero. Equal incorrect penalties leave advantages identical; unequal penalties introduce a within-incorrect preference.')
    d.text(20,10,'Follow the same four rollouts',25 if mobile else 28)
    d.text(20,52,'Illustrative · β = 1 · population std · ε = 0',17 if mobile else 20,GRAY)
    # The independent hand-derived vectors are used for the static comparison.
    cases=[('Equal incorrect penalties',[1.,1.,-2.,-2.]),('Unequal incorrect penalties',[1.,1.,-1.,-3.])]
    for ci,(label,reward) in enumerate(cases):
        x=20 if mobile else 20+ci*500; y=98+ci*380 if mobile else 100
        pw=420 if mobile else 460; d.rect(x,y,pw,355,LINE,PAPER);d.text(x+18,y+12,label,22,GREEN if ci==0 else ORANGE)
        col=[x+156+j*(pw-170)/4 for j in range(4)]
        for j,xx in enumerate(col):d.text(xx,y+56,f'y{j+1}',19,GRAY,'middle')
        centered=np.array(reward)-np.mean(reward);adv=centered/np.std(reward)
        rows=[('Binary R',[1,1,0,0]),('Shaped r′',reward),('Centered',centered),('Advantage',adv)]
        for ri,(rlabel,values) in enumerate(rows):
            yy=y+90+ri*47; d.text(x+18,yy,rlabel,18,GRAY if ri<3 else GREEN)
            for xx,v in zip(col,values):
                txt=f'{v:.2f}' if ri==3 else f'{v:g}'
                d.text(xx,yy,txt,19,INK,'middle')
        cos=float(np.dot([1,1,-1,-1],adv)/(2*np.linalg.norm(adv)))
        d.line(x+16,y+280,x+pw-16,y+280,LINE)
        d.text(x+18,y+295,f'Cosine {cos:.3f}  ·  energy {(1-cos*cos)*100:.2f}%',19,GREEN if ci==0 else ORANGE)
        d.text(x+18,y+324,'Same credit.' if ci==0 else 'A preference among incorrect solutions.',17,GRAY)
    yy=882 if mobile else 493
    d.text(20,yy,'Binary advantages: [1, 1, −1, −1]',20)
    endnote='All wrong: the gate is off.\nTask-reward advantages are zero.\nCosine is undefined.' if mobile else 'All wrong: the deployed gate is off.\nTask-reward advantages are zero; cosine is undefined.'
    d.text(20,yy+43,endnote,18 if mobile else 21,GRAY)
    d.save(excalidraw=False)


def measured(mobile=False):
    name='advantage-novelty'+('-mobile' if mobile else '')
    candidates=[ROOT/'evidence/inputs/geometry_records.json', ROOT.parent/'LaViDA/eval_results/oracle_phase3_seed0_n8/g7_coverage_advantage_records.json']
    path=next((p for p in candidates if p.exists()),None)
    if path is None:raise FileNotFoundError('Missing derived geometry records; cannot draw measured ECDF.')
    payload=json.loads(path.read_text(encoding='utf-8')); groups=defaultdict(list)
    for row in payload['records']:groups[row['group_id']].append(row)
    energies=[];all_a=[];all_b=[];ids=[]
    for gid,rows in sorted(groups.items()):
        rows=sorted(rows,key=lambda r:r['sample_idx']);r=np.array([float(x['correct']) for x in rows]);q=np.array([float(x['deployed_distance']) for x in rows]);rr=r-.1*q
        a=(r-r.mean())/(r.std()+1e-4);b=(rr-rr.mean())/(rr.std()+1e-4)
        all_a.extend(a);all_b.extend(b)
        if 0<r.sum()<len(r):
            c=float(np.dot(a,b)/(np.linalg.norm(a)*np.linalg.norm(b)))
            energies.append(max(0.,1-c*c)*100); ids.append(gid)
    assert len(groups)==500 and len(energies)==185
    e=np.sort(energies); yy=np.arange(1,len(e)+1)/len(e)*100;med=float(np.median(e))
    a=np.array(all_a);b=np.array(all_b);cos=float(np.dot(a,b)/(np.linalg.norm(a)*np.linalg.norm(b)));eng=(1-cos*cos)*100;delta=np.linalg.norm(b-a)/np.linalg.norm(a)*100
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':15 if mobile else 14,'axes.edgecolor':LINE,'axes.labelcolor':INK,'text.color':INK,'xtick.color':GRAY,'ytick.color':GRAY,'svg.fonttype':'none','pdf.fonttype':42})
    fig=plt.figure(figsize=(5.1,7.8) if mobile else (10.5,6.4),facecolor=PAPER)
    if mobile: ax=fig.add_axes([.17,.43,.78,.40],facecolor=PAPER)
    else: ax=fig.add_axes([.10,.29,.56,.51],facecolor=PAPER)
    # Show every observed group, while using the space to reveal the low-energy
    # part of the distribution. The caption states the displayed/theoretical range.
    assert e[-1] < 40
    ax.step(np.r_[0,e,40],np.r_[0,yy,100],where='post',color=GREEN,lw=2.4)
    median_share=np.searchsorted(e,med,side='right')/len(e)*100
    ax.axhline(50,color=LINE,lw=1)
    ax.plot([med,med],[0,median_share],color=ORANGE,lw=1,ls='--',alpha=.75)
    ax.plot([med],[median_share],'o',color=ORANGE,ms=7,zorder=4)
    ax.annotate(f'Median {med:.2f}%',xy=(med,median_share),xytext=(10,31),textcoords='data',color=ORANGE,fontsize=14,arrowprops={'arrowstyle':'-','color':ORANGE,'lw':1})
    ax.set_xlim(0,40);ax.set_ylim(0,103);ax.set_xticks([0,10,20,30,40]);ax.set_yticks([0,25,50,75,100]);ax.set_xlabel('Per-group orthogonal energy (%)',labelpad=10,fontsize=14);ax.set_ylabel('Groups at or below x (%)',labelpad=8,fontsize=14)
    ax.spines[['top','right']].set_visible(False);ax.grid(axis='y',color=LINE,alpha=.5,lw=.7)
    fig.text(.045 if mobile else .04,.95,'Advantage novelty across prompt groups',fontsize=16 if mobile else 20,color=INK)
    fig.text(.045 if mobile else .04,.90,'Post-hoc re-decode · 185 mixed groups',fontsize=12 if mobile else 13,color=GRAY)
    if mobile:
        fig.text(.06,.25,'Concatenated vector (a different aggregate)',fontsize=12,color=GRAY)
        fig.text(.06,.20,f'{eng:.2f}% orthogonal energy',fontsize=17,color=GREEN)
        fig.text(.06,.155,f'{cos:.3f} cosine · {delta:.1f}% relative change',fontsize=14)
        fig.text(.06,.043,'500 groups: 47 all-wrong and 268 all-correct\nexcluded from the per-group distribution.\nβ = 0.1; population standard deviation + 10⁻⁴.',fontsize=11.5,color=GRAY,linespacing=1.6)
    else:
        fig.text(.71,.73,'CONCATENATED VECTOR',fontsize=11,color=GRAY)
        fig.text(.71,.64,f'{eng:.2f}%',fontsize=31,color=GREEN)
        fig.text(.71,.58,'orthogonal energy',fontsize=13)
        fig.text(.71,.48,f'{cos:.3f} cosine',fontsize=16)
        fig.text(.71,.40,f'{delta:.1f}% relative change',fontsize=14)
        fig.text(.71,.30,'Not an average group value.\nNot a training-time estimate.',fontsize=11,color=GRAY,linespacing=1.6)
        fig.text(.10,.11,'500 groups total. The 47 all-wrong and 268 all-correct groups have undefined\nper-group cosine and are excluded here. β = 0.1; population standard deviation + 10⁻⁴.',fontsize=12,color=GRAY,linespacing=1.6)
    fig.savefig(OUT/f'{name}.svg',facecolor=PAPER,metadata={'Title':'Per-group orthogonal advantage energy','Description':'Empirical cumulative distribution calculated from the saved 185 mixed-group records; global concatenated statistics displayed separately.'})
    # External SVGs cannot inherit the article's local fonts. Keep text editable
    # while supplying a real sans-serif fallback on systems without DejaVu.
    svg_path=OUT/f'{name}.svg'
    svg_path.write_text(svg_path.read_text(encoding='utf-8').replace("'DejaVu Sans'", "'DejaVu Sans', Arial, sans-serif"),encoding='utf-8')
    fig.savefig(OUT/f'{name}.pdf',facecolor=PAPER,metadata={'Title':'Per-group orthogonal advantage energy','Author':'Pritish Saha'})
    plt.close(fig)
    # Export plotted data to keep the figure independently inspectable.
    if not mobile:
        (OUT/'advantage-novelty-data.json').write_text(json.dumps({'source':'evidence/inputs/geometry_records.json','beta':.1,'epsilon':1e-4,'ddof':0,'n_all_groups':500,'n_eligible_groups':185,'median_percent':med,'global_cosine':cos,'global_energy_percent':eng,'relative_change_percent':float(delta),'groups':[{'group_id':gid,'orthogonal_energy_percent':val} for gid,val in zip(ids,energies)]},indent=2)+'\n',encoding='utf-8')


def main():
    font_notice=Path(matplotlib.get_data_path())/'fonts/ttf/LICENSE_DEJAVU'
    shutil.copyfile(font_notice,OUT/'LICENSE_DEJAVU.txt')
    for mobile in [False,True]:
        shaping(mobile);normalization(mobile);gradient(mobile);measured(mobile)
    from build_revision_figures import main as revision_figures
    revision_figures()
    print('Built seven figure families, desktop/mobile SVG+PDF; three editable Excalidraw diagrams.')


if __name__=='__main__':main()
