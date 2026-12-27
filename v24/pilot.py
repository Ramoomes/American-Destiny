"""Isolated H11 smoke test. No installation or replacement of a game file."""
from package import HERE, INPUTS, base, localise
from domain import ACTIONS, factor, body
import re, struct

P = HERE/'prototype'
LABELS = {
 'ad_24_readout_label': (r'CONGRESS\nFederal influence [Root.ad_21_house]/4  ·  Strain [Root.ad_21_rift]/4',
                         r'КОНГРЕСС\nВлияние центра [Root.ad_21_house]/4  ·  Раскол [Root.ad_21_rift]/4'),
 'ad_24_readout_tt': ('Session cycle active. At 0 or 4 the next sitting opens in deadlock.',
                      'Созывы идут. При 0 или 4 следующее заседание начнётся с тупика.'),
 'ad_24_broker_label': ('Senate settlement  ·  90', 'Посредничество Сената  ·  90'),
 'ad_24_broker_tt': ('Once before the convention, at peace and strain 2 or higher. Pay 90 ducats to reduce strain by 2 and restore influence to 2.',
                     'Один раз до конвента, в мирное время при расколе от 2. За 90 дукатов раскол снизится на 2, влияние центра вернётся к 2.')
}


def check():
    gui, gfx, custom = [(P/('ad_24.'+ext)).read_text() for ext in ('gui','gfx','txt')]
    for kind,typ in [('window','windowType'),('text_box','instantTextBoxType'),('button','guiButtonType')]:
        entry = body(custom,'custom_'+kind)
        element = body(gui,typ)
        assert 'scripted = yes' in element and re.search(r'name = (\w+)',entry)[1] in element
    for symbol,w,h in [('plate',360,124),('brass',294,34)]:
        data = (P/f'ad_24_{symbol}.dds').read_bytes()
        assert data[:4]==b'DDS ' and struct.unpack_from('<II',data,12)==(h,w)
        assert 'GFX_ad_24_'+symbol in gui and 'GFX_ad_24_'+symbol in gfx and f'ad_24_{symbol}.dds' in gfx
    for key in LABELS:
        assert key in gui+custom
    button = body(custom,'custom_button')
    assert body(button,'trigger')=='ad_24_can_mediation = yes'
    assert body(button,'effect')=='ad_24_do_mediation = yes'
    for p in INPUTS:
        files = base(p)
        factor(files,ACTIONS)
        localise(LABELS,'RU' if 'GEKS' in p else 'EN')
        guard = body(files['common/scripted_triggers/ad_24.txt'].decode(),'ad_24_can_mediation')
        handler = body(files['common/scripted_effects/ad_24.txt'].decode(),'ad_24_do_mediation')
        assert 'NOT = { has_country_flag = ad_21_mediation_done }' in guard
        assert handler.count('set_country_flag = ad_21_mediation_done')==1
        assert 'limit = { ad_24_can_mediation = yes }' in handler
        assert 'ad_24_do_mediation = yes' in files['decisions/ad_21.txt'].decode()
    print('H11 STATIC PASS: 4 inputs, 3 bindings, 2 DDS, 1 shared guarded action. Runtime BLOCKED.')


if __name__=='__main__':
    check()
