"""Read only the owner's G12 selection; explicit values, no implicit final NI choice."""
import argparse,csv,json,math,re
from decimal import Decimal,InvalidOperation
from pathlib import Path
from context import ROOT,loc
import native

CAT=ROOT/'docs/g12/ideas.csv'

def catalog():
    with CAT.open(encoding='utf-8-sig',newline='') as f: rows={r['ID']:r for r in csv.DictReader(f)}
    if len(rows)!=35:raise ValueError('G12 catalog mismatch')
    return rows

def bounds(row):
    text=row['Диапазон'].replace('−','-').replace(',','.');nums=[Decimal(x) for x in re.findall(r'[+-]?\d+(?:\.\d+)?',text)]
    if not nums or len(nums)>2:raise ValueError('unsupported range '+text)
    if '%' in text or row['Ключ EU4']=='min_autonomy_in_territories':nums=[n/100 for n in nums]
    return min(nums),max(nums)

def selection(book,values=None,complete=False):
    from openpyxl import load_workbook
    cat=catalog();by_key={}
    for r in cat.values():by_key.setdefault(r['Ключ EU4'],[]).append(bounds(r))
    wb=load_workbook(book,read_only=True,data_only=False,keep_links=False)
    try:
        if 'Выбор' not in wb.sheetnames:raise ValueError('нет листа Выбор')
        s=wb['Выбор'];ids=[s.cell(i,3).value for i in range(6,16)]
        if any(x is not None and (not isinstance(x,str) or x not in cat) for x in ids):raise ValueError('unknown or formula ID')
        picked=[x for x in ids if x];
        if len(set(picked))!=len(picked):raise ValueError('duplicate idea ID')
        mains=[cat[k]['Ключ EU4'] for k in picked]
        if len(set(mains))!=len(mains):raise ValueError('duplicate primary modifiers')
        records=[]
        if values:
            with Path(values).open(encoding='utf-8-sig',newline='') as f:records=list(csv.DictReader(f))
        elif 'Эффекты' in wb.sheetnames:
            cells=list(wb['Эффекты'].values)
            if not cells or tuple(cells[0][:3])!=('slot','key','value'):raise ValueError('invalid Эффекты header')
            records=[dict(zip(('slot','key','value'),row[:3])) for row in cells[1:] if any(x is not None for x in row[:3])]
        modifiers={i:{} for i in range(1,11)};seen=set()
        for r in records:
            try:i=int(r['slot']);key=str(r['key']);v=Decimal(str(r['value']))
            except (KeyError,ValueError,TypeError,InvalidOperation):raise ValueError('invalid modifier row')
            if i not in modifiers or not ids[i-1] or not v.is_finite() or key not in by_key or key in seen:raise ValueError('invalid, unknown or duplicate modifier '+key)
            if not any(lo<=v<=hi for lo,hi in by_key[key]):raise ValueError('modifier outside candidate range: '+key)
            modifiers[i][key]=format(v,'f');seen.add(key)
        result=[]
        for i,k in enumerate(ids,1):
            if k is None:
                if complete:raise ValueError('all ten slots must be explicitly selected')
                result.append({'slot':i,'id':None});continue
            r=cat[k];items=modifiers[i]
            if complete and r['Ключ EU4'] not in items:raise ValueError('no explicit primary numeric value at slot '+str(i))
            result.append({'slot':i,'id':k,'en':r['English'],'ru':r['Название'],'desc_en':r['History'],'desc_ru':r['История'],'primary':r['Ключ EU4'],'range':r['Диапазон'],'modifiers':items})
        return result
    finally:wb.close()

def patch(root,game,lang,book,values=None):
    rows=selection(book,values,True)
    matches=[]
    for p,raw,clean,items in native.files(game,'ideas'):
        for i in native.children(items,None,b'USA_ideas'):
            _,a,b,_=items[i];names=[items[j][0] for j in native.children(items,i)];
            if len(names)!=10 or len(set(names))!=10 or not {b'trigger',b'start',b'bonus'}<=set(names):raise ValueError('unexpected USA idea shape')
            # Preserve original free scalar/trigger semantics; require USA-only trigger and free=yes.
            j=native.one(native.children(items,i,b'trigger'),'USA trigger');_,start,end,_=items[j]
            if not re.fullmatch(rb'\s*tag\s*=\s*USA\s*',clean[start+1:end]) or not re.search(rb'\bfree\s*=\s*yes\b',native.direct(clean,items,i)):raise ValueError('unexpected USA idea eligibility')
            matches.append((p,raw,a,b))
    # Host has 11 blocks? The known checked native adapter requires trigger + start + bonus + 7 = 10 blocks.
    p,raw,a,b=native.one(matches,'USA_ideas');labels={}
    def mods(rs):return ' '.join(k+' = '+v for r in rs for k,v in r['modifiers'].items())
    parts=[' trigger = { tag = USA } free = yes',' start = { '+mods(rows[:2])+' }']
    labels['USA_ideas_start']=(' + '.join(r['en'] for r in rows[:2]),' + '.join(r['ru'] for r in rows[:2]))
    labels['USA_ideas_bonus']=(rows[-1]['en'],rows[-1]['ru'])
    for i,row in enumerate(rows[2:9],1):
        key='ad_13_idea_'+str(i);labels[key]=(row['en'],row['ru']);labels[key+'_desc']=(row['desc_en'],row['desc_ru']);parts.append(' '+key+' = { '+mods([row])+' }')
    parts.append(' bonus = { '+mods(rows[-1:])+' }')
    data=('\n'+'\n'.join(parts)+'\n').encode('ascii');native.write(root,p.relative_to(game),raw[:a+1]+data+raw[b:])
    native.write(root,'localisation/ad_13_ideas_l_english.yml',loc(labels,lang))
    return rows

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('book',type=Path);p.add_argument('--values',type=Path);p.add_argument('--complete',action='store_true');p.add_argument('--out',type=Path,required=True);a=p.parse_args();r=selection(a.book,a.values,a.complete)
    with a.out.open('x',encoding='utf-8') as f:json.dump(r,f,ensure_ascii=False,indent=2)
