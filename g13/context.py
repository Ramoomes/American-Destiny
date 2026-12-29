"""Import the pinned, checked G09–G12 modules without changing their source."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
for p in (ROOT/'g12',ROOT/'g11',ROOT/'v24',ROOT/'tests/autonomous/script',ROOT):
    if str(p) not in sys.path: sys.path.append(str(p))
import common12
from domain import body,block
from verify import parse,shape,T,E,H
from package import sha,safe_name,zip_bytes,checksum_manifest,write_immutable
from panel import loc,ENTRY,flag,no,LEDGER
