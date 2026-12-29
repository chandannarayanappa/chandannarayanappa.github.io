'use strict';
(()=>{
 const allowed=document.getElementById('permitted'),suggestion=document.getElementById('proposed');
 function run(){
  const options=allowed.value, pick=suggestion.value;
  const valid=pick?options.includes(pick):!options;
  const result=document.getElementById('verdict');
  result.className=valid?'ok':'miss';
  result.textContent=pick?(valid?'Allowed. Strategy '+pick+' is available. Its suitability still needs review.':'Blocked. Strategy '+pick+' is unavailable. '+(options?'Check strategy A instead.':'Defer to a person.')):(valid?'Correct deferral. No strategy is available.':'Review needed. An available option went unaddressed.');
 }
 allowed.onchange=suggestion.onchange=run;
 run();
 document.querySelector('.bench').hidden=false;
})();
