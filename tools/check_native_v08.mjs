// Reproduce v0.8 candidate variants; no engine semantic verification.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
function generate(out,prev,col,en,ru,includeCrisis){
const allowed=new Set(["add_adm_power","add_dip_power","add_mil_power","add_treasury","add_prestige"]);const ids=new Set([...prev.matchAll(/^\s{4}(ad_[a-z_]+) = \{$/gm)].map(m=>m[1]));const chosen=out.filter(x=>includeCrisis||x.module==="core");
for(const x of chosen){if(!/^ad_[a-z_]+$/.test(x.id)||ids.has(x.id)||x.release_enabled!==false||x.prerequisites.some(p=>!ids.has(p)))throw Error("invalid mission "+x.id);if(x.module!=="core"&&!includeCrisis)throw Error("crisis dependency");if(x.conditions.some(c=>/always\s*=\s*yes|[\r\n#"]/.test(c)))throw Error("unsafe condition");for(const c of x.conditions){let n=0;for(const a of c){if(a==="{")n++;if(a==="}")n--;if(n<0)throw Error("brace")}if(n)throw Error("brace")}for(const l of ["en","ru"])if([x.title[l],x.description[l]].some(v=>!v||/[\r\n"\\]/.test(v)))throw Error("unsafe loc");if(x.rewards.some(r=>!allowed.has(r.key)||!Number.isInteger(r.value)||Math.abs(r.value)>1000||(r.key==="add_treasury"?r.value>0:r.value<0)))throw Error("reward");const cost=-x.rewards.filter(r=>r.key==="add_treasury").reduce((n,r)=>n+r.value,0);if(cost&&!x.conditions.some(c=>/^treasury = \d+$/.test(c)&&Number(c.split(" = ")[1])>=cost))throw Error("unguarded cost");ids.add(x.id)}
const render=(x,row)=>`    ${x.id} = {\n        icon = mission_assemble_an_army\n        position = ${row}\n        required_missions = { ${x.prerequisites.join(" ")} }\n        trigger = {\n${x.conditions.map(c=>"            "+c).join("\n")}\n        }\n        effect = {\n            if = {\n                limit = { NOT = { has_country_flag = ${x.id}_rewarded } }\n                set_country_flag = ${x.id}_rewarded\n${x.rewards.map(r=>"                "+r.key+" = "+r.value).join("\n")}\n            }\n        }\n    }\n`;
const baseCount=ids.size-chosen.length;const loc=(base,l)=>base.trimEnd()+"\n"+chosen.map(x=>` ${x.id}_title:0 "${x.title[l]}"\n ${x.id}_desc:0 "${x.description[l]}"`).join("\n")+"\n";
return {"missions/ad_g2_native_missions.txt":prev.trimEnd().slice(0,-1)+chosen.map((x,i)=>render(x,baseCount+i+1)).join("")+"}\n","missions/ad_g27_colonial.txt":col,"localisation/ad_g2_native_l_english.yml":loc(en,"en"),"geks-source/ad_g2_native_l_english.yml":loc(ru,"ru")};
}
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const read=p=>fs.readFileSync(path.join(root,p),'utf8');
const b='prototype/g2-lab-v07-missions/';
const m=JSON.parse(read('data/mission-native-candidates-v08.json'));
for(const [name,crisis] of [['core',false],['crisis',true]]){const files=generate(m.missions,read(b+'missions/ad_g2_native_missions.txt'),read(b+'missions/ad_g27_colonial.txt'),read(b+'localisation/ad_g2_native_l_english.yml'),read(b+'geks-source/ad_g2_native_l_english.yml'),crisis);for(const [p,c] of Object.entries(files))if(read('prototype/g2-lab-v08-'+name+'/'+p)!==c)throw Error('stale '+name+'/'+p)}
console.log('8 files reproduce');
