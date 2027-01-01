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
old=json.load(open(R+'tools/hd_map/painted/ways.json')) # the moor's paths and its level places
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
trees=[["oak_a",49.2,42.3,0.93,20,0.9],["oak_c",81.3,63.7,0.9,25,-0.45],["oak_d",97.7,27.2,0.88,0,0.0],["willow",132.8,112.2,1.0,0,-0.45],["willow",153.6,115.8,0.92,30,-0.45],["willow",143.4,124.0,1.05,-25,-0.45],["oak_c",5.6,23.5,0.62,0,None],["oak_c",5.9,29.5,0.56,30,None],["oak_c",5.2,35.5,0.64,-20,None],["hollow",70.0,134.0,1.0,0,0.0],["oak_b",95.8,59.5,0.9,10,-0.3],["fir_a",94.2,66.5,0.9,-15,-0.4]]
islets=[(81.2,63.9),(95.7,59.7),(94.1,66.7),(132.7,112.4),(153.5,116.0),(143.3,124.2)]  # a tree by the water stands on stones
r=random.Random(4)
listed=[["painted/ruin/ring",75.2,67.6,0.35,1.0,-20,-24],["painted/ruin/steps",75.9,69.9,-0.85,1.0,-20,0],["painted/ruin/pillar_a",71.2,70.4,-1.1,1.0,15,6],["painted/ruin/pillar_b",79.6,68.3,-1.0,1.0,50,-9]]
for x,y in islets:
    for i in range(5):
        a=i*1.257+r.uniform(-.3,.3); listed.append([r.choice(["painted/stones/stone_a","painted/stones/stone_b","painted/stones/stone_c"]),round(x+math.cos(a)*1.0,2),round(y+math.sin(a)*0.9,2),-1.05,round(r.uniform(1.0,1.35),2),r.randrange(360),0])
    listed.append(["painted/leaves/fern_b",round(x+1.0,2),round(y+0.8,2),-0.35,0.9,r.randrange(360),0]); listed.append(["painted/leaves/bush_b",round(x-1.1,2),round(y+0.6,2),-0.4,1.0,r.randrange(360),0])
def wild(kinds,n,x0,y0,x1,y1,y,size,far=0.0,ok=lambda x,y:True):
    """Strewn over ground nobody walks on."""
    got=[]
    for _ in range(n*60):
        if len(got)==n: break
        x,z=round(r.uniform(x0,x1),2),round(r.uniform(y0,y1),2)
        if C[int(z)][int(x)]!=0 or not ok(x,z) or any(math.hypot(x-a,z-b)<far for a,b in got): continue
        got.append((x,z)); listed.append([r.choice(kinds),round(x,2),round(z,2),y,round(r.uniform(*size),2),r.randrange(360),0])
wet=nd.distance_transform_edt(C==0)
shore=lambda a,b:lambda x,y:a<wet[int(y)][int(x)]<=b
wild(["painted/green/pad_a","painted/green/pad_b"],15,66,57,88,86,-0.68,(0.9,1.3),2.0,shore(1.0,3.0))
wild(["painted/green/reed_a","painted/green/reed_b"],34,62,55,90,88,-0.75,(1.0,1.5),1.3,shore(0.9,1.6))
# groups where one cannot walk: the strips by the ramps, the cliff's gap, the shore
for q in [["painted/ruin/shrine",59.9,39.0,0.0,0.95,0,0],["painted/ruin/fallen",71.9,67.6,-0.95,1.0,38,0],["painted/leaves/fern_a",58.3,39.3,0.0,1.0,40,0],["painted/caps/cap_b",57.4,39.6,0.0,0.9,10,0],["painted/leaves/bush_a",53.2,38.9,0.0,1.0,20,0],
  ["painted/sleeper/giant",49.3,46.9,0.0,1.0,28,0],["painted/lit/flame",49.3,46.9,0.0,1.0,28,0],["painted/props/barrels",50.5,51.3,0.0,0.95,-15,0],["painted/leaves/fern_b",47.9,47.6,1.0,1.1,20,0],["painted/leaves/fern_a",48.6,51.0,0.5,1.0,80,0],["painted/leaves/fern_a",47.9,49.3,0.3,1.0,10,0],["painted/caps/cap_a",48.3,50.3,0.1,1.1,0,0],["painted/leaves/bush_b",47.3,46.0,1.9,1.1,0,0],["painted/caps/cap_b",51.3,47.6,0.0,0.8,70,0],
  ["painted/props/handcart",60.2,80.9,0.0,1.0,12,0],["painted/leaves/fern_b",57.7,81.3,0.0,1.1,0,0],["painted/trees/roots_b",54.4,81.0,0.4,0.9,30,0],["painted/snags/snag_b",56.6,81.2,0.3,0.55,0,0],["painted/ruin/pillar_b",52.2,81.0,0.6,0.9,15,0],["painted/old/menhir_b",46.4,39.0,1.6,0.6,20,0],["painted/leaves/bush_a",47.6,38.8,1.4,1.1,60,0],["painted/leaves/bush_a",50.8,81.1,0.8,1.1,0,0],["painted/leaves/fern_a",48.6,81.0,0.9,1.2,0,0],["painted/leaves/bush_b",46.8,80.8,1.2,1.1,90,0]]:
    listed.append(q)
