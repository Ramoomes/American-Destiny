// Offline review compiler. Node 24; no emitted game script.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
function compileDraft(specs,blueprint,pilot){
 const safe=/^ad_[a-z0-9_]+$/; const ids=new Set(),layout=new Set(),by=new Map(),plan=new Map();
 const native={stability:"integer",treasury:"integer",is_subject:"boolean",is_at_war:"boolean"};
 const rewards={ADM:"add_adm_power",DIP:"add_dip_power",MIL:"add_mil_power",TREASURY:"add_treasury",PRESTIGE:"add_prestige"};
 for(const x of blueprint.missions){if(!safe.test(x.id)||plan.has(x.id))throw Error("invalid/duplicate blueprint ID");plan.set(x.id,x)}
 for(const m of specs.missions){if(!safe.test(m.id)||by.has(m.id)||!plan.has(m.id)||m.emit!==false||m.reward_once_flag!==m.id+"_rewarded")throw Error("invalid spec "+m.id);by.set(m.id,m)}
 if(by.size!==plan.size)throw Error("missing spec");
 const pilotMap=new Map(pilot.missions.map(x=>[x.id,x]));
 const rows=[];
 for(const [id,m] of by){const p=plan.get(id),unknown=[];const lines=[];
 for(const c of m.conditions){if(!Object.hasOwn(native,c.key)){unknown.push(c.key);continue}const t=native[c.key];if(t==="boolean"?(typeof c.value!=="boolean"||c.comparison!=="equals"):(!Number.isInteger(c.value)||c.value<0||c.comparison!=="min"))throw Error("invalid condition "+id+" "+c.key);lines.push(c.key+" = "+(t==="boolean"?(c.value?"yes":"no"):c.value))}
 let cost=0;const rr=[];
 for(const r of m.rewards){if(!Object.hasOwn(rewards,r.key)||!Number.isInteger(r.value)||r.kind!=="one_time"||r.scope!=="country"||r.approved!==false||Math.abs(r.value)>10000||r.key!=="TREASURY"&&r.value<0)throw Error("invalid reward "+id);if(r.key==="TREASURY"){if(r.value>0)throw Error("unexpected free treasury");cost-=r.value}rr.push(rewards[r.key]+" = "+r.value)}
 if(cost&&!m.conditions.some(c=>c.key==="treasury"&&c.value>=cost&&c.comparison==="min"))throw Error("unguarded cost "+id);
 for(const pre of p.prerequisites){const pred=plan.get(pre);if(!pred||pred.eligibility!==p.eligibility||pred.layout.row>=p.layout.row)throw Error("invalid prerequisite "+id)}
 const cell=[p.eligibility,p.layout.slot,p.layout.row].join(":");if(layout.has(cell))throw Error("duplicate cell "+cell);layout.add(cell);
 const old=pilotMap.get(id);
 if(old){const orig=Object.entries(old.conditions).map(([k,v])=>k+" = "+(typeof v==="boolean"?(v?"yes":"no"):v));const oldRewards=Object.entries(old.rewards).map(([k,v])=>k+" = "+v);if(JSON.stringify(orig)!==JSON.stringify(lines)||JSON.stringify(oldRewards)!==JSON.stringify(rr)||unknown.length||m.event!==(old.event||null))throw Error("pilot drift "+id);}
 rows.push({id,eligibility:p.eligibility,phase:p.phase,known_condition_preview:lines,unresolved:[...new Set(unknown)],reward_preview:rr,prerequisites:p.prerequisites,status:old?"FROZEN_PILOT":unknown.length?"BLOCKED_ADAPTER":"SYNTAX_CANDIDATE_ONLY",release_enabled:false});
 }
 for(const id of pilotMap.keys())if(!by.has(id))throw Error("lost pilot");
 return {schema:1,policy:"Review IR only, not installable PDXScript. Unknown conditions are never replaced by always=yes; all rows release disabled. Pilot exact conditions/rewards/event preserved; blueprint positions are not native slots.",missions:rows,counts:Object.fromEntries(["FROZEN_PILOT","BLOCKED_ADAPTER","SYNTAX_CANDIDATE_ONLY"].map(s=>[s,rows.filter(r=>r.status===s).length]))};
}
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const read=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8'));
const result=compileDraft(read('data/mission-specifications-v03.json'),read('data/mission-blueprint-v02.json'),read('data/g2-native-pilot.json'));
const output=JSON.stringify(result,null,2)+'\n';
if(process.argv.includes('--check')){if(output!==fs.readFileSync(path.join(root,'data/mission-compiler-preview-v05.json'),'utf8'))throw Error('stale preview');console.log(result.counts)}else console.log(output);
