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
  const button=el.querySelector('button'),right=el.querySelector('#assignment-alternative');let swapped=true;
  const signed=v=>(v>0?'+':'')+v.toFixed(3);
  function panel(a,id,title){
    const cards=a.B.map((b,i)=>i<2?`<div class="solution-card correct"><strong>y${i+1} ✓</strong><span>Correct</span><small>Advantage ${b.toFixed(3)}<br>Residual 0</small></div>`:`<div class="solution-card failure failure-${i}"><strong>y${i+1} ×</strong><span>Incorrect</span><div class="penalty-label">Penalty <b class="penalty-chip" data-penalty="${a.penalties[i-2]}">${a.penalties[i-2]}</b></div><small>Advantage <b>${b.toFixed(3)}</b><br>Residual <b>${signed(a.W[i])}</b></small></div>`).join('');
    const [x,y]=a.residual;
    return `<h4>${title}</h4><div class="solution-cards">${cards}</div><div class="fixed-gradients"><span>↓<br>h₃ = (1, 0) →</span><span>↓<br>h₄ = (0, 1) ↑</span></div><p class="combine-caption">Weight the fixed directions, then add</p><svg viewBox="0 0 320 245" role="img" aria-label="${title}: synthetic residual gradient (${x.toFixed(3)}, ${y.toFixed(3)})"><defs><marker id="${id}-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10" fill="#24634f"/></marker></defs><path d="M45 118H280M160 208V25" stroke="#b6c3b5" fill="none"/><text x="278" y="139" font-size="13">θ₁</text><text x="170" y="30" font-size="13">θ₂</text><path d="M160 118L${160+420*x} ${118-420*y}" stroke="#24634f" stroke-width="3" class="assignment-arrow" pathLength="1" marker-end="url(#${id}-arrow)"/><circle cx="160" cy="118" r="3" fill="#26352e"/><text x="160" y="235" text-anchor="middle" font-size="14">S = (${x.toFixed(3)}, ${y.toFixed(3)})</text></svg>`;
  }
  el.querySelector('#assignment-original').innerHTML=panel(calculate(false),'original','Original assignment');
  function render(animate=false){
    const old={};right.querySelectorAll('.penalty-chip').forEach(c=>old[c.dataset.penalty]=c.getBoundingClientRect());
    const a=calculate(swapped);el.dataset.swapped=String(swapped);right.innerHTML=panel(a,'alternative',swapped?'Penalties swapped':'Original restored');
    if(animate&&!matchMedia('(prefers-reduced-motion: reduce)').matches){right.querySelectorAll('.penalty-chip').forEach(c=>{const from=old[c.dataset.penalty],to=c.getBoundingClientRect();if(from)c.animate([{transform:`translate(${from.x-to.x}px,${from.y-to.y}px)`,background:'#ead9bb'},{transform:'translate(0,0)',background:'#f2e7d4'}],{duration:650,easing:'ease-in-out'});});}
    el.querySelector('#assignment-readout').textContent=`Cosine ${a.cosine.toFixed(4)} · orthogonal energy ${(100*a.energy).toFixed(2)}% · relative change ${(100*a.relative).toFixed(2)}%. The advantage norm is unchanged too.`;
    el.querySelector('#assignment-state').textContent=swapped?'In the second panel, y₄ receives the smaller penalty. The synthetic residual gradient points in the opposite direction.':'Both panels now use the original assignment. Swap the penalties in the second panel to compare them again.';
    button.setAttribute('aria-pressed',String(swapped));button.textContent=swapped?'Restore original assignment in the second panel':'Swap penalties in the second panel';
  }
  button.addEventListener('click',()=>{swapped=!swapped;render(true);});el.hidden=false;render();document.getElementById('assignment-fallback').classList.add('enhanced-fallback');
})(typeof window!=='undefined'?window:globalThis);
