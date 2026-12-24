"""Recompute the bundled CPU evidence. No network, models, or GPU required."""
from pathlib import Path
import argparse, contextlib, csv, hashlib, importlib.util, io, json, math, statistics, sys
from collections import Counter
import numpy as np

ROOT=Path(__file__).resolve().parents[1]; E=ROOT/'evidence'

def load(path):return json.loads(path.read_text(encoding='utf-8'))
def clean(x):
    if isinstance(x,float) and not math.isfinite(x):return None
    if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [clean(v) for v in x]
    if isinstance(x,np.generic):return clean(x.item())
    return x
def save(path,value):path.write_text(json.dumps(clean(value),ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def module(path):
    spec=importlib.util.spec_from_file_location(path.stem,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def compare(a,b,label='root',tol=1e-10):
    if isinstance(a,dict):
        for k,v in a.items():
            if k not in b:raise AssertionError(f'{label}.{k} missing')
            compare(v,b[k],f'{label}.{k}',tol)
    elif isinstance(a,list):
        assert len(a)==len(b),label
        for i,(x,y) in enumerate(zip(a,b)):compare(x,y,f'{label}[{i}]',tol)
    elif isinstance(a,(int,float)) and not isinstance(a,bool):
        if math.isnan(a):assert b is None or math.isnan(b),label
        else:assert abs(a-b)<=tol*max(1,abs(a)),f'{label}: {a} != {b}'
    else:assert a==b,f'{label}: {a} != {b}'

def fixture_tests(audit):
    assert np.allclose(audit.normalize([1,1,0,0],0,0),[1,1,-1,-1])
    a=audit.normalize([1,1,0,0],0,0);b=audit.normalize([1,1,-2,-2],0,0)
    assert audit.metrics(a,b)=={'cosine':1.,'energy':0.,'relative':0.,'norm':1.}
    b=audit.normalize([1,1,-1,-3],0,0);m=audit.metrics(a,b)
    assert abs(m['cosine']-3/math.sqrt(11))<1e-12 and abs(m['energy']-2/11)<1e-12
    rng=np.random.default_rng(7)
    for k in range(3,18):
        for n in range(1,k):
            R=np.r_[np.ones(n),np.zeros(k-n)];d=rng.uniform(0,6,k);d[R==1]=0
            beta=float(rng.uniform(0,2));p=R.mean();d0=d[R==0].mean();u=(1-R)*(d-d0);s=1+beta*d0
            assert abs(np.dot(R-p,u))<1e-10
            analytic=s*s*p*(1-p)/(s*s*p*(1-p)+beta*beta*np.mean(u*u))
            for eps in (0,1e-4):
                measured=audit.metrics(audit.normalize(R,eps,0),audit.normalize(R-beta*d,eps,0))['cosine']**2
                assert abs(analytic-measured)<1e-10
    assert audit.metrics([0,0],[0,0])=={'cosine':None,'energy':None,'relative':None,'norm':None}
    for bad in [
        {'metadata':{},'records':[{'group_id':'x','sample_idx':0,'R':1,'shaped_reward':1}]},
        {'metadata':{'normalization':'group','epsilon':0,'ddof':0},'records':[{'group_id':'x','sample_idx':0,'R':1,'shaped_reward':float('nan')}]},
        {'metadata':{'normalization':'group','epsilon':0,'ddof':0},'records':[{'group_id':'x','sample_idx':0,'R':1,'shaped_reward':1}]*2},
    ]:
        try:audit.audit(bad)
        except ValueError:pass
        else:raise AssertionError('malformed fixture accepted')

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--bootstrap-resamples',type=int,default=20000);args=parser.parse_args()
    if args.bootstrap_resamples!=20000:raise ValueError('Publication verification locks 20,000 bootstrap draws.')
    (E/'derived').mkdir(exist_ok=True,parents=True)
    for item in load(E/'input_hashes.json')['files']:
        p=ROOT/item['packaged'];assert sha(p)==item['packaged_sha256'],f'Hash mismatch: {p}'
    geometry=module(E/'estimators/analyze_coverage_advantage_novelty.py')
    payload,groups=geometry.load_groups(E/'inputs/geometry_records.json')
    assert len(groups)==500 and all(len(g)==8 for g in groups)
    assert all(type(r['correct']) is bool for r in payload['records'])
    print('Recomputing geometry and 20,000 prompt-bootstrap draws...',flush=True)
    cov=geometry.compute_core_metrics(groups,.1)
    cov['bootstrap']=geometry.bootstrap_intervals(groups,.1,resamples=20000,seed=0)
    original=load(E/'recorded/original_advantage_analysis.json')
    for key in ['coverage','advantage','novelty','advantage_sign','diagnostic_geometry','ordering','bootstrap']:
        compare(original[key],cov[key],key)
    cov['provenance']={'records':'evidence/inputs/geometry_records.json','records_sha256':sha(E/'inputs/geometry_records.json'),'estimator':'evidence/estimators/analyze_coverage_advantage_novelty.py','normalization':'per-prompt population std plus 1e-4','beta':.1,'post_hoc':True,'status':'recomputed_from_saved_records','policy_gradient':'not part of this CPU recomputation'}
    save(E/'derived/coverage_advantage.json',cov)
    training=module(E/'estimators/analyze_g7_training_coverage.py');old=sys.argv
    sys.argv=['training','--history',str(E/'inputs/training_history.csv'),'--output',str(E/'derived/training_coverage.json'),'--group-size','16','--beta','0.1']
    try:
        with contextlib.redirect_stdout(io.StringIO()):training.main()
    finally:sys.argv=old
    tr=load(E/'derived/training_coverage.json');expected=load(E/'recorded/original_training_analysis.json')
    for k in ['coverage','aligned_gap','trainability','first_100','last_100']:compare(expected[k],tr[k],k)
    with (E/'inputs/training_history.csv').open(encoding='utf-8-sig',newline='') as f:history=list(csv.DictReader(f))
    assert [int(r['training_step']) for r in history]==list(range(1,2001))
    tr['provenance']['history']='evidence/inputs/training_history.csv';tr['provenance']['status']='recomputed_from_group_level_history';save(E/'derived/training_coverage.json',tr)
    paired=module(E/'estimators/analyze_math500_n8.py');runs={}
    for name in ['A_2000','D_OracleAug','G7','G7_redecode']:
        run=paired.load_run(E/'inputs'/f'{name}.json');runs[name]=run
        assert run['n_problems']==500 and run['samples_per_problem']==8
        for r in run['payload']['per_problem']:
            assert len(r['samples'])==8 and sum(x['correct'] for x in r['samples'])==r['n_correct']
            assert (r['n_correct']>0)==r['any_correct']
    print('Recomputing two 20,000-draw paired comparisons...',flush=True)
    comparisons={}
    for right in ['G7','D_OracleAug']:
        lm,rm,lc,rc=paired.align_runs(runs['A_2000'],runs[right])
        comparisons[right+'_minus_A_2000']={'mean_correctness':paired.paired_bootstrap(lm,rm,20000,0),'pass_at_8':{'delta':sum(rc)/500-sum(lc)/500,**paired.exact_mcnemar(lc,rc)}}
    assert round(100*comparisons['G7_minus_A_2000']['mean_correctness']['delta'],2)==-1.03
    compare(comparisons['G7_minus_A_2000']['mean_correctness'],{'delta':-.01025,'ci_low':-.0435,'ci_high':.023,'p_two_sided':.5513},'G7 paired',tol=1e-10)
    compare(comparisons['D_OracleAug_minus_A_2000']['mean_correctness'],{'delta':.047,'ci_low':.0125,'ci_high':.08125,'p_two_sided':.0069},'D paired',tol=1e-10)
    result={'status':'recomputed_from_slimmed_saved_evaluations','bootstrap':{'resamples':20000,'seed':0,'unit':'prompt','generator':'Python random.Random; historical estimator retained','warning':'not training-seed uncertainty'},'runs':{name:{k:run[k] for k in ['n_problems','samples_per_problem','mean_correctness','problem_se','pass_at_8']} for name,run in runs.items()},'comparisons':comparisons}
    save(E/'derived/paired_results.json',result)
    def decode_summary(run):
        rows=run['payload']['per_problem'];counts=Counter(r['n_correct'] for r in rows)
        uniques=Counter(len(set(s['prediction'] for s in r['samples'])) for r in rows)
        return {'n_prompts':500,'mean_correctness':run['mean_correctness'],'empirical_pass_at_8':run['pass_at_8'],'n_correct_distribution':{str(i):counts[i] for i in range(9)},'groups':{'all_wrong':counts[0],'mixed':500-counts[0]-counts[8],'all_correct':counts[8]},'one_unique_parsed_prediction':uniques[1]}
    locked=decode_summary(runs['G7']);red=decode_summary(runs['G7_redecode'])
    assert locked['groups']=={'all_wrong':127,'mixed':10,'all_correct':363}
    assert red['groups']=={'all_wrong':47,'mixed':185,'all_correct':268}
    assert locked['one_unique_parsed_prediction']==484 and red['one_unique_parsed_prediction']==274
    left={r['unique_id']:r for r in runs['G7']['payload']['per_problem']};right={r['unique_id']:r for r in runs['G7_redecode']['payload']['per_problem']}
    assert set(left)==set(right)
    transitions={'fail_to_pass':sum(not left[k]['any_correct'] and right[k]['any_correct'] for k in left),'pass_to_fail':sum(left[k]['any_correct'] and not right[k]['any_correct'] for k in left)}
    assert transitions=={'fail_to_pass':81,'pass_to_fail':1}
    save(E/'derived/decode_discrepancy.json',{'status':'recomputed_from_slimmed_saved_evaluations','locked':locked,'redecode':red,'paired_pass_transitions':transitions,'scope':'Correctness counts and exact parsed predictions only. Locked completions/token IDs are absent; decoder-version causation is not established.'})
    audit=module(ROOT/'companion/audit_rewards.py');fixture_tests(audit)
    ui=[];generic=[]
    for group in groups:
        R=np.asarray([float(r['correct']) for r in group]);d=np.asarray([r['deployed_distance'] for r in group],dtype=float)
        n=int(R.sum());kind='all_wrong' if n==0 else ('all_correct' if n==8 else 'mixed')
        assert np.all(np.isfinite(d)) and np.all(d>=0)
        assert all((not r['correct'] and kind=='mixed') or d[i]==0 for i,r in enumerate(group))
        rp=R-.1*d;a=audit.normalize(R,1e-4,0);b=audit.normalize(rp,1e-4,0)
        entry={'group_id':group[0]['group_id'],'n_correct':n,'group_type':kind,'samples':[],**audit.metrics(a,b)}
        for i,r in enumerate(group):
            entry['samples'].append({'sample_idx':i,'R':int(R[i]),'d':float(d[i]),'diagnostic_distance':r.get('diagnostic_distance'),'r_shaped':float(rp[i]),'A':float(a[i]),'A_shaped':float(b[i])})
            generic.append({'group_id':group[0]['group_id'],'sample_idx':i,'R':int(R[i]),'shaped_reward':float(rp[i]),'score_available':kind=='mixed' and not bool(R[i])})
        ui.append(entry)
    eligible=[r for r in ui if r['energy'] is not None];assert len(eligible)==185
    median=statistics.median(r['energy'] for r in eligible)
    default=min(eligible,key=lambda r:(abs(r['energy']-median),r['group_id']))['group_id']
    save(E/'derived/groups.json',{'metadata':{'beta':.1,'epsilon':1e-4,'ddof':0,'cohort':'post-hoc final-checkpoint re-decode','total_groups':500,'eligible_groups':185,'default_group_id':default,'default_selection':'closest to median per-group orthogonal energy; tie-break lexical group ID','median_energy':median},'groups':ui})
    generic_payload={'metadata':{'normalization':'group','epsilon':1e-4,'ddof':0,'cohort':'post-hoc re-decode; score_available denotes deployed G7 incorrect-in-mixed eligibility, not diagnostic scoring'},'records':generic}
    companion_result=audit.audit(generic_payload)
    compare(companion_result['global'],{'cosine':cov['advantage']['cosine_shaped_vs_binary_all_rollouts'],'energy':cov['advantage']['novel_advantage_energy_fraction_all_rollouts'],'relative':cov['advantage']['relative_delta_norm_all_rollouts'],'norm':cov['advantage']['norm_ratio_shaped_to_binary_all_rollouts']},'independent companion')
    save(E/'derived/companion_input.json',generic_payload);save(E/'derived/companion_results.json',companion_result)
    sample={'metadata':{'normalization':'group','epsilon':0,'ddof':0},'records':[{'group_id':gid,'sample_idx':i,'R':R,'shaped_reward':v} for gid,vals in [('equal',[1,1,-2,-2]),('unequal',[1,1,-1,-3]),('all_wrong',[0,0,0,0])] for i,(R,v) in enumerate(zip([1,1,0,0] if gid!='all_wrong' else [0,0,0,0],vals))]}
    save(ROOT/'companion/sample_records.json',sample)
    replay=load(E/'recorded/gradient_replay.json')
    assert load(E/'recorded/redecode_summary.json')['math500_pass8']['temperature']==0.6
    assert replay['metadata']['records_sha256']==sha(E/'inputs/geometry_records.json')
    assert len(replay['metadata']['selected_group_ids'])==32 and set(replay['metadata']['selected_group_ids']).issubset({r['group_id'] for r in eligible})
    claim_map=[]
    claims=[('C01','Headline task means','paired_results.json','runs'),('C02','G7 minus GRPO paired comparison','paired_results.json','comparisons.G7_minus_A_2000'),('C03','Pooled diagnostic AUROC','coverage_advantage.json','diagnostic_geometry.pooled_auroc_neg_distance'),('C04','Within-prompt pair-weighted diagnostic AUROC','coverage_advantage.json','diagnostic_geometry.within_prompt_pair_weighted_auroc_neg_distance'),('C05','Global advantage cosine','coverage_advantage.json','advantage.cosine_shaped_vs_binary_all_rollouts'),('C06','Global orthogonal energy','coverage_advantage.json','advantage.novel_advantage_energy_fraction_all_rollouts'),('C07','Relative advantage change','coverage_advantage.json','advantage.relative_delta_norm_all_rollouts'),('C08','Advantage norm ratio','coverage_advantage.json','advantage.norm_ratio_shaped_to_binary_all_rollouts'),('C09','Median group orthogonal energy','groups.json','metadata.median_energy'),('C11','Re-decode composition','decode_discrepancy.json','redecode.groups'),('C12','Direct shaping coverage on re-decode','coverage_advantage.json','coverage.nonzero_bonus_rollout_fraction'),('C13','Reconstructed training composition','training_coverage.json','coverage.groups'),('C14','Reconstructed training shaping eligibility','training_coverage.json','coverage.nonzero_bonus_rollout_fraction'),('C15','Training correctness window means','training_coverage.json','first_100.mean_reward;last_100.mean_reward'),('C16','Active head loss window means','training_coverage.json','first_100.mean_active_head_loss;last_100.mean_active_head_loss'),('C17','Matrix off-diagonal movement','training_coverage.json','trainability'),('C18','Locked/re-decode correctness','decode_discrepancy.json','locked.mean_correctness;redecode.mean_correctness'),('C19','Locked/re-decode pass@8','decode_discrepancy.json','locked.empirical_pass_at_8;redecode.empirical_pass_at_8'),('C20','Locked/re-decode mixed group count','decode_discrepancy.json','locked.groups.mixed;redecode.groups.mixed')]
    for cid,wording,file,key in claims:
        claim_map.append({'claim_id':cid,'wording':wording,'status':'recomputed_from_saved_records','result_file':'evidence/derived/'+file,'result_sha256':sha(E/'derived'/file),'result_key':key,'verification_date':'2026-11-26','limitations':'CPU reproduction of saved-record analysis, not new training or raw model extraction. Cohort/estimator and input hashes are in the linked outputs and manifest.'})
    claim_map.extend([{'claim_id':'C10','wording':'32-group gradient replay','status':'recorded_not_replayed','result_file':'evidence/recorded/gradient_replay.json','result_sha256':sha(E/'recorded/gradient_replay.json'),'scope':'The recorded selected IDs and extraction-record hash were checked; no model gradient was recomputed. Missing exact model/checkpoint provenance remains missing. The on-policy label in the original record is not adopted; see evidence/replay_scope_note.md.'},{'claim_id':'C21','wording':'Prospective follow-up remained incomplete','status':'prospective','source':'LaViDA/PTA_2026_LIVE_EXECUTION_LOG.md (local operational log; not redistributed)','scope':'Historical completion status reviewed; no confirmatory results represented here.'},{'claim_id':'C22','wording':'Head clearing/clipping lifecycle defect','status':'recorded_source_audit','source':'LaViDA/EXPERIMENTS.md and historical trainer source audit','scope':'Reported implementation finding, not a replay of historical updates or causal quantification.'},{'claim_id':'C23','wording':'Intermediate greedy checkpoint curve','status':'excluded','scope':'Intermediate checkpoint evaluation records were not traced; no curve generated from hard-coded numbers.'}])
    save(E/'claim_map.json',{'version':1,'claims':claim_map})
    report=f'''# Evidence verification\n\nHistorical records checked by this command. The complete 185-group replay and four-bit experiment are documented separately in [Methods and data](../evidence.html). Command: `python -B tools/verify_evidence.py`.\n\n## Passed CPU checks\n\n- All {len(load(E/'input_hashes.json')['files'])} bundled input/estimator hashes match the snapshot.\n- 500 groups, 4,000 rollout records, 185 mixed groups; unique contiguous sample IDs and reward-gate semantics.\n- Historical geometry, AUROC, ordering, coverage, and all stored 20,000-draw prompt-bootstrap intervals reproduced (relative tolerance 1e-10).\n- Two independent calls to the historical paired-bootstrap estimator, each 20,000 draws / seed 0, reproduce G7–GRPO and Oracle-nearest-MSE–GRPO results. Exact McNemar computations also recomputed.\n- Training windows, active-group auxiliary loss, skip counts, and coverage reconstruction reproduce the stored report.\n- Locked/re-decode correctness distributions, exact parsed-answer uniqueness, and pass transitions reproduce their recorded values.\n- Separately implemented generic companion matches global historical advantage geometry to tolerance 1e-10.\n- Equal/unequal examples, homogeneous vectors, analytic decomposition across group sizes 3–17, both stabilizer settings, and malformed-input rejection pass.\n- Inspector default `{default}` is chosen by nearest-to-median energy, then lexical group ID.\n\n## Reproducibility boundary\n\nThese are CPU recomputations from saved or field-projected records. No model, VAE, distance extraction, or training was rerun. This file covers the historical pilot. The pilot gradient replay is an imported result; its extraction-record hash and 32 selected group IDs match, but its model gradient was not replayed. The original on-policy label is qualified in [the scope correction](replay_scope_note.md): the sampling summary records temperature 0.6, while the estimator differentiates untempered logits. The recorded null checkpoint/VAE hashes and unpinned model revision are preserved, not filled in. The locked evaluation has no raw completions/token IDs, so the decode analysis concerns correctness counts and parsed answers only. The intermediate greedy curve is excluded. No new claim of cross-seed replication is made.\n\n## Files\n\nSee [input hashes](input_hashes.json), [claim map](claim_map.json), [geometry](derived/coverage_advantage.json), [paired results](derived/paired_results.json), [training](derived/training_coverage.json), [decoder comparison](derived/decode_discrepancy.json), [groups](derived/groups.json), and [recorded replay](recorded/gradient_replay.json).\n\nDependencies used: Python {sys.version.split()[0]}, NumPy {np.__version__}.\n'''
    (E/'verification_report.md').write_text(report,encoding='utf-8')
    print('PASS: input hashes, full CPU historical recomputation, companion cross-check, toy/edge fixtures.',flush=True)

if __name__=='__main__':main()
