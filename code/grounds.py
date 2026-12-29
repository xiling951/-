from craft import *
def terrain(root):
 c=col('01 / 地块与水景',root)
 d=col('02 / 道路与铺地',root)
 def layer(key,label,z,m,collection=c):
  M=Mesh(label,collection)
  for points,faces in plan['surfaces'][key]:
   start=M.verts([(x,y,z) for x,y in points])
   for f in faces:M.face(tuple(i+start for i in f),m)
   if z>.019:
    edges=set()
    for f in faces:
     for a,b in zip(f,f[1:]+f[:1]):
      if (b,a) in edges:edges.remove((b,a))
      else:edges.add((a,b))
    low=M.verts([(x,y,-.025)for x,y in points])
    for a,b in edges:M.face((a+low,b+low,b+start,a+start),m)
  M.finish(props={'图层':key})
 # Cut water out of the top sheet: every shore has a retaining face.
 layer('bed','01 / 沙盘 · 下承面',-1.35,'black')
 layer('grass','02 / 绿地',0,'field')
 layer('meadow','03 / 大草坪',.033,'lawn')
 layer('water','04 / 湖面 · 中心湖与月牙湾',-.69,'water')
 layer('margin','05 / 岸线石路',.067,'bank')
 layer('outer','06 / 地界收边',.019,'caramel')
 M=Mesh('07 / 驳岸 · 垂直落差',c)
 for p in plan['banks']:M.loft([(u,v,-1.35) for u,v in p],[(u,v,.066)for u,v in p],'concrete2')
 M.finish()
 for key,label,z,m in [('grassland','草甸',.011,'lawn'),('garden','公园分区',.014,'lawn'),('trees','树丛林下',.018,'grove'),('brush','灌木带',.023,'hedge')]:
  layer(key,'植被分区 / '+label,z,m)
 for key,label,z,m in [('squares','广场',.106,'tile2'),('jog','环湖慢行步道',.151,'jogging'),('cars','停车场',.148,'road'),('bike','自行车停放区',.146,'concrete'),('parkroads','园中小径',.135,'path')]:
  layer(key,'地面 / '+label,z,m,d)
 layer('plaza','01 / 铺地与广场',.098,'tile',d)
 layer('walk','02 / 校园步道',.129,'path',d)
 layer('cycle','03 / 慢行道',.156,'cycle',d)
 layer('edge','04 / 路侧人行道',.18,'concrete',d)
 layer('asphalt','05 / 车道',.209,'road',d)
 M=Mesh('06 / 路面标线',d)
 for x,y,u,v in plan['axes']:
  M.box((x+u)/2,(y+v)/2,.23,dist((x,y),(u,v)),.143,.008,'line',atan2(v-y,u-x))
 M.finish()
 # Circumference of the display slab. A real beveled silhouette instead of a rectangle.
 M=Mesh('08 / 展台 · 石墨青与拉丝黄铜',c)
 P=plan['edge'][::-1]
 for lo,hi,m in [(-32.5,-29,'black'),(-29,-28.16,'caramel'),(-28.16,-5.84,'ink'),(-5.84,-4.32,'caramel'),(-4.32,.02,'ink')]:
  M.loft([(x,y,lo) for x,y in P],[(x,y,hi)for x,y in P],m,True)
 M.patch([(x,y,-32.5) for x,y in P[::-1]],'ink')
 M.finish()
 M=Mesh('摄影台 · 仅渲染',col('91  ·  背景展台'))
 M.box(0,0,-36.1,15200,15200,7.1,'felt')
 o=M.finish();o['skip_glb']=True;o.hide_select=True
 log('terrain built')

