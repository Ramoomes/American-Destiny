#!/usr/bin/env python3
"""American Destiny structural linter. Static only: no game execution or script evaluation."""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
import json
import re
import sys

PASS, FAIL, UNSUP, BLOCK = "STATIC PASS", "FAIL", "UNSUPPORTED", "BLOCKED"
LEX = re.compile(r'(?P<w>\s+)|(?P<c>\#[^\n]*)|(?P<s>"(?:\\.|[^"\\])*")|(?P<op><=|>=|!=|\?=|==|[=<>])|(?P<b>[{}])|(?P<a>[^\s={}"#<>!?]+)|(?P<bad>.)', re.S)
OPS = {"=", "==", "!=", "?=", "<", ">", ">=", "<="}
class Syntax(ValueError):
    def __init__(self,line,msg): super().__init__(msg); self.line=line

@dataclass
class Node:
    key: str | None
    value: str | list
    line: int
    op: str = ""
    @property
    def group(self): return isinstance(self.value,list)
    def children(self,k=None):
        return [n for n in self.value if k is None or n.key==k] if self.group else []
    def first(self,k):
        return next(iter(self.children(k)),None)
    def scalar(self,k,default=None):
        n=self.first(k)
        return n.value if n and not n.group else default

def parse(txt):
    toks=[]; line=1
    for m in LEX.finditer(txt):
        raw=m[0]; kind=m.lastgroup
        if kind=="bad": raise Syntax(line,'Unterminated quoted string or unsupported token '+repr(raw))
        if kind not in ('w','c'): toks.append((raw,line))
        line+=raw.count('\n')
    def val(t): return t[1:-1] if t.startswith('"') else t
    def group(i,start,depth):
        result=[]
        if depth>200: raise Syntax(start,'Input nesting exceeds parser limit of 200')
        while i<len(toks):
            a,ln=toks[i]
            if a=='}':
                if not depth: raise Syntax(ln,'Unexpected closing brace')
                return result,i+1
            if a in OPS: raise Syntax(ln,'Operator without a left operand')
            if a=='{':
                x,i=group(i+1,ln,depth+1); result.append(Node(None,x,ln));continue
            if i+1<len(toks) and toks[i+1][0] in OPS:
                key,op=val(a),toks[i+1][0]; i+=2
                if i==len(toks) or toks[i][0]=='}' or toks[i][0] in OPS: raise Syntax(ln,'Missing right operand after '+key)
                b,bline=toks[i]
                if b=='{': value,i=group(i+1,bline,depth+1)
                else: value=val(b);i+=1
                result.append(Node(key,value,ln,op))
            else:
                result.append(Node(None,val(a),ln));i+=1
        if depth: raise Syntax(start,'Unclosed block')
        return result,i
    nodes,_=group(0,1,0);return Node(None,nodes,1)

def tag_conditions(block):
    if not block:return set(),set()
    def literal(n):return not n.group and re.fullmatch(r"[A-Z][A-Z0-9]{2}",n.value)
    yes={n.value for n in block.children("tag") if literal(n)}
    no={n.value for b in block.children("NOT") if len(b.children())==1 for n in b.children("tag") if literal(n)}
    return yes,no

def fingerprint(node):
    if not node:return ()
    return tuple((n.key,n.op,fingerprint(n) if n.group else n.value) for n in node.children())

def locate(path):
    p=Path(path).resolve()
    def game(d):return any((d/k).is_dir() for k in ("missions","events","decisions","common"))
    if game(p):return p
    # Accept a single packaged mod at shallow depth, never auto-select old source snapshots.
    ds=[] if not p.is_dir() else [d for d in p.iterdir() if d.is_dir() and d.name.startswith("american_destiny") and game(d)]
    if len(ds)==1:return ds[0]
    raise ValueError("Point --root at exactly one unpacked AD edition/mod, not the repo's historical source directories or mixed profiles")

