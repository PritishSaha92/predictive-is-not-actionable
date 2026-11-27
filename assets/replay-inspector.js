/* Selection over recorded observations; no resampling or inference. */
(()=>{'use strict';const el=document.getElementById('replay-inspector');if(!el)return;
 const data=JSON.parse(document.getElementById('replay-data').textContent),s=data.summary,rows=data.draws,select=el.querySelector('select');
 select.innerHTML='<option value="learned">Learned assignment</option><option value="length">Length assignment</option>'+rows.map(r=>`<option value="${r.draw}">Recorded shuffle ${r.draw}</option>`).join('');
 function render(){const key=select.value,ref=s.exact_reference.learned,base=s.primary.learned.reference_norm;let norm,cos,ratio,diff,label;
 if(key==='learned'){norm=ref.residual_norm_over_binary_norm;cos=1;ratio=ref.observed_over_expected_squared_norm;diff=0;label='Observed learned assignment.';}
 else if(key==='length'){const l=s.exact_reference.length;norm=l.residual_norm_over_binary_norm;cos=s.residual_cross_rule.cosine;ratio=l.observed_over_expected_squared_norm;diff=s.length_vs_learned.relative_difference;label='Observed length assignment. Ratio uses its own exact expectation; no length shuffles were sampled.';}
 else {const r=rows.find(r=>r.draw===Number(key));norm=r.residual_norm/base;cos=r.residual_cosine;ratio=r.residual_squared_norm/ref.exact_expected_squared_norm;diff=r.full_relative_difference;label=`Recorded shuffle ${key}: penalties reassigned only among incorrect completions within each prompt.`;}
 el.querySelector('#replay-values').innerHTML=[['Residual norm / binary norm',(norm*100).toFixed(2)+'%'],['Residual cosine with learned',cos.toFixed(4)],['Squared norm / own expectation',ratio.toFixed(4)+'×'],['Full-gradient change / learned norm',(diff*100).toFixed(2)+'%']].map(([a,b])=>`<div><dt>${a}</dt><dd>${b}</dd></div>`).join('');
 el.querySelector('#replay-state').textContent=label;el.dataset.selection=key;
 }
 select.addEventListener('change',render);render();el.hidden=false;
})();
