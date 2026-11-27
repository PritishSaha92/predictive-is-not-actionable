/* Exact illustrative arithmetic. Fixed synthetic score gradients, no model. */
(function(global){
  'use strict';
  function calculate(swapped=false){
    const root=Math.sqrt(11),A=[1,1,-1,-1];
    const B=(swapped?[3,3,-5,-1]:[3,3,-1,-5]).map(x=>x/root);
    const alpha=3/root,W=B.map((v,i)=>v-alpha*A[i]);
    const h=[[1,1],[1,1],[1,0],[0,1]];
    const grad=v=>[0,1].map(axis=>v.reduce((s,x,i)=>s+x*h[i][axis]/4,0));
    return {A,B,W,h,penalties:swapped?[3,1]:[1,3],cosine:alpha,energy:2/11,relative:Math.sqrt(2-6/root),residual:grad(W),gradient:grad(B)};
  }
  global.AssignmentMath={calculate};if(typeof module!=='undefined')module.exports={calculate};
  if(typeof document==='undefined')return;
  const el=document.getElementById('assignment-demo');if(!el)return;
  const button=el.querySelector('button');let swapped=false;
  function render(){
    const a=calculate(swapped);el.dataset.swapped=String(swapped);
    el.querySelector('tbody').innerHTML=a.B.map((b,i)=>`<tr><th>y${i+1} ${i<2?'correct':'incorrect'}</th><td>${i<2?'0':a.penalties[i-2]}</td><td>${b.toFixed(3)}</td><td>${a.W[i].toFixed(3)}</td></tr>`).join('');
    el.querySelector('#assignment-readout').textContent=`Cosine ${a.cosine.toFixed(4)} · orthogonal energy ${(100*a.energy).toFixed(2)}% · relative change ${(100*a.relative).toFixed(2)}%. All three stay fixed.`;
    const [x,y]=a.residual,ox=160,oy=145,k=480;
    el.querySelector('#assignment-vector').innerHTML=`<svg viewBox="0 0 320 290" role="img" aria-label="Synthetic residual gradient (${x.toFixed(3)}, ${y.toFixed(3)}). It reverses when penalties are swapped."><defs><marker id="res-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10" fill="#24634f"/></marker></defs><path d="M25 145H290M160 260V25" stroke="#b6c3b5" fill="none"/><text x="285" y="165" font-size="13">θ₁</text><text x="170" y="30" font-size="13">θ₂</text><path d="M160 145L${ox+k*x} ${oy-k*y}" stroke="#24634f" stroke-width="3" class="assignment-arrow" pathLength="1" marker-end="url(#res-arrow)"/><circle cx="160" cy="145" r="3" fill="#26352e"/><text x="160" y="281" text-anchor="middle" font-size="14">S = (${x.toFixed(3)}, ${y.toFixed(3)})</text></svg>`;
    el.querySelector('#assignment-state').textContent=swapped?'y₄ now receives the smaller penalty. The residual gradient reverses; the advantage statistics are identical.':'y₃ receives the smaller penalty. Swap the penalties while keeping both solutions and their score gradients fixed.';
    button.setAttribute('aria-pressed',String(swapped));button.textContent=swapped?'Restore original assignment':'Swap penalties between failures';
  }
  button.addEventListener('click',()=>{swapped=!swapped;render();});render();el.hidden=false;document.getElementById('assignment-fallback').classList.add('enhanced-fallback');
})(typeof window!=='undefined'?window:globalThis);
