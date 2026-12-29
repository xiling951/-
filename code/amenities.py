"""Readable street-scale models. Mapped outlines, artistic contents. Shared meshes in all three scenes."""
from gardens import bicycle,bench,pole,bed
from arbor import *
public=plan['public']
def car(M,m,estate=False):
 def hull(x0,x1,b,z,cut):
  return [(x,y,z) for x,y in [(x0,-b+cut),(x0+cut,-b),(x1-cut,-b),(x1,-b+cut),(x1,b-cut),(x1-cut,b),(x0+cut,b),(x0,b-cut)]]
 h0,h1,h2,h3,h4=hull(-2.19,2.17,.863,.226,.215),hull(-2.24,2.225,.921,.465,.221),hull(-2.167,2.145,.902,.751,.233),hull(-1.94,1.37,.866,.897,.193),hull(-1.49 if estate else -1.18,.71,.699,1.542 if estate else 1.423,.146)
 for g1,g2,key in [(h0,h1,'frame'),(h1,h2,m),(h2,h3,m),(h3,h4,'night')]:M.loft(g1,g2,key)
 M.patch(h0[::-1],'coal');M.patch(h4,m)
 for j in [0,2,4,6]:M.rod(h3[j],h4[j],.055,m,5)
 for sign in (-1,1):
  for x in [-1.366,1.38]:
   for y0,y1,r,mat0 in [(.779,.95,.319,'shadow'),(.949,.966,.213,'al'),(.966,.971,.135,'frame'),(.972,.991,.055,'silver')]:
    M.rod((x,sign*y0,.32),(x,sign*y1,.32),r,mat0,14)
   for j in range(5):
    u=j*tau/5;M.rod((x,sign*.974,.32),(x+.158*sin(u),sign*.973,.32+.158*cos(u)),.021,'al',4)
  M.rod((-.19,sign*.864,.894),(-.19,sign*.693,h4[0][2]),.081,'coal',5)
  M.box(.873,sign*.959,1.013,.193,.213,.117,m)
  M.box(-.52,sign*.926,.736,1.68,.027,.034,'al')
  M.box(2.173,sign*.588,.643,.084,.378,.127,'light')
  M.box(-2.221,sign*.589,.641,.068,.416,.143,'red')
  M.box(2.218*sign,0,.558,.07,.39,.119,'blue')
 M.box(2.224,0,.453,.036,1.39,.093,'coal')
def lamp(M):
 for z,r,r2,h,m in [(0,.238,.238,.147,'concrete2'),(.147,.167,.123,.78,'frame'),(.927,.121,.073,6.9,'al'),(.929,.134,.134,.069,'brass')]:
  M.cyl(0,0,z,r,h,m,8,r2)
 M.rod((0,0,6.71),(1.44,0,7.78),.054,'al',7,.038)
 M.rod((0,0,7.82),(2.1,0,7.82),.072,'silver',7,.044)
 M.box(2.17,0,7.779,.941,.419,.09,'al')
 M.box(2.21,0,7.716,.719,.31,.042,'lamp')
def rose(M,m):
 R=random.Random(10931)
 M.cyl(0,0,0,1,.36,'stone',38)
 M.cyl(0,0,.32,1.018,.084,'tile2',38)
 M.cyl(0,0,.401,.934,.023,'bark',32)
 for j in range(26):
  a=j*2.39996;r=.799*sqrt((j+.5)/26);x=r*cos(a);y=r*sin(a);z=.634-.12*r
  clump(M,(x,y,z),(.234,.24,R.uniform(.149,.259)),lambda k:R.choice(['朴树2','香樟2','香樟1']),R.uniform,7,4)
  for k in range(4):
   b=R.uniform(0,tau);u=x+.188*cos(b);v=y+.188*sin(b);z1=z+R.uniform(.112,.29)
   M.rod((x,y,z),(u,v,z1),.008,'香樟2',4)
   for t in range(5):
    aa=t*tau/5+b
    clump(M,(u+.032*cos(aa),v+.032*sin(aa),z1),(.036,.036,.033),lambda _:m,R.uniform,4,2)
   M.cyl(u,v,z1,.021,.031,'roseyellow',6)
