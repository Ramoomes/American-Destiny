#!/usr/bin/env python3
"""Render selected original EU4 previews for private design review; no network."""
import argparse
import json
import math
from pathlib import Path
import re
from PIL import Image, ImageDraw, ImageFont


def run(selection, library, output, font=None):
    base = library.resolve()
    catalog = json.loads(selection.read_text(encoding="utf-8-sig"))
    seen = set()
    def face(size):
        return ImageFont.truetype(str(font or "DejaVuSans.ttf"), size)
    regular, small, heading, namefont = (face(n) for n in (19, 15, 36, 23))
    for pos, group in enumerate(catalog, 1):
        slug = group["slug"]
        if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,48}", slug) or slug in seen:
            raise ValueError(f"Invalid or duplicate sheet ID: {slug!r}")
        seen.add(slug)
        cards = group["cards"]
        if not 1 <= len(cards) <= 36: raise ValueError("Use 1–36 references per sheet")
        cols, w, h, pad, top = 3, 368, 224, 24, 110
        sheet = Image.new("RGB",(2*pad+cols*w,top+math.ceil(len(cards)/cols)*h+52),"#ede7db")
        d=ImageDraw.Draw(sheet)
        def txt(x,y,s,f=regular,colour="#282721"):
            d.text((x,y),s,font=f,fill=colour)
        txt(pad,14,f"EUROPA UNIVERSALIS IV   /   AMERICAN DESTINY     •     {pos:02d}",small,"#694a2c")
        txt(pad,39,group["title"],heading)
        for i,card in enumerate(cards):
            path=(base/card["preview"]).resolve()
            if not path.is_relative_to(base) or path.suffix.lower() != ".png": raise ValueError("Invalid preview path")
            with Image.open(path) as raw:
                if raw.format != 'PNG': raise ValueError("Expected an original PNG preview")
                raw.load()
                thumb=raw.convert('RGBA')
            x,y=pad+i%cols*w,top+i//cols*h
            x2=x+w-12
            d.rectangle((x,y,x2,y+h-13), fill="#faf6ee",outline="#b2a698",width=1)
            d.rectangle((x+1,y+1,x2-1,y+112), fill="#34373a")
            # Ledger/caption below gives native dimensions. Bounded enlargement for tiny icons.
            ratio=min(3,(w-36)/thumb.width,98/thumb.height)
            dest=(max(1,round(thumb.width*ratio)),max(1,round(thumb.height*ratio)))
            thumb=thumb.resize(dest,Image.Resampling.LANCZOS if ratio<1 else Image.Resampling.NEAREST)
            sheet.paste(thumb,(x+(w-12-dest[0])//2,y+(114-dest[1])//2),thumb)
            txt(x+10,y+117,card['label'],namefont)
            # Keep the exact identifier readable instead of replacing its tail with ellipses.
            ident=card['sprite']
            sz=19
            while sz>10 and d.textlength(ident,font=face(sz))>w-32: sz-=1
            txt(x+10,y+152,ident,face(sz),"#314150")
            txt(x+10,y+182,str(Path(card['preview']).name)+"   |   "+str(card['width'])+" × "+str(card['height']),small,"#685341")
        txt(pad,sheet.height-36,"Оригинальные превью · Каталожные размеры · Масштаб ячеек различается",small)
        output.mkdir(parents=True,exist_ok=True)
        sheet.save(output/f"{pos:02d}-{slug}.png",optimize=True)
    return len(catalog)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--selection",type=Path,required=True)
    p.add_argument("--library",type=Path,required=True,help="Folder containing preview/ and the original CSV catalogs")
    p.add_argument("--output",type=Path,required=True,help="Private output directory (outside mod and public repository)")
    p.add_argument("--font",type=Path,help="Optional Cyrillic-capable TTF, e.g. a local Windows font")
    a=p.parse_args();print(f"{run(a.selection,a.library,a.output,a.font)} sheets written")
