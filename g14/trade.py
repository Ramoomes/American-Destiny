"""Compare the G1-A topologies on a private nodes.json extraction. Never serialize game files."""
from collections import deque
from graphlib import TopologicalSorter
import json,sys,csv
from pathlib import Path
E='chesapeake_bay'
W='california'
CUT=[(E,'st_lawrence'),(E,'english_channel')]
POLY='polynesia_node'
PLANS={'V0':([],[]),'T1':(CUT,[]),'T2':(CUT,[('philippines',W)]),
       'T3':(CUT+[(W,t) for t in ('mexico','mississippi_river','girin',POLY)],[(POLY,W)]),
       'T4':(CUT+[(W,'mexico'),(W,POLY)],[(POLY,W)])}
def routes(graph,start):
    dist={start:0}
    queue=deque([start])
    while queue:
        x=queue.popleft()
        for y in graph[x]:
            if y not in dist:
                dist[y]=dist[x]+1
                queue.append(y)
    return dist
def compare(data):
    order=data['order']
    assert len(set(order))==len(order)==80
    for variant,(minus,plus) in PLANS.items():
        g={x:set(data['nodes'][x]['outgoing'] or []) for x in order}
        assert sum(map(len,g.values()))==159
        for x,y in minus:g[x].remove(y)
        for x,y in plus:
            assert y not in g[x]
            g[x].add(y)
        assert len(list(TopologicalSorter(g).static_order()))==80
        bad=sum(order.index(x)>=order.index(y) for x in order for y in g[x])
        for src in (E,W,'philippines',POLY,'malacca','mexico','carribean_trade','mississippi_river','ohio'):
            d=routes(g,src)
            yield [variant,sum(map(len,g.values())),bad,sum(not r for r in g.values()),src,*[d.get(y,'-') for y in (E,W,'english_channel','sevilla')]]
if __name__=='__main__':
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow(['variant','edges','order_errors','ends','from',E,W,'english_channel','sevilla'])
    w.writerows(compare(json.loads(Path(sys.argv[1]).read_text())))
