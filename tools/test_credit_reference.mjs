// Independent accounting reference model. Not an EU4 adapter, not a released loan mechanic.
function step(s,a){const n=JSON.parse(JSON.stringify(s));const bad=()=>{throw Error("ineligible "+a.kind)};const int=x=>Number.isSafeInteger(x)&&x>0;
 if(!["offer","accept","decline","repay","default","cancel_offer"].includes(a.kind))bad();
 if(a.kind==="offer"){if(n.stage!=="idle"||!int(a.principal)||a.principal>100||!Number.isSafeInteger(a.fee)||a.fee<0||a.fee>5||n.lender<a.principal)bad();n.stage="offered";n.principal=a.principal;n.fee=a.fee}
 if(a.kind==="cancel_offer"||a.kind==="decline"){if(n.stage!=="offered")bad();n.stage="closed"}
 if(a.kind==="accept"){if(n.stage!=="offered"||!a.consent||!a.eligible||n.lender<n.principal)bad();n.lender-=n.principal;n.borrower+=n.principal;n.stage="active"}
 if(a.kind==="repay"){if(n.stage!=="active"||n.borrower<n.principal+n.fee)bad();n.borrower-=n.principal+n.fee;n.lender+=n.principal+n.fee;n.stage="closed"}
 if(a.kind==="default"){if(n.stage!=="active"||!a.due)bad();n.stage="defaulted";n.loss=n.principal}
 if(n.lender<0||n.borrower<0||n.lender+n.borrower!==s.lender+s.borrower)throw Error("conservation");return n}
function test(){let checks=0;const assert=b=>{if(!b)throw Error("assert");checks++};const bad=(s,a)=>{const snap=JSON.stringify(s);let fail=false;try{step(s,a)}catch{fail=true}assert(fail);assert(JSON.stringify(s)===snap)};
 for(const cash of [0,25,100,200])for(const p of [1,25,100])for(const fee of [0,5]){
 const s={stage:"idle",lender:cash,borrower:100,principal:0,fee:0,loss:0};const a={kind:"offer",principal:p,fee};
 if(cash<p){bad(s,a);continue}const offer=step(s,a);assert(offer.lender===cash&&offer.borrower===100);bad(offer,{kind:"accept",consent:false,eligible:true});bad(offer,{kind:"accept",consent:true,eligible:false});
 const closed=step(offer,{kind:"decline"});assert(closed.stage==="closed"&&closed.lender===cash);bad(closed,{kind:"accept",consent:true,eligible:true});
 const active=step(offer,{kind:"accept",consent:true,eligible:true});assert(active.lender===cash-p&&active.borrower===100+p);bad(active,{kind:"accept",consent:true,eligible:true});bad(active,{kind:"default",due:false});
 const repaid=step(active,{kind:"repay"});assert(repaid.lender===cash+fee&&repaid.borrower===100-fee);bad(repaid,{kind:"repay"});const def=step(active,{kind:"default",due:true});assert(def.loss===p&&def.stage==="defaulted");bad(def,{kind:"repay"});
 const poor={...active,borrower:0};bad(poor,{kind:"repay"});
 }return checks}
console.log('Credit model assertions:',test());