SERIES_FIELDS={"slot","generic","ai","has_country_shield","potential","potential_on_load"}
COUNTRY_TRIGGERS={"has_country_flag","tag","treasury"}
COUNTRY_EFFECTS={"set_country_flag","clr_country_flag","add_prestige","add_treasury"}
SCOPE={"owner":"country","controller":"country","capital_scope":"province","any_owned_province":"province","every_owned_province":"province","random_owned_province":"province","any_country":"country","every_country":"country","random_country":"country","num_of_owned_provinces_with":"province"}
FIXED_ARTIFACT="https://github.com/cwtools/cwtools-eu4-config/tree/a85622d368bbb7afca938ed70fdd5eda44aec769"
class Audit:
    def __init__(self,root):
        self.root=root;self.findings=[];self.ops=Counter();self.passing=Counter()
        self.files={};self.defs=defaultdict(dict);self.missions={};self.series={};self.cells=defaultdict(list);self.edges={}
        self.cmdb=defaultdict(set);self.refs=defaultdict(set)
        self.catalog=json.loads(Path(__file__).with_name("cwt_literals.json").read_text(encoding="utf8"))
        self.unknown=defaultdict(dict);self.evt_calls=set();self.only_events={};self.incomplete=set()
    def f(self,cat,state,check,path="",line=0,message=""):
        self.findings.append(dict(category=cat,status=state,check=check,file=path,line=line,message=message))
    def test(self,cat,check,ok,path,line,why):
        self.ops[cat,check]+=1
        if ok:self.passing[cat,check]+=1
        else:self.f(cat,FAIL,check,path,line,why)
        return ok
    def record(self,kind,id,path,n):
        if not id:return
        where=self.defs[kind].get(id);self.test("definitions","unique."+kind,not where,path,n.line,f"{id} already defined at {where[0]}:{where[1]}" if where else "")
        self.defs[kind].setdefault(id,(path,n.line))
    def shape(self,cat,n,path,k,kind,required=True,nonempty=False):
        ns=n.children(k)
        if not ns and not required:return None
        valid=len(ns)==1 and (ns[0].group==(kind=="block")) and (not nonempty or bool(ns[0].value))
        self.test(cat,"shape."+k,valid,path,(ns[0] if ns else n).line,f"{n.key}: expected one {k} {kind}"+(" (non-empty)" if nonempty else ""))
        return ns[0] if valid else None
    def declarations(self,p,doc):
        for n in doc.children():
            if not n.key:continue
            if p.startswith("missions/"):
                if not n.group: self.test("missions","series.block",False,p,n.line,"Unexpected scalar mission-series declaration");continue
                self.record("mission_series",n.key,p,n)
                sl=self.shape("missions",n,p,"slot","scalar")
                slot=sl.value if sl else ""
                valid=slot in {"1","2","3","4","5"};self.test("missions","grid.column",valid,p,n.line,f"{n.key}: invalid column {slot!r}; AD layout uses 1..5")
                pre=n.first("potential"); self.series[n.key]=(pre,slot)
                for b in n.children():
                    if b.key in SERIES_FIELDS:continue
                    if not b.key or not b.group:
                        self.test("missions","mission.block",False,p,b.line,"Unexpected non-block in mission series");continue
                    for child in b.children():
                        if child.key and child.key.startswith("ad_") and child.group and (child.first("position") or child.first("required_missions")):
                            self.test("missions","nested.declaration",False,p,child.line,f"{child.key}: mission-shaped AD declaration nested inside {b.key}")
                    mid=b.key;self.record("mission",mid,p,b);self.missions[mid]=(p,b,n.key)
                    pos=self.shape("missions",b,p,"position","scalar")
                    ispos=bool(pos and re.fullmatch(r'[1-9]\d*',pos.value))
                    self.test("missions","grid.row",ispos,p,b.line,f"{mid}: expected positive explicit row for AD layout")
                    if valid and ispos:self.cells[int(slot),int(pos.value)].append((mid,n.key,p,b.line))
                    req=self.shape("missions",b,p,"required_missions","block")
                    deps=[]
                    if req:
                        for d in req.children():
                            if self.test("missions","dependency.literal",d.key is None and not d.group,p,d.line,f"{mid}: dependency must be a literal mission ID"):deps.append((d.value,d.line))
                    self.edges[mid]=deps
                    self.shape("missions",b,p,"trigger","block",nonempty=True);self.shape("missions",b,p,"effect","block",nonempty=True)
            elif p.startswith("events/") and n.key in {"country_event","province_event"}:
                ident=self.shape("events",n,p,"id","scalar")
                if not ident:continue
                eid=ident.value;self.record("event",eid,p,n)
                namespace=eid.rpartition(".")[0]
                if namespace:
                    self.test("events","event.namespace",namespace in {x.value for x in doc.children("namespace") if not x.group},p,ident.line,f"{eid}: namespace not declared in same event file")
                if n.scalar("hidden")!="yes":
                    self.test("events","event.option",bool(n.children("option")),p,n.line,f"{eid}: visible event lacks an option")
                    for o in n.children("option"):
                        self.shape("events",o,p,"name","scalar")
                elif not n.children("option"):
                    self.f("events",UNSUP,"event.hidden_without_option",p,n.line,f"{eid}: hidden = yes; visible option requirement is inapplicable, hidden event runtime semantics not verified")
                if n.scalar("is_triggered_only")=="yes":self.only_events[eid]=(p,n.line)
            elif p.startswith("decisions/") and n.key in {"country_decisions","religion_decisions"}:
                for b in n.children():
                    if not b.key:continue
                    self.record("decision",b.key,p,b)
                    self.shape("decisions",b,p,"effect","block",nonempty=True)
                    for k in ("potential","allow"):self.shape("decisions",b,p,k,"block",required=False)
            elif p.startswith("common/"):
                family=p.split("/")[1]
                kind={"event_modifiers":"modifier","scripted_triggers":"trigger","scripted_effects":"effect","government_reforms":"reform"}.get(family)
                if kind:
                    self.record(kind,n.key,p,n)
                    self.test("definitions","block."+kind,n.group,p,n.line,f"{n.key}: expected a definition block")
                    if kind=="reform":
                        for k in ("potential","trigger","modifiers","effect","removed_effect"):
                            self.shape("reforms",n,p,k,"block",required=False)
    def validate_graph(self):
        for cell,occupants in self.cells.items():
            for i,(m,a,p,line) in enumerate(occupants):
                for m2,b,_,_ in occupants[:i]:
                    pa=self.series[a][0];pb=self.series[b][0];ya,na=tag_conditions(pa);yb,nb=tag_conditions(pb)
                    disjoint=bool(ya&nb or yb&na or (ya and yb and ya!=yb))
                    if disjoint:self.test("missions","grid.overlap",True,p,line,"");continue
                    if a==b or fingerprint(pa)==fingerprint(pb):
                        self.test("missions","grid.overlap",False,p,line,f"Simultaneous position {cell}: {m2} and {m}")
                    else:self.f("missions",UNSUP,"grid.conditional_overlap",p,line,f"{cell}: {m2}/{m}; can't prove different potentials overlap or are mutually exclusive")
        for m,edges in self.edges.items():
            for d,line in edges:
                path=self.missions[m][0]
                if d not in self.edges and self.incomplete_for("mission"):self.f("missions",BLOCK,"dependency.exists",path,line,f"Parser coverage incomplete; cannot verify {d}")
                else:self.test("missions","dependency.exists",d in self.edges,path,line,f"{m} requires missing mission {d} in this standalone AD mission set")
        state={};stack=[]
        def visit(m):
            state[m]=1;stack.append(m)
            for d,line in self.edges[m]:
                if d not in self.edges:continue
                if state.get(d)==1:
                    self.test("missions","dependency.acyclic",False,self.missions[m][0],line," -> ".join(stack[stack.index(d):]+[d]))
                elif not state.get(d):visit(d)
            stack.pop();state[m]=2
        for m in self.edges:
            if not state.get(m):visit(m)
        if self.edges:
            if not self.ops["missions","dependency.acyclic"]:self.test("missions","dependency.acyclic",True,"",0,"")
            available=set()
            while True:
                nxt={m for m,deps in self.edges.items() if all(d in available for d,_ in deps)}
                if nxt<=available:break
                available.update(nxt)
            for m in self.edges:
                if m not in available and self.incomplete_for("mission"):
                    self.f("missions",BLOCK,"dependency.root_path",self.missions[m][0],self.missions[m][1].line,f"Incomplete mission index; cannot resolve root path for {m}");continue
                self.test("missions","dependency.root_path",m in available,self.missions[m][0],self.missions[m][1].line,f"{m}: no complete path from unconditional dependency roots; ignores live trigger availability")
    def unresolved(self,kind,key,p,line):
        self.unknown[kind].setdefault(key,(p,line))
    def incomplete_for(self,kind):
        return any(p.startswith({"event":"events/", "effect":"common/scripted_effects/", "trigger":"common/scripted_triggers/", "modifier":"common/event_modifiers/", "reform":"common/government_reforms/", "mission":"missions/"}[kind]) for p in self.incomplete)
    def ref(self,kind,key,p,line):
        if not isinstance(key,str):return
        if kind=="event":self.evt_calls.add(key)
        own=key.startswith(("ad_","american_destiny.")) 
        if own and key not in self.defs[kind] and self.incomplete_for(kind):
            self.f("references",BLOCK,"resolve."+kind,p,line,f"Incomplete declaration index; cannot resolve {key} conclusively")
        elif own or key in self.defs[kind]:
            self.test("references","resolve."+kind,key in self.defs[kind],p,line,f"Undefined local {kind}: {key}")
        else:self.unresolved("external."+kind,key,p,line)
    def cmd(self,kind,n,p,scope):
        key=n.key
        if key is None:
            self.test("syntax","statement.assignment",False,p,n.line,"Bare token in a command block (missing assignment?)");return
        if key in {"ROOT","FROM","PREV","THIS"} or re.fullmatch(r'(?:[A-Z]{3}|\d+)',key) or key.startswith(("event_target:","saved_")) or key in SCOPE:
            target="province" if key.isdecimal() else ("country" if re.fullmatch(r"[A-Z]{3}",key) and key not in {"AND","NOT","XOR","NOR"} else SCOPE.get(key))
            if key not in {"AND","NOT","XOR","NOR","OR"}:
                for c in n.children():
                    if key=="num_of_owned_provinces_with" and c.key=="value":continue
                    if kind=="effect" and c.key=="limit" and c.group:
                        for t in c.children():self.cmd("trigger",t,p,target)
                    else:self.cmd(kind,c,p,target)
                return
        if key in {"AND","OR","NOT","NOR","NAND","XOR"}:
            if kind=="trigger":
                for c in n.children():self.cmd(kind,c,p,scope)
                return
        if key in {"if","else_if","else","hidden_effect"} and kind=="effect":
            for c in n.children():
                if c.key=="limit":
                    for g in c.children():self.cmd("trigger",g,p,scope)
                else:self.cmd("effect",c,p,scope)
            return
        if kind=="effect" and key in {"limit","trigger","ai_chance","name"}:return
        if key.startswith("ad_"):self.ref(kind,key,p,n.line)
        elif key in self.catalog[kind]:self.cmdb[kind].add(key)
        elif (kind,key) in {("trigger","add_prestige"),("trigger","set_country_flag"),("effect","has_country_flag")}:
            self.test("commands","wrong.command_class",False,p,n.line,f"{key}: not valid in literal {kind} context")
        else:self.unresolved("literal."+kind,key,p,n.line)
        if scope=="province" and key in (COUNTRY_EFFECTS if kind=="effect" else COUNTRY_TRIGGERS):
            self.test("scope","country_only."+key,False,p,n.line,f"{key}: country-only {kind} in explicit province scope")
        elif scope=="country" and key in (COUNTRY_EFFECTS if kind=="effect" else COUNTRY_TRIGGERS):
            self.test("scope","country_only."+key,True,p,n.line,"")
        
    def contexts(self,p,doc):
        def block(n,kind,scope):
            if n and n.group:
                for c in n.children():self.cmd(kind,c,p,scope)
        def modifiers(n):
            for x in n.children():
                if x.key=="ship_cost":self.test("modifiers","invalid.ship_cost",False,p,x.line,"ship_cost is not the EU4 ship cost modifier; pinned CWT lists global_ship_cost")
                elif x.key in self.catalog["modifier"]:self.cmdb["modifier"].add(x.key)
                elif x.key is not None:self.unresolved("literal.modifier",x.key,p,x.line)
        def walk(n):
            for c in n.children():
                if c.key in {"country_event","province_event"}:
                    eid=c.scalar("id") if c.group else c.value
                    if eid:self.ref("event",eid,p,c.line)
                elif c.key in {"add_country_modifier","add_province_modifier","has_country_modifier","has_province_modifier","remove_country_modifier","remove_province_modifier"}:
                    self.ref("modifier",c.scalar("name") if c.group else c.value,p,c.line)
                elif c.key in {"add_government_reform","has_reform","remove_government_reform"} and not c.group:self.ref("reform",c.value,p,c.line)
                elif c.key in {"mission_completed","has_completed_mission"} and not c.group:self.ref("mission",c.value,p,c.line)
                walk(c)
        for n in doc.children():
            # A declaration is never its own event call.
            walk(n)
            if p.startswith("missions/"):
                block(n.first("potential"),"trigger","country")
                for m in n.children():
                    if m.key not in SERIES_FIELDS:
                        block(m.first("trigger"),"trigger","country");block(m.first("effect"),"effect","country")
            elif p.startswith("decisions/") and n.key in {"country_decisions","religion_decisions"}:
                for d in n.children():
                    block(d.first("potential"),"trigger","country");block(d.first("allow"),"trigger","country");block(d.first("effect"),"effect","country")
                    pre=d.first("potential")
                    if pre and any(x.value=="no" for x in pre.children("always")):self.test("decisions","unreachable.always_no",False,p,pre.line,f"{d.key}: direct AND always = no in potential; cannot be displayed (intentional gates require review)")
            elif p.startswith("events/") and n.key in {"country_event","province_event"}:
                sc="country" if n.key=="country_event" else "province"
                block(n.first("trigger"),"trigger",sc);block(n.first("immediate"),"effect",sc);block(n.first("after"),"effect",sc)
                for o in n.children("option"):
                    for c in o.children():
                        if c.key=="trigger":block(c,"trigger",sc)
                        elif c.key not in {"name","ai_chance","highlight","tooltip"}:self.cmd("effect",c,p,sc)
            elif p.startswith("common/event_modifiers/"):modifiers(n)
            elif p.startswith("common/government_reforms/"):
                if n.first("modifiers"):modifiers(n.first("modifiers"))
                block(n.first("potential"),"trigger","country");block(n.first("trigger"),"trigger","country");block(n.first("effect"),"effect","country")
            elif p.startswith("common/scripted_triggers/"):block(n,"trigger",None)
            elif p.startswith("common/scripted_effects/"):block(n,"effect",None)
    def run(self):
        if not self.root:self.f("input",BLOCK,"script.mod_root",message="No unambiguous unpacked AD mod root")
        else:
            for family in ("missions","decisions","events","common"):
                d=self.root/family
                for path in sorted(d.rglob('*.txt')) if d.is_dir() else []:
                    p=path.relative_to(self.root).as_posix()
                    try:
                        buf=path.read_bytes()
                        if b'\x00' in buf:raise Syntax(1,'NUL in text script')
                        try:txt=buf.decode("utf-8-sig")
                        except UnicodeDecodeError:txt=buf.decode("cp1252")
                        if re.search(r"(?m)^\s*(?:\[\[|@\[)",txt):
                            self.f("coverage",UNSUP,"script.dynamic_grammar",p,0,"Dynamic bracket macro grammar is outside static parser subset")
                            self.incomplete.add(p);continue
                        doc=parse(txt);self.files[p]=doc;self.test("syntax","lexical.structure",True,p,1,"")
                        for node in doc.children():
                            self.test("syntax","top.assignment",node.key is not None,p,node.line,"Bare top-level token or block")
                    except OSError as e:
                        self.incomplete.add(p);self.f("input",BLOCK,"script.read",p,0,str(e))
                    except (Syntax,UnicodeError) as e:
                        self.incomplete.add(p);self.test("syntax","lexical.structure",False,p,getattr(e,"line",1),str(e))
            if not self.files and not self.ops:self.f("input",BLOCK,"script.files",message="No scoped .txt scripts present")
            for p,doc in self.files.items():self.declarations(p,doc)
            for p,doc in self.files.items():self.contexts(p,doc)
            self.validate_graph()
            for k,(p,line) in self.only_events.items():
                if k not in self.evt_calls:self.unresolved("event.no_literal_caller",k,p,line)
        for kind,keys in self.cmdb.items():
            if keys:self.f(kind+"s",PASS,"catalog.recognized."+kind,message=f"{len(keys)} distinct literal identifiers found in pinned CWT catalog (recognition, not execution)")
        for kind,keys in self.unknown.items():
            for k,(p,line) in sorted(keys.items()):
                self.f("coverage",UNSUP,kind,p,line,k+"; "+("no literal incoming event call in indexed scripts; on_actions, external/dynamic calls and actual reachability not proven" if kind=="event.no_literal_caller" else "not resolved by this partial static registry; not proof of an engine error"))
        for (cat,check),n in sorted(self.passing.items()):
            self.f(cat,PASS,check,message=f"{n}/{self.ops[cat,check]} included instances passed")
        self.f("coverage",UNSUP,"engine.semantics",message="Unknown/dynamic scopes and builtins, gameplay readiness, reward delivery/repetition and notifications are not executed; root_path is graph-only.")
        return {"tool":"ad-static","version":"1.0","mode":"static-only","catalog_source":FIXED_ARTIFACT,"files_parsed":len(self.files),"definitions":{k:len(v) for k,v in sorted(self.defs.items())},"literal_catalog_matches":{k:sorted(v) for k,v in sorted(self.cmdb.items())},"findings":self.findings,"counts":dict(Counter(f["status"] for f in self.findings)),"checks_evaluated":[dict(category=k,check=c,instances=n,passed=self.passing[k,c]) for (k,c),n in sorted(self.ops.items())]}
def audit(root):
    try:r=locate(root)
    except ValueError:r=None
    return Audit(r).run()
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--root",type=Path,required=True);ap.add_argument("--json",type=Path)
    args=ap.parse_args();report=audit(args.root);dest=json.dumps(report,ensure_ascii=False,indent=2)+"\n"
    if args.json:args.json.parent.mkdir(parents=True,exist_ok=True);args.json.write_text(dest,encoding="utf8")
    else:print(dest)
    return int(report["counts"].get(FAIL,0)>0)
if __name__=="__main__":sys.exit(main())