# the causeway: a bridge that once went over both waters; a boat
O="painted/old/"; T_="painted/timber/"
for q in [[O+"pier_c",77.2,75.3,-.7,1.0,5,0],[O+"pier_b",82.2,74.7,-.7,1.0,5,0],[O+"pier_a",95.7,73.9,-.7,1.0,5,0],[O+"pier_b",100.9,73.4,-.75,1.0,5,0],[O+"pier_c",106.3,72.9,-.9,1.0,5,0],[T_+"boat",97.4,85.6,-.62,1.1,62,0],[T_+"lantern",92.5,59.4,-.5,1.0,160,0],[T_+"lantern",85.2,92.6,-.5,1.0,-20,0],
# the barrow: a door in its side, stones up both sides of its ramp
  [O+"door",132.5,53.1,0,1.05,-22,0],[O+"menhir_a",137.9,56.2,0,1.0,10,0],[O+"menhir_b",138.0,59.9,0,1.0,-30,0],[O+"menhir_c",137.9,63.6,0,0.95,0,0],[O+"menhir_c",148.9,56.4,0,0.95,40,0],[O+"menhir_a",149.0,60.3,0,1.0,200,0],[O+"menhir_b",148.9,64.0,0,1.05,0,0],[T_+"lantern",138.1,66.6,0,1.0,0,0],[T_+"lantern",148.9,66.6,0,1.0,180,0],[T_+"lantern",124.3,34.0,0,1.0,0,0],
  ["painted/leaves/fern_a",129.6,51.7,0,1.0,0,0],["painted/leaves/bush_a",136.0,54.3,0,1.0,0,0],
# the black pool: drowned stones, logs, white lilies
  [O+"menhir_c",142.2,113.2,-1.0,1.0,0,4],[O+"menhir_a",145.3,114.5,-1.0,1.0,60,-5],[O+"menhir_b",143.0,116.5,-.9,1.1,20,0],[T_+"log",137.6,120.6,-.75,1.0,25,0],[T_+"log",150.8,109.6,-.8,0.9,160,0],
# the abbey: what stands of its nave, the tower at its end
  ["painted/abbey/arch",102.2,24.6,0,1.0,0,0],["painted/abbey/arch",106.6,24.6,0,1.0,0,0],["painted/abbey/arch_b",111.0,24.6,0,1.0,0,0],["painted/abbey/tower",115.0,26.7,0,0.85,0,0],["painted/abbey/low_a",101.2,28.3,0,1.0,182,0],["painted/abbey/low_b",107.9,28.5,0,1.0,4,0],["painted/abbey/low_a",97.1,24.4,0,0.9,92,0],
  ["painted/stones/scree_a",112.6,27.6,0,1.1,0,0],["painted/stones/scree_b",104.5,26.6,0,1.0,60,0],["painted/leaves/fern_a",99.8,26.2,0,1.1,0,0],["painted/leaves/bush_a",110.0,27.2,0,1.1,0,0],["painted/leaves/fern_b",113.2,23.0,0,1.1,0,0],["painted/leaves/bush_b",104.4,22.9,0,1.2,0,0]]:
    listed.append(q)