def streets(c):
 R=random.Random(2012)
 lanes=col('01 / 道路与照明',c);park=col('02 / 停车与骑行',c);bikes=col('03 / 自行车',c)
 bank={};counts={}
 def put(key,title,collection,callback,x,y,z,a,s=1):
  if key in bank:obj=link(bank[key].copy(),collection)
  else:
   M=Mesh(title,collection);callback(M);obj=M.finish();bank[key]=obj;counts[key]=0
  counts[key]+=1
  obj.name=title+' / %03d'%counts[key];obj.location=(x,y,z);obj.rotation_euler.z=a;obj['prototype']=key
  obj.scale=(s,s,s)if not isinstance(s,tuple) else s
  return obj
 M=Mesh('道路边线 · 路缘石与斑马线',lanes)
 for p in public['kerbs']:M.line(p,.177,.146,.14,'concrete')
 for x,y,a,w in public['zebras']:
  for j in range(11):
   u,v=xy((0,(j-5)*(w-.65)/11),a)
   M.box(x+u,y+v,.23,3.706,.562,.012,'line',a)
  for j in [-3.71,3.71]:
   u,v=xy((j,0),a);M.box(x+u,y+v,.226,.26,w-.41,.012,'line',a)
 M.finish()
 for x,y,a in public['lamps']:
  if (x-539)**2+(y-75.65)**2<67 or (x+389.01)**2+(y+122.94)**2<20:continue
  put('lamp','主路 · 悬臂灯',lanes,lamp,x,y,.182,a)
 M=Mesh('泊位边线与限位器',park)
 for i,key,x,y,a,f,s in public['stalls']:
  carpark=key=='cars';w=2.62 if carpark else .815;d=5.32 if carpark else 2.02
  def rect(u,v,z,b,L,h,mat0):
   X,Y=xy((u,v),a);M.box(x+X,y+Y,z,b,L,h,mat0,a)
  if carpark:
   rect(w*.5,0,.169,.093,d,.013,'lotmark')
   for sig in (-1,1):
    rect(sig*.857,s*d*.44,.163,.842,.076,.009,'lotmark')
    rect(sig*.674,-s*d*.35,.216,.59,.147,.144,'frame')
    rect(sig*.674,-s*d*.351,.291,.279,.146,.018,'goldline')
   if f:
    color=R.choice(['light','silver','silver','night','coal','blue','red','light'])
    put('car_'+color,'停车 · '+color,park,lambda M:car(M,color,color in ['silver','blue']),x,y,.153,a+pi*.5*s+R.uniform(-.032,.032),R.uniform(.908,1.007))
  else:
   rect(0,-s*d*.35,.232,w,.146,.103,'frame')
   for t in [-.062,.062]:rect(t,-s*d*.346,.327,.029,.381,.349,'al')
   if f:
    color=R.choice(['ochre','blue','teal','silver','red'])
    put('bike_'+color,'单车 · '+color,bikes,lambda M:bicycle(M,0,0,0,color),x,y,-.037,a+pi*.5*s+R.uniform(-.12,.12),R.uniform(.951,1.01))
 M.finish()
 flower=col('04 / 宿迁玫瑰园 · 花岛与园牌',c)
 for x,y,r,k in public['beds']:
  m=['rosepetal','rosepink','rosepetal','roseyellow'][k]
  put('roses_'+m,'月季 · '+m,flower,lambda M:rose(M,m),x,y,.018,R.uniform(0,tau),(r,r,r*.29+.63))
 M=Mesh('石材园牌与小径灯',flower)
 M.box(542.03,-438.13,.634,5.66,.57,1.24,'stone')
 M.box(542.03,-438.13,1.268,5.79,.64,.118,'concrete')
 label(flower,'园名 · 宿迁玫瑰园','宿迁玫瑰园',542.03,-438.443,.704,4.63,.669,'ox',calligraphy=True)
 for j in range(8):
  a=(j+.5)*tau/8;pole(M,547+18.36*cos(a),-412+27.21*sin(a),3.23)
 for sx in [-1,1]:
  for y in [-427,-415,-406,-397]:bench(M,547+19.96*sx,y,pi*.5*-sx)
 M.finish()
 for i,name,x,y in public['bus']:
  stop(c,i,name,x+1.93,y,-1.378)
 promenade(c)
 housing(c)
 log('shared details',counts)
