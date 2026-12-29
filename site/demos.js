'use strict';
// Use the fitted TF-IDF and logistic regression parameters from projects/triage.
const termIndex = new Map(model.terms.map((term,i)=>[term,i]));
const stopWords = new Set(model.stop);
function vector(text) {
  const clean = text.replace(/\S+@\S+|https?:\/\/\S+|\b\d{5,}\b/g,' ').toLowerCase();
  const tokens = (clean.match(/[a-z]+/g)||[]).filter(word=>!stopWords.has(word));
  const known = tokens.filter(t=>termIndex.has(t)).length;
  const terms = tokens.concat(tokens.slice(1).map((w,i)=>tokens[i]+' '+w));
  const freq = Array(model.terms.length).fill(0);
  for (const term of terms) if(termIndex.has(term)) freq[termIndex.get(term)]++;
  const values = freq.map((n,i)=>n ? (1+Math.log(n))*model.idf[i] : 0);
  const norm = Math.hypot(...values)||1;
  return {features:values.map(n=>n/norm),known,coverage:known/(tokens.length||1)};
}
const samples = model.samples.map(([,text])=>vector(text).features);
function predict(text) {
  const {features,known,coverage} = vector(text);
  const dot = v=>v.reduce((sum,n,i)=>sum+n*features[i],0);
  const exp = model.weights.map((row,i)=>Math.exp(dot(row)+model.bias[i]));
  const total = exp.reduce((a,b)=>a+b);
  const ranked = exp.map((n,i)=>({score:n/total,label:model.labels[i]})).sort((a,b)=>b.score-a.score);
  const gap = ranked[0].score-ranked[1].score;
  const similarity = samples.map(dot);
  const max = Math.max(...similarity);
  const [label,example] = model.samples[similarity.lastIndexOf(max)];
  const reason = Math.round(max*1000)<250 ? 'No close training example.' :
    known<2 || coverage<.6 ? 'Too few familiar words.' :
    gap<.15 ? 'Two teams scored too closely.' :
    label!==ranked[0].label ? 'The nearest example suggests a different team.' : '';
  return {team:reason?'review':label,reason,example:max>0?example:''};
}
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