G="painted/giants/"; H_="painted/hamlet/"; E_="painted/elder/"
for q in [["painted/temple/rotunda",113.5,78.5,-.5,1.0,0,0],
# the old tree over its graves
  [O+"menhir_b",64.6,132.8,-.2,0.62,10,0],[O+"menhir_a",66.0,135.2,-.3,0.55,-20,8],[O+"menhir_b",75.9,132.2,-.2,0.58,40,-6],[O+"menhir_a",77.4,134.0,-.3,0.60,5,0],[O+"menhir_b",73.9,135.4,-.3,0.5,90,10],["painted/leaves/fern_a",67.3,132.2,0,1.1,0,0],["painted/leaves/fern_b",73.0,132.2,0,1.0,0,0],["painted/caps/cap_a",64.0,134.8,0,1.1,0,0],["painted/caps/cap_b",76.4,135.3,0,1.2,0,0],["painted/leaves/bush_a",63.2,133.7,0,1.0,0,0],
# the bog
  [H_+"planks_a",38.6,124.6,-.62,1.0,62,0],[H_+"planks_b",43.2,122.6,-.62,1.0,76,0],[G+"cap_d",29.8,126.6,-.8,1.0,0,0],[G+"cap_e",46.6,123.7,-.8,1.0,80,0],[G+"cap_e",34.0,130.4,-.8,0.9,200,0],["painted/snags/snag_a",45.0,128.3,-.5,1.0,0,0],["painted/snags/snag_b",32.6,123.0,-.5,0.9,90,0],["painted/snags/snag_a",51.2,126.6,-.5,0.8,200,0],[T_+"log",37.0,128.9,-.75,1.0,-15,0],[T_+"log",46.9,125.4,-.8,0.8,70,0],
# the mill and the woodcutter stand on the rim, the landing on the southern water
  [O+"mill",6.6,76.0,None,0.95,0,0],[H_+"sails",6.6,76.0,None,0.95,0,0],[H_+"hut",71.5,6.2,None,1.0,0,0],
  [H_+"planks_a",66.2,153.0,-.62,1.0,2,0],[T_+"boat",69.0,153.4,-.62,1.1,98,0],[T_+"lantern",64.9,150.9,-.3,1.0,0,0],[T_+"boat",98.0,154.2,-.62,1.0,20,0]]:
    listed.append(q)
for i in range(9):  # the stone ring between the bases
    a=i*.698+.35; listed.append([O+"menhir_"+"abcab"[i%5],round(19.6+math.cos(a)*5.0,2),round(59.5+math.sin(a)*2.9,2),None,round(r.uniform(.78,.95),2),round(math.degrees(-a))+90,0])
listed+=[["painted/ruin/steps",19.6,59.6,1.95,0.62,8,0],["painted/caps/cap_b",16.2,58.2,None,0.9,0,0],["painted/leaves/fern_a",23.6,60.9,None,0.9,0,0]]
wild(["painted/green/reed_a","painted/green/reed_b"],46,30,150,140,157,-.75,(1.0,1.6),2.0,shore(0.9,1.9))
wild(["painted/green/pad_a","painted/green/pad_b"],18,30,150,140,157,-.68,(0.9,1.3),3.5,shore(1.0,3.4))
wild(["painted/bloom/lily_a","painted/bloom/lily_b"],16,126,104,160,128,-.68,(0.9,1.3),3.0,shore(1.0,6.0))
wild(["painted/bloom/lily_b"],6,62,56,86,98,-.68,(0.9,1.1),5.0,shore(1.0,3.5))
for (x0,y0,x1,y1),n,k in [((94,54,134,100),12,26),((125,103,161,129),14,34),((22,118,54,137),12,34)]:
    wild(["painted/green/pad_a","painted/green/pad_b"],n,x0,y0,x1,y1,-.68,(0.9,1.3),3.0,shore(0.9,2.8))
    wild(["painted/green/reed_a","painted/green/reed_b"],k,x0,y0,x1,y1,-.75,(1.0,1.6),1.6,shore(0.9,1.7))
