import json,heapq,math
import numpy as np
from scipy import ndimage as nd
R='/home/user/coop/'
m=json.load(open(R+'data/maps/moor.json')); C=np.array([[int(c) for c in r] for r in m['rows']])
free=nd.distance_transform_edt(C>0)
def route(a,b):
    a,b=(int(a[0]),int(a[1])),(int(b[0]),int(b[1])); D={a:0};P={};h=[(0,a)]
    while h:
        d,p=heapq.heappop(h)
        if p==b: break
        if d>D[p]: continue
        for dx in(-1,0,1):
            for dy in(-1,0,1):
                q=(p[0]+dx,p[1]+dy)
                if (dx or dy) and C[q[1]][q[0]]>0:
                    e=d+math.hypot(dx,dy)*(1+3/max(1,free[q[1]][q[0]]))
                    if e<D.get(q,1e9): D[q]=e;P[q]=p;heapq.heappush(h,(e,q))
    o=[b]
    while o[-1]!=a: o.append(P[o[-1]])
    o=o[::-1][::7]+[b]
    return [[x+.5,y+.5] for x,y in o]
old=json.load(open(R+'data/land/moor.json'))
roads=[{"wide":1.9,"line":[[62,34.5],[60,41],[57.6,47],[58.6,54],[56.6,62],[58.6,70],[58,78],[62,86]]},{"wide":1.7,"line":[[58.4,52.5],[66,51],[75,48.5],[84,50],[88.6,49],[88,57],[86.3,65],[88.5,74],[89.5,82],[88,104]]}]
for a,b in old['paths']:
    inside=lambda p:46<p[0]<92 and 36<p[1]<80
    l=route(a,b)
    run=[]
    for p in l+[None]:
        if p is None or inside(p):
            if len(run)>2: roads.append({"wide":1.6,"line":run})
            run=[]
        else: run.append(p)
plan={"theme":"painted","seed":18,"corner":[40,30,96,86],"land":[-16,-24,192,184],"shade":[0.667,-0.48],"roads":roads,
 "clear":[[62,46,5],[53,58,0.1],[64,57,5]],"trees":[],"crowns":{},"listed":[],"paths":old['paths'],"spots":[],"built":[],"flats":old.get('flats',[]),"held":[],"decals":[],"forms":[]}
o=[]
for k,v in plan.items():
    o.append(' "%s": %s'%(k,json.dumps(v) if not(isinstance(v,list) and v and isinstance(v[0],(list,dict))) else '[\n  '+',\n  '.join(json.dumps(x) for x in v)+'\n ]'))
open(R+'data/land/painted/moor.json','w').write('{\n'+',\n'.join(o)+'\n}\n'); print(len(roads))
