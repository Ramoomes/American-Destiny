"""Accept only the two documented chains of named hosts in a private installation."""
from install import blocks,direct
import re
def inject(raw,host,fragment):
    if b'\0' in raw or re.search(rb'ad_(?:g10|14|15)_',raw,re.I):raise ValueError('binary or occupied GUI')
    clean,items=blocks(raw)
    if b'"' in clean:raise ValueError('unbalanced GUI')
    def match(i,expected):
        kind,start,end,parent=items[i]
        if kind not in (b'windowType',b'containerWindowType') or parent is None:return False
        names=list(re.finditer(rb'\bname\s*=\s*',direct(clean,items,i)))
        if len(names)!=1:return False
        return bool(re.match(rb'\s*(?:"'+expected+rb'"|'+expected+rb'(?=[\s}]))',raw[start+1+names[0].start()+len(names[0][0].rstrip()):]))
    def gui(i):return i is not None and items[i][0]==b'guiTypes' and items[i][3] is None
    matches=[i for i in range(len(items)) if match(i,host)]
    if len(matches)!=1:raise ValueError('absent or ambiguous host '+host.decode())
    _,_,end,p=items[matches[0]]
    if host==b'province_window':
        if not (match(p,b'provinceview') and gui(items[p][3])):raise ValueError('unexpected province parent')
    elif host!=b'countrygovernmentview' or not gui(p):raise ValueError('unexpected government parent')
    return raw[:end]+b'\n'+fragment.encode('ascii')+b'\n'+raw[end:]