# at the foot of the cliff, by the last cell one cannot walk on
for kind,x,y,size in [["caps/cap_b",52.0,50.6,0.85],["leaves/fern_b",52.2,46.2,0.9],["leaves/fern_b",51.9,57.0,0.8],["leaves/fern_b",53.2,66.4,0.9],["leaves/fern_a",53.0,70.6,0.8],["caps/cap_a",53.9,73.8,0.8]]:
    listed.append(["painted/"+kind,x,y,0.0,size,r.randrange(360),0])
# props, in groups (scenes.py)
import scenes, strew
camps=json.load(open(R+"data/camps.json"))["maps"]["moor"]
props=scenes.Places(C)
props.taken+=[(49.3,46.9),(132.5,53.1),(6.6,76.0),(71.5,6.2),(106,25)]  # the sleeper, the barrow's door, mill, hut and abbey
for q in [("trader",6.3,41.0,20,2.0,(5.6,6.0)),("king",5.4,34.4,16,2.0,(7.4,5.0)),("well",6.9,48.6,18,2.0,(5.8,5.4)),("woodcutter",3.6,27.6,20,2.0,(6.0,5.0)),
  ("bees",26.0,6.6,0,2.0,(7.0,4.4)),("hand",37.5,8.4,0,2.0,(6.6,4.4)),("washing",15.0,13.0,20,2.0,(5.6,4.8)),
  ("turtle",3.6,56.0,10,2.0,(8.4,6.4)),("camp",7.6,68.5,15,2.0,(5.4,5.2)),("trader",4.9,88.5,20,2.0,(5.6,5.6)),("bees",5.0,81.6,20,2.0,(5.0,4.4)),("king",8.6,103.5,20,2.0,(6.0,5.0)),
  ("turtle",159.6,13.0,0,0.0,(8.4,6.0)),("gate",106.0,3.6,0,0.0,(7,4.2)),
  ("post",59.4,39.3,0,0.0,None),("store",49.6,39.4,0,2.0,None),("store",56.2,28.9,0,0.0,None),("store",49.2,81.0,0,2.0,None),("post",62.9,81.0,0,0.0,None),
  ("lamp_",137.9,66.0,0,0.0,None),("lamp_",149.0,66.0,0,0.0,None),
  ("broken",67.6,49.0,0,0.0,None),("boards",33.9,47.9,0,2.0,None),("broken",93.8,104.0,0,0.0,None),("boards",64.0,57.5,30,0.0,None),("broken",36.6,31.9,0,2.0,None),("boards",85.5,109.6,0,0.0,None),("broken",150.4,70.8,0,0.0,None),("boards",113.5,110.6,0,0.0,None),("broken",34.6,139.4,0,0.0,None),("boards",90.0,148.9,0,0.0,None),("broken",70.5,113.5,0,0.0,None)]:
    props.scene(*q)
def theme(x,y,side):
    if y>100 and x>60: return ("king","hand","camp","hand")
    if y>100: return ("woodcutter","camp","hand")
    if x<62: return ("well","trader","woodcutter","washing","camp","bees")
    if x>130: return ("king","camp","hand","trader","gate")
    return ("woodcutter","hand","well","king","gate","bees")
n=props.rim(5,12.0,theme,[q["box"] for q in m["scenery"] if q["kind"]!="rock"])
# by the water: jetties, boats, nets
for piece,x,y,turn,size,up in [("painted/props/jetty",75.6,62.9,0,1.0,0.0),("painted/timber/boat",78.2,63.4,15,1.0,-.62),("painted/props/net",69.6,66.2,-10,1.0,-.55),("painted/props/traps",72.8,62.7,0,1.0,-.45),
  ("painted/props/jetty",104.0,57.0,0,1.0,0.0),("painted/timber/boat",101.4,58.0,-12,1.0,-.62),("painted/props/net",107.8,57.6,6,1.0,-.55),("painted/props/jetty",147.5,108.6,0,1.0,0.0),("painted/timber/boat",150.3,110.6,160,0.9,-.62),
  ("painted/props/jetty",39.5,121.6,0,1.0,0.0),("painted/props/net",34.6,121.8,0,1.0,-.55),("painted/props/jetty",84.0,153.6,0,1.0,0.0),("painted/props/traps",87.5,154.4,0,1.0,-.5),("painted/props/net",120.5,153.6,0,1.0,-.55),("painted/props/jetty",48.0,154.4,0,1.0,0.0),("painted/props/net",52.5,153.0,0,1.0,-.5)]:
    props.one(piece,x,y,turn,size,up,0.0)
