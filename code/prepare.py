"""Choose the model footprint, classify roads and triangulate landscape in metric local coordinates.
Run with system Python + Shapely 2.1, then build.py with Blender. Does not access the network."""
from layout import *
from collections import Counter,defaultdict
import csv, time,sys
started=time.time()
rng=random.Random(1902);U=rng.uniform;pick=rng.choice
def info(*a):print('%.2f'%(time.time()-started),*a,flush=True)
from cluster import district
additions=json.loads((ROOT/'assets'/'facades.json').read_text('utf8'))
bld=[]
special={
300030310:('李文正图书馆','library',5,31.72),300030325:('纪忠楼','jizhong',5,23.8),
300020024:('焦廷标馆','auditorium',3,20.5),300020030:('圆形报告厅','round',3,14.2),
630686644:('九龙湖体育馆','arena',2,30.8),851764288:('游泳馆','swim',1,16.8),
1315047648:('至善亭','monument',1,12.49),1056927538:('人文社科综合楼','social',18,87),
1056927536:('信息电子教学综合楼','it',15,65),1056927537:('生医科研综合楼','bio',12,57.63),
1056927534:('能环科研综合楼','energy',14,60),1056927514:('土木交通教学科研楼','civil',13,60),
1056927550:('兰园宿舍','lan',15,51),630686661:('桃园北食堂','peach',2,11.5),
300162243:('东大门北侧','eastGate',1,5.65),300162244:('东大门南侧','eastGate',1,5.65),
1488713409:('钟山书院','academy',3,15)}
groups={300030302:'arts',300030306:'arts',300030321:'arts',300030319:'economy',
300030305:'civilLab',300030307:'department',300030322:'department',637696077:'department',637696078:'department',
637696079:'department',549677715:'department',300020042:'administration',300030330:'hotel',
300020023:'student',300010611:'engineering'}
shapes={i:area(i).simplify(.23) for i in bids}
for i,p in shapes.items():
 t=tag(i);nm=name(i);floors=int(t.get('building:levels') or 0)
 if i==630141871:nm='梅园4C'
 if i==934913057:nm='东侧水榭';floors=1
 if i in special:nm,kind,floors,h=special[i]
 else:
  if i in groups:kind=groups[i]
  elif '食堂' in nm or t.get('amenity')=='restaurant':kind='dining'
  elif p.area<345 and (630136411<=i<=630141916 or 1056927519<=i<=1056927522 or i in [998738586,998738587,1056927539,1056927540,1056931930,1056931931]):kind='link'
  elif nm.startswith('教学楼'):kind='teaching'
  elif t['building']=='dormitory' or (nm[:2] in ['桃园','橘园','梅园']):kind='dorm'
  elif '大门' in nm or nm.endswith('南门') or nm.endswith('北门'):kind='gate'
  elif p.area<575 or (not nm and p.area<1000) or t['building']=='retail':kind='ancillary'
  elif '实验' in nm:kind='lab'
  else:kind='academic'
  if not floors:floors={'link':2,'dorm':6,'gate':1,'dining':2,'teaching':5,'ancillary':2,'student':3,'lab':3,'engineering':3,'administration':4,'hotel':5,'civilLab':3,'department':5,'arts':5,'economy':5}.get(kind,4)
  h=round(floors*{'link':3.18,'dorm':3.17,'gate':4.7,'dining':5.,'ancillary':3.4,'engineering':5.1,'lab':4.8,'student':4.7,'civilLab':5.15}.get(kind,4.05)+.55,2)
  if i==934913057:h=5.21
  if not nm:nm={'link':'组团连廊','ancillary':'配套用房','dorm':'桃园宿舍'}.get(kind,'校园建筑')+'·'+str(i)[-4:]
 p=orient_polygons(p)
 assert p.geom_type=='Polygon' and not p.interiors and p.is_valid
 if i in (300020032,300020037):h=4.42;nm='南门 · '+('西' if i==300020032 else '东')+'侧门廊'
 grade='专题塑形' if i in special else ('照片分型' if kind in {'dorm','teaching','department','arts','economy','civilLab'} else '轮廓体量')
 if i in (300030310,1315047648,1056927538,1056927537,300020032,300020037):grade='开源构件改造'
 source='东大竣工资料' if i in (1056927538,300162243,300162244) else '外观估算'
 levels='东大竣工资料' if i in (1056927538,630686661) else ('OSM 标签' if 'building:levels' in t else '估算')
 if i in district:
  key,floors=district[i]
  grade='开源构件改造';h=round(additions[key]['bounds'][1][2],2)
  source='既有模型估算';levels='校方餐饮资料' if kind=='dining' else '立面估算'
 bld.append(dict(id=i,name=nm,kind=kind,grade=grade,floors=floors,h=h,height_ref=source,levels_ref=levels,area=round(p.area,1),xy=pts([p.centroid.coords[0]])[0],shell=pts(p.exterior.coords[:-1])))
