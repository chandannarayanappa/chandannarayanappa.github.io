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
function predict(text, minGap=.15) {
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
    gap<minGap ? 'Two teams scored too closely.' :
    label!==ranked[0].label ? 'The nearest example suggests a different team.' : '';
  return {team:reason?'review':label,reason,example:max>0?example:''};
}
