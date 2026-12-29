"""Execute the generated credit bodies and guards, including their callbacks."""
from deck import *
from simulate import Notes,copy
from overseas import TAGS
class Portfolio(Notes):
    def __init__(self,root):
        super().__init__(root)
        self.states['USA']['flags'].update(['ad_ext_buttonwood_exchange_rewarded','ad_strategic_partnerships_rewarded'])
    def match(self,t,n):
        if n.key.startswith('ad_15_'):
            if not n.group:return self.match(t,self.gates.first(n.key))
            return all(self.match(t,c) for c in n.children())
        if n.key=='any_country':
            return any(all(self.match(tag,c) for c in n.children()) for tag in self.states if tag!=t)
        if n.key in TAGS and n.key!='GBR':return n.key in self.states and all(self.match(n.key,c) for c in n.children())
        return super().match(t,n)
    def apply(self,t,items):
        # G14 handles USA and GBR scopes. Outgoing SPA/NED offers only enqueue an event.
        if any(c.key in TAGS[1:] for c in items.children()):
            for c in items.children():
                if c.key in TAGS[1:]:
                    assert all(x.key=='country_event' for x in c.children())
                else:super().apply(t,Single(c))
        else:super().apply(t,items)
class Single:
    def __init__(self,n):self.n=n
    def children(self):return [self.n]
def test(root):
    from unittest.mock import patch
    import simulate
    with patch.object(simulate,'Notes',Portfolio):simulate.notes(root)
    w=Portfolio(root)
    us=w.states['USA']
    us['cash']=1200
    for t in ('SPA','NED'):w.states[t]=copy.deepcopy(w.states['GBR'])
    def offer(t):w.apply('USA',w.defs.first('ad_14_do_offer_'+t))
    def full():return w.match('USA',w.gates.first('ad_15_full'))
    us['flags'].add('ad_v2_export_asked')
    offer('GBR')
    assert 'ad_14_portfolio' not in us['flags']
    us['flags'].remove('ad_v2_export_asked')
    offer('GBR');offer('SPA');offer('NED')
    assert full() and 'ad_14_offer_NED' not in us['flags']
    for tag,n in [('SPA',5606),('GBR',5600)]:
        w.fire(tag,n);w.fire(tag,n)
    assert full() and w.cash()==(800,850,850,650)
    assert w.match('USA',w.gates.first('ad_15_capital400'))
    w.fire('SPA',5608,1);w.fire('SPA',5608)
    w.fire('GBR',5602);w.fire('GBR',5602)
    assert not full() and w.cash()==(1010,640,850,650)
    offer('NED');assert full()
    w.fire('NED',5612,1);w.fire('NED',5612)
    w.fire('SPA',5609);w.fire('SPA',5609)
    assert w.cash()==(1220,640,640,650) and sum(w.cash())==3150
    assert not full()
    print('SIMULATION PASS · 12 G14 cases and concurrent portfolio')
if __name__=='__main__':test(Path(sys.argv[1]))
