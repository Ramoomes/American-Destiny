"""Rebuild the v2.3 DXT1 paintings offline using Pillow 13.0.0. No game files needed."""
from io import BytesIO
from pathlib import Path
import hashlib,json,struct
from PIL import Image
HERE=Path(__file__).resolve().parent
def generate():
    outdir=HERE/'panels'; outdir.mkdir(exist_ok=True)
    for row in json.loads((HERE/'sources.json').read_text(encoding='utf-8')):
        master=(HERE/row['master']).read_bytes()
        assert hashlib.sha256(master).hexdigest()==row['master_sha256'],row['key']
        with Image.open(BytesIO(master)) as im:
            assert list(im.size)==row['master_size']
            panel=im.convert('RGB').crop(tuple(row['crop'])).resize((512,132),Image.Resampling.LANCZOS)
            target=outdir/('ad_23_'+row['key']+'.dds')
            panel.save(target,format='DDS',pixel_format='DXT1')
            data=target.read_bytes()
            assert len(data)==128+512*132//2 and data[:4]==b'DDS ' and data[84:88]==b'DXT1'
            assert struct.unpack_from('<II',data,12)==(132,512)
if __name__=='__main__':generate()
