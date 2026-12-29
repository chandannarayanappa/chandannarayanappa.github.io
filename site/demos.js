'use strict';
const el = id=>document.getElementById(id);
function classify(){
  const input=el('question').value.trim();
  const result=predict(input);
  el('team').textContent=!input?'Enter a ticket':result.team==='review'?'Human review':result.team;
  el('reason').textContent=!input?'Try an example below.':result.reason||'The classifier and the closest example agree.';
  el('evidence').textContent=result.example?'Closest example — “'+result.example+'”':'';
}
el('question').addEventListener('input',classify);
document.querySelectorAll('[data-ticket]').forEach(button=>button.onclick=()=>{
  el('question').value=button.dataset.ticket;
  classify();
});
classify();

// Playback of the lost acknowledgement scenario in projects/relay/demo.py.
const frames=[
  ['—','Ready','—','The source will publish three stock updates. Step through the deliveries to see why a retry is safe.'],
  ['8','ACK lost','8','The replica saves version 1, but the response disappears. The worker schedules a retry.'],
  ['11','Sent v2','11','Version 2 arrives while the first delivery waits for its retry.'],
  ['14','Sent v3','14','The replica now has 14 units. One old message is still waiting.'],
  ['14','Retry v1','14','The replica recognizes the first event ID and ignores the duplicate. A version check also protects against unseen older events.']
];
let position=0;
function draw(){
  const row=frames[position];
  ['source','bus','replica','story'].forEach((id,i)=>el(id).textContent=row[i]);
  el('count').textContent=position+' / 4';
  el('step').textContent=['Send update','Send version 2','Send version 3','Retry version 1','Start again'][position];
  el('back').disabled=position===0;
  el('flow').dataset.step=position;
  document.querySelectorAll('.marks span').forEach((m,i)=>m.classList.toggle('done',i<position));
}
el('step').onclick=()=>{position=(position+1)%frames.length;draw()};
el('back').onclick=()=>{position=Math.max(0,position-1);draw()};
draw();