props.scene("camp",52.2,97.5,10,0.0,(5.6,5.4)); props.scene("woodcutter",53.0,103.0,0,0.0,(5.0,4.4))
off=[(x,y,7.2) for x,y in m["starts"]+m["expands"]]+[(x,y,3.6) for x,y in m["ore"]+m["vents"]]+[(x,y,6.5) for _,x,y in camps]+[(x,y,q+1.2) for x,y,q in ((60.5,50.2,6.6),(88.6,104.4,6.2),(120.3,108.0,5.2),(30.0,142.0,5.6),(84.3,146.2,5.0),(144.2,71.0,5.8),(106.3,36.4,4.6),(116.5,46.5,4.6),(30.4,43.4,5.5),(35.6,86.6,5.5))]
print(props.strips(8,11.0),"lamps and banners on strips,",props.low(9,9.0,off,roads,strew),"low groups")
print("%d nooks at the rim, %d props, left out: %s"%(n,len(props.listed),props.out))
listed+=[[q["piece"],*q["at"],q["size"],q["turn"],0] for q in props.listed]
# the forest all round and in the old wood: [kind, x, y, size, turn], on the rock nobody walks on
w=random.Random(12); H,W=C.shape
B=np.pad(C,16,mode="edge"); walk=nd.distance_transform_edt(B==0)
places=[q["box"] for q in m["scenery"] if q["kind"]=="ruin"]  # these get sights of their own
lakes=np.pad(np.zeros_like(C),16)
for q in m["scenery"]:
    if q["kind"]=="water":
        x0,y0,x1,y1=q["box"]; y1=H+16 if y1>=H else y1; x0=-16 if x0<=0 else x0; x1=W+16 if x1>=W else x1
        lakes[y0+16:y1+16,x0+16:x1+16]=B[y0+16:y1+16,x0+16:x1+16]==0
water=nd.distance_transform_edt(lakes==0)
forest=[]; crowns=json.load(open(R+"art3d/hd/painted/crowns.json"))
for _ in range(60000):
    x,y=w.uniform(-11,W+11),w.uniform(-11,H+11); i,j=int(y)+16,int(x)+16
    d=walk[i,j]
    if d<2.6 or water[i,j]<3.0 or any(a-1<x<c+1 and b-1<y<e+1 for a,b,c,e in places): continue
    if any(math.hypot(x-a,y-b)<c+1.0 for a,b,c in props.rooms): continue
    if (B[max(0,i-6):i,j-2:j+3]>0).any(): continue  # its crown would hide who walks north of it
    if any(math.hypot(x-a,y-b)<c for a,b,c in ((6.6,75.5,5.6),(72,6,5.8),(5.6,29.5,0),(5.6,23.5,3.2),(5.9,29.5,3.2),(5.2,35.5,3.2))): continue
    gap=2.7 if d<7 else 3.5
    if any(abs(x-q[1])<gap and math.hypot(x-q[1],y-q[2])<gap for q in forest): continue
    deep=y>105 or 80<x<124 and y>118
    kind=w.choices(["wood_a","wood_b","fir_a","fir_b"],(2,4,2,2) if deep else (4,2,1,2))[0]
    size,turn=round(w.uniform(.85,1.2)*(0.85 if kind[0]=="f" else 1),2),w.randrange(-35,36)
    a=math.radians(turn)
    def room(bx,by,bz,br):  # from the end of a clump to where one walks
        u,v=x+(bx*math.cos(a)+by*math.sin(a))*size,y+(-bx*math.sin(a)+by*math.cos(a))*size
        return walk[min(H+31,max(0,int(v)+16)),min(W+31,max(0,int(u)+16))]-br*size
    if min(room(*q) for q in crowns[kind])<0.75: continue
    forest.append([kind,round(x,2),round(y,2),size,turn])