info('footprints',len(bld),Counter(x['kind'] for x in bld))
# Four-part meadow and the cut-out water level. The arc enclosing the back of the library
# is traced schematically from the SEU general plan where OSM only contains footbridges.
channel=LineString([(-115,72),(-99,89),(-77,96),(-42,106),(-19,109),(6,110),(40,107),(76,98),(109,83),(135,57),(151,22),(171,-10),(184,-29),(191,-60),(189,-96)]).buffer(4.25,quad_segs=7)
bay=Polygon([(126,67),(164,24),(181,-19),(153,-9),(138,29)]).buffer(3)
bay2=Polygon([(120,-35),(148,-33),(178,-40),(181,-68),(133,-69)]).buffer(4)
isle=Point(-182,-48).buffer(13).union(Point(-178,-45).buffer(8))
pond=union_all([water,moon,channel,bay,bay2]).difference(isle).intersection(border.buffer(-.6))
roads=defaultdict(list);stripes=[];bridges=[];axes=[];counts=Counter()
def addroad(path,w,cls):
 roads[cls].append(path.buffer(w/2,quad_segs=4,join_style='round'))
for i in ways:
 t=tag(i);h=t.get('highway')
 if not h or not border.intersects(path(i)):continue
 g=path(i).simplify(.14)
 if g.is_ring and (t.get('area')=='yes' or h=='pedestrian'):
  roads['square'].append(area(i));continue
 if i==630436309:
  bridges.append(['九曲桥',pts(g.coords),4.4]);continue
 if h=='unclassified':cls,w='main',11.75 if name(i) not in ['中央大道','南工路'] else 13.2
 elif h=='service':cls,w='drive',6.15
 elif h=='cycleway':cls,w='cycle',4.2
 else:cls,w='walk',3.25
 if i in [936597192,936597193,936597194,936597195,936597196,633558642]:w=4.9
 if i==300030303:w=29
 if i==630100651:w=10.5
 if i==630957172:w=7.8
 if i in (630100652,630100659,630100665,630100666,300163631,633558645):w=5.45
 if t.get('bridge')=='yes' and g.distance(pond)<6:
  bridges.append([name(i) or '景观小桥',pts(g.coords),w])
 for z in getLines(g.intersection(border)):
  counts[cls]+=1
  if z.length<.3:continue
  addroad(z,w,cls)
  if cls in ('main','drive','cycle') and z.length>12:axes.append((z,w,cls))
  if cls=='main' and z.length>26:
   for k in range(5,int(z.length)-2,9):
    a=z.interpolate(k);b=z.interpolate(k+3.9)
    if pond.distance(a)<2:continue
    stripes.append([round(a.x,2),round(a.y,2),round(b.x,2),round(b.y,2)])
