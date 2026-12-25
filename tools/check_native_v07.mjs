// Reproduce v0.7 candidate files from frozen v0.6 and typed draft; not a native semantic validator.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
function generate(m,prev,en,ru){
const safe=/^ad_[a-z_]+$/, allowed=["add_adm_power","add_dip_power","add_mil_power","add_treasury","add_prestige"];
const oldIds=[...prev.matchAll(/^\s{4}(ad_[a-z_]+) = \{$/gm)].map(x=>x[1]);
if(oldIds.length!==13||new Set(oldIds).size!==13||!prev.trimEnd().endsWith("}"))throw Error("bad frozen predecessor");
const usa=new Set(oldIds),colony=new Set();
const safeText=t=>typeof t==="string"&&t.length&&!/[\n\r"\\]/.test(t);
for(const x of m.missions){
if(!safe.test(x.id)||!["usa","colony"].includes(x.scope)||x.release_enabled!==false||usa.has(x.id)||colony.has(x.id))throw Error("invalid mission "+x.id);
const set=x.scope==="usa"?usa:colony;
if(x.row!==set.size+1||!Array.isArray(x.prerequisites)||x.prerequisites.some(p=>!set.has(p)))throw Error("invalid prereq/layout "+x.id);
for(const l of ["en","ru"])if(!safeText(x.title[l])||!safeText(x.description[l]))throw Error("bad text");
if(!Array.isArray(x.conditions)||!x.conditions.length||x.conditions.some(c=>typeof c!=="string"||/[\n\r#"]/.test(c)||/always\s*=\s*yes/i.test(c)))throw Error("invalid conditions");
for(const c of x.conditions){let d=0;for(const t of c){if(t==="{")d++;if(t==="}")d--;if(d<0)throw Error("unbalanced condition")}if(d!==0)throw Error("unbalanced condition")}
if(!Array.isArray(x.rewards)||x.rewards.some(r=>!allowed.includes(r.key)||!Number.isInteger(r.value)||Math.abs(r.value)>1000||r.key==="add_treasury"?!(allowed.includes(r.key)&&Number.isInteger(r.value)&&r.value<=0&&r.value>=-1000):r.value<0))throw Error("bad reward");
const cost=-x.rewards.filter(r=>r.key==="add_treasury").reduce((n,r)=>n+r.value,0);
if(cost>0&&!x.conditions.some(c=>/^treasury = \d+$/.test(c)&&Number(c.split(" = ")[1])>=cost))throw Error("cost guard");
set.add(x.id);
}
function render(x){return `    ${x.id} = {\n        icon = mission_assemble_an_army\n        position = ${x.row}\n${x.prerequisites.length?"        required_missions = { "+x.prerequisites.join(" ")+" }\n":""}        trigger = {\n${x.conditions.map(c=>"            "+c).join("\n")}\n        }\n        effect = {\n            if = {\n                limit = { NOT = { has_country_flag = ${x.id}_rewarded } }\n                set_country_flag = ${x.id}_rewarded\n${x.rewards.map(r=>"                "+r.key+" = "+r.value).join("\n")}\n            }\n        }\n    }\n`}
const loc=(base,l)=>base.trimEnd()+"\n"+m.missions.map(x=>` ${x.id}_title:0 "${x.title[l]}"\n ${x.id}_desc:0 "${x.description[l]}"`).join("\n")+"\n";
return {
"missions/ad_g2_native_missions.txt":prev.trimEnd().slice(0,-1)+m.missions.filter(x=>x.scope==="usa").map(render).join("")+"}\n",
"missions/ad_g27_colonial.txt":`# Experimental v0.7: colonial subject only; separate from USA series.\nad_g27_colonial_5 = {\n    slot = 5\n    generic = no\n    ai = no\n    potential = {\n        is_colonial_nation = yes\n        capital_scope = { colonial_region = colonial_eastern_america }\n    }\n${m.missions.filter(x=>x.scope==="colony").map(render).join("")}}\n`,
"localisation/ad_g2_native_l_english.yml":loc(en,"en"),"geks-source/ad_g2_native_l_english.yml":loc(ru,"ru")};
}
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const read=p=>fs.readFileSync(path.join(root,p),'utf8');
const base='prototype/g2-lab-v06-missions/';
const m=JSON.parse(read('data/mission-native-candidates-v07.json'));
const out=generate(m,read(base+'missions/ad_g2_native_missions.txt'),read(base+'localisation/ad_g2_native_l_english.yml'),read(base+'geks-source/ad_g2_native_l_english.yml'));
for(const [p,c] of Object.entries(out)){if(read('prototype/g2-lab-v07-missions/'+p)!==c)throw Error('stale '+p)}
console.log('4 generated files match the committed v0.7 candidate');
