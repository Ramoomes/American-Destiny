#!/usr/bin/env python3
"""Re-create vendored plain identifier data from an offline, pinned MIT checkout."""
import argparse
import hashlib
import json
import re
from pathlib import Path
REF="a85622d368bbb7afca938ed70fdd5eda44aec769"
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cwt_checkout",type=Path);ap.add_argument("out",type=Path)
    args=ap.parse_args()
    d={"source":"https://github.com/cwtools/cwtools-eu4-config/tree/"+REF,"sha":REF,"license":"MIT; see CWT-LICENSE.txt","note":"Literal effect/trigger aliases and modifier aliases/registrations only; nonexhaustive EU4 1.37.5 coverage. No engine or CWTools runtime."}
    for group in ("effect","trigger","modifier"):
        path=args.cwt_checkout/(group+"s.cwt")
        content=path.read_bytes()
        if hashlib.sha256(content).hexdigest()!=EXPECTED[group]:
            raise SystemExit(f"Input mismatch ({path.name}); expected pinned config {REF}")
        txt=content.decode("utf8")
        keys=set(re.findall(r"^alias\["+group+r":([a-zA-Z0-9_]+)\]\s*=",txt,re.M))
        if group=="modifier":
            block=re.search(r"^modifiers\s*=\s*\{(.*?)^\}",txt,re.M|re.S).group(1)
            keys.update(re.findall(r"^\s*([a-zA-Z0-9_]+)\s*=",block,re.M))
        d[group]=sorted(keys)
    args.out.write_text(json.dumps(d,ensure_ascii=False,indent=1)+"\n",encoding="utf-8")
EXPECTED={'effect': 'd0e20325cfaf754e0fcca82af09f3b9ecbe1318a4db792796a8043ecad3a17ba', 'trigger': '9082580aa80c12a0a6543cbb58a63d70ad17933696771c701c3b4b8dd4604c76', 'modifier': '8cb5cae0fc4063378a7f08c20cb4d8801690bd3b50fbeaf4e36add9c53a7d56e'}
if __name__=="__main__":main()
