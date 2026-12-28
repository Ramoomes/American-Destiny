"""Read-only parity tests. Do not resave the Excel files."""
import csv,openpyxl
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'docs/g12'
data=list(csv.reader((p/'ideas.csv').open()))
book=openpyxl.load_workbook(p/'ideas.xlsx')
s,c=book.worksheets
assert list(map(list,c.iter_rows(min_row=5,min_col=2,max_col=19,max_row=40,values_only=True)))==data
assert len(data)==36 and s.data_validations.count==1
assert s.data_validations.dataValidation[0].formula1.strip('"').split(',')==[r[0] for r in data[1:]]
for i in range(6,16):
    assert s[f'C{i}'].value is None
    for col in 'DEFG':
        cell=s[col+str(i)]
        assert cell.data_type=='f' and f'C{i}' in cell.value and '#REF!' not in cell.value
assert not book._external_links
print('35 records match, 10 blank slots, 40 formulas and list validation')
