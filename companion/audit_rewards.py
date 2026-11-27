"""CPU audit of grouped binary/shaped rewards or recorded advantages.

Input JSON: {metadata: {epsilon, ddof, normalization: 'group'}, records: [...]}
Each record has group_id, sample_idx, R and shaped_reward. Alternatively provide
binary_advantage and shaped_advantage on every row (then shaped_reward optional).
score_available is optional: availability is unknown if it was not logged.
"""
from __future__ import annotations
import argparse, json, math
from collections import defaultdict
from pathlib import Path
import numpy as np

TOL=1e-10

def finite(value,name):
    if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value):
        raise ValueError(f'{name} must be a finite number')
    return float(value)

def normalize(values,epsilon,ddof):
    x=np.asarray(values,dtype=float)
    c=x-x.mean()
    if len(x)<=ddof: raise ValueError('group size must exceed ddof')
    std=x.std(ddof=ddof)
    return c/(std+epsilon) if std+epsilon else np.zeros_like(x)

def metrics(a,b):
    a=np.asarray(a,dtype=float); b=np.asarray(b,dtype=float)
    an=float(np.linalg.norm(a)); bn=float(np.linalg.norm(b))
    cosine=float(np.clip(np.dot(a,b)/(an*bn),-1,1)) if an and bn else None
    return {'cosine':cosine,'energy':max(0.,1-cosine*cosine) if cosine is not None else None,
            'relative':float(np.linalg.norm(b-a))/an if an else None,'norm':bn/an if an else None}

def audit(payload):
    rows=payload.get('records'); meta=payload.get('metadata',{})
    if not isinstance(rows,list) or not rows: raise ValueError('records must be a nonempty list')
    grouped=defaultdict(list); seen=set()
    modes=set()
    for r in rows:
        gid=r.get('group_id'); idx=r.get('sample_idx')
        if not isinstance(gid,str) or not gid or isinstance(idx,bool) or not isinstance(idx,int) or idx<0: raise ValueError('invalid group_id or sample_idx')
        if (gid,idx) in seen:raise ValueError('duplicate group/sample ID')
        seen.add((gid,idx))
        if type(r.get('R')) not in (bool,int,float) or r['R'] not in (0,1):raise ValueError('R must be binary')
        has_a='binary_advantage' in r and 'shaped_advantage' in r
        if ('binary_advantage' in r)!=('shaped_advantage' in r):raise ValueError('supply both advantage fields')
        modes.add('logged' if has_a else 'reconstructed')
        if not has_a and 'shaped_reward' not in r:raise ValueError('shaped_reward missing')
        for field in ['shaped_reward','binary_advantage','shaped_advantage']:
            if field in r:finite(r[field],field)
        if 'score_available' in r and type(r['score_available']) is not bool:raise ValueError('score_available must be a bool when supplied')
        grouped[gid].append(r)
    if len(modes)!=1:raise ValueError('cannot mix logged and reconstructed advantages')
    mode=modes.pop()
    if mode=='reconstructed':
        if meta.get('normalization')!='group':raise ValueError('explicit normalization=group required; other schemes need logged advantages')
        epsilon=finite(meta.get('epsilon'),'epsilon'); ddof=meta.get('ddof')
        if epsilon<0 or type(ddof) is not int or ddof not in (0,1):raise ValueError('epsilon>=0 and ddof 0 or 1 required')
    result=[]; flat_a=[]; flat_b=[]; changes=0; known_changes=0; available=0; known_available=0
    kinds={'all_wrong':0,'mixed':0,'all_correct':0}; sign_changes=0
    pair_counts={'incorrect_ties':0,'incorrect_ties_broken':0,'correct_ties':0,'correct_ties_broken':0,'strict_cross_outcome_pairs':0,'strict_cross_outcome_reversals':0}
    for gid,group in sorted(grouped.items()):
        group=sorted(group,key=lambda r:r['sample_idx'])
        if [r['sample_idx'] for r in group]!=list(range(len(group))):raise ValueError('sample indices must be contiguous from zero')
        R=np.array([float(r['R']) for r in group]); n=int(R.sum())
        kind='all_wrong' if n==0 else ('all_correct' if n==len(group) else 'mixed');kinds[kind]+=1
        if mode=='logged':a=np.array([r['binary_advantage'] for r in group]);b=np.array([r['shaped_advantage'] for r in group])
        else:a=normalize(R,epsilon,ddof);b=normalize([r['shaped_reward'] for r in group],epsilon,ddof)
        for r in group:
            if 'shaped_reward' in r:
                known_changes+=1;changes+=abs(r['shaped_reward']-r['R'])>TOL
            if 'score_available' in r:
                known_available+=1;available+=r['score_available']
        sign_changes+=int(np.count_nonzero(np.sign(np.where(abs(a)<TOL,0,a))!=np.sign(np.where(abs(b)<TOL,0,b))))
        if all('shaped_reward' in r for r in group):
            for i in range(len(group)):
                for j in range(i+1,len(group)):
                    x,y=group[i],group[j]
                    if x['R']==y['R']:
                        label='correct' if x['R'] else 'incorrect'
                        pair_counts[label+'_ties']+=1
                        pair_counts[label+'_ties_broken']+=abs(x['shaped_reward']-y['shaped_reward'])>TOL
                    else:
                        pair_counts['strict_cross_outcome_pairs']+=1
                        pair_counts['strict_cross_outcome_reversals']+=(x['R']-y['R'])*(x['shaped_reward']-y['shaped_reward'])<-TOL
        result.append({'group_id':gid,'n_rollouts':len(group),'n_correct':n,'group_type':kind,**metrics(a,b)})
        flat_a.extend(a);flat_b.extend(b)
    return {'metadata':{'input_mode':mode,'normalization':meta,'scope':'reward/advantage audit only; no model-gradient inference'},
            'counts':{'groups':len(result),'rollouts':len(rows),'group_types':kinds,'defined_group_cosines':sum(r['cosine'] is not None for r in result),'undefined_group_cosines':sum(r['cosine'] is None for r in result)},
            'coverage':{'direct_reward_change_count':int(changes),'reward_observation_count':known_changes,'direct_reward_change_fraction':changes/known_changes if known_changes else None,'score_available_count':available,'availability_observation_count':known_available,'score_available_fraction':available/known_available if known_available else None,'note':'Unlogged availability remains unknown; direct change is not score availability.'},
            'global':metrics(flat_a,flat_b),'advantage_sign_changes':sign_changes,'ordering':{k:int(v) for k,v in pair_counts.items()},'groups':result}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    out=audit(json.loads(a.input.read_text(encoding='utf-8')))
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(out,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({'counts':out['counts'],'global':out['global'],'output':str(a.output)},indent=2))

if __name__=='__main__':main()
