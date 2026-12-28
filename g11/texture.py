"""Original, resolution-matched vector work for the 480 by 512 government child."""
def box(x,y,w,h,paint,edge='#201916',r=1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{paint}" stroke="{edge}"/>'

def defs(style):
    palettes=[
        ('#394851','#1b2934','#596453','#262e25','#794038','#461f22','#505c66','#253340'),
        ('#524538','#302721','#936239','#442622','#48452f','#262924','#70533d','#38251e'),
        ('#2c4053','#152333','#53697d','#182d44','#374f67','#1b2534','#415d68','#1a2d3f')]
    p=palettes[style]
    out=''
    for key,colors in [('cloth',p[:2]),('ribbon',p[2:4]),('velvet',p[4:6]),('steel',p[6:]),('brass',['#52331f','#ecd599','#aa8148','#79512b','#39231a']),('bar',['#7a532b','#e7c788','#805834'])]:
        out+=f'<linearGradient id="{key}" x2="0" y2="1">'+''.join(f'<stop offset="{i/(len(colors)-1)}" stop-color="{c}"/>' for i,c in enumerate(colors))+'</linearGradient>'
    return out+'''<pattern id="weave" width="7" height="5" patternUnits="userSpaceOnUse">
    <path stroke="#070e12" opacity=".12" d="M0 1h7M0 3h4M1 0v5M5 2v2"/>
    <path stroke="#f9e6c2" opacity=".055" d="M2 2h5M1 4h3M3 0v2"/></pattern>
    <g id="scroll"><path fill="none" stroke="url(#bar)" stroke-width="2" d="M0 34C1 13 10 7 20 9C31 12 21 22 17 16Q15 13 21 13M0 27C8 5 30 7 56 6M4 17Q20 0 43 6"/>
    <path fill="url(#brass)" d="M10 11Q14 -2 30 2Q22 9 10 11M24 8Q36 16 43 8Q32 7 24 8M6 18Q16 17 10 29Z"/>
    <circle cx="4" cy="6" r="5" fill="url(#brass)" stroke="#291a14"/><circle cx="4" cy="6" r="2.6" fill="#763531"/></g>'''

def frame(x,y,w,h,bg):
    return (box(x,y,w,h,'url(#brass)','#120f0a',3)+box(x+2,y+2,w-4,h-4,'url(#'+bg+')','#39261c',2)
            +box(x+3,y+3,w-6,h-6,'url(#weave)','#655a46'))

def asset(k):
    if k=='board':
        a=frame(1,1,478,510,'cloth')+box(6,6,468,500,'none','#aa8550',4)
        a+=frame(10,9,460,32,'ribbon')+frame(12,42,456,69,'velvet')
        a+=box(15,112,450,27,'#1b2329','#736447')+box(16,140,448,43,'url(#weave)','none')
        for y in (186,424):
            a+=box(15,y,450,3,'url(#bar)')
            a+=f'<path fill="url(#brass)" stroke="#342317" d="M220 {y+1}l20 -5 20 5 -20 5Z"/>'
        for j in range(4):
            a+=box(16,191+j*57,448,54,'#19232b','#4a4e4a',2)+box(17,192+j*57,446,52,'url(#weave)','none')
        for x in (0,480):
            for y in (0,512):
                a+=f'<use xlink:href="#scroll" transform="translate({x} {y}) scale({-1 if x else 1} {-1 if y else 1})"/>'
        for x in (68,412):
            a+=f'<g transform="translate({x} 25)"><path fill="url(#brass)" stroke="#271b11" d="M-14 -8Q0 -3 14 -8L10 3 0 12 -10 3Z"/><path fill="#293446" d="M-10 -5Q0 -1 10 -5L7 2 0 9 -7 2Z"/><path fill="#d1bc8c" d="M0 -4L2 0 7 0 3 3 4 6 0 4 -4 6 -3 3 -7 0 -2 0Z"/></g>'
        return a
    if k in ('bill','link'):
        w=216 if k=='bill' else 144
        a=frame(.5,.5,w-1,31,'steel' if k=='bill' else 'ribbon')
        for x in (7,w-7):
            a+=f'<path fill="url(#brass)" stroke="#392d23" d="M{x} 9l3 7 -3 7 -3 -7Z"/>'
        return a
    i=int(k[-1])
    a=box(1,2,214,8,'#161a1c','#af8b56',3)
    a+=box(3,4,4+i*51,4,'#798e70' if k.startswith('house') else '#aa5441','none')
    for j in range(5):
        x=6+j*51
        a+=f'<path fill="url(#brass)" stroke="#241b13" d="M{x} 0l{5 if j==i else 1} 6 -{5 if j==i else 1} 6 -{5 if j==i else 1} -6Z"/>'
    return a
