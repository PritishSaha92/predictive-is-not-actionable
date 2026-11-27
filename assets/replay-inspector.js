/* Selection over recorded observations; no resampling or inference. */
(()=>{'use strict';const el=document.getElementById('replay-inspector');if(!el)return;
 const data=JSON.parse(document.getElementById('replay-data').textContent),s=data.summary,rows=data.draws,select=el.querySelector('select');
 select.innerHTML='<option value="learned">Learned assignment</option><option value="length">Length assignment</option>'+rows.map(r=>`<option value="${r.draw}">Recorded shuffle ${r.draw}</option>`).join('');
 const ref=s.exact_reference.learned,base=s.primary.learned.reference_norm;
 const points=rows.map(r=>({key:String(r.draw),x:r.residual_cosine,y:100*r.residual_norm/base,ratio:r.residual_squared_norm/ref.exact_expected_squared_norm,color:'#97a69c',label:`Shuffle ${r.draw}`}));
 points.push({key:'learned',x:1,y:100*ref.residual_norm_over_binary_norm,ratio:ref.observed_over_expected_squared_norm,color:'#24634f',label:'Learned'});
 points.push({key:'length',x:s.residual_cross_rule.cosine,y:100*s.exact_reference.length.residual_norm_over_binary_norm,ratio:s.exact_reference.length.observed_over_expected_squared_norm,color:'#316b86',label:'Length'});
 function plots(key){
  const active=points.find(p=>p.key===key),W=350,H=315,left=48,right=333,top=47,bottom=255;
  const x=v=>left+(v+.3)/1.45*(right-left),y=v=>bottom-(v-14)/11*(bottom-top),rx=v=>left+(v-.65)/1.95*(right-left);
  const baseSvg=title=>`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${title}; selected ${active.label}"><text x="175" y="20" text-anchor="middle" font-size="15">${title}</text>`;
  const dot=(p,cx,cy)=>`<circle cx="${cx}" cy="${cy}" r="${p.key==='learned'||p.key==='length'?5:3.5}" fill="${p.color}" data-draw="${p.key}"><title>${p.label}</title></circle>`;
  let first=baseSvg('Scale and direction')+`<path d="M${left} ${top}V${bottom}H${right}" fill="none" stroke="#aab8ab"/>`;
  for(const v of [15,20,25])first+=`<path d="M${left} ${y(v)}H${right}" stroke="#e3e9df"/><text x="${left-8}" y="${y(v)+4}" text-anchor="end" font-size="12">${v}</text>`;
  for(const v of [-.2,0,.5,1])first+=`<text x="${x(v)}" y="${bottom+20}" text-anchor="middle" font-size="12">${v}</text>`;
  const expected=100*ref.root_expected_squared_norm/base;
  first+=`<path d="M${left} ${y(expected)}H${right}" stroke="#819384" stroke-dasharray="4 4"/>`;
  first+=points.map(p=>dot(p,x(p.x),y(p.y))).join('');
  first+=`<circle class="selected-point" cx="${x(active.x)}" cy="${y(active.y)}" r="9" fill="none" stroke="#a65c25" stroke-width="2"/><text x="190" y="302" text-anchor="middle" font-size="12">Residual cosine with learned</text><text transform="translate(13 155) rotate(-90)" text-anchor="middle" font-size="12">Residual norm / binary norm (%)</text></svg>`;
  const cy=(p,i)=>p.key==='learned'?95:p.key==='length'?217:148+(i%5-2)*7;
  let second=baseSvg('Compared with random assignment')+`<path d="M${left} ${bottom}H${right}" stroke="#aab8ab"/><path d="M${rx(1)} ${top}V${bottom}" stroke="#819384" stroke-dasharray="4 4"/>`;
  for(const v of [1,1.5,2,2.5])second+=`<text x="${rx(v)}" y="${bottom+20}" text-anchor="middle" font-size="12">${v}</text>`;
  second+='<text x="48" y="66" font-size="12">Learned and 32 shuffles</text><text x="48" y="241" font-size="12">Length: exact reference only</text>';
  second+=points.map((p,i)=>dot(p,rx(p.ratio),cy(p,i))).join('');
  second+=`<circle class="selected-point" cx="${rx(active.ratio)}" cy="${cy(active,points.indexOf(active))}" r="9" fill="none" stroke="#a65c25" stroke-width="2"/><text x="190" y="302" text-anchor="middle" font-size="12">Squared norm / own expectation</text></svg>`;
  el.querySelector('#replay-scale').innerHTML=first;el.querySelector('#replay-reference').innerHTML=second;
  el.querySelectorAll('[data-draw]').forEach(dot=>dot.addEventListener('click',()=>{select.value=dot.dataset.draw;render();}));
 }
 function render(){const key=select.value,ref=s.exact_reference.learned,base=s.primary.learned.reference_norm;let norm,cos,ratio,diff,label;
 if(key==='learned'){norm=ref.residual_norm_over_binary_norm;cos=1;ratio=ref.observed_over_expected_squared_norm;diff=0;label='Observed learned assignment.';}
 else if(key==='length'){const l=s.exact_reference.length;norm=l.residual_norm_over_binary_norm;cos=s.residual_cross_rule.cosine;ratio=l.observed_over_expected_squared_norm;diff=s.length_vs_learned.relative_difference;label='Observed length assignment. Ratio uses its own exact expectation; no length shuffles were sampled.';}
 else {const r=rows.find(r=>r.draw===Number(key));norm=r.residual_norm/base;cos=r.residual_cosine;ratio=r.residual_squared_norm/ref.exact_expected_squared_norm;diff=r.full_relative_difference;label=`Recorded shuffle ${key}: penalties reassigned only among incorrect completions within each prompt.`;}
 el.querySelector('#replay-values').innerHTML=[['Residual norm / binary norm',(norm*100).toFixed(2)+'%'],['Residual cosine with learned',cos.toFixed(4)],['Squared norm / own expectation',ratio.toFixed(4)+'×'],['Full-gradient change / learned norm',(diff*100).toFixed(2)+'%']].map(([a,b])=>`<div><dt>${a}</dt><dd>${b}</dd></div>`).join('');
 el.querySelector('#replay-state').textContent=label;el.dataset.selection=key;plots(key);
 }
 select.addEventListener('change',render);render();el.hidden=false;document.getElementById('replay-fallback').classList.add('enhanced-fallback');
})();