listed=[{"piece":q[0],"at":[q[1],q[2],q[3]],"size":q[4],"turn":q[5]%360,"tip":q[6]} for q in listed]
roads.append({"wide":1.0,"line":[[125.5,62.5],[128,59.5],[131,57.2],[131.8,55.0]]})
paved=[]  # round places, stone by stone
for x,y,q in [(19.6,59.6,2.6)]:
    k=0.0
    while k<q:
        n=max(1,round(k*6.283/1.02))
        for i in range(n):
            a=(i+r.uniform(-.12,.12))/n*6.283+k
            if r.random()<0.9-0.45*(k/q)**2: paved.append([round(x+math.cos(a)*k,2),round(y+math.sin(a)*k,2),round(r.uniform(.50,.60),2)])
        k+=0.94
# camps of wild ones, as data/camps.json has them: what lies about them is low, since one walks there
camps=json.load(open(R+"data/camps.json"))["maps"]["moor"]
def lies(piece,x,y,size,turn,up=0.0):
    if C[int(y)][int(x)]!=0 and not any(k=="brothers" and math.hypot(x-a,y-b+4.5)<2.6 for k,a,b in camps): # the Brothers' vent lies north of them
        listed.append({"piece":piece,"at":[round(x,2),round(y,2),round((2.0 if C[int(y)][int(x)]==2 else 0.0)+up,2)],"size":round(size,2),"turn":turn%360,"tip":0})
for n,(kind,x,y) in enumerate(camps):
    w=random.Random(n+40)
    def about(q0,q1,a=None):
        a=w.uniform(0,6.283) if a is None else a; q=w.uniform(q0,q1); return x+math.cos(a)*q*1.1,y+math.sin(a)*q*0.9
    if kind=="bull":
        lies("painted/bones/ribs",*about(3.6,4.0,2.5+n),0.85,w.randrange(360),-.16); lies("painted/bones/skull",*about(3.4,3.8,5.6+n),0.8,w.randrange(-40,40),-.08)
        for _ in range(2): lies("painted/bones/bones",*about(2.8,4.2),w.uniform(.9,1.05),w.randrange(360))
        lies("painted/nest/nest",*about(3.8,4.2,4.1+n),0.8,w.randrange(360))
    elif kind=="hexer":
        for i in range(7): lies("painted/bog/cattail_"+"ab"[i%2],*about(3.4,4.0,i*.898+.4),w.uniform(.62,.72),w.randrange(360),-.05)
        for _ in range(3): lies("painted/caps/cap_b",*about(3.0,4.3),w.uniform(.6,.85),w.randrange(360))
    else:
        for i in range(9): lies("painted/stones/"+w.choice(["stone_a","stone_c","scree_a","scree_b"]),*about(3.6,4.9,i*.698+w.uniform(-.2,.2)),w.uniform(.45,.8),w.randrange(360),-.05)
        for i in range(12):
            a,b=about(0.6,3.2); paved.append([round(a,2),round(b,2),round(w.uniform(.45,.85),2)])
# small things in the wide meadows: flowers, stones that sank, ferns
q_=random.Random(31); import strew
for n,(x,y) in enumerate(strew.groups(q_,C.tolist(),roads,strew.busy(m,camps)+[(a["at"][0],a["at"][1],3.5) for a in listed if C[int(min(159,max(0,a["at"][1])))][int(min(175,max(0,a["at"][0])))]!=0],9.5,0.55)):
    kinds=[("posies/bed_a","posies/bed_b","stones/stone_c"),("stones/stone_b","stones/stone_a","leaves/fern_b"),("bells/bed_a","posies/bed_b"),("leaves/fern_a","bells/bed_b","stones/stone_c"),("posies/bed_a","posies/bed_a","bells/bed_b")][n%5]
    for k,a,b in strew.about(q_,x,y,kinds,0.9,1.5):
        up=2.0 if C[int(y)][int(x)]==2 else 0.0
        listed.append({"piece":"painted/"+k,"at":[a,b,round(up-(0.14 if "stone" in k else 0.0),2)],"size":round(q_.uniform(.52,.66) if "stone" in k else q_.uniform(.85,1.0),2),"turn":q_.randrange(360),"tip":0})
