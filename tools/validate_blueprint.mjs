// Node.js 24, no dependencies. Design-only validation; no PDXScript emission.
import fs from 'node:fs';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
function validate(d,known,pilotIds){const errs=[],by=new Map(),grid=new Set(),covered=new Set();for(const x of d.missions){if(by.has(x.id))errs.push("duplicate id "+x.id);by.set(x.id,x);const k=[x.eligibility,x.layout.slot,x.layout.row].join(":");if(grid.has(k))errs.push("collision "+k);grid.add(k);if(!x.title.ru||!x.title.en||!x.goal_ru||!x.reward_design_ru||x.release_enabled!==false)errs.push("incomplete/unsafe "+x.id);if(x.layout.slot<1||x.layout.slot>5||x.layout.row<1)errs.push("layout "+x.id);for(const id of x.history_ids){if(!known.has(id))errs.push("unknown historical ID "+id);covered.add(id)}}for(const x of d.missions)for(const p of x.prerequisites){const a=by.get(p);if(!a||a.eligibility!==x.eligibility||a.layout.row>=x.layout.row)errs.push("invalid edge "+p+" -> "+x.id)}for(const id of pilotIds)if(!by.has(id))errs.push("pilot ID lost "+id);for(const id of known)if(!covered.has(id))errs.push("uncovered "+id);return {errors:errs,missions:by.size,history:covered.size,edges:d.missions.reduce((n,x)=>n+x.prerequisites.length,0),phases:Object.fromEntries([...new Set(d.missions.map(x=>x.phase))].map(p=>[p,d.missions.filter(x=>x.phase===p).length]))}}
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const m=JSON.parse(fs.readFileSync(path.join(root,'data/mission-blueprint-v02.json'),'utf8'));
const k=JSON.parse(fs.readFileSync(path.join(root,'data/mission-history-ids-v011.json'),'utf8'));
const p=JSON.parse(fs.readFileSync(path.join(root,'data/g2-native-pilot.json'),'utf8'));
const r=validate(m,new Set(k),p.missions.map(x=>x.id));console.log(JSON.stringify(r,null,2));if(r.errors.length)process.exitCode=1;