def bridges(root):
 c=col('03 / 桥梁',root)
 for i,(nm,p,width) in enumerate(plan['bridges']):
  p=[Vector((x,y)) for x,y in p];q=p[0]
  M=Mesh('%02d / '%(i+1)+nm,c,(q.x,q.y,0))
  p=[r-q for r in p]
  full=nm=='两江北路';bent=nm=='九曲桥'
  if not bent:
   ext=1.4 if full else (2.74 if i>7 else 1.26)
   axis=(p[-1]-p[0]).normalized();p[0]-=axis*ext;p[-1]+=axis*ext
  # Mitred corners keep the two rails parallel at every turn of the zigzag walkway.
  directions=[(b-a).normalized()for a,b in zip(p,p[1:])]
  v=[Vector((a.y,-a.x)) for a in directions]
  offs=[v[0]]+[(u+w)/max(.28,1+u.dot(w))for u,w in zip(v,v[1:])]+[v[-1]]
  radius=width*.5+(.98 if full else 0)
  pos=lambda i,s:p[i]+offs[i]*s
  z=.31 if full else .45 if bent else .336
  floor='road' if full else 'deck' if bent else 'tile2'
  for k in range(len(p)-1):
   ends=(k==0,k==len(p)-2)
   railreach=radius-.17
   L=(p[k]-p[k+1]).length
   P=[pos(k,radius),pos(k+1,radius),pos(k+1,-radius),pos(k,-radius)]
   M.poly([tuple(b)for b in P],z-.38,.38,'concrete',floor)
   if full or bent:
    for j in range(1,max(2,round(L/8.5))):
     center=p[k].lerp(p[k+1],j/max(2,round(L/8.5)))
     for sign in [-1,1]:
      u=center+v[k]*radius*.72*sign
      M.cyl(u.x,u.y,-1.4,.47 if full else .21,1.57,'concrete',10)
   if bent:
    for t in range(1,int(L/.31)):
     f=t*.31/L;u=pos(k,radius-.05).lerp(pos(k+1,radius-.05),f);v2=pos(k,-radius+.05).lerp(pos(k+1,-radius+.05),f)
     M.line([u,v2],.012,z,.006,'bronze')
    for side in [-1,1]:
     for j in range(round(L/5.4)):
      r=pos(k,side*radius*.668).lerp(pos(k+1,side*radius*.668),(j+.5)/round(L/5.4))
      M.cyl(r.x,r.y,z,.066,.017,'al',8)
   if full:
    for j in range(1,round(L/6)):
     pt=p[k].lerp(p[k+1],j/round(L/6))
     M.box(pt.x,pt.y,z+.026,3,.166,.045,'line')
   for sign in (-1,1):
    a=pos(k,sign*railreach);b=pos(k+1,sign*railreach);d=(b-a).length
    A=atan2((b-a).y,(b-a).x)
    def beam(w,t,h,mat):M.box((a.x+b.x)/2,(a.y+b.y)/2,z+t,d+.12,w,h,mat,A)
    beam(.49 if full else .26,.087,.18,'stone')
    if not full and not bent and i<=6:
     beam(.32,.272,.21,'light')
     for pp in (a,b):M.cyl(pp.x,pp.y,z,.184,.58,'concrete',8)
     continue
    count=max(1,round(d/2.28))
    for j in range(count+1):
     if j==0 and k!=0:continue
     r=a.lerp(b,j/count)
     M.box(r.x,r.y,z+.595,.16,.188,1.185,'stone' if full else 'frame',A)
     M.box(r.x,r.y,z+1.191,.248,.252,.107,'light',A)
    beam(.167,1.086,.142,'light' if full else 'deck')
    for tt in (.365,.59,.8):beam(.059,tt,.05,'silver')
  M.finish(props={'名称':nm})
 # Extend a short visual foreground at the south entrance.
 M=Mesh('南门外 · 青石铺地与门前平台',c)
 apron=[(-73,-753),(-65,-770),(-46,-788),(-5,-795),(36,-789),(59,-770),(70,-746),(53,-737),(16,-735),(-58,-737)]
 M.poly(apron,-32.46,32.55,'ink','tile')
 M.poly([(-52,-771),(-51,-784),(-5,-791),(39,-785),(43,-772),(30,-766),(-42,-766)],.094,.064,'concrete','road')
 M.box(-5,-751.6,.172,97,22.66,.142,'tile2')
 for side in [-1,1]:
  for i in range(8):
   M.box(-5+side*(7.15+i*1.47),-756,.263,.8,4.81,.012,'line')
  for i in range(4):M.box(-5+side*(26+i*5),-757,.32,2.87,2.83,.23,'concrete2')
  for j in range(12):
   x=-5+side*(5.22+j*1.92)
   M.cyl(x,-746.4,.181,.167,.76,'frame',10,.136)
   M.cyl(x,-746.4,.854,.16,.08,'brass',10)
 M.finish()
 # Approach pad bridges the recess in the OSM parcel at the east entrance.
 M=Mesh('东门引道 · 场地收口',c)
 P=[(1012,-147),(1047.69,-158),(1049.57,-110),(1012,-117)]
 M.poly(P,-32.53,32.645,'ink','concrete')
 M.poly([(1012,-143),(1047.65,-155),(1049.34,-115),(1012,-120)],.10,.132,'road')
 for k in (-1,1):
  for j in range(4):M.box(1033+j*3,-131.37+2.83*k,.255,.24,6.2,.019,'goldline',.69*k)
  for j in range(6):M.box(1025,-131.6+(2.94+j*1.33)*k,.254,3.9,.77,.035,'line')
 M.finish()
 log('bridges',len(plan['bridges']))
