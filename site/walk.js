'use strict';
const diagram=document.querySelector('.walk');
const stops=[...diagram.querySelectorAll('[data-i]')];
function highlight(selected){
  for (const item of stops){
    const active=item===selected;
    document.querySelector(item.hash).hidden=!active;
    if(active) item.setAttribute('aria-current','step');
    else item.removeAttribute('aria-current');
  }
}
for(const item of stops) item.addEventListener('click',event=>{
  if(event.ctrlKey||event.metaKey||event.shiftKey||event.altKey)return;
  event.preventDefault();
  highlight(item);
});
function restore(){highlight(stops.find(a=>a.hash===location.hash)||stops[0]);}
window.addEventListener('hashchange',restore);
restore();
