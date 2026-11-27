"""Version 2 figures, derived only from the portable publication snapshot."""
from pathlib import Path
import csv,json,math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from build_figures import Drawing, PAPER, GREEN, BLUE, GRAY, ORANGE

ROOT=Path(__file__).resolve().parents[1]
E=ROOT/'evidence/paper-v2'; OUT=ROOT/'assets/diagrams'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'svg.fonttype':'none','pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#26352e','text.color':'#26352e','axes.edgecolor':'#aab6aa','axes.facecolor':PAPER,'figure.facecolor':PAPER,'savefig.facecolor':PAPER})

def save(fig,name,mobile):
    name+= '-mobile' if mobile else ''
    fig.savefig(OUT/(name+'.svg'),bbox_inches='tight')
    svg=OUT/(name+'.svg')
    svg.write_text(svg.read_text(encoding='utf-8').replace("'DejaVu Sans'","'DejaVu Sans', Arial, sans-serif"),encoding='utf-8')
    fig.savefig(OUT/(name+'.pdf'),bbox_inches='tight',metadata={'Author':'Pritish Saha','Title':name})
    plt.close(fig)

def interventions(mobile):
    fig,axs=plt.subplots(2 if mobile else 1,1 if mobile else 2,figsize=(4.5,6.4) if mobile else (9,3.5),layout='constrained')
    b=np.linspace(0,12,300);shift=np.linspace(0,12,300)
    for ax,xx,yy,title,label in zip(np.ravel(axs),[b,shift],[np.sqrt(.5/(.5+(b/(1+2*b))**2)),np.sqrt(.5/(.5+(1/(3+shift))**2))],['Scale fixed distances','Shift at fixed spread'],[r'Coefficient $\beta$: penalties $[\beta,3\beta]$',r'Added shift $a$: penalties $[1+a,3+a]$']):
        ax.plot(xx,yy,c=GREEN,lw=2.4);ax.set(ylim=(.8,1.015),xlim=(0,12),ylabel='Advantage cosine',xlabel=label,title=title);ax.grid(alpha=.15)
    np.ravel(axs)[0].axhline(math.sqrt(2/3),c=GRAY,ls='--',lw=1)
    np.ravel(axs)[0].text(4,.825,'Coefficient-independent floor',fontsize=9)
    np.ravel(axs)[0].scatter([1],[3/math.sqrt(11)],color=ORANGE,zorder=3)
    np.ravel(axs)[1].scatter([0],[3/math.sqrt(11)],color=ORANGE,zorder=3)
    save(fig,'interventions',mobile)

def distributions(mobile):
    rows=[r for r in csv.DictReader((E/'per_group.csv').open()) if r['normalization']=='std']
    fig,axs=plt.subplots(2 if mobile else 1,1 if mobile else 2,figsize=(4.5,6.5) if mobile else (9,3.6),layout='constrained')
    for ax,group,title in zip(np.ravel(axs),[rows,[r for r in rows if r['opportunity']=='True']],['All 185 mixed groups','132 groups with at least two failures']):
        for key,label,col in [('learned_energy','Learned',GREEN),('length_energy','Length',BLUE)]:
            x=np.sort([100*float(r[key]) for r in group]);y=np.arange(1,len(x)+1)/len(x)
            ax.step(np.r_[0,x],np.r_[0,y],where='post',color=col,lw=2,label=f'{label}: median {np.median(x):.2f}%')
        ax.set(xlim=(0,50),ylim=(0,1.02),xlabel='Per-group orthogonal energy (%)',ylabel='Fraction of groups',title=title)
        ax.grid(alpha=.15);ax.legend(loc='lower right',fontsize=9,frameon=False)
    save(fig,'advantage-novelty',mobile)

