"""Independently verify v2 display inputs and exact identities. CPU only."""
from pathlib import Path
import csv,hashlib,itertools,json,math,subprocess,shutil
import numpy as np
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'evidence/paper-v2'
def load(n):return json.loads((E/n).read_text())
def close(a,b):assert np.allclose(a,b,rtol=1e-9,atol=1e-12),(a,b)
def main():
    paper = json.loads((ROOT/'assets/paper/manifest.json').read_text())
    assert hashlib.sha256((ROOT/'assets/paper'/paper['paper']).read_bytes()).hexdigest() == paper['sha256'], 'Paper PDF does not match manifest'
    for n,h in load('manifest.json').items():assert hashlib.sha256((E/n).read_bytes()).hexdigest()==h,n
    summary=load('replay_summary.json');r=load('replay_result.json');names=r['direction_names'];gram=np.array(r['direction_gram'])
    assert r['status']=='COMPLETE' and r['groups_complete']==185
    def metrics(a,b):
        i,j=names.index(a),names.index(b);na,nb=gram[i,i],gram[j,j]
        return dict(cosine=gram[i,j]/math.sqrt(na*nb),norm_ratio=math.sqrt(na/nb),relative_difference=math.sqrt(max(0,na+nb-2*gram[i,j])/nb))
    for rule in ['learned','constant','length']:
        for key,value in metrics(rule,'binary').items():close(value,summary['primary'][rule][key])
    for rule in ['learned','length']:
        ref=summary['exact_reference'][rule];n=gram[names.index('residual_'+rule),names.index('residual_'+rule)]
        close(n,ref['observed_squared_norm']);close(n/r['exact_expected_squared_residual_norm'][rule],ref['observed_over_expected_squared_norm'])
        close(metrics('residual_'+rule,'binary')['norm_ratio'],ref['residual_norm_over_binary_norm'])
    draws=list(csv.DictReader((E/'permutation_draws.csv').open()))
    assert len(draws)==32
    for row in draws:
        n=int(row['draw']);full=metrics(f'shuffle_{n:02}','learned');res=metrics(f'residual_shuffle_{n:02}','residual_learned')
        close(full['cosine'],float(row['full_cosine']));close(full['relative_difference'],float(row['full_relative_difference']));close(res['cosine'],float(row['residual_cosine']))
        sq=gram[names.index(f'residual_shuffle_{n:02}'),names.index(f'residual_shuffle_{n:02}')];close(sq,float(row['residual_squared_norm']))
        # Exactly the same difference vector, after changing only residual assignment.
        close(full['relative_difference']**2*gram[1,1],res['relative_difference']**2*summary['exact_reference']['learned']['observed_squared_norm'])
    rows=[x for x in csv.DictReader((E/'per_group.csv').open()) if x['normalization']=='std'];assert len(rows)==185
    opportunity=[x for x in rows if x['opportunity']=='True'];assert len(opportunity)==132
    a=load('assignment_summary.json')['normalizations']['std']
    for subset,key in [(rows,'all_mixed'),(opportunity,'at_least_two_incorrect')]:
        for rule in ['learned','length']:
            values=[float(x[rule+'_energy']) for x in subset]
            for label,quantile in [('q1',.25),('median',.5),('q3',.75)]:
                close(np.quantile(values,quantile),a['cohorts'][key][rule+'_energy'][label])
    for row in csv.DictReader((E/'geometry.csv').open()):
        c,rho,D,eng,within,weight=[float(row[x]) for x in ['c','rho','D','E','E_within','E_weight']]
        close(D**2,1+rho*rho-2*rho*c);close(eng,within+weight)
    # Exhaustive finite permutation reference and exact toy UI arithmetic.
    W=np.array([2.,-1.,-1.]);h=np.array([[2.,1.],[-1.,0.],[-1.,3.]])
    samples=np.array([np.array(x)@h for x in itertools.permutations(W)])
    exact=W@W/(len(W)-1)*np.sum((h-h.mean(0))**2)
    close(np.mean(np.sum(samples*samples,axis=1)),exact);close(samples.mean(0),[0,0])
    node=shutil.which('node') or 'C:/Program Files/nodejs/node.exe'
    vals=json.loads(subprocess.check_output([node,'-e',"const m=require('./assets/assignment.js');process.stdout.write(JSON.stringify([m.calculate(false),m.calculate(true)]));"],cwd=ROOT,text=True))
    for v in vals:
        B=np.array(v['B']);A=np.array(v['A']);W=B-A*(A@B)/(A@A)
        close(v['W'],W);close(v['residual'],W@np.array(v['h'])/4);close(v['cosine'],A@B/(np.linalg.norm(A)*np.linalg.norm(B)))
    close(vals[0]['residual'],-np.array(vals[1]['residual']));close(vals[0]['energy'],2/11)
    report={'status':'PASS','scope':'CPU verification of saved full-replay arithmetic and blog illustrations; no GPU rerun','groups':185,'completion_records':1480,'draws_checked':32,'conditional_groups':132,'checks':['SHA256 inputs','Gram-derived gradient metrics','all draw metrics and difference identity','own-rule exact references','conditional energy medians','pooled geometry identities','exhaustive permutation identity','actual JavaScript assignment fixture']}
    (E/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
    claims={'version':'2.0','claims':[
      {'claim':'Learned residual norm 17.48%; full-gradient cosine 0.9844 and change 17.59%','source':'replay_summary.json','keys':['exact_reference.learned','primary.learned'],'cohort':'185 mixed test groups; 1480 completions; reconstructed prompts'},
      {'claim':'32 shuffled assignments: median full-gradient difference 24.83%','source':'permutation_draws.csv','definition':'Difference / learned full-gradient norm; within-incorrect permutations'},
      {'claim':'Squared norm / exact expectation: learned 1.0824, length 2.3213','source':'replay_summary.json','keys':['exact_reference'],'limit':'Separate own-rule expectations. No sampled length shuffles or significance claim.'},
      {'claim':'Learned/length advantage cosine .9684, within-group residual cosine .2303','source':'assignment_summary.json','keys':['normalizations.std.global_advantage_comparison','normalizations.std.global_residual_comparison']},
      {'claim':'132/500 structural opportunity; conditional medians 3.05% and 1.32%','source':'per_group.csv','definition':'Mixed groups with at least two incorrect completions; constant scores retained'},
      {'claim':'Earlier results, AUROC, training summaries','source':'../claim_map.json','limit':'Original cohort definitions retained; earlier replay superseded by full sample'},
      {'claim':'Normalization, permutation and coefficient-floor identities','source':'../../assets/paper/grpo-reward-shaping.pdf','definition':'Propositions and corollaries; standard projection/permutation mathematics'}]}
    (E/'claims.json').write_text(json.dumps(claims,indent=2)+'\n')
    print('PASS: v2 hashes, all 32 draws, full-replay Gram arithmetic, conditional cohorts, exact permutation and JS assignment.')
if __name__=='__main__':main()
