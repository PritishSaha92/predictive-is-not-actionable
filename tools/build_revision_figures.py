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
    w=440 if mobile else 880;h=670 if mobile else 400
    d=Drawing('assignment-static'+('-mobile' if mobile else ''),w,h,'Same statistics, different assignment','Two incorrect solutions swap penalties. Advantage geometry stays fixed; a synthetic residual gradient reverses.')
    d.text(20,15,'Keep the solutions. Swap the penalties.',21)
    d.text(20,48,'Illustration · fixed two-dimensional score gradients',14,GRAY)
    for j,(title,pen,adv,vec) in enumerate([('Original assignment','[1, 3]','[-1, -5] / √11','S = (0.151, -0.151)'),('Swap the two failures','[3, 1]','[-5, -1] / √11','S = (-0.151, 0.151)')]):
        x=20 if mobile else 20+j*440;y=90+j*245 if mobile else 90
        d.rect(x,y,400,220);d.text(x+18,y+16,title,20,GREEN)
        d.text(x+18,y+53,'Wrong-solution penalties: '+pen,17)
        d.text(x+18,y+86,'Their advantages: '+adv,17)
        d.text(x+18,y+126,vec,19,BLUE)
        d.text(x+18,y+164,'h₃ = (1, 0), h₄ = (0, 1); N = 4',15,GRAY)
    d.text(20,h-65,'Both: cosine 0.9045 · energy 18.18%',18,GREEN)
    d.text(20,h-35,'Same credit geometry; opposite residual gradients.',16,GRAY)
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
