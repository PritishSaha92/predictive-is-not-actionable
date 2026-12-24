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
    audit=load('audit.json')
    samples=json.loads((ROOT/'evidence/derived/groups.json').read_text())['groups']
    crossings={(x['group_id'],s['sample_idx']) for x in samples for s in x['samples']
               if not s['R'] and s['A']<0<s['A_shaped']}
    assert len(crossings)==32 and crossings=={(x['group_id'],x['sample_idx']) for x in audit['signs']['records']}
    assert sum(x['correct_count']==1 for x in audit['signs']['records'])==27
    ids=[names.index(f'shuffle_{i:02d}') for i in range(32)]
    den=gram[names.index('learned'),names.index('learned')]
    dist=[math.sqrt((gram[i,i]+gram[j,j]-2*gram[i,j])/den) for i,j in itertools.combinations(ids,2)]
    assert len(dist)==496
    close(np.median(dist),audit['replay']['shuffle_shuffle']['median'])
    close(math.sqrt(2*r['exact_expected_squared_residual_norm']['learned']/den),audit['replay']['shuffle_shuffle']['exact_rms'])
    training=load('learning.json')
    article=(ROOT/'article.md').read_text(encoding='utf-8')
    evidence=(ROOT/'evidence.md').read_text(encoding='utf-8')
    for setting in [training,*training['sensitivity'].values()]:
        for model in ('bits','categorical'):
            data=setting[model]
            for arm,values in data['endpoints'].items():
                assert len(values)==256 and all(0<=x<=1 for x in values)
                close(np.mean(values),data['curves'][arm]['50'])
                if setting is training:assert f'{100*np.mean(values):.2f}%' in article
            delta=np.array(data['endpoints']['ordered'])-data['endpoints']['shuffled']
            close(np.mean(delta),data['ordered_minus_shuffled'])
            assert f'{abs(100*np.mean(delta)):.2f}' in evidence
            binary_delta=np.array(data['endpoints']['ordered'])-data['endpoints']['binary']
            close(binary_delta.mean(),data['ordered_minus_binary'])
            # Two-sided 95% Student interval, df=255. Avoid a SciPy dependency here.
            width=1.96931056984919*binary_delta.std(ddof=1)/16
            bounds=[binary_delta.mean()-width,binary_delta.mean()+width]
            close(bounds,data['ordered_minus_binary_ci95'])
            if setting is training:
                for value in [binary_delta.mean(),*bounds]:
                    assert f'{abs(value*100):.2f}' in evidence
                assert f'{abs(binary_delta.mean()*100):.2f}' in article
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
    report={'status':'PASS','scope':'Saved full replay, sign records, four-bit endpoints and blog illustrations. No GPU rerun.','groups':185,'completion_records':1480,'draws_checked':32,'conditional_groups':132,'checks':['SHA256 inputs','Gram-derived gradient metrics','all draw metrics and difference identity','own-rule exact references','conditional energy medians','pooled geometry identities','exhaustive permutation identity','actual JavaScript assignment fixture','32 sign changes','496 shuffle distances','four-bit endpoints in all four settings']}
    (E/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
    claims={'version':'2.6','claims':[
      {'claim':'32 positive failure advantages, 27 outside the within-prompt AUROC sample. Median between shuffles 23.88%.','source':'audit.json'},
      {'claim':'Four-bit success after 50 updates. Separate primary and sensitivity settings.','source':'learning.json','protocol':'PROTOCOL.md'},
      {'claim':'Learned residual norm 17.48%; full-gradient cosine 0.9844 and change 17.59%','source':'replay_summary.json','keys':['exact_reference.learned','primary.learned'],'cohort':'185 mixed test groups; 1480 completions; reconstructed prompts'},
      {'claim':'32 shuffled assignments: median full-gradient difference 24.83%','source':'permutation_draws.csv','definition':'Difference / learned full-gradient norm; within-incorrect permutations'},
      {'claim':'Squared norm / exact expectation: learned 1.0824, length 2.3213','source':'replay_summary.json','keys':['exact_reference'],'limit':'Separate own-rule expectations. No sampled length shuffles or significance claim.'},
      {'claim':'Learned/length advantage cosine .9684, within-group residual cosine .2303','source':'assignment_summary.json','keys':['normalizations.std.global_advantage_comparison','normalizations.std.global_residual_comparison']},
      {'claim':'132/500 structural opportunity; conditional medians 3.05% and 1.32%','source':'per_group.csv','definition':'Mixed groups with at least two incorrect completions; constant scores retained'},
      {'claim':'Earlier results, AUROC, training summaries','source':'../claim_map.json','limit':'Original cohort definitions retained; earlier replay superseded by full sample'},
      {'claim':'Normalization, permutation and coefficient-floor identities','source':'../../assets/paper/grpo-reward-shaping.pdf','definition':'Propositions and corollaries; standard projection/permutation mathematics'}]}
    (E/'claims.json').write_text(json.dumps(claims,indent=2)+'\n')
    print('PASS: evidence hashes, full replay, sign changes, 496 pairs, four-bit endpoints and JS assignment.')
if __name__=='__main__':main()
