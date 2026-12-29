'use strict';
(()=>{
// Synthetic fixtures mirror projects/triage/{challenge,eval}.tsv.
const cases={
  "challenge": [
    [
      "identity",
      "Cannot sign in after password change"
    ],
    [
      "identity",
      "SSO login redirects repeatedly"
    ],
    [
      "payments",
      "Refund pending for cancelled purchase"
    ],
    [
      "payments",
      "Duplicate card payment on statement"
    ],
    [
      "storage",
      "Database disk full again"
    ],
    [
      "storage",
      "Postgres locks blocked write transactions"
    ],
    [
      "messaging",
      "Queue workers stopped polling"
    ],
    [
      "messaging",
      "Dead letter queue growing"
    ],
    [
      "review",
      "Conference room needs new screen"
    ],
    [
      "review",
      "Where is the cafeteria"
    ],
    [
      "review",
      "Password reset for payroll"
    ],
    [
      "review",
      "SQL timeout and checkout payment errors"
    ]
  ],
  "eval": [
    [
      "identity",
      "Login loops after SSO"
    ],
    [
      "identity",
      "Password reset link has expired"
    ],
    [
      "identity",
      "API rejects my OAuth token"
    ],
    [
      "identity",
      "MFA code fails"
    ],
    [
      "payments",
      "Checkout shows payment timeout"
    ],
    [
      "payments",
      "Card refund still pending"
    ],
    [
      "payments",
      "Invoice has duplicate charge"
    ],
    [
      "payments",
      "My bank shows two debits"
    ],
    [
      "storage",
      "Postgres query blocked by locks"
    ],
    [
      "storage",
      "Database replica shows lag"
    ],
    [
      "storage",
      "SQL queries suddenly slow"
    ],
    [
      "storage",
      "Too many connections to database"
    ],
    [
      "messaging",
      "Messages delayed in queue"
    ],
    [
      "messaging",
      "Growing topic consumer lag"
    ],
    [
      "messaging",
      "Subscription missing events"
    ],
    [
      "messaging",
      "Worker idle with large backlog"
    ],
    [
      "review",
      "Please order a new desk"
    ],
    [
      "review",
      "Login and payment both fail"
    ],
    [
      "review",
      "Laptop screen broken"
    ],
    [
      "review",
      "Queue backlog and database locks"
    ],
    [
      "review",
      "Can I take Friday off"
    ],
    [
      "review",
      "Please help"
    ],
    [
      "review",
      "Office lights flickering"
    ],
    [
      "review",
      "Payroll portal password reset"
    ]
  ]
};
const get=id=>document.getElementById(id);
const name=team=>team==='review'?'human review':team;
function render(){
 const data=cases[get('corpus').value], threshold=Number(get('gap').value);
 let routed=0, correct=0;
 const list=get('predictions');
 list.replaceChildren();
 for(const [expected,ticket] of data){
   const {team,reason}=predict(ticket,threshold);
   if(team!=='review'){routed++;if(expected===team)correct++;}
   const li=document.createElement('li');
   const title=document.createElement('strong');
   title.textContent=ticket;
   li.append(title,document.createElement('br'),name(team)+' · expected '+name(expected)+(reason?' · '+reason:''));
   if(team!==expected)li.className='miss';
   list.append(li);
 }
 const metrics=get('numbers');
 metrics.replaceChildren();
 for(const [label,value] of [['Suggested',routed],['Wrong team',routed-correct],['For review',data.length-routed]]){
   const el=document.createElement('div');
   const n=document.createElement('b');
   n.textContent=value;
   el.append(n,label);
   metrics.append(el);
 }
 get('finding').textContent=routed?correct+' of '+routed+' suggestions matched the labels ('+Math.round(100*correct/routed)+'% precision). The classifier suggested a team for '+Math.round(100*routed/data.length)+'% of tickets.':'All tickets went to review. With no suggestions, precision is undefined.';
}
for(const id of ['corpus','gap'])get(id).addEventListener('change',render);
render();
document.querySelector('.bench').hidden=false;
})();