# Extra paving and courtyards. Keep travel paths distinct from facades.
plazas=[box(-125,-120,120,-46),box(-199,-145,192,-119),Point(-2,-132).buffer(30.5),
 box(582,-29,709,13),box(605,-60,799,-43),box(587,-208,817,-57),box(735,-31,875,39),box(-27,279,26,337),
 box(-484,-119,-258,-87),box(-53,-733,44,-709),box(-67,-629,60,-571),
 box(-14,133,10,282),box(-8,-571,4,-382)]
for i in bids:
 p=shapes[i]
 plazas.append(p.buffer(2.5 if p.area<2000 else 5.3,join_style='mitre',mitre_limit=1.7))
for a,b in [((-230,-30),(-220,-122)),((-379,-105),(-379,-128)),((-179,64),(-179,109)),((-236,-24),(-243,-99)),((-661,578),(-663,601)),((592,504),(728,511)),((558,510),(650,512)),((-175,-46),(-209,-29))]:
 addroad(LineString([a,b]),4.4,'walk')
# Split the paving layers to avoid coplanar overlap.
bound=border.buffer(-.36)
uni=lambda s:union_all(list(s),grid_size=.025).buffer(0)
rv={k:uni(v).intersection(bound) for k,v in roads.items()}
surface={}
surface['asphalt']=rv['main'].union(rv['drive'])
surface['edge']=rv['main'].buffer(2.55).union(rv['drive'].buffer(1.45)).intersection(bound)
surface['cycle']=rv['cycle']
surface['walk']=rv['walk']
surface['plaza']=uni(plazas+roads['square']).intersection(bound)
base=uni(surface.values())
forbidden=uni([pond.buffer(1.8),base.buffer(2.35),lawn.buffer(-1.25),box(-26,-716,22,-614),box(-16,112,12,358)])
info('axes',counts,'water',round(pond.area))
# Blanketing wide gym/teaching precincts would hide paths. Prefer selected rows and clusters.
def polydata(g):
 ds=[]
 for p in getPolys(g.simplify(.095)):
  if p.area<.1:continue
  p=orient_polygons(p)
  coords=[];index={};triangles=[]
  for tri in cdt(p).geoms:
   a,b,c=tri.exterior.coords[:3]
   if (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])<0:b,c=c,b
   f=[]
   for v in (a,b,c):
    key=tuple(round(q,3) for q in v)
    if key not in index:index[key]=len(coords);coords.append(key)
    f.append(index[key])
   if len(set(f))==3:triangles.append(f)
  if triangles:ds.append([coords,triangles])
 return ds
# Water is inset and edged by an embankment on all sides.
surfs={}
for k,g in list(surface.items()):
 surfs[k]=polydata(g.difference(pond.buffer(.74)).intersection(bound))
surfs['grass']=polydata(border.difference(pond))
surfs['water']=polydata(pond)
surfs['meadow']=polydata(lawn.difference(pond))
surfs['margin']=polydata(pond.buffer(1.62).difference(pond).intersection(border))
surfs['outer']=polydata(border.buffer(4.6).difference(border))
surfs['bed']=polydata(border.buffer(4.6))
shorelines=[pts(r.coords[:-1]) for p in getPolys(pond) for r in [p.exterior,*p.interiors]]
# Sports data: remove whole-site double counts in favour of individual tracks.
fields=[];fieldavoid=[]
for i in sports:
 t=tag(i)
 if i in [630686644,851764288,817128568,817128624,630436331]:continue
 role='track' if t['leisure']=='track' else ('stands' if t['leisure']=='bleachers' else t.get('sport','multi'))
 p=area(i);fieldavoid.append(p.buffer(3))
 v=p.minimum_rotated_rectangle
 a,b,c,d=v.exterior.coords[:4]
 if dist(a,b)>dist(b,c):a,b,c=b,c,d
 w=dist(a,b);h=dist(b,c);angle=(atan2(b[1]-a[1],b[0]-a[0])+pi*.5)%pi-pi*.5
 if role=='track':angle=-.046 if i!=630436330 else .004
 fields.append([i,role,*pts([v.centroid.coords[0]])[0],round(w,3),round(h,3),round(angle,5)])
