"""Independent Python-vs-JavaScript arithmetic and generated-SVG geometry checks.

Node executes the real calculator source against a minimal DOM fixture. This
checks its numerical UI output and SVG coordinates, not browser layout.
"""
from pathlib import Path
import json, math, subprocess, shutil, os

ROOT=Path(__file__).resolve().parents[1]

def normalize(x,eps):
    m=sum(x)/len(x);c=[v-m for v in x];sd=math.sqrt(sum(v*v for v in c)/len(x))
    return [v/(sd+eps) for v in c] if sd+eps else [0.]*len(x)
def close(a,b):
    if a is None or b is None:assert a is b,(a,b)
    elif isinstance(a,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):close(x,y)
    else:assert abs(a-b)<1e-10,(a,b)

NODE=r'''
const fs=require('fs'),vm=require('vm');const source=fs.readFileSync(process.argv[1],'utf8');
const api=require(process.argv[1]);const cases=JSON.parse(fs.readFileSync(0,'utf8'));
const output=[];
for(const c of cases){
 const nodes={};function node(id){return nodes[id]||(nodes[id]={id,value:'0',checked:false,clientWidth:320,dataset:{},handlers:{},textContent:'',innerHTML:'',classList:{add(){}},addEventListener(k,v){this.handlers[k]=v},setAttribute(){}})}
 node('#beta').value='1';node('#spread').value='0';
 const presets=['equal','unequal','wrong'].map(p=>{const n=node(p);n.dataset.preset=p;return n});
 const box={dataset:{},querySelector(id){if(id==='[data-preset="equal"]')return presets[0];return node(id)},querySelectorAll(){return presets}};
 const sandbox={window:{addEventListener(){}},document:{getElementById(id){return id==='calculator'?box:node(id)}}};
 vm.runInNewContext(source,sandbox);
 if(c.wrong)presets[2].handlers.click();
 node('#beta').value=String(c.beta);node('#spread').value=String(c.spread);node('#stabilizer').checked=c.eps!==0;node('#beta').handlers.input();
 const svg=node('#geometry').innerHTML;
 const hx=svg.match(/d="M35 140H([0-9.e+-]+)"/);const vy=svg.match(/d="M[0-9.e+-]+ 140V([0-9.e+-]+)"/);
 output.push({calculation:api.calculate(c.beta,c.spread,c.eps,c.wrong),svg_x:hx?Number(hx[1]):null,svg_y:vy?Number(vy[1]):null,ui_cosine:box.dataset.cosine,ui_energy:box.dataset.energy});
}
console.log(JSON.stringify({output,zero_shaped:api.metrics([1,-1],[0,0]),zero_binary:api.metrics([0,0],[1,-1])}));
'''

def main():
    cases=[{'beta':b,'spread':t,'eps':e,'wrong':w} for b in [0,.1,1,2] for t in [0,1,2] for e in [0,1e-4] for w in [False,True]]
    node=shutil.which('node') or str(Path(os.environ.get('ProgramFiles','C:/Program Files'))/'nodejs/node.exe')
    result=subprocess.run([node,'-e',NODE,str(ROOT/'assets/normalization.js')],input=json.dumps(cases),text=True,capture_output=True,check=True)
    data=json.loads(result.stdout)
    for c,actual in zip(cases,data['output']):
        beta,t,eps,wrong=c['beta'],c['spread'],c['eps'],c['wrong']
        R=[0.]*4 if wrong else [1.,1.,0.,0.];d=[0.]*4 if wrong else [0.,0.,2-t,2+t]
        r=[x-beta*y for x,y in zip(R,d)];a=normalize(R,eps);b=normalize(r,eps)
        close(a,actual['calculation']['A']);close(b,actual['calculation']['B']);close(r,actual['calculation']['r'])
        if wrong:
            for key in ['cosine','energy','relative','norm']:assert actual['calculation'][key] is None
            assert actual['ui_cosine']=='undefined' and actual['ui_energy']=='undefined'
            close(actual['svg_x'],35);close(actual['svg_y'],140)
        else:
            an=math.sqrt(sum(x*x for x in a));bn=math.sqrt(sum(x*x for x in b))
            cos=sum(x*y for x,y in zip(a,b))/(an*bn)
            close(cos,actual['calculation']['cosine']);close(max(0,1-cos*cos),actual['calculation']['energy'])
            close(math.sqrt(sum((x-y)**2 for x,y in zip(a,b)))/an,actual['calculation']['relative'])
            close(bn/an,actual['calculation']['norm'])
            gx=1+2*beta;gy=beta*t*math.sqrt(2);scale=110/max(1,gx,gy)
            close(actual['svg_x'],35+gx*scale);close(actual['svg_y'],140-gy*scale)
            close(gx/math.sqrt(gx*gx+gy*gy),cos)
    assert data['zero_shaped']=={'cosine':None,'energy':None,'relative':1,'norm':0},data['zero_shaped']
    assert data['zero_binary']=={'cosine':None,'energy':None,'relative':None,'norm':None}
    print(f'PASS: {len(cases)} calculator cases, SVG vector coordinates/directions, numerical labels, and zero-norm metric semantics. Node arithmetic fixture; not browser QA.')

if __name__=='__main__':main()
