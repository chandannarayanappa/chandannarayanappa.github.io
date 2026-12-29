'use strict';
(()=>{
  const sizes=[85,100,115,130,150,175,200], key='cn-reading-size';
  let pos=1;
  const read=()=>{try{const stored=sizes.indexOf(Number(localStorage.getItem(key)));if(stored>=0)pos=stored;}catch{}};
  const dock=document.createElement('div');
  dock.className='sizebar';
  dock.lang='en';
  dock.setAttribute('role','group');
  dock.setAttribute('aria-label','Text size');
  dock.innerHTML='<div><span>Text size</span><button type="button" aria-label="Decrease text size">A−</button><button type="button" aria-label="Reset text size to 100%"><output aria-live="polite"></output> · Reset</button><button type="button" aria-label="Increase text size">A+</button></div>';
  const [minus,reset,plus]=dock.querySelectorAll('button');
  const root=document.documentElement;
  function apply(){
    root.dataset.scale=sizes[pos];
    root.classList.toggle('enlarged',pos>1);
    dock.querySelector('output').textContent=sizes[pos]+'%';
    minus.disabled=pos===0;
    plus.disabled=pos===sizes.length-1;
    reset.disabled=pos===1;
  }
  function change(n){
    const anchor=document.elementFromPoint(innerWidth*.45,Math.min(125,innerHeight*.35))?.closest('p,h1,h2,h3,h4,summary,li,article,.caseitem');
    const top=anchor?.getBoundingClientRect().top;
    pos=n;
    apply();
    if(anchor && scrollY>55)window.scrollBy({top:anchor.getBoundingClientRect().top-top,behavior:'instant'});
    try{localStorage.setItem(key,String(sizes[pos]));}catch{}
  }
  minus.onclick=()=>change(pos-1);
  plus.onclick=()=>change(pos+1);
  reset.onclick=()=>change(1);
  read();apply();document.body.prepend(dock);
  window.addEventListener('pageshow',()=>{read();apply()});
})();