def stop(c,i,name,x,y,a):
 M=Mesh('教八站 · 站台、顶棚与校车站牌',c,(x,y,0),a)
 M.box(0,0,.182,12.12,3.23,.226,'tile')
 for k in range(5):
  xx=(k-2)*2.23;M.box(xx,.92,1.702,.101,.14,2.93,'silver')
  M.rod((xx,.92,2.55),(xx,-.62,3.14),.051,'silver',6)
  if k!=4:M.box(xx+1.115,.97,1.65,2.11,.087,1.91,'steelglass')
 for h in (.65,2.64):M.box(0,.918,h,9.17,.181,.085,'al')
 M.box(0,0,3.171,10.37,2.83,.152,'al',0,-.047)
 M.box(0,-1.39,3.119,10.4,.106,.443,'traffic')
 M.box(-3.29,.813,1.686,1.92,.093,1.669,'light')
 for j in range(7):M.box(-3.32,.758,1.98-j*.149,1.54-.17*(j%3),.041,.042,'traffic' if j==0 else 'frame')
 for k in range(2):bench(M,k*3.49-1.069,.349)
 M.finish(props={'OSM_node':str(i),'说明':'根据站点位置设计的示意站亭'})
 def title(txt,u,v,z,w,h,m):
  X,Y=xy((u,v),a);label(c,'站台 · '+txt,txt,x+X,y+Y,z,w,h,m,a,depth=.021)
 title(name,-3.61,-1.466,3.139,1.724,.297,'light')
 title('东南大学　校车',2.829,-1.466,3.139,3.42,.226,'light')
 title('校园交通',-3.31,.743,2.266,1.132,.206,'traffic')
def promenade(c):
 deck=col('05 / 环湖步道与观景平台',c)
 for i,(x,y,a) in enumerate(public['decks']):
  M=Mesh('观景台 · %02d'%(i+1),deck,(x,y,0),a)
  M.box(0,.16,-.015,17.52,7.87,.376,'concrete2')
  for j in range(64):M.box((j-31.5)*.273,.16,.238,.259,7.838,.131,'cedar')
  for j in range(9):
   u=(j-4)*2.13
   M.cyl(u,3.818,-1.31,.147,1.197,'bronze',10)
   M.cyl(u,3.818,.29,.055,1.149,'frame',10)
  for h in (.59,.85,1.113,1.43):M.box(0,3.814,h,17.32,.107 if h>1.4 else .052,.079,'deck'if h>1.4 else 'silver')
  for sign in [-1,1]:
   u=sign*8.53
   for j in range(3):M.cyl(u,1.69*j-1.25,.289,.055,1.151,'frame',10)
   for z in [.59,.85,1.113,1.43]:M.box(u,1.281,z,.092,5.23,.071,'deck' if z>1.4 else 'silver')
   bench(M,sign*4.49,-1.996,pi);pole(M,sign*7.959,-3.14,3.862)
  M.finish(props={'依据':'依据校方环湖改造说明重建的示意性平台，位置与尺寸为艺术布置。'})
