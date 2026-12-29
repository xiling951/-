from landmarks import *

def hall(root):
 b=catalog[300020024]
 c=group_for(b,root)
 M=Mesh('01 / 折面金属壳 · 玻璃山墙',c)
 # Chamfered auditorium end with continuous return over the eaves.
 poly=[(646,6.11),(646,11.3),(650,15.8),(656,20),(681,20.42),(683,20.1),(685,18.4),(690,10.92),(690,9.39),(688.5,6.11)]
 def offset(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
 for y in [5.49,52.1]:
  p=[(x,y,z) for x,z in poly]
  M.patch(p[::-1] if y<10 else p,'night')
 for i,(a,b1) in enumerate(zip(poly,poly[1:])):
  x0,z0=a;x1,z1=b1
  def ribbon(k,l,y0,y1,m):
   x,z=offset(a,b1,k);u,v=offset(a,b1,l)
   M.patch([(x,y0,z),(x,y1,z),(u,y1,v),(u,y0,v)],m)
  for y0,y1 in [(4.1,8.5),(9.4,11.5),(44,53)]:
   ribbon(0,1,y0,y1,'al')
  ribbon(0,1,8.5,9.4,'frame')
  if i in [1,2,6,7,8]:
   for k in range(22):
    v=11.5+k*32.5/22
    ribbon(0,.235,v,v+1.5,'al');ribbon(.235,.735,v,v+1.5,'night' if k%4 else 'blue');ribbon(.735,1,v,v+1.5,'silver')
    M.rod((*[x0,v],z0),(x1,v,z1),.047,'silver',6)
  else:ribbon(0,1,11.5,44,'silver')
  M.rod((x0,4.1,z0),(x1,4.1,z1),.28,'silver',6)
  for j in range(3):
   v=11.5+(j+1)*8
   M.rod((x0,v,z0),(x1,v,z1),.072,'al',6)
 for j in range(31):
  z=6.38+j*.436;xs=[]
  for a,b1 in zip(poly,poly[1:]):
   if min(a[1],b1[1])<=z<max(a[1],b1[1]):xs.append(offset(a,b1,(z-a[1])/(b1[1]-a[1]))[0])
  if len(xs)==2:
   M.box(sum(xs)/2,4.81,z,max(xs)-min(xs)-.21,.36,.102,'silver')
 for x in range(648,690,2):
  h=max([offset(a,b1,(x-a[0])/(b1[0]-a[0]))[1]for a,b1 in zip(poly,poly[1:])if min(a[0],b1[0])<=x<=max(a[0],b1[0])and a[0]!=b1[0]]+[6.25])
  M.box(x,5.22,(h+6.19)/2,.112,.32,h-6.19,'al')
 M.box(666.9,29,6.13,43.6,48.85,.45,'silver')
 M.box(666.6,30.2,3.22,39.1,44.3,5.77,'blue')
 for j in range(17):
  M.box(648.2+j*2.3,7.94,3.2,.125,.34,5.46,'silver')
  M.box(686.23,9.06+j*2.66,3.2,.29,.15,5.52,'silver')
 for j in range(6):M.box(685.23,j*8.41+7,3.16,.73,.83,5.78,'light')
 M.finish(props=info(b))
 M=Mesh('02 / 绛红铭牌墙 · 架空大厅',c)
 M.box(659.21,4.27,7.51,19.42,3.41,14.84,'red')
 M.box(666.07,2.476,3.12,5.75,.19,.62,'night')
 for j in range(4):M.box(666.09,2.48,13.33-1.68*j,1.35,.21,1.44,'ox')
 for j in range(18):
  M.box(620.33+j*1.75,22.86,6.93,1.722,1,12.14,pane())
  M.box(619.47+j*1.75,22.17,7.05,.148,.54,11.86,'silver')
 M.box(634.19,35.06,7.25,24.44,23.7,13.98,'snow')
 M.box(634.19,35.06,14.41,25.1,24.54,.55,'light')
 M.box(634.19,39.64,11.4,26.7,16.28,7.03,'blue')
 M.box(634.19,40.06,15.11,28,16.41,.87,'al')
 M.box(635.4,18.78,2.44,26.62,8.15,4.32,'concrete')
 M.box(635.4,18.78,4.66,26.61,8.15,.26,'tile2')
 M.box(635.4,18.67,11.95,29.19,12.15,.53,'silver')
 for j in range(14):
  M.box(622.22+2.03*j,18.6,11.66,.107,12.05,.21,'frame')
 for x in (623,628.16,643,648):M.cyl(x,15.76,4.66,.22,7.03,'al',12)
 stairs(M,635.4,14.67,23.1,11.41,4.55,27)
 for k in [-1,1]:pot(M,635.4+k*10.14,16.5,4.82,.78)
 M.finish(.028)
 label(c,'竖额 · 焦廷标馆','焦廷标馆',666.1,2.312,10.81,1.07,6.14,'brass',vertical=True,depth=.1)
 # The auditorium and student activity centre share the complex but use separate source polygons.
 r=catalog[300020030];M=Mesh('03 / 圆形报告厅 · 弧面条窗',c,(606,34,0))
 M.cyl(0,0,.19,18.16,3.48,'blue',56)
 M.cyl(0,0,3.71,18.79,10.51,'snow',56)
 for j in range(56):
  a=j*tau/56
  M.box(18.28*cos(a),18.28*sin(a),2.23,.36,.43,3.7,'al',a)
  for k in range(2):
   a1=a+k*.017
   M.box(18.8*cos(a1),18.8*sin(a1),6.48+k*4.97,.27,.77,4.21,pane(),a1)
   M.box(18.96*cos(a1),18.96*sin(a1),6.41+k*4.97,.08,.78,.089,'silver',a1)
 M.cyl(0,0,14.13,19.18,.57,'light',56)
 M.cyl(0,0,14.7,18.43,.23,'roof',56)
 M.finish(props=info(r))
 log('auditorium built')

def monument(root):
 b=catalog[1315047648];c=group_for(b,root);base=(-1.9,307.8,0)
 M=Mesh('01 / 至善亭 · 玉琮四门',c,base)
 for j in range(5):M.box(0,0,.218+j*.173,26-j*.89,26-j*.89,.265,'tile2')
 for k in range(4):
  a=k*pi*.5
  def block(x,y,z,w,d,h,m):
   X,Y=xy((x,y),a);M.box(X,Y,z,w,d,h,m,a)
  for side in [-1,1]:
   block(side*4.67,-4.92,8.09,2.82,2.16,14.16,'snow')
   block(side*6.43,-4.54,8.24,.65,1.78,13.96,'stone')
   block(side*4.72,-6.17,8.08,2.67,.76,14.17,'snow')
   block(side*6.21,-7.59,1.83,4.9,2.15,1.64,'stone')
   block(side*6.21,-7.59,2.65,5.22,2.21,.14,'light')
   for n in range(3):block(side*(2.66+n*.26),-5.82-n*.31,5.52,.31,.88,9.07,'light')
  # Five-sided reveal, successively deeper towards the sanctuary.
  for n in range(4):
   r=2.53+n*.26;top=12.14+n*.24
   profile=[(-r,9.88),(0,top),(r,9.88),(r,15.14),(-r,15.14)]
   ya=-5.74-n*.31;yb=ya-.37 if n<3 else -6.59
   if n==3:ya=-6.58;yb=-6.75
   g=lambda v:[(*xy((xx,v),a),zz) for xx,zz in profile]
   M.patch(g(yb),'light' if n!=3 else 'snow')
   M.loft(g(ya),g(yb),'stone')
  block(0,-5.09,13.91,9.55,2.61,2.44,'stone')
  for sign in (-1,1):
   block(sign*4.39,-4.16,8.61,2.36,1.71,13.04,'stone')
   for j in range(5):
    block(sign*4.86,-6.571,1.87+2.99*j,3.33,.043,.038,'concrete2')
   # Interior hood follows the gable all the way to the octagonal upper ring.
   p=[(0,12.34),(3.29*sign,9.64),(3.29*sign,13.72),(0,13.72)]
   p=p if sign==1 else p[::-1]
   make=lambda v:[(*xy((u,v),a),z) for u,z in p]
   M.loft(make(-3.23),make(-5.81),'stone')
   M.patch(make(-3.23)[::-1],'stone')
  for z in [3.74,6.78,9.84,13.53]:
   for q in [-1,1]:block(q*4.72,-6.558,z,2.61,.024,.029,'concrete2')
  block(0,-5.7,15.24,12.01,2.21,.18,'light')
  for n in range(3):block(0,-10.4-n*.59,1.14-n*.055,4.83,.62,.24,'stone')
 M.cyl(0,0,1.13,.89,3.02,'bronze',36)
 for z,r,h in [(1.09,1.46,.36),(1.45,1.1,.37),(4.09,1.09,.17),(4.26,.91,.08)]:M.cyl(0,0,z,r,h,'brass',40)
 for k in range(7):
  r=6.03-.8*k;M.cyl(0,0,14.64-k*.16,r,.21,'bronze' if k%2==0 else 'brass',8)
 M.cyl(0,0,13.53,.84,.13,'lamp',8)
 M.finish(props=info(b))
 label(c,'纪年 · 1902','1902',base[0],base[1]-6.84,13.91,2.03,.79,'bronze')
 for s in (-1,1):
  label(c,'至善亭 · 横额','至善亭',base[0]+s*6.82,base[1],13.93,2.78,1.03,'bronze',s*pi/2,calligraphy=True)
 log('pavilion built')
