"""Public CSV update & independent read-only workbook parity/privacy check."""
import argparse,csv,json,re,zipfile,sys
from pathlib import Path
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'progress'

def read(name):
    with (P/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.reader(f))
def write(name,rows):
    with (P/(name+'.csv')).open('w',encoding='utf-8',newline='') as f:csv.writer(f,quoting=csv.QUOTE_ALL,lineterminator='\r\n').writerows(rows)

def update(out):
    tasks=read('PROGRESS');log=read('CHANGE_LOG');g09=next(r for r in tasks if r[0]=='G09');g09[4]='На проверке';g09[5]='';g09[-1]='G13: общие обработчики и пояснения интегрированы; EU4 1.37.5, GEKS и реальные сохранения открыты.'
    row=['G13','Ядро','v2.4 — Integrated Preview 1','G09–G12, M01–M10, T01–T02','На проверке','','Четыре базовых ZIP, локальное сочетание war/law/estate/ideas, безопасная установка и откат, автономные проверки; игровая приёмка отдельно.','Проверить новый Safe в EU4 1.37.5, затем Experimental. Специальный мир и смена стороны не подтверждены.']
    if any(r[0]=='G13' for r in tasks):tasks=[row if r[0]=='G13' else r for r in tasks]
    else:tasks.append(row)
    line=['2026-12-29','G13-A–R','Интеграция, переиспользование P3, пояснения, локальный адаптер, поздние округа и защита оплаты; 4 базовых ZIP','На проверке; STATIC/SIMULATION, без ENGINE/VISUAL PASS','docs/g13/REPORT.md','Изолированная игровая матрица; проверить договоры, GEKS и сейвы.']
    log=[r for r in log if len(r)<2 or r[1]!='G13-A–R'];log.append(line)
    write('PROGRESS',tasks);write('CHANGE_LOG',log)
    out.write_text(json.dumps({'tasks':tasks[1:],'log':log[1:]},ensure_ascii=False,indent=2))

def verify(book):
    tasks=read('PROGRESS')[1:];logs=read('CHANGE_LOG')[1:]
    with zipfile.ZipFile(book) as z:
        assert z.testzip() is None
        names=z.namelist();assert not any(re.search(r'(?i)externalLinks|vbaProject|customXml|connections|threadedComments|persons',n) for n in names)
        wb=ET.fromstring(z.read('xl/workbook.xml'));assert [s.get('name') for s in wb.findall('.//{*}sheet')]==['Обзор','Ядро','Дополнения','Журнал'];assert all(s.get('state','visible')=='visible' for s in wb.findall('.//{*}sheet'))
        for rel in [n for n in names if n.endswith('.rels')]:assert not any(x.get('TargetMode')=='External' for x in ET.fromstring(z.read(rel)))
        if 'docProps/core.xml' in names:
            props=ET.fromstring(z.read('docProps/core.xml'))
            for item in props:
                if item.tag.split('}')[-1] in ('creator','lastModifiedBy','description','keywords','subject','title'):assert (item.text or '') in ('','American Destiny','OpenAI','openpyxl'),item.text
        strings=[''.join(c.itertext()) for c in ET.fromstring(z.read('xl/sharedStrings.xml'))] if 'xl/sharedStrings.xml' in names else []
        used=set();total_formulas=0
        def val(c):
            t=c.get('t');v=c.findtext('{*}v','')
            if t=='s':used.add(int(v));return strings[int(v)]
            if t=='inlineStr':return ''.join(c.find('{*}is').itertext())
            if t=='e':raise AssertionError('error cache '+c.get('r'))
            if c.find('{*}f') is not None:return '='+c.findtext('{*}f')
            return v
        for i in range(1,5):
            d=ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml'))
            assert not any(x.get('hidden') in ('1','true') for x in d.iter());cells={c.get('r'):val(c) for c in d.findall('.//{*}c')};total_formulas+=sum(c.find('{*}f') is not None for c in d.findall('.//{*}c'))
            if i in (2,3):
                expected=[r[:1]+r[2:] for r in tasks if r[1]==('Ядро' if i==2 else 'Дополнения')]
                for number,r in enumerate(expected,5):
                    for l,v in zip('ABCDEFG',r):
                        current=cells.get(l+str(number),'')
                        if l=='E':assert current==f'=IF(D{number}="Выполнено","✓","")'
                        else:assert current==v,(i,number,l,current,v)
                if i==2:
                    assert len(expected)==18 and cells['A22']=='G13';dv=' '.join(x.get('sqref','') for x in d.findall('.//{*}dataValidation'));assert 'D22' in dv
            elif i==4:
                for n,row in enumerate(logs,5):
                    for col,v in zip('ABCDEF',row):assert cells.get(col+str(n),'')==v,(n,col)
            else:
                assert 'A5:A22' in cells['B5'] and 'D5:D22' in cells['C5'] and 'D5:D22' in cells['D5'];assert d.find('.//{*}c[@r="B5"]/{*}v').text=='18';assert d.find('.//{*}c[@r="C5"]/{*}v').text=='3'
        assert used==set(range(len(strings))), 'unused shared strings; do not publish hidden historical data'
        assert total_formulas==33,total_formulas
    print('CSV/XLSX parity, 27 tasks,',len(logs),'journal entries, 33 formulas, 4 visible tabs, no external relationships, no personal metadata')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--prepare',type=Path);p.add_argument('--check',type=Path);a=p.parse_args()
    if a.prepare:update(a.prepare)
    if a.check:verify(a.check)