def courtyard(c):
 M=Mesh('图书馆前 · 双挑臂庭院灯',c)
 # Recessed-looking apron bands share the four levels of the reconstructed forecourt.
 for y1,y2,z,w in [(-101.33,-79.33,1.371,16.35),(-119.13,-106.77,.846,16.39),(-133.11,-124.76,.552,16.39)]:
  for sign in [-1,1]:
   for out,d,m in [(0,.134,'concrete2'),(.298,.519,'concrete'),(.669,.087,'concrete2')]:
    M.box(-.063+sign*(w-out),(y1+y2)/2,z,.134 if out==0 else d,y2-y1,.014,m)
  for j in range(1,round((y2-y1)/2.88)):
   M.box(-.063,y1+(y2-y1)*j/round((y2-y1)/2.88),z,2*w-1.48,.017,.009,'concrete')
 # Small embedded floor studs on the approach to the steps.
 for sign in [-1,1]:
  for y in [-98.01,-94.31,-90.61,-86.91,-83.21]:
   x=-.063+sign*16.07;M.cyl(x,y,1.364,.152,.035,'bronze',14);M.cyl(x,y,1.396,.116,.023,'lamp',14)
 for sign in [-1,1]:
  for x in [32.5,60.2,72.52]:
   for y,base in [(-86.11,1.36),(-111.73,.827),(-134.68,.41)]:
    u=-.074+x*sign
    M.cyl(u,y,base,.183,.395,'concrete2',10,.136)
    M.cyl(u,y,base+.29,.096,5.29,'silver',10,.069)
    for k in [-1,1]:
     M.rod((u,y,base+4.69),(u+k*.741,y,base+5.65),.043,'silver',7)
     M.rod((u+k*.741,y,base+5.65),(u+k*.741,y,base+6.02),.043,'silver',7)
     M.cyl(u+k*.741,y,base+5.878,.186,.067,'al',10)
     M.cyl(u+k*.741,y,base+5.94,.173,.416,'lamp',10,.235)
     M.cyl(u+k*.741,y,base+6.351,.304,.079,'al',12,.08)
 M.finish()

def housing(c):
 court=col('06 / 宿舍中庭 · 坐凳、车架和绿岛',c)
 M=Mesh('庭院 · 自行车停放带与行走空间',court)
 # Clear the doorway centre. Keep racks on the mapped strip and separate the cluster by an open row.
 for x0,y0 in [(596.24,-663.13),(661.5,-663.33),(596.72,-598.62),(661.53,-598.68),(731.76,-664.01),(797.4,-664.71),(732.36,-600.01),(797.81,-600.3)]:
  for side in [-1,1]:
   for x in [-19.11,18.81]:
    bed(M,x+x0,y0+side*6.85,9.13,1.36)
    pole(M,x+x0+2.02,y0+side*6.85,3.71)
    bench(M,x+x0-1.17,y0+side*5.65,pi if side<0 else 0)
   for k in range(3):M.box(x0,y0+(5.15+.14*k)*side,.169,50.47,.045,.023,'lotmark')
   for u in [-24.38,-12.8,12.8,24.38]:
    M.cyl(x0+u,y0+side*4.37,.146,.098,.675,'frame',8)
    M.cyl(x0+u,y0+side*4.37,.73,.103,.063,'goldline',8)
  for j in [-18.,-7,6,17]:
   M.box(x0+j,y0,.164,.179,8.82,.02,'concrete2')
 # Sample wall signs use each block's mapped name. No assumed room numbers.
 for nm,x,y,face in [('梅园 1A',572.72,-673.64,pi),('梅园 2B',573.86,-653.15,0),('梅园 1D',637.54,-673.86,pi),('梅园 3B',638.33,-653.31,0)]:
  sg=1 if face else -1
  M.box(x,y+1.26*sg,1.307,2.51,.32,2.35,'concrete2')
  M.box(x,y+1.42*sg,1.78,2.41,.048,.828,'traffic')
  M.box(x,y+1.43*sg,.714,2.28,.048,.147,'brass')
  label(court,'楼幢标识 · '+nm,nm,x,y+1.477*sg,1.79,1.99,.491,'light',face,depth=.023)
 M.finish()
 for key,x,y,a in [('教一楼',356.6,-102.31,.11),('教八楼',483.18,94.39,pi-.04)]:
  T=Mesh('教学组团庭院牌 · '+key,court,(x,y,0),a)
  T.box(0,0,.356,3.21,.81,.561,'concrete')
  T.box(0,0,1.243,2.54,.376,1.28,'stone')
  T.box(-.95,-.218,1.243,.37,.11,1.278,'traffic')
  T.box(0,0,1.923,2.59,.409,.141,'light')
  T.finish()
  u,v=xy((.173,-.227),a);label(court,'教学楼 · '+key,key,x+u,y+v,1.27,1.69,.579,'ink',a,depth=.036)
