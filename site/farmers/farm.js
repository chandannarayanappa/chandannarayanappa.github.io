'use strict';
const byId = id => document.getElementById(id);
let en = false, sample = false, selected = null;
const tr = (kn, english) => en ? english : kn;
const money = paise => (paise < 0 ? '−' : '') + '₹' +
  (Math.abs(paise)/100).toLocaleString('en-IN', {maximumFractionDigits:2});
const buyer = id => tr('ಖರೀದಿದಾರ ', 'Buyer ') + id;
function add(parent, tag, text = '') {
  const element = document.createElement(tag);
  element.textContent = text;
  parent.append(element);
  return element;
}
for (const id of ['A','B']) {
  const group = add(byId('buyers'), 'fieldset');
  add(group, 'legend', buyer(id)).dataset.en = 'Buyer ' + id;
  for (const [key, kn, english] of [['price','ದರ (₹)','Price (₹)'],['trip','ಸಾಗಣೆ (₹)','Transport (₹)'],
                                     ['fees','ಇತರ ವೆಚ್ಚ (₹)','Other costs (₹)']]) {
    const label = add(group,'label');
    add(label,'span',kn).dataset.en = english;
    const field = add(label,'input');
    Object.assign(field,{id:key+id,type:'number',min:'0',max:'9999999.99',step:'0.01',inputMode:'decimal'});
  }
}
const fields = [...document.querySelectorAll('input[type=number]')];
function calculate() {
  const output = byId('result');
  output.replaceChildren();
  if (sample) add(output,'p',tr('ಉದಾಹರಣೆಯ ದರಗಳನ್ನು ಪರಿಶೀಲಿಸಿ','Started from sample data · Check all entries'));
  const amounts = fields.map(f => Math.round(f.valueAsNumber*100));
  if (fields.some(f => !f.validity.valid || !/^\d{1,7}(\.\d{1,2})?$/.test(f.value)) ||
      [0,1,4].some(i => amounts[i] <= 0)) {
    add(output,'span',tr('ತೂಕ, ದರ ಮತ್ತು ಎಲ್ಲ ವೆಚ್ಚಗಳನ್ನು ತುಂಬಿ. ವೆಚ್ಚ ಇಲ್ಲದಿದ್ದರೆ 0 ಬಳಸಿ.',
                         'Enter positive weight and prices. Enter 0 for any cost that does not apply.'));
    return;
  }
  const [weight,a,t,u,b,v,w] = amounts;
  const divisor = BigInt(100 * Number(byId('unit').value));
  function net(price,cost) {
    const numerator = BigInt(weight)*BigInt(price) - BigInt(cost)*divisor;
    const positive = numerator >= 0n;
    return (positive ? 1 : -1)*Number(((positive ? numerator : -numerator)+divisor/2n)/divisor);
  }
  const first = net(a,t+u), second = net(b,v+w);
  const diff = Math.abs(first-second);
  add(output,'strong',diff===0 ? tr('ಎರಡೂ ಸಮಾನ','Equal proceeds') :
      buyer(first>second?'A':'B')+' · '+money(diff)+tr(' ಹೆಚ್ಚು',' more'));
  add(output,'div','A  '+money(first)+'   /   B  '+money(second));
  if (Math.min(first,second)<0) add(output,'p',tr('ಋಣಾತ್ಮಕ ಮೊತ್ತ ಎಂದರೆ ವೆಚ್ಚವು ಮಾರಾಟದ ಮೊತ್ತಕ್ಕಿಂತ ಹೆಚ್ಚು.',
    'A negative value means costs exceed sale proceeds.'));
}
for (const field of fields) field.addEventListener('input', calculate);
byId('unit').onchange = () => {
  for(const key of ['priceA','priceB']) {
    const f = byId(key);
    if (!f.value) continue;
    const converted = f.valueAsNumber * (byId('unit').value==='1' ? 0.01 : 100);
    const exact = Math.abs(converted*100-Math.round(converted*100)) < 0.00001;
    f.value = exact && converted <= 9999999.99 ? converted.toFixed(2) : '';
  }
  calculate();
};
byId('example').onclick = () => {
  sample = true;
  byId('unit').value = '100';
  fields.forEach((f,i) => f.value = [500,2400,400,100,2600,1600,150][i]);
  calculate();
  byId('result').scrollIntoView({block:'nearest'});
};
byId('reset').onclick = () => {
  sample = false;
  fields.forEach(f => f.value = '');
  byId('unit').value='100';
  calculate();
  byId('kg').scrollIntoView({block:'center'});
};
function grams(s) {
  const set = new Set();
  for(let i=0;i<s.length-2;i++) set.add(s.slice(i,i+3));
  return set;
}
function match(text) {
  const q = text.toLowerCase().trim(), a = grams(q);
  return Object.keys(resources).filter(key => resources[key].examples.some(term => {
    term = term.toLowerCase();
    if (/^[a-z ]+$/.test(term)) {
      if ((' '+q.replace(/[^a-z]+/g,' ')+' ').includes(' '+term+' ')) return true;
      if (term.length < 6) return false;
    } else if (q.includes(term)) return true;
    const b = grams(term);
    const common = [...a].filter(x => b.has(x)).length;
    return common > 0 && common/(a.size+b.size-common) >= 0.48;
  }));
}
function show(keys) {
  selected = keys;
  const cards = byId('cards');
  cards.replaceChildren();
  if (!keys.length) add(cards,'p',tr('ಮೇಲಿನ ವಿಷಯಗಳಲ್ಲಿ ಒಂದನ್ನು ಆರಿಸಿ.','Please choose one of the topics above.'));
  for(const key of keys) {
    const entry = resources[key], card = add(cards,'article');
    add(card,'h3',entry.title[Number(en)]);
    add(card,'p',entry.note[Number(en)]);
    add(card,'a',tr('ಅಧಿಕೃತ ಜಾಲತಾಣ →','Official website →')).href = entry.url;
  }
  cards.scrollIntoView({block:'nearest'});
}
byId('ask').onclick = () => show(match(byId('question').value));
byId('question').onkeydown = e => {if(e.key==='Enter' && !e.isComposing) byId('ask').click();};
byId('question').oninput = () => { selected=null; byId('cards').replaceChildren(); };
for(const b of document.querySelectorAll('[data-topic]')) b.onclick = () => { byId('question').value=''; show([b.dataset.topic]); };
for(const e of document.querySelectorAll('[data-en]')) e.dataset.kn = e.textContent;
byId('language').onclick = () => {
  en = !en;
  document.documentElement.lang = en?'en':'kn';
  for(const e of document.querySelectorAll('[data-en]')) e.textContent = tr(e.dataset.kn,e.dataset.en);
  byId('language').lang = en?'kn':'en';
  byId('language').textContent = tr('English','ಕನ್ನಡ');
  byId('question').placeholder = tr('ಉದಾ. ನಾಳೆ ಮಳೆ ಬರಬಹುದೇ?','e.g. Where can I find a rain forecast?');
  calculate();
  if (selected) show(selected);
};
calculate();

document.querySelector('header').hidden = false;
document.querySelector('main').hidden = false;
byId('fallback').hidden = true;
if (location.hash === '#sante' || location.hash === '#raita') byId(location.hash.slice(1)).scrollIntoView();