fieldavoid+= [box(262,-110,523,114),box(-523,-402,-384,-251),box(557,435,742,612),box(476,248,609,410),box(-620,240,-491,357),box(-324,251,-156,347),box(-495,-291,-393,-214),box(-199,-148,192,-42),box(568,-224,880,90),box(913,-163,1030,-104)]
for k,geo,w in bridges:fieldavoid.append(LineString(geo).buffer(w*.5+2))
notrees=prepared.prep(uni([forbidden,*fieldavoid]).buffer(0))
inside=prepared.prep(border.buffer(-5))
treeList=[];binmap=defaultdict(list)
def plant(x,y,h,t,force=False):
 a=round(x/7);b=round(y/7)
 if not force:
  p=Point(x,y)
  if not inside.contains(p) or notrees.contains(p):return False
 for i in range(a-2,a+3):
  for j in range(b-2,b+3):
   if any((x-X)**2+(y-Y)**2<(.329*(h+H))**2 for X,Y,H in binmap[(i,j)]):return False
 treeList.append([round(x,2),round(y,2),round(h,2),t,rng.randrange(3),round(U(0,6.283),3)])
 binmap[a,b].append((x,y,h));return True
for sign in (-1,1):
 for i in range(20):
  for x in [19,30]:plant(-3+sign*x,-410-14.8*i,U(7.4,11),'金叶' if x==19 else '香樟',True)
 for i in range(11):plant(-2+sign*25,140+12*i,U(8.5,11),'香樟',True)
 for y in [-65,-85,-104]:
  for x in [34,44,62,72,82,92,105,115]:
   plant(-2+sign*x,y,U(5.2,7.65),'金叶' if x in (44,72,105) else '香樟',True)
 for x in range(36,190,12):plant(-2+sign*x,-115,U(5.6,8.6),'香樟',True)
 for x in range(1,18):
  plant(-185+sign*10+22*x,278,U(6,9),'香樟')
for p in getPolys(pond):
 if p.area<5000:continue
 for k in range(0,int(p.exterior.length)-4,9):
  x,y=p.exterior.interpolate(k).coords[0]
  for _ in range(4):
   a=U(0,tau);rr=U(3.6,9)
   if plant(x+cos(a)*rr,y+sin(a)*rr,U(6,11),pick(('垂柳','垂柳','香樟','乌桕','杉木'))):break
for z,w,cls in axes:
 step={'main':11,'drive':14,'cycle':14}[cls]
 if cls=='cycle' and z.length<70:continue
 aaa=pick(['香樟','香樟','金叶','杉木'])
 for k in range(3,int(z.length)-1,step):
  x,y=z.interpolate(k).coords[0];u,v=z.interpolate(k+1).coords[0]
  for s in [-1,1]:
   t=aaa if rng.random()<.77 else pick(['香樟','杉木','乌桕'])
   d=(.5*w+(6 if cls=='main' else 4.7))*s
   plant(x-d*(v-y),y+d*(u-x),U(6.5,10.5),t)
for x in range(-735,1078,13):
 for y in range(-810,645,13):
  val=cos(x*.023+y*.011)*sin(y*.026)+.56*sin(x*.053+y*.013)
  rate=.6 if x<-470 and y>50 or y>368 and x<475 else .25
  if rng.random()>rate+.17*val:continue
  t=pick(['香樟']*7+['金叶','杉木','杉木','乌桕','朴树','朴树'])
  if not plant(x+U(-5,5),y+U(-5,5),U(6,12),t):continue
  if val>.24:
   for j in range(rng.randint(1,5)):plant(x+U(-16,16),y+U(-16,16),U(5,10.8),t if rng.random()<.7 else '香樟')