def assignment(mobile):
    w=460 if mobile else 920;h=1390 if mobile else 790
    d=Drawing('assignment-static'+('-mobile' if mobile else ''),w,h,'Same penalties. Different assignments.','The same four solutions retain their positions. Penalties 1 and 3 swap between the failures, preserving advantage geometry while reversing the synthetic residual gradient.')
    d.text(20,8 if mobile else 12,'Same penalties.\nDifferent assignments.' if mobile else 'Same penalties. Different assignments.',23)
    d.text(20,73 if mobile else 48,'Illustration · fixed solutions and score gradients',16,GRAY)
    for j,title in enumerate(['Original assignment','Penalties swapped']):
        x=20 if mobile else 20+j*460;y=110+j*580 if mobile else 90
        d.rect(x,y,420,560);d.text(x+18,y+12,title,22,GREEN)
        for i in range(4):
            cx=x+16+(i%2)*202;cy=y+55+(i//2)*100
            d.rect(cx,cy,186,84 if i<2 else 152,fill='#f0f4ed' if i<2 else '#fbf0e8' if i==2 else '#edf3fa')
            d.text(cx+12,cy+8,f'y{i+1}  '+('correct' if i<2 else 'incorrect'),18)
            if i<2:d.text(cx+12,cy+38,'Advantage 0.905\nResidual 0',15,GRAY)
            else:
                penalty=([1,3] if j==0 else [3,1])[i-2]
                adv=(1 if penalty==1 else 5)/math.sqrt(11)
                res=(2 if penalty==1 else -2)/math.sqrt(11)
                d.text(cx+12,cy+43,f'Penalty  {penalty}',21,ORANGE)
                d.text(cx+12,cy+82,f'Advantage  {-adv:.3f}\nResidual  {res:+.3f}',16)
                d.line(cx+93,cy+154,cx+93,cy+176,color=GRAY,arrow=True)
                d.text(cx+93,cy+183,'h₃ = (1, 0) →' if i==2 else 'h₄ = (0, 1) ↑',16,BLUE,'middle')
        d.text(x+210,y+375,'Weight the fixed directions, then add',16,GRAY,'middle')
        ox=x+210;oy=y+455;sign=1 if j==0 else -1
        d.line(ox-90,oy,ox+90,oy,color='#ccd3c8');d.line(ox,oy-58,ox,oy+58,color='#ccd3c8')
        d.text(ox+88,oy+4,'θ₁',13,GRAY);d.text(ox+8,oy-60,'θ₂',13,GRAY)
        d.line(ox,oy,ox+sign*43,oy+sign*43,color=GREEN,arrow=True,width=3)
        d.text(ox,y+527,f'S = ({sign*.1507557:.3f}, {-sign*.1507557:.3f})',18,GREEN,'middle')
    bottom=1280 if mobile else 680
    d.text(20,bottom,'Unchanged',19,GREEN)
    d.text(20,bottom+28,'Cosine 0.9045 · energy 18.18% · change 43.70%',16)
    d.text(20,bottom+59,'Changed: which failure receives credit.',17)
    d.text(20,bottom+87,'Opposite residual gradients in this toy example; N = 4.',14,GRAY)
    d.save()

def replay(mobile):
    s=json.loads((E/'replay_summary.json').read_text());rows=list(csv.DictReader((E/'permutation_draws.csv').open()))
    baseline=s['primary']['learned']['reference_norm'];ref=s['exact_reference']['learned'];le=s['exact_reference']['length']
    fig,axs=plt.subplots(2 if mobile else 1,1 if mobile else 2,figsize=(4.5,7.2) if mobile else (9,4),layout='constrained');a,b=np.ravel(axs)
    a.scatter([float(r['residual_cosine']) for r in rows],[100*float(r['residual_norm'])/baseline for r in rows],c='#96a398',s=25,label='32 learned-penalty shuffles')
    a.scatter([1],[100*ref['residual_norm_over_binary_norm']],c=GREEN,s=65,label='Learned',marker='D')
    a.scatter([s['residual_cross_rule']['cosine']],[100*le['residual_norm_over_binary_norm']],c=BLUE,s=65,label='Length',marker='s')
    a.axhline(100*ref['root_expected_squared_norm']/baseline,c=GRAY,ls='--',lw=1)
    a.set(xlim=(-.3,1.13),ylim=(14,25),xlabel='Residual cosine with learned',ylabel='Residual norm / binary norm (%)',title='Scale and direction')
    a.legend(fontsize=8,loc='upper center',frameon=False)
    ratios=[float(r['residual_squared_norm'])/ref['exact_expected_squared_norm'] for r in rows]
    b.scatter(ratios,[(i%5-2)*.045 for i in range(32)],s=22,c='#96a398')
    b.scatter([ref['observed_over_expected_squared_norm']],[.38],c=GREEN,s=65,marker='D')
    b.scatter([le['observed_over_expected_squared_norm']],[-.45],c=BLUE,s=65,marker='s')
    b.axvline(1,c=GRAY,ls='--',lw=1);b.set(xlim=(.65,2.6),ylim=(-.9,.85),yticks=[],xlabel='Squared norm / own expectation',title='Exact random-assignment reference')
    b.text(.7,.6,'Learned + its 32 shuffles',fontsize=10);b.text(.7,-.75,'Length: no sampled shuffles',fontsize=10)
    save(fig,'replay',mobile)

def main():
    for mobile in (False,True):interventions(mobile);distributions(mobile);assignment(mobile);replay(mobile)
    print('Built v2 curves, conditional distributions, editable assignment diagram, and full-replay plots.')
if __name__=='__main__':main()
