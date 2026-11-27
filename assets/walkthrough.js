/* Reader-controlled walkthrough. No changes to the underlying calculation. */
(()=>{'use strict';const root=document.getElementById('calculator');if(!root)return;
 const stages=[...root.querySelectorAll('.chart-stage')],reduced=matchMedia('(prefers-reduced-motion: reduce)');
 const panel=document.createElement('div');panel.className='walkthrough';
 panel.innerHTML='<div class="step-controls" role="group" aria-label="Follow the calculation"><button type="button" id="walk-prev" aria-label="Previous step">Previous</button><button type="button" id="walk-play" aria-pressed="false">Play the steps</button><button type="button" id="walk-next" aria-label="Next step">Next</button><button type="button" id="walk-all">Show all</button></div><p id="walk-note" aria-live="polite"></p>';
 stages[0].before(panel);const play=panel.querySelector('#walk-play'),note=panel.querySelector('#walk-note');let index=-1,timer=null,playing=false;
 const messages=['1 / 3 · Start with the rewards. Correctness stays fixed; the penalty changes the two failures.','2 / 3 · Subtract each group mean. Every solution is now compared with its own group.','3 / 3 · Divide by each standard deviation. With equal penalties, the advantage direction stays the same.','Follow the same four solutions through rewards, centering and normalization.'];
 function paint(){root.dataset.walkStep=String(index);stages.forEach((s,i)=>{s.classList.toggle('step-active',i===index);s.classList.toggle('step-muted',index>=0&&i!==index);});note.textContent=index===2&&Number(root.querySelector('#spread').value)>0?'3 / 3 · Divide by each standard deviation. Unequal penalties preserve a distinction between the two failures.':messages[index<0?3:index];if(index===2&&Number(root.querySelector('#beta').value)===0)note.textContent='3 / 3: With zero penalty strength, binary and shaped advantages coincide.';if(root.querySelector('#beta').disabled&&index>=0)note.textContent=`${index+1} / 3 · With no correct reference, shaping is inactive. Both task-reward advantage vectors are zero.`;panel.querySelector('#walk-prev').disabled=index<=0;panel.querySelector('#walk-next').disabled=index===2;play.textContent=playing?'Pause':index===2?'Replay the steps':'Play the steps';play.setAttribute('aria-pressed',String(playing));root.dataset.walkPlaying=String(playing);}
 function stop(){clearTimeout(timer);timer=null;playing=false;paint();}
 function schedule(){clearTimeout(timer);if(!playing)return;timer=setTimeout(()=>{if(index>=2){stop();return;}index++;paint();schedule();},2300);}
 play.addEventListener('click',()=>{if(playing){stop();return;}if(index<0||index===2)index=0;playing=true;paint();schedule();});
 panel.querySelector('#walk-next').addEventListener('click',()=>{stop();index=Math.min(2,index+1);paint();});
 panel.querySelector('#walk-prev').addEventListener('click',()=>{stop();index=Math.max(0,index-1);paint();});
 panel.querySelector('#walk-all').addEventListener('click',()=>{stop();index=-1;paint();});
 root.addEventListener('input',()=>{stop();paint();});root.addEventListener('change',()=>{stop();paint();});
 root.addEventListener('click',e=>{if(!panel.contains(e.target)){stop();paint();}});
 new IntersectionObserver(entries=>{if(!entries[0].isIntersecting&&playing)stop();}).observe(panel);
 document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});reduced.addEventListener('change',stop);paint();
})();
