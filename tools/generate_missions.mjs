// American Destiny G2-Static. Node.js, no dependencies.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
function compile(data){
 const fail=m=>{throw Error(m)}, id=/^ad_[a-z0-9_]+$/, cond={is_subject:"bool",is_at_war:"bool",stability:"int",treasury:"int"}, reward={add_prestige:10,add_adm_power:30,add_dip_power:30,add_treasury:100};
 if(data.schema!==1||!id.test(data.series)||data.icon!=="mission_assemble_an_army"||!Array.isArray(data.missions)||!data.missions.length)fail("manifest header");
 const map=new Map(),grid=new Set();
 for(const m of data.missions){if(!id.test(m.id)||map.has(m.id))fail("duplicate/invalid id "+m.id);if(!Number.isInteger(m.slot)||m.slot<1||m.slot>5||!Number.isInteger(m.row)||m.row<1)fail("grid");const k=m.slot+":"+m.row;if(grid.has(k))fail("duplicate grid "+k);grid.add(k);map.set(m.id,m);
 if(!/^HB-[A-Z][0-9]+$/.test(m.history)||!Array.isArray(m.prereq)||new Set(m.prereq).size!==m.prereq.length)fail("history/prereq");
 for(const loc of [m.title,m.desc])for(const l of ["en","ru"]){if(typeof loc?.[l]!=="string"||!loc[l].trim()||/[\r\n"\\]/.test(loc[l]))fail("localization "+m.id)}
 for(const [k,v] of Object.entries(m.conditions)){if(!Object.hasOwn(cond,k)||(cond[k]==="bool"?typeof v!=="boolean":!Number.isInteger(v)||v<0))fail("unsupported trigger "+k)}
 for(const [k,v] of Object.entries(m.rewards)){if(!Object.hasOwn(reward,k)||!Number.isInteger(v)||Math.abs(v)>reward[k]||(k==="add_treasury"&&v>0))fail("unsupported reward "+k)}
 if(m.event&&m.event!=="american_destiny.1")fail("event id");
 }
 const visited=new Set(),active=new Set();function visit(k){if(active.has(k))fail("cycle "+k);if(visited.has(k))return;active.add(k);const m=map.get(k);for(const p of m.prereq){if(!map.has(p))fail("unknown prerequisite "+p);visit(p);if(map.get(p).row>=m.row)fail("prerequisite must be above "+k)}active.delete(k);visited.add(k)}for(const k of map.keys())visit(k);
 const fmt=(k,v)=>k+" = "+(typeof v==="boolean"?(v?"yes":"no"):v);
 const groups=new Map();for(const m of data.missions){if(!groups.has(m.slot))groups.set(m.slot,[]);groups.get(m.slot).push(m)}
 let script="# G2 STATIC CANDIDATE - NOT GAME TESTED\n";
 for(const [slot,ms] of [...groups].sort((a,b)=>a[0]-b[0])){script+=`${data.series}_${slot} = {\n    slot = ${slot}\n    generic = no\n    ai = no\n    potential = { tag = USA }\n`;for(const m of ms.sort((a,b)=>a.row-b.row)){script+=`    # ${m.history}; numbers are provisional\n    ${m.id} = {\n        icon = ${data.icon}\n        position = ${m.row}\n        required_missions = { ${m.prereq.join(" ")} }\n        trigger = {\n${Object.entries(m.conditions).map(([k,v])=>"            "+fmt(k,v)).join("\n")}\n        }\n        effect = {\n            if = {\n                limit = { NOT = { has_country_flag = ${m.id}_rewarded } }\n                set_country_flag = ${m.id}_rewarded\n${Object.entries(m.rewards).map(([k,v])=>"                "+fmt(k,v)).join("\n")}${m.event?"\n                country_event = { id = "+m.event+" }":""}\n            }\n        }\n    }\n`};script+="}\n"};
 const locale={};for(const [l,lang] of [["en","english"],["ru","russian"]]){locale[l]="\ufeffl_"+lang+":\n"+data.missions.map(m=>` ${m.id}_title:0 "${m.title[l]}"\n ${m.id}_desc:0 "${m.desc[l]}"`).join("\n")+"\n"}
 return {script,locale};
}
function selfTest(data){const clone=x=>JSON.parse(JSON.stringify(x));let passed=[];const a=compile(data);if(a.script!==compile(data).script)throw Error("nondeterministic");passed.push("deterministic generation");if((a.script.match(/_rewarded\n/g)||[]).length!==data.missions.length)throw Error("reward guard count");passed.push("reward guard per mission");if(data.missions.some(m=>!a.locale.en.includes(m.id+"_title")||!a.locale.ru.includes(m.id+"_desc")))throw Error("localization");passed.push("RU/EN coverage");for(const [name,mutate] of [["duplicate id",x=>x.missions[1].id=x.missions[0].id],["duplicate position",x=>x.missions[1].row=x.missions[0].row],["unknown prerequisite",x=>x.missions[1].prereq=["ad_missing"]],["cycle",x=>x.missions[0].prereq=[x.missions[1].id]],["unsupported trigger",x=>x.missions[0].conditions.fake_key=1],["excess reward",x=>x.missions[0].rewards.add_prestige=100],["invalid localization",x=>x.missions[0].title.en='a"b']]){let d=clone(data);mutate(d);let rejected=false;try{compile(d)}catch(e){rejected=true}if(!rejected)throw Error("accepted bad fixture "+name);passed.push(name+" rejected")}return passed;}
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const data=JSON.parse(fs.readFileSync(path.join(root,'data/g2-missions.json'),'utf8'));
const checks=selfTest(data); console.log(checks.join('\n'));
const out=compile(data);
if(process.argv.includes('--write')){
 const dir=path.join(root,'prototype/g2-static');
 const files={'missions/ad_g2_missions.txt':out.script,'localisation/ad_g2_missions_l_english.yml':out.locale.en,'ru-source/ad_g2_missions_l_russian.yml':out.locale.ru};
 for(const [p,s] of Object.entries(files)){const dest=path.join(dir,p);fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,s,'utf8');}
} else if(process.argv.includes('--check')) {for(const [p,s] of Object.entries({'missions/ad_g2_missions.txt':out.script,'localisation/ad_g2_missions_l_english.yml':out.locale.en,'ru-source/ad_g2_missions_l_russian.yml':out.locale.ru})){if(fs.readFileSync(path.join(root,'prototype/g2-static',p),'utf8')!==s)throw Error('stale generated file '+p)}}
