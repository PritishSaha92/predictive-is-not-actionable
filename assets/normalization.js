/* Illustrative arithmetic; no model inference. */
(function (global) {
  'use strict';
  const mean = x => x.reduce((a,b)=>a+b,0)/x.length;
  const norm = x => Math.sqrt(x.reduce((s,v)=>s+v*v,0));
  function normalize(x, eps=0) { const m=mean(x), c=x.map(v=>v-m), sd=Math.sqrt(mean(c.map(v=>v*v))); return sd+eps ? c.map(v=>v/(sd+eps)) : c.map(()=>0); }
  function metrics(a,b) {const na=norm(a),nb=norm(b);if(!na)return {cosine:null,energy:null,relative:null,norm:null};if(!nb)return {cosine:null,energy:null,relative:1,norm:0};const c=Math.max(-1,Math.min(1,a.reduce((s,v,i)=>s+v*b[i],0)/(na*nb)));return {cosine:c,energy:Math.max(0,1-c*c),relative:norm(b.map((v,i)=>v-a[i]))/na,norm:nb/na};}
  function calculate(beta=1,spread=0,eps=0,wrong=false) {const R=wrong?[0,0,0,0]:[1,1,0,0],d=wrong?[0,0,0,0]:[0,0,2-spread,2+spread],r=R.map((v,i)=>v-beta*d[i]),A=normalize(R,eps),B=normalize(r,eps);return {R,d,r,A,B,centerR:R.map(v=>v-mean(R)),centerS:r.map(v=>v-mean(r)),...metrics(A,B)};}
  const api={normalize,metrics,calculate}; if(typeof module!=='undefined')module.exports=api; global.AuditMath=api;
  if(typeof document==='undefined')return;
  const box=document.getElementById('calculator'); if(!box)return;
  const beta=box.querySelector('#beta'), spread=box.querySelector('#spread'), eps=box.querySelector('#stabilizer'); let wrong=false;
  function plot(id,x,y) {
    const el=box.querySelector('#'+id),w=Math.max(260,el.clientWidth),compact=w<440;
    const h=compact?188:170,pad=38,top=compact?46:28,bottom=h-35;
    let low=Math.min(0,...x,...y),high=Math.max(0,...x,...y);
    if(high===low){high=1;low=-1;}
    const scale=v=>bottom-(v-low)/(high-low)*(bottom-top),zero=scale(0),gap=(w-2*pad)/4,bw=Math.min(20,gap*.21);
    const description=`${id.replaceAll('-',' ')}. Binary: ${x.map(v=>v.toFixed(2)).join(', ')}. Shaped: ${y.map(v=>v.toFixed(2)).join(', ')}.`;
    let svg=`<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="${description}"><line x1="${pad-2}" x2="${w-pad+10}" y1="${zero}" y2="${zero}" stroke="#8d9b90"/>`;
    const ticks=[low,high];if(zero>top+16&&zero<bottom-16)ticks.push(0);
    ticks.forEach(v=>{svg+=`<text x="${pad-7}" y="${scale(v)+5}" text-anchor="end" font-size="12" fill="#5c6b60">${Math.round(v*10)/10}</text>`;});
    x.forEach((v,i)=>{
      const cx=pad+gap*(i+.5);
      [[v,-bw-2,'#7e9286'],[y[i],2,'#24634f']].forEach(([value,offset,color])=>{
        const yy=scale(value);svg+=`<rect x="${cx+offset}" y="${Math.min(yy,zero)}" width="${bw}" height="${Math.max(1,Math.abs(zero-yy))}" fill="${color}" rx="2"/>`;
      });
      svg+=compact?`<text x="${cx}" y="16" text-anchor="middle" font-size="13" fill="#526451">${v.toFixed(2)}</text><text x="${cx}" y="34" text-anchor="middle" font-size="13" fill="#24634f">${y[i].toFixed(2)}</text>`:`<text x="${cx}" y="16" text-anchor="middle" font-size="13" fill="#46564e">${v.toFixed(2)} / ${y[i].toFixed(2)}</text>`;
      svg+=`<text x="${cx}" y="${h-12}" text-anchor="middle" font-size="14" fill="#303c35">y${i+1} ${wrong||i>1?'×':'✓'}</text>`;
    });
    el.innerHTML=svg+'</svg>';
  }
  function update(){const b=+beta.value,t=+spread.value,e=eps.checked?1e-4:0,z=calculate(b,t,e,wrong);box.querySelector('#beta-value').textContent=b.toFixed(2);box.querySelector('#spread-value').textContent=t.toFixed(2);beta.disabled=spread.disabled=wrong;box.querySelector('#distance-values').textContent=wrong?'No correct reference. The gate is off.':`Incorrect distances: ${(2-t).toFixed(2)} and ${(2+t).toFixed(2)} · mean fixed at 2`;
    plot('raw-rewards',z.R,z.r);plot('centered-rewards',z.centerR,z.centerS);plot('advantages',z.A,z.B);
    box.querySelector('#cosine-value').textContent=z.cosine===null?'Undefined':z.cosine.toFixed(4);box.querySelector('#energy-value').textContent=z.energy===null?'Undefined':(z.energy*100).toFixed(2)+'%';box.querySelector('#change-value').textContent=z.relative===null?'Undefined':(z.relative*100).toFixed(2)+'%';
    box.querySelector('#state-note').textContent=wrong?'Both task-reward advantage vectors are zero. Cosine and relative change have zero denominators; neither is assigned a numeric value.':b===0?'No penalty is applied. Binary and shaped rewards and advantages coincide.':t===0?(e?'The vectors stay collinear. The numerical stabilizer can change their magnitudes under rescaling.':'The reward gap changes, but the normalized advantages coincide. Equal penalties supply no new direction.'):z.B[2]>0?'The third solution is wrong. Its reward is above the group mean, so its advantage is positive.':z.B[2]===0?'The third solution is exactly at the group mean. Its advantage is zero.':'The two wrong solutions have different penalties. Both advantages are still negative.';
    const gx=wrong?0:(1+2*b),gy=wrong?0:b*t*Math.sqrt(2),scale=110/Math.max(1,gx,gy),xx=35+gx*scale,yy=140-gy*scale;
    box.querySelector('#geometry').innerHTML=`<svg viewBox="0 0 240 180" role="img" aria-label="Orthogonal components of centered shaped reward, illustrative advantage geometry"><defs><marker id="tip" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0L6 3L0 6" fill="#24634f"/></marker></defs><path d="M35 20V140H210" fill="none" stroke="#b5b9ad"/><path d="M35 140H${xx}" stroke="#24634f" stroke-width="3"/><path d="M${xx} 140V${yy}" stroke="#b46a2e" stroke-width="3" stroke-dasharray="4 3"/><path d="M35 140L${xx} ${yy}" stroke="#24634f" stroke-width="2" marker-end="url(#tip)"/><text x="45" y="165" font-size="13" fill="#24634f">Outcome component</text><text x="43" y="18" font-size="13" fill="#975524">Within-incorrect residual</text></svg>`;
    box.dataset.cosine=z.cosine===null?'undefined':String(z.cosine);box.dataset.energy=z.energy===null?'undefined':String(z.energy);
    const preset=wrong?'wrong':t===0?'equal':t===1.75&&b===1?'above':'unequal';
    box.querySelectorAll('[data-preset]').forEach(btn=>btn.setAttribute('aria-pressed',String(btn.dataset.preset===preset)));
  }
  box.querySelectorAll('[data-preset]').forEach(btn=>btn.addEventListener('click',()=>{wrong=btn.dataset.preset==='wrong';beta.value=1;spread.value=btn.dataset.preset==='above'?1.75:btn.dataset.preset==='unequal'?1:0;eps.checked=false;box.querySelectorAll('[data-preset]').forEach(b=>b.setAttribute('aria-pressed',String(b===btn)));update();}));
  beta.addEventListener('input',update);spread.addEventListener('input',update);eps.addEventListener('change',update);box.querySelector('#reset-calculator').addEventListener('click',()=>box.querySelector('[data-preset="equal"]').click());window.addEventListener('resize',update);box.hidden=false;update();document.getElementById('normalization-fallback').classList.add('enhanced-fallback');
})(typeof window!=='undefined'?window:globalThis);
