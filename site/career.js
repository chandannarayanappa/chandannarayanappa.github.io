'use strict';
const byId = id => document.getElementById(id);
const stages = [
  ['Which team should investigate?', 'A trace points to our service. Claude suggests our team and an engineer confirms ownership.', 'Local error', 'Our team', 'Confirm', 'Next example →'],
  ['Follow the downstream call', 'Our service responded, but the next call timed out. Claude suggests a downstream team. An engineer checks the trace before routing the ticket.', 'Timeout', 'Other team', 'Review', 'Next example →'],
  ['When evidence is missing', 'The ticket alone cannot establish ownership. The engineer requests more context before assigning it.', 'Missing', 'No owner', 'Investigate', 'Start again']
];
const sim = document.querySelector('.sim');
const steps = Array.from(sim.querySelectorAll('[data-stage]'));
let stage = 0;
function setStep(index) {
  stage = index;
  sim.dataset.active = String(stage);
  steps.forEach((button,i) => button.setAttribute('aria-pressed',String(i===stage)));
  ['actionTitle','explain','signal','suggestion','decision','advance'].forEach((id,i) => {
    byId(id).textContent=stages[stage][i];
  });

}
steps.forEach((button,i) => button.onclick=()=>setStep(i));
byId('advance').onclick=()=>setStep((stage+1)%3);
setStep(0);
sim.querySelectorAll('[hidden]').forEach(node=>node.hidden=false);


const links = [...document.querySelectorAll('.jump a')];
const targets = links.map(a=>byId(a.hash.slice(1)));
function currentRole(){
  const active=targets.filter(t=>t.getBoundingClientRect().top<=Math.max(100,innerHeight*.3)).pop() || targets[0];
  for(const a of links){
    if(a.hash==='#'+active.id) a.setAttribute('aria-current','location');
    else a.removeAttribute('aria-current');
  }
}
const orchestration=byId('orchestration');
function revealStory(){if(location.hash==='#orchestration')orchestration.open=true;}
window.addEventListener('hashchange',revealStory);
document.querySelector('.impact a[href="#orchestration"]').addEventListener('click',reveal=>{orchestration.open=true;});
revealStory();
window.addEventListener('scroll',currentRole,{passive:true});
window.addEventListener('resize',currentRole);
currentRole();
