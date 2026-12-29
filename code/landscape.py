"""Add secondary OSM land cover and amenities. Coordinates are in the same local frame as layout.py."""
from layout import *
from collections import defaultdict,Counter
def refine(pond,rv,axes,shapes,trees,polydata,surfs,fields,bridges,plant):
 raw2=json.loads((ref/'publicrealm.json').read_text('utf8'))
 R=random.Random(1978);U=R.uniform
 pools=defaultdict(list);lots=[];ids=defaultdict(list);bus=[];paths=[]
 road=rv['main'].union(rv['drive'])
 built=union_all(list(shapes.values())).buffer(.37)
 track=union_all([area(row[0]).buffer(1) for row in fields])
 exclusion=union_all([road.buffer(.45),rv['cycle'],pond.buffer(1.5),built,track])
 frame=border.buffer(-.52)
 for e in raw2['elements']:
  tags=e.get('tags',{});idx=e['id']
  if e['type']=='node':
   if tags.get('highway')=='bus_stop' and frame.covers(Point(vec(unit(e)))):
    bus.append([idx,tags.get('name','校车站'),*vec(unit(e))])
   continue
  ps=[vec(unit(n)) for n in e.get('geometry',[]) if n]
  if len(ps)<3 or ps[0]!=ps[-1] or not border.covers(LineString(ps).centroid):continue
  p=Polygon(ps).buffer(0).intersection(frame)
  if p.is_empty or p.area<12:continue
  key=tags.get('amenity') or tags.get('natural') or tags.get('landuse') or tags.get('leisure') or tags.get('place')
  typ={'bicycle_parking':'bike','parking':'cars','wood':'trees','forest':'trees','scrub':'brush','meadow':'grassland','square':'squares','park':'garden'}.get(key)
  if not typ:continue
  if typ in ['cars','bike','squares']:
   p=p.difference(exclusion)
   if p.area<8:continue
   if typ!='squares':lots.append((idx,typ,p))
  pools[typ].append(p);ids[typ].append(idx)
 cut=union_all([built,road.buffer(1.15),pond.buffer(1.7),rv['cycle'],rv['walk'],track])
 outside={}
 for typ,group in pools.items():
  g=union_all(group,grid_size=.02).buffer(0)
  if typ not in ['cars','bike','squares']:g=g.difference(cut)
  if typ in ['cars','bike','trees','garden']:outside[typ]=g
  surfs[typ]=polydata(g)
 jog=rv['walk'].intersection(pond.buffer(16.6)).intersection(box(-643,-119,-131,609)).difference(pond.buffer(.83)).difference(built)
 surfs['jog']=polydata(jog)
 # Deliberately separate a mapped parking polygon from the illustrative occupancy inside.
 rows=[];symbols=[];lotsArea=union_all([outside['cars'],outside['bike']])
 for idx,typ,geom in lots:
  motor=typ=='cars';ww=2.62 if motor else .815;dd=5.32 if motor else 2.02
  ps=sorted(getPolys(geom),key=lambda p:-p.area)
  g=ps[0];a,b,c,d=g.minimum_rotated_rectangle.exterior.coords[:4]
  if dist(a,b)<dist(b,c):a,b,c=b,c,d
  angle=(atan2(b[1]-a[1],b[0]-a[0])+pi*.5)%pi-pi*.5
  o=g.centroid.coords[0]
  h=rotate(g,-angle,origin=o,use_radians=True)
  l,t,r,u=h.bounds
  mask=prepared.prep(h.buffer(.04));used=[]
  def point(x,y):
   return [round(q,3) for q in rotate(Point(x,y),angle,origin=o,use_radians=True).coords[0]]
  cand=[t+dd*.55,u-dd*.55,(t+u)*.5,t+(u-t)*.27,t+(u-t)*.73]
  if u-t>dd*(3 if motor else 5):cand=[t+dd*.68,u-dd*.68,t+(u-t)*.33,t+(u-t)*.67,(t+u)*.5]
  for k,y in enumerate(cand):
   if any(abs(y-yy)<dd+1.1 for yy in used):continue
   n=int((r-l-.32)/ww)
   trial=[]
   for j in range(n):
    x=(l+r)*.5+(j-(n-1)*.5)*ww
    if mask.covers(box(x-ww*.493,y-dd*.494,x+ww*.493,y+dd*.494)):
     trial.append((x,y))
   if not trial:continue
   if not motor and len(trial)>21:trial=trial[(len(trial)-21)//2:][:21]
   for x,y in trial:
    fill=R.random()<(.42 if motor else .64)
    rows.append([idx,typ,*point(x,y),round(angle,6),int(fill),1 if len(used)%2 else -1])
   used.append(y)
   if len(used)>=2:break
  x,y=g.representative_point().coords[0];symbols.append([idx,typ,round(x,2),round(y,2)])
 # Schematic walking loops on two named gardens, clipped to actual garden polygons.
 rose=next(g for idx,g in zip(ids['garden'],pools['garden']) if idx==630863540)
 meiyuan=next(g for idx,g in zip(ids['garden'],pools['garden']) if idx==300036077)
 beds=[];lanes=[]
 for garden,cx,cy,R1,R2 in [(rose,547,-412,16.8,25.7),(meiyuan,356,-658,86,45)]:
  for ratio in [1.,.57]:
   ellipse=affinity.scale(Point(cx,cy).buffer(1,quad_segs=24),R1*ratio,R2*ratio).boundary
   lanes.append(ellipse.buffer(1.02 if garden is rose else 1.62).intersection(garden))
  for v in [(R1+25,0),(0,R2+27)]:
   lanes.append(LineString([(cx-v[0],cy-v[1]),(cx+v[0],cy+v[1])]).buffer(1.16).intersection(garden))
  if garden is rose:
   lanes.append(Point(cx,cy).buffer(4.13));beds.append([cx,cy,2.73,0])
   for m in (1,2):
    for j in range(8*m):
     a=(j+.5)*tau/(8*m)
     p=Point(cx+R1*(.326 if m==1 else .779)*cos(a),cy+R2*(.326 if m==1 else .779)*sin(a))
     if rose.covers(p.buffer(1.87)):beds.append([round(p.x,3),round(p.y,3),1.36 if m==1 else 1.74,1+j%3])
 lanes=union_all(lanes).difference(exclusion)
 surfs['parkroads']=polydata(lanes)
 # Short wooden shore overlooks, fixed to bank normals and clear of the footbridges.
 decks=[];pads=[]
 coast=water.exterior
 for target in [(-352,175),(-475,74),(-162,-94),(-319,481)]:
  t=coast.project(Point(target));x,y=coast.interpolate(t).coords[0]
  a,b=coast.interpolate(t-4.93),coast.interpolate(t+4.93)
  ang=atan2(b.y-a.y,b.x-a.x)
  if not pond.covers(Point(x-2*sin(ang),y+2*cos(ang))):ang+=pi
  f=rotate(box(x-8.8,y-3.8,x+8.8,y+4.3),ang,origin=(x,y),use_radians=True)
  if built.distance(f)<1 or road.distance(f)<1:continue
  decks.append([round(x,3),round(y,3),round(ang,5)]);pads.append(f)
 # Model a finer edge condition only along the roads. Suppress curbs at crosswalks.
 paths2=[];lamps=[];crossings=[]
 forbidden=prepared.prep(union_all([built.buffer(.87),pond.buffer(1.84),road.buffer(.38),lotsArea.buffer(.11),track,box(-119,-144,119,-41),box(-51,-748,46,-695)]))
 prev=[]
 for i in ways:
  t=tag(i);h=t.get('highway')
  if not h or not border.intersects(path(i)):continue
  g=path(i).simplify(.62)
  if g.is_ring and (t.get('area')=='yes' or h=='pedestrian'):continue
  typ={'unclassified':'主路','service':'支路','cycleway':'骑行'}.get(h,'步道')
  for z in getLines(g.intersection(border)):
   if z.length<2:continue
   paths.append([typ,name(i),pts(z.coords)])
   if typ=='步道' and z.length>6:paths2.append(z)
 for z,w,cls in axes:
  if cls!='main' or z.length<17:continue
  for pos in range(14,int(z.length)-3,38):
   p=z.interpolate(pos);q=z.interpolate(pos+1);phi=atan2(q.y-p.y,q.x-p.x)
   for sign in (-1,1):
    a=phi+sign*pi*.5;x=p.x+cos(a)*(w*.5+1.45);y=p.y+sin(a)*(w*.5+1.45)
    if not frame.contains(Point(x,y))or forbidden.contains(Point(x,y))or any((x-X)**2+(y-Y)**2<11.52**2 for X,Y,_ in lamps):continue
    lamps.append([round(x,2),round(y,2),round(a+pi,5)])
  for walk in paths2:
   if walk.distance(z)>.2:continue
   p=walk.intersection(z)
   if p.geom_type!='Point' or p.is_empty:continue
   d=z.project(p)
   if d<6 or d>z.length-6 or p.distance(pond)<7 or any(p.distance(q)<21 for q in prev):continue
   q=z.interpolate(d+.8);a=atan2(q.y-p.y,q.x-p.x)
   prev.append(p);crossings.append([round(p.x,2),round(p.y,2),round(a,5),w])
 cuts=union_all([pond.buffer(1.32),*[q.buffer(7.42) for q in prev],*[p.buffer(1.21) for p in pads]])
 kerbs=[pts(z.simplify(.29).coords)for z in getLines(road.boundary.difference(cuts))if z.length>1.2]
 # Infill actual wooded outlines, then clear planting that intersects adapted buildings.
 for p in getPolys(outside['trees']):
  for _ in range(min(950,round(p.area/47))):
   l,t,r,u=p.bounds;x=U(l,r);y=U(t,u)
   if p.contains(Point(x,y)):plant(x,y,U(6.1,11.7),R.choice(['香樟','杉木','朴树','乌桕']))
 keep=prepared.prep(union_all([lanes.buffer(1.5),rose.buffer(.72),lotsArea.buffer(1.5),box(-122,-142,122,-42),box(-25,280,24,336),box(154,393,239,478),box(-365,279,-165,343),box(-62,-775,54,-710),*[p.buffer(1.56)for p in pads]]))
 trees[:]=[q for q in trees if not keep.contains(Point(q[0],q[1]))]
 # Keep clear of the added entrance canopies, circular mosaic, formal planting and crossings.
 # Relocate trees to nearby green surfaces instead of letting trunks pass through pavements.
 entrances=[(625,-491,645,-466),(-636,-523,-556,-509),(322,-474,339,-461),(256,-476,282,-457),(233,399,237,471),(-607,-529,-582,-511),(599,93,630,104),(609.5,84,622,95),
   (58,-456,84,-441),(-86,-454,-56,-443),(316,-524,338,-505),(-108,-490,-92,-476),
   (89,-501,109,-481)]
 formal=box(-32.9,-580,24.75,-402)
 bedsafe=union_all([box(*q) for q in entrances]+[Point(-4.26,-497.55).buffer(13.05),
    box(-1.5,-576,13.76,-405),box(-21.4,-576,-6.5,-405)])
 for tree in trees:
  x,y=tree[:2]
  if x in [-22,16] and -582<y<-409:
   j=round((-410-y)/14.8)
   tree[0]=-25 if x<0 else 16.6
   tree[1]=[-414,-426,-440,-448,-460,-469,-483,-491,-507,-514,-528,-551][j]
   tree[2]=round(tree[2]*.82,2)
 never=prepared.prep(union_all([exclusion,rv['walk'].buffer(.43),rv['cycle'],road.buffer(.47),bedsafe,lanes,rose,lotsArea,pond.buffer(1.1),*[p.buffer(.85)for p in pads]]))
 # Search only on named landscape surfaces. The source map carries no real tree inventory.
 skip=prepared.prep(union_all([formal,box(-123,-143,123,-41),lawn]))
 occ=defaultdict(list);moved=[]
 for j,t in enumerate(trees):
  x,y=t[:2]
  if never.contains(Point(x,y)):moved.append(j)
  else:occ[(int(x//6),int(y//6))].append((x,y))
 for j in moved:
  x,y=trees[j][:2];done=False
  for scale in range(1,51):
   for m in range(18):
    a=(m*.34906585+j*.793+scale*.26)
    u=round(x+1.581*scale*cos(a),2);v=round(y+1.581*scale*sin(a),2)
    p=Point(u,v)
    if never.contains(p)or skip.contains(p)or not frame.contains(p):continue
    a0,b0=int(u//6),int(v//6)
    if any((u-X)**2+(v-Y)**2<22 for a1 in range(a0-1,a0+2)for b1 in range(b0-1,b0+2)for X,Y in occ[a1,b1]):continue
    trees[j][:2]=[u,v];occ[a0,b0].append((u,v));done=True;break
   if done:break
  assert done,(j,x,y)
 print('shifted planting',len(moved))
 result=dict(timestamp=raw2['osm3s']['timestamp_osm_base'],ids=ids,bus=bus,stalls=rows,icons=symbols,beds=beds,decks=decks,lamps=lamps,zebras=crossings,kerbs=kerbs,paths=paths)
 print('secondary', {k:len(v) for k,v in ids.items()},'stalls',Counter(x[1] for x in rows if x[5]),'roads',len(paths),'lights',len(lamps),'crossings',len(crossings),'decks',decks,flush=True)
 return result
