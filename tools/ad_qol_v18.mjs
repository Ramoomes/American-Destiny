// American Destiny 1.8 QOL: deterministic transform of extracted published v1.7 EN/RU package.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
function parse(text){
 const tokens=[...text.matchAll(/#[^\n]*|"(?:\\.|[^"\\])*"|[{}=]|[^\s{}=#"]+/g)].filter(x=>!x[0].startsWith("#")).map(x=>({v:x[0],i:x.index}));
 let pos=0;
 function group(end){let out=[];while(pos<tokens.length){const k=tokens[pos++];if(k.v==="}"){if(!end)throw Error("unexpected }");return {children:out,close:k.i}}if(k.v==="{"){throw Error("bare opening brace")}if(tokens[pos]?.v!=="="){out.push({key:k.v,start:k.i,atom:true});continue}pos++;const v=tokens[pos++];if(!v)throw Error("missing value");if(v.v==="{"){const a=group(true);out.push({key:k.v,start:k.i,open:v.i,close:a.close,children:a.children})}else{if(v.v==="}"||v.v==="=")throw Error("value");out.push({key:k.v,start:k.i,value:v.v})}}if(end)throw Error("unclosed brace");return {children:out}}
 return group(false).children
}
function encodeLoc(text,map){
 const bom=text.startsWith("\ufeff");if(!bom)throw Error("missing BOM");
 const enc=Object.fromEntries(Object.entries(map).map(([k,v])=>[k,String.fromCharCode(v)])),dec=Object.fromEntries(Object.entries(enc).map(([k,v])=>[v,k]));
 const tokens=/(\$[^$\r\n]+\$|\[[^\]\r\n]+\]|£[^£\r\n]+£|§.|\\.)/g;
 let keys=[],letters=0;
 const result=text.split("\n").map((line,i)=>{
  if(!line.trim()||line.trim().startsWith("#")||line.trim()==="l_english:")return line;
  const m=line.match(/^(\s*[\w.\-]+\s*:\s*\d*\s*")(.*)("\s*(?:#.*)?)$/);if(!m)throw Error("loc line "+(i+1));
  keys.push(m[1].trim().split(":")[0]);
  const parts=m[2].split(tokens);
  const v=parts.map((p,j)=>{if(j%2){if(/[\u0400-\u052f]/.test(p))throw Error("Cyrillic in token");return p}let q="";for(const c of p){if(Object.hasOwn(enc,c)){q+=enc[c];letters++}else{if(/[\u0400-\u052f]/.test(c)||Object.hasOwn(dec,c))throw Error("unmapped or ambiguous character "+c+" line "+(i+1));q+=c}}if([...q].map(c=>dec[c]??c).join("")!==p)throw Error("roundtrip");return q}).join("");
  return m[1]+v+m[3]
 }).join("\n");
 if(new Set(keys).size!==keys.length)throw Error("dup loc");
 return {text:result,keys,letters};
}
function highlight(text,kind){
 const top=parse(text),entries=top.flatMap(s=>s.children??[]).filter(x=>x.children&&/^ad_[a-z0-9_]+$/.test(x.key));let inserts=[],added=[],skips=[];
 const localAllowed=new Set(["is_city","development","base_production","base_manpower","base_tax","has_building","province_has_center_of_trade_of_level","continent","colonial_region","is_core","culture","trade_goods","has_province_flag","has_port","OR","AND","NOT","owned_by","has_province_modifier"]);
 const safeLocal=ns=>ns.every(n=>!n.atom&&localAllowed.has(n.key)&&(n.children?safeLocal(n.children):!!n.value));
 const body=n=>text.slice(n.open+1,n.close).trim().replace(/\s+/g," ");
 for(const entry of entries){
  if(entry.children.some(n=>n.key==="provinces_to_highlight"))continue;
  const gate=entry.children.find(n=>n.key===(kind==="mission"?"trigger":"allow"));if(!gate?.children)continue;
  const nodes=gate.children,clauses=[];
  const ids=[...new Set(nodes.filter(x=>x.key==="owns_core_province"&&/^\d+$/.test(x.value??"")).map(x=>x.value))];
  for(const id of ids){
   const local=nodes.filter(n=>n.key===id&&n.children);let more="";
   if(local.length&&local.every(n=>safeLocal(n.children)))more=" "+local.map(body).join(" ");
   else if(local.length)skips.push({id:entry.key,province:id,reason:"local scope not on allowlist; core-only highlight"});
   clauses.push(`AND = { province_id = ${id} NOT = { AND = { owned_by = ROOT is_core = ROOT${more} } } }`)
  }
  for(const cap of nodes.filter(n=>n.key==="capital_scope"&&n.children)){
   if(safeLocal(cap.children)&&cap.children.length)clauses.push(`AND = { is_capital_of = ROOT NOT = { AND = { ${body(cap)} } } }`);
   else skips.push({id:entry.key,reason:"capital scope not on allowlist"})
  }
  if(entry.key==="ad_ext_california_prospecting"){
   const or=nodes.find(n=>n.key==="OR"&&n.children?.every(p=>/^\d+$/.test(p.key)&&p.children?.some(x=>x.key==="trade_goods"&&x.value==="gold")));
   if(or?.children?.length)clauses.push(`AND = { OR = { ${or.children.map(n=>"province_id = "+n.key).join(" ")} } trade_goods = gold is_city = yes }`)
  }
  if(!clauses.length)continue;
  const patch=`provinces_to_highlight = { OR = { ${clauses.join(" ")} } }\n        `;
  inserts.push({at:gate.start,patch});added.push({id:entry.key,kind,ids,capital:clauses.some(s=>s.includes("is_capital_of")),gold:entry.key==="ad_ext_california_prospecting"})
 }
 let output=text;for(const x of inserts.slice().reverse())output=output.slice(0,x.at)+x.patch+output.slice(x.at);
 let rev=output;for(const x of inserts){const i=rev.indexOf(x.patch,x.at);if(i!==x.at)throw Error("reversal");rev=rev.slice(0,i)+rev.slice(i+x.patch.length)}if(rev!==text)throw Error("changed original logic");
 parse(output);return {output,added,skips,entries:entries.length}
}
function patchFiles(files,lang,map){
 const out={},added=[],skips=[],keys=[],counts={missions:0,decisions:0,events:0,modifiers:0,loc:0,letters:0};
 for(const [name,txt] of Object.entries(files)){
  let s=txt;const dest=name.replace(/^american_destiny_17_lab/,"american_destiny_18_lab");
  if(/\/missions\/|\/decisions\//.test(name)){const kind=name.includes("/missions/")?"mission":"decision",p=highlight(s,kind);s=p.output;added.push(...p.added);skips.push(...p.skips);counts[kind==="mission"?"missions":"decisions"]+=p.entries}
  else if(name.includes("/events/"))counts.events+=(s.match(/^\s{4}id\s*=\s*[\w.]+/gm)||[]).length;
  else if(name.includes("/common/event_modifiers/"))counts.modifiers+=(s.match(/^ad_\w+\s*=/gm)||[]).length;
  if(name.endsWith(".yml")){
   if(lang==="RU"){const e=encodeLoc(s,map);s=e.text;keys.push(...e.keys);counts.letters+=e.letters}
   else keys.push(...[...s.matchAll(/^\s*([\w.\-]+):\d*\s*"/gm)].map(x=>x[1]))
  }
  if(name.endsWith(".mod"))s=s.replaceAll("American Destiny 1.7 LAB","American Destiny 1.8 QOL LAB").replaceAll('version="1.7-lab"','version="1.8-qol-lab"').replaceAll("mod/american_destiny_17_lab","mod/american_destiny_18_lab");
  out[dest]=s;
 }
 counts.loc=keys.length;
 if(new Set(keys).size!==867||counts.loc!==867||counts.missions!==78||counts.decisions!==154||counts.events!==64||counts.modifiers!==95)throw Error("counts "+JSON.stringify(counts));
 if(added.filter(x=>/^ad_v09_anchor_.*_register$/.test(x.id)).length!==50||added.filter(x=>/^ad_project_/.test(x.id)).length!==51)throw Error("state coverage");
 return {out,added,skips,counts,keys}
}
const here=path.dirname(fileURLToPath(import.meta.url));
const args=process.argv.slice(2);
if(args.length!==3||!['EN','RU'].includes(args[0]))throw Error('Usage: node tools/ad_qol_v18.mjs RU extracted-v17-folder new-output-folder');
const [lang,input,output]=args;if(fs.existsSync(output))throw Error('Output must be a new directory');
const map=JSON.parse(fs.readFileSync(path.resolve(here,'../data/geks-lt-20261226-map.json'),'utf8'));
const files={};function walk(dir){for(const e of fs.readdirSync(dir,{withFileTypes:true})){if(e.isSymbolicLink())throw Error('symlink');const p=path.join(dir,e.name);if(e.isDirectory())walk(p);else{const k=path.relative(input,p).split(path.sep).join('/');if(!/^american_destiny_17_lab(?:\.mod|\/[\w.\/-]+)$/.test(k))throw Error('unexpected input '+k);files[k]=fs.readFileSync(p,'utf8')}}}
walk(input);const result=patchFiles(files,lang,map);
for(const [p,s] of Object.entries(result.out)){const dest=path.join(output,p);fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,s,'utf8')}
console.log(JSON.stringify({counts:result.counts,highlighted:result.added.length},null,2));
