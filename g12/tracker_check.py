"""Read-only public tracker parity check, including formula and validation ranges."""
import csv,zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
P=Path(__file__).resolve().parents[1]/'progress'
def read(name):
    with (P/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.reader(f))[1:]
def main():
    assert __debug__
    tasks=read('PROGRESS')
    with zipfile.ZipFile(P/'American_Destiny_Progress.xlsx') as z:
        assert len(z.namelist())==11 and not any('external' in k.lower() or 'docprops' in k.lower() or 'vba' in k.lower() for k in z.namelist())
        strings=[''.join(c.itertext()) for c in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        used=set()
        def val(cell):
            v=cell.findtext('{*}v','')
            if cell.get('t')=='s':
                used.add(int(v));return strings[int(v)]
            if cell.get('t')=='inlineStr':return ''.join(cell.find('{*}is').itertext())
            return v
        results=[]
        for i in range(1,5):
            root=ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml'))
            assert not any(c.get('hidden') in ('1','true') for c in root.iter())
            data=[[] for _ in range(100)]
            for row in root.findall('.//{*}row'): data[int(row.get('r'))-1]=[val(c) for c in row]
            while not data[-1]:data.pop()
            results.extend(c.text for c in root.findall('.//{*}f'))
            if i==1:
                assert data[4][1:4]==['17','3','0.17647058823529413']
                assert 'A5:A21' in results[0] and all('D5:D21' in v for v in results[1:3])
            elif i==4:assert data[4:]==read('CHANGE_LOG')
            else:
                expected=[r[:1]+r[2:] for r in tasks if r[1]==('Ядро' if i==2 else 'Дополнения')]
                assert data[4:]==expected,[(n,u,v) for n,(u,v) in enumerate(zip(data[4:],expected)) if u!=v][:1]
                if i==2:
                    assert len(expected)==17 and sum(r[3]=='Выполнено' for r in expected)==3
                    assert any('D21' in d.get('sqref') for d in root.findall('.//{*}dataValidation'))
        assert used==set(range(len(strings))) and len(results)==32
        print(len(tasks),'tasks,',len(read('CHANGE_LOG')),'entries, 32 formulas. CSV/XLSX match.')
if __name__=='__main__':main()
