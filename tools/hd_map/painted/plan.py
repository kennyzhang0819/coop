"""Writes data/land/painted/moor.json: roads, trees and what stands at the edges. python3.13 tools/hd_map/painted/plan.py, then
ground.py, which paints the trees' shade from it."""
import json,heapq,math,random
import numpy as np
from scipy import ndimage as nd
import os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","..","")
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
# trees stand where nobody walks: [kind, x, y, size, turn, height of their foot]
trees=[["oak_c",49.3,41.6,1.0,20,1.0],["oak_a",49.0,47.6,0.95,-25,1.0],["oak_b",50.6,52.0,0.88,10,1.35],["oak_b",56.5,39.0,0.9,-20,0.6],["oak_a",80.0,61.4,0.9,25,-0.45],["oak_a",46.0,38.9,0.9,0,1.2],["oak_c",57.5,80.9,0.85,-10,0.8],["oak_a",95.8,59.5,0.9,10,-0.3],["oak_b",94.2,66.5,0.85,-15,-0.4]]
TONES=[[1,1,1],[0.86,0.98,1.0],[1.10,1.0,0.86],[0.95,0.95,0.95],[1.22,1.02,0.72]]
islets=[(79.9,61.6),(95.7,59.7),(94.1,66.7)]  # a tree by the water stands on stones
r=random.Random(4)
listed=[["painted/ruin/ring",75.2,67.6,0.35,1.0,-20,-24],["painted/ruin/steps",75.9,69.9,-0.85,1.0,-20,0],["painted/ruin/pillar_a",71.2,70.4,-1.1,1.0,15,6],["painted/ruin/pillar_b",79.6,68.3,-1.0,1.0,50,-9]]
for x,y in islets:
    for i in range(5):
        a=i*1.257+r.uniform(-.3,.3); listed.append([r.choice(["painted/stones/stone_a","painted/stones/stone_b","painted/stones/stone_c"]),round(x+math.cos(a)*1.0,2),round(y+math.sin(a)*0.9,2),-1.05,round(r.uniform(1.0,1.35),2),r.randrange(360),0])
    listed.append(["painted/green/fern_b",round(x+1.0,2),round(y+0.8,2),-0.35,0.9,r.randrange(360),0]); listed.append(["painted/green/bush_b",round(x-1.1,2),round(y+0.6,2),-0.4,1.0,r.randrange(360),0])
def wild(kinds,n,x0,y0,x1,y1,y,size,far=0.0,ok=lambda x,y:True):
    """Strewn over ground nobody walks on."""
    got=[]
    for _ in range(n*60):
        if len(got)==n: break
        x,z=r.uniform(x0,x1),r.uniform(y0,y1)
        if C[int(z)][int(x)]!=0 or not ok(x,z) or any(math.hypot(x-a,z-b)<far for a,b in got): continue
        got.append((x,z)); listed.append([r.choice(kinds),round(x,2),round(z,2),y,round(r.uniform(*size),2),r.randrange(360),0])
wet=nd.distance_transform_edt(C==0)
shore=lambda a,b:lambda x,y:a<wet[int(y)][int(x)]<=b
wild(["painted/green/pad_a","painted/green/pad_b"],15,66,57,88,86,-0.68,(0.9,1.3),2.0,shore(1.0,3.0))
wild(["painted/green/reed_a","painted/green/reed_b"],34,62,55,90,88,-0.75,(1.0,1.5),1.3,shore(0.9,1.6))
wild(["painted/green/fern_a","painted/green/fern_b","painted/green/bush_a","painted/green/bush_b"],30,47,38,52,54,1.0,(0.9,1.35),1.1)
wild(["painted/green/fern_a","painted/green/bush_a","painted/green/bush_b"],20,44,38,62,40,0.6,(0.9,1.3),1.4)
wild(["painted/green/fern_a","painted/green/bush_a","painted/green/bush_b"],24,46,80,64,82,0.7,(0.9,1.3),1.4)
wild(["painted/green/fern_a","painted/green/bush_a","painted/green/bush_b"],12,46,80,55,82,1.1,(1.0,1.4),1.1)
# at the foot of the cliff, by the last cell one cannot walk on
for kind,x,y,size in [["caps/cap_a",52.1,44.6,0.85],["caps/cap_b",52.0,50.2,1.1],["green/fern_b",52.2,46.2,0.9],["green/fern_b",51.9,57.0,0.8],["green/fern_b",53.2,66.4,0.9],["caps/cap_b",62.2,39.9,1.0],["green/fern_a",53.0,70.6,0.8],["caps/cap_a",53.9,73.8,0.8]]:
    listed.append(["painted/"+kind,x,y,0.0,size,r.randrange(360),0])
listed=[{"piece":q[0],"at":[q[1],q[2],q[3]],"size":q[4],"turn":q[5]%360,"tip":q[6]} for q in listed]
plan={"theme":"painted","seed":18,"corner":[40,30,96,86],"land":[-16,-24,192,184],"shade":[0.667,-0.48],"roads":roads,
 "clear":[[62,46,5],[53,58,0.1],[64,57,5]],"trees":[{"piece":"painted/trees/"+k,"at":[x,y],"size":s,"turn":t,"foot":h,"tone":TONES[i%5]} for i,(k,x,y,s,t,h) in enumerate(trees)],
 "crowns":json.load(open(R+"art3d/hd/painted/crowns.json")),"listed":listed,"stones":[[x,y,1.9] for x,y in islets]+[[71.2,70.4,0.5],[79.6,68.3,0.5],[72.6,66.7,0.45],[77.8,68.5,0.45],[74.6,69.5,0.8],[76.0,70.1,0.9],[77.4,70.6,0.7]],"paths":old['paths'],"spots":[],"built":[],"flats":old.get('flats',[]),"held":[],"decals":[],"forms":[]}
o=[]
for k,v in plan.items():
    o.append(' "%s": %s'%(k,json.dumps(v) if not(isinstance(v,list) and v and isinstance(v[0],(list,dict))) else '[\n  '+',\n  '.join(json.dumps(x) for x in v)+'\n ]'))
open(R+'data/land/painted/moor.json','w').write('{\n'+',\n'.join(o)+'\n}\n'); print(len(roads))