# Garden courts and formal rows added separately after the park scatter.
keepout=prepared.prep(uni([pond.buffer(1.72),rv['main'].buffer(2.09),rv['drive'].buffer(1.03),rv['walk'].buffer(.51),rv['cycle'].buffer(.65),*[p.buffer(2.86) for p in shapes.values()]]))
def row(x,y,height,t):
 p=Point(x,y)
 if not inside.contains(p) or keepout.contains(p):return
 plant(x,y,height,t,True)
for b in bld:
 if b['kind'] not in ['dorm','teaching','arts','department','economy','academic','student','dining']:continue
 p=shapes[b['id']];l,t,r,u=p.bounds
 for x in range(round(l)+3,round(r),10):
  for y in (t-5.33,u+5.32):
   row(x,y,U(5.22,8.75),pick(['香樟','朴树','香樟','杉木']))
for i in range(12):
 for y in (-14,-206):
  row(595+18*i,y, U(5.51,7.92),'香樟' if i%4!=1 else '朴树')
for x in list(range(571,627,9))+list(range(675,737,10)):
 for y in [-22,-8]:row(x,y,U(5.62,7.51),'朴树')
for sign in [-1,1]:
 for dx in (26,44,70,88):
  for y in (47,57,66,75,84,93):row(-2+sign*dx,y,U(6,8.8),'朴树'if dx==26 else '香樟')
 for y in (-196,-188,-76,-66):
  for dx in (36,52,68,85,103):row(700+sign*dx,y,U(5.4,7.9),'香樟')
 for x in (66,87,112,136,158,182):
  row(-2+sign*x,-136,U(6.32,8.09),'朴树')
 for j in range(7):
  row(-3+sign*17.42,278+9.74*j,U(6,8.4),'金叶'if j%3==2 else '香樟')
for x in [-434,-421,-405,-390,-379,-362,-351,-313,-301,-282]:
 row(x,-104.51,U(5.91,8.51),'香樟')
for s in (-1,1):
 for j,x in enumerate([787,797,805,815,826,862]):
  row(x,-133+s*27,U(5.6,9.2),'朴树' if j%3==0 else '香樟')
 for x in [783,793,803,813]:
  row(x,-133+s*38,U(5.67,8.27),'香樟')
 for x in [910,921,932,943,954,965,976,987,998]:
  row(x,-132+s*19.5,U(7.5,10.2),'朴树')
for x in [-187,-178]:
 for y in [-43,-52]:row(x,y,U(6,9),'垂柳')
treeList=[q for q in treeList if not (q[0]==667 and q[1]==-14)]
from landscape import refine
public=refine(pond,rv,axes,shapes,treeList,polydata,surfs,fields,bridges,plant)
info('trees',len(treeList),'court groups',len(fields),'bridge spans',len(bridges))
geo={'public':public,'meta':{'attribution':'© OpenStreetMap contributors · https://www.openstreetmap.org/copyright · ODbL 1.0',
'osm_timestamp':raw['osm3s']['timestamp_osm_base'],'units':'m','rotation_deg':-3.66,'source_boundary':171389014,'area':round(border.area,2),'roads':dict(counts)},
'border':pts(border.exterior.coords[:-1]),'edge':pts(border.buffer(4.6).exterior.coords[:-1]),'buildings':bld,'surfaces':surfs,
'trees':treeList,'axes':stripes,'banks':shorelines,'sports':fields,'bridges':bridges}
(DATA/'campus.json').write_text(json.dumps(geo,ensure_ascii=False,separators=(',',':')),encoding='utf8')
with (DATA/'建筑目录.csv').open('w',encoding='utf-8-sig',newline='') as fh:
 wr=csv.writer(fh);wr.writerow(['OSM 轮廓编号','模型名称','类别','建模依据','平面约㎡','层数参考','层数依据','主要高度约m','高度依据','原标注'])
 for item in bld:wr.writerow([item[x] for x in ('id','name','kind','grade','area','floors','levels_ref','h','height_ref')]+[name(item['id'])])
info('wrote',DATA)
