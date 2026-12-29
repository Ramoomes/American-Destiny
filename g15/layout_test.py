from deck import *
def measure(panel):
    import subprocess
    from fontTools.ttLib import TTFont
    font=TTFont(subprocess.check_output(['fc-match','Liberation Serif','-f','%{file}']).decode())
    cmap=font.getBestCmap()
    bad=set()
    for p,k,kind,x,y,w,h,label,sprite in panel.boxes:
        if not label:continue
        for t in pair(label):
            width=sum(font['hmtx'][cmap[ord(c)]][0] for c in t)*18/font['head'].unitsPerEm
            if width>w-(8 if kind=='button' else 2):bad.add((t,round(width),w))
    return sorted(bad)
def fits(width,height,scale):
    return all((o+s)*scale<=n*100 for o,s,n in zip(ORIGIN,(480,512),(width,height)))
if __name__=='__main__':
    p=Panel(set(prior.COMBINED)|{'province'})
    bad=measure(p)
    print(len(bad),bad[:40])
    for w,h in [(1280,720),(1920,1080)]:
        for z in (100,125,150):print(w,h,z,fits(w,h,z))
    assert not bad