# the drawn floor (drawn.py): round floors [x, y, size, how much of it is gone], steps [box, depth, bow], where roads are still paved
# [x, y, reach, how whole], pools of warm light [x, y, reach, how strong]
floors=[[60.5,50.2,6.6,0.42],[25.5,34.8,6.3,0.30],[27.5,84.8,6.3,0.34],[80.5,24.5,5.6,0.40],[67.5,109.6,5.6,0.42],[145.5,34.5,5.6,0.36],[88.6,104.4,6.2,0.40],[120.3,108.0,5.2,0.42],[30.0,142.0,5.6,0.50],[84.3,146.2,5.0,0.48],[144.2,71.0,5.8,0.36],[106.3,36.4,4.6,0.45],[116.5,46.5,4.6,0.46],[19.6,59.6,4.2,0.40]]
squares=[[30.4,43.4,4.3,-8,0.40],[35.6,86.6,4.1,4,0.42],[88.9,76.2,3.0,3,0.25]] # open squares: [x, y, half its side, turn, how much of it is gone]
plates=[[66.9,55.6,24,0.85],[38.2,40.6,-30,0.75],[21.0,47.5,12,0.8],[68.0,45.2,-15,0.7],[20.5,74.5,15,0.8],[73.5,31.0,-20,0.8],[75.5,113.0,10,0.8],[95.2,99.0,-28,0.8],[127.0,104.5,20,0.8],[136.5,70.0,0,0.7],[152.0,75.5,33,0.8],[40.0,138.0,-12,0.8],[78.5,142.5,18,0.8],[112.0,38.5,-10,0.7],[149.0,29.0,24,0.8]]
steps=[[44.6,30.1,61.6,37.9,1.24,1.0,"e"],[46.6,82.1,63.6,89.9,1.24,1.0,"e"],[116.4,35.6,131.5,41.9,1.24,0.8,"w"],[139.1,52.6,147.9,67.6,1.20,0.8,"s"]]
paving=[[88,80,400,0.34],[60.0,52.0,20,0.86],[30.0,38.0,24,0.90],[58.0,35.0,14,0.8],[32.0,86.0,24,0.88],[62.0,86.0,12,0.7],[88.5,76.0,26,0.92],[88.0,104.0,18,0.86],[80.0,26.0,15,0.8],[67.5,109.0,14,0.8],[145.0,36.0,18,0.86],[144.0,72.0,16,0.84],[120.0,108.0,14,0.8],[30.0,142.0,14,0.7],[84.0,146.0,14,0.74],[108.0,40.0,16,0.8]]
lights=[[62,18,7,0.6],[93,13,7,0.6],[118,12,7,0.6],[126,26,6,0.55],[95,38,6.5,0.6],[165,50,7,0.6],[160,78,6.5,0.55],[30,18,7,0.6],[42,66,6,0.55],[20,100,6.5,0.6],[70,125,6,0.5],[110,118,7,0.55],[60,146,7,0.55],[110,145,7,0.55],[150,135,7,0.6],[20,120,6.5,0.55],[50.0,48.0,5.5,0.75],[61.0,51.0,10.5,1.0],[29.0,41.5,10.0,1.0],[25.5,33.0,7.0,0.6],[53.0,34.0,8,0.75],[75.0,48.0,6,0.6],[58.0,66.0,6,0.6],[35.0,47.0,6,0.5],[32.0,86.0,10.5,1.0],[55.0,86.0,8,0.75],[80.5,25.5,9.5,0.95],[67.5,109.5,9.5,0.95],[145.5,36.0,10,1.0],[88.9,77.0,9.0,1.0],[88.6,104.4,9.5,1.0],[120.3,108.0,9.0,0.95],[30.0,142.0,9.0,0.9],[84.3,146.2,9.0,0.9],[144.2,70.0,9.5,1.0],[143.5,58.0,7,0.7],[106.3,37.0,8,0.85],[117.0,45.0,7,0.7],[40.5,97.5,6.5,0.7],[104.5,46.5,6.0,0.55],[138.5,77.0,6.5,0.7],[100.5,106.5,6.5,0.7],[45.5,140.5,6.5,0.7],[130.0,142.0,9.0,0.8],[156.0,92.0,9.0,0.8],[88.0,60.0,6,0.6],[88.5,90.0,7,0.7],[60.0,122.0,6.5,0.55],[19.6,60.0,6,0.8]]+[[x,y+0.6,4.2,0.75] for x,y,_ in props.rooms]
plan={"floors":floors,"squares":squares,"plates":plates,"steps":steps,"paving":paving,"lights":lights,"smokes":[[72.3,5.6,7.4,6,12,3.6,1.5,"c9c6c0",0.6]],"theme":"painted","seed":18,"shade":[0.667,-0.48],"roads":roads,
 "clear":[[62,46,5],[53,58,0.1],[64,57,5]],"trees":[{"piece":("painted/elder/" if k=="hollow" else "painted/trees/")+k,"at":[x,y],"size":s,"turn":t,"foot":h} for k,x,y,s,t,h in trees],
 "forest":forest,
 "crowns":json.load(open(R+"art3d/hd/painted/crowns.json")),"listed":listed,"bare":[[71.2,62.6,3.0],[84.2,70.5,2.6]],"rounds":[[19.6,59.6,2.8]],"level":[[11,54,30,66]],"courts":[[97,21.5,118.5,29.5]],"dark":[[125,103,161,129],[22,118,54,137]],"camps":camps,"glow":[[70.0,134.0,1.7]],"gates":[[x,y,q+0.4] for x,y,q in props.rooms]+[[132.6,53.0,2.6],[49.6,45.6,3.0],[50.0,49.6,2.6],[50.7,51.4,1.7]],"lamps":[[50.3,48.8,3.8,"#d09a34",0.05]]+props.lamps,"slabs":paved+[[round(x+r.uniform(-.7,.7),2),round(y+r.uniform(-.35,.35),2),round(r.choice((.34,.46,.62,.80))*r.uniform(.9,1.1),2)] for x,y in [[59.9,43.2],[59.2,44.1],[58.4,45.0],[58.6,46.0],[57.7,46.9],[57.3,48.2],[58.2,49.0],[62.4,51.6],[63.6,51.3],[64.9,51.4],[76.6,48.8],[77.8,49.0],[57.6,71.2],[58.3,72.3],[57.6,73.4],[88.0,58.6],[87.4,59.8]]],"stones":[[x,y,1.9] for x,y in islets]+[[77.2,75.3,1.3],[82.2,74.7,1.5],[95.7,73.9,1.5],[100.9,73.4,1.5],[106.3,72.9,1.3],[113.5,78.5,5.0],[142.2,113.2,.6],[145.3,114.5,.7],[143.0,116.5,.7],[137.6,120.6,.9],[71.2,70.4,0.5],[71.2,68.1,0.6],[72.7,66.9,0.6],[79.6,68.3,0.5],[72.6,66.7,0.45],[77.8,68.5,0.45],[74.6,69.5,0.8],[76.0,70.1,0.9],[77.4,70.6,0.7]],"paths":old['paths'],"spots":[],"built":[],"nooks":props.nooks,"flats":old.get('flats',[])+props.nooks,"held":[],"decals":[],"forms":[]}
o=[]
for k,v in plan.items():
    o.append(' "%s": %s'%(k,json.dumps(v) if not(isinstance(v,list) and v and isinstance(v[0],(list,dict))) else '[\n  '+',\n  '.join(json.dumps(x) for x in v)+'\n ]'))
open(R+'data/land/painted/moor.json','w').write('{\n'+',\n'.join(o)+'\n}\n'); print(len(roads),len(forest))
