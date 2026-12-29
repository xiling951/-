"""The repetitive teaching/dormitory fabric, using footprint-specific detailing."""
from parts import *
def splitroof(M,p,z,style):
 x,y,w,d,a=outer(p);compact=abs(signed(p))/(w*d)
 if compact>.864 and min(w,d)>5 and d<31:
  M.hip(x,y,z+.36,w+1.91,d+1.91,min(d*.158,3.7),'slate',a)
  if style=='dorm':
   for dx in (-w*.5+2.11,w*.5-2.11):
    dx,dy=xy((dx,0),a)
    M.box(x+dx,y+dy,z*.53,5.07,d+.75,z+.88,'stone',a)
    M.hip(x+dx,y+dy,z+1.48,6.65,d+1.61,1.19,'slate',a)
    for k in (-1,1):
     u,v=xy((0,k*(d*.5+.41)),a)
     for j in range(6):M.box(x+dx+u,y+dy+v,2.28+j*3.16,1.55,.165,1.55,'blue',a)
    for k in (-1,1):
     u,v=xy((2.57*(1 if dx>0 else -1),k*d*.30),a)
     for j in range(6):M.box(x+dx+u,y+dy+v,2.14+j*3.16,.153,1.28,1.3,'blue',a)
 elif w>=10:
  for j in [-.19,.19]:
   u,v=xy((j*w,.219*d),a);equipment(M,u+x,v+y,z,a,3.8)
def schoolroof(M,b,ox,oy,h):
 roofs={
  1:[(340,-78,85,23),(295,-55,37,23),(337,-90,64,8)],
  2:[(455,-54,84,25),(497,-30,34,20)],
  3:[(340,-32.8,85,18),(295,-12,37,24)],
  4:[(455,-7.4,84,18),(497,14,34,19)],
  5:[(340,10,85,18)],6:[(454,35.7,81,19),(497,56,34,19)],
  7:[(340,56,85,24),(286,53,26,17)],8:[(451.4,79,78,19.5)]}
 number=int(b['name'][-1])
 for i,(x,y,w,d) in enumerate(roofs[number]):
  M.hip(x-ox,y-oy,h+.56+.24*i,w+2.15,d+1.8,min(3.4,d*.15),'slate')
 tx,ty=[(303,-76),(491,-52),(303,-34),(491,-8),(303,10),(490,36),(303,53),(490,78)][number-1]
 u,v=tx-ox,ty-oy
 M.box(u,v,h*.5+1.56,11.74,12.7,h+3.01,'stone')
 lantern(M,u,v,h+3.14,11.73,12.7,3.2)
 s=-1 if number%2 else 1
 for j in range(5):
  for k in range(7):
   M.box(u+5.9*s,v+1.024*(k-3),j*4+2.94,.17,.644,1.38,'blue')
 for j in range(8):M.box(u+6.17*s,v+(j-3.5)*1.024,11.68,.57,.19,20.38,'light')
 for j in range(10):
  M.box(u+6.15*s,v,2.3+2.09*j,.53,8.28,.15,'light')
def common(root):
 folders={'dorm':'学生宿舍','link':'组团连廊','gate':'南北校门','ancillary':'配套用房','department':'院系组团','arts':'文科楼组团',
          'economy':'经管楼','teaching':'公共教学区','dining':'餐饮与服务','student':'文体设施','lab':'实验教学'}
 for b in catalog.values():
  kind=b['kind']
  if b['grade'] in ('专题塑形','开源构件改造'):continue
  x,y=b['xy'];h=b['h'];n=b['floors']
  group=folders.get(kind,'其他院系及办公楼')
  if kind=='dorm':group=b['name'][:2]+' · 宿舍'
  c=col(group,root);p=[(u-x,v-y)for u,v in b['shell']]
  title=b['name']+' / '+str(b['id'])[-5:]
  M=Mesh(title,c,(x,y,0))
  if b['id']==934913057:
   M.poly(p,-.095,.66,'concrete','tile2')
   M.poly(p,4.61,.44,'snow','slate')
   M.poly(p,5.05,.16,'coal')
   for u,v in p:M.cyl(u,v,-.91,.256,5.6,'concrete',10)
   for j in range(4):
    for u in (-2.98,.43):M.cyl(u,1.93-7*j,-.92,.171,5.68,'stone',10)
   for j in range(6):M.box(-1.28,-7.06-3.38*j,5.24,5.39,.205,.17,'bronze')
  elif kind=='link':
   block(M,p,.14,h,n,'concrete','link')
  elif kind=='gate':
   M.poly(p,.13,h,'concrete2','coal')
   for A,B in around(p):
    facade_strip(M,A,B,h-.07,.32,.46,'silver')
    if dist(A,B)>8:
     facade_strip(M,A,B,.99,2.35,.19,'night')
     for j in range(1,8):
      u,v=[m+(q-m)*j/8 for m,q in zip(A,B)]
      M.box(u,v,2.21,.33,.33,2.51,'al')
   if b['id']==300020032:label(c,'南门 · 东南大学','东南大学',-40.62,-743.94,2.36,10.34,2.03,'brass',-.026,calligraphy=True)
  elif kind=='dorm':
   material='snow' if b['name'][:2]=='桃园' else 'stone'
   block(M,p,.16,h-.16,n,material,'dorm')
   splitroof(M,p,h,'dorm')
  elif kind=='teaching':
   block(M,p,.18,h-.18,n,'stone','teaching')
   schoolroof(M,b,x,y,h)
  elif kind=='arts':
   block(M,p,.15,h-.15,n,'stone','campus')
   splitroof(M,p,h,'campus')
   upper=max(v for u,v in p);lower=min(v for u,v in p)
   u0=min(u for u,v in p)+4.62;v0=(lower+upper)*.5
   M.box(u0,v0,.5*h+.99,10.21,upper-lower+2.46,h+1.91,'stone')
   M.box(u0+2.34,lower-1.31,h*.5,3.75,.54,h-1.5,'blue')
   M.box(u0+10,lower-.17,h*.5,10.1,.86,h-.32,'blue')
   for j in range(6):M.box(u0+5.27+j*1.96,lower-.67,h*.5,.092,.16,h,'silver')
   for j in range(9):
    M.box(u0+10.21,lower-.66,j*2.16+1.1,10.4,.10,.081,'frame')
    M.box(u0+2.34,lower-1.69,j*2.16+1.1,3.75,.13,.09,'frame')
   lantern(M,u0,v0,h+1.93,10.74,upper-lower+2.63,3.91)
   label(c,'院名 · '+b['name'],b['name'],x+u0-2.37,y+lower-1.34,13.4,1.28,9.96,'brass',vertical=True)
  elif kind=='economy':
   block(M,p,.15,h-.15,n,'stone','campus')
   for X,Y,w,d in [(-169,195,54,16),(-166,151,63,16),(-148,173,12,31)]:
    M.hip(X-x,Y-y,h+.46,w+1.06,d+1.36,2.41,'slate')
   for u,v in [(-192,151),(-192,195)]:
    M.box(u-x,v-y,.5*h+1.87,11.53,19.87,h+3.71,'stone')
    M.box(u+1.36-x,v-y-10.1,.5*h+1.71,4.55,.55,h+2.7,'blue')
    for j in range(12):M.box(u+1.36-x,v-y-10.45,1.6+j*1.94,4.55,.14,.085,'silver')
    M.box(u-x,v-y,h+3.94,12.65,20.88,.7,'light')
   label(c,'院名 · 经管楼','经管楼',-195.35,140.89,14.3,1.12,6.56,'brass',vertical=True)
  else:
   old=kind in ('department','administration','academic','hotel')
   skin={'lab':'concrete','engineering':'concrete','student':'snow','dining':'snow','civilLab':'snow','ancillary':'stone'}.get(kind,'stone')
   style='campus' if old else 'simple' if kind=='ancillary' else 'ribbon' if kind in ('student','dining') else 'lab'
   block(M,p,.14,h-.14,n,skin,style)
   if kind=='administration':
    for u,v,w,d in [(-135,-635,79,24),(-86,-632,20,40),(-141,-665,9,38)]:
     M.hip(u-x,v-y,h+.53,w+1.88,d+1.9,2.9,'slate')
    lantern(M,-141-x,-675-y,h+1,15.16,16.56,3.65)
   elif kind=='department':
    z=h+.62
    for a,bb in around(p):
     if dist(a,bb)>29:
      u=(a[0]+bb[0])/2;v=(a[1]+bb[1])/2
      A=atan2(bb[1]-a[1],bb[0]-a[0]);d=12.8
      u-=sin(A)*d*.5;v+=cos(A)*d*.5
      M.hip(u,v,z,dist(a,bb)+.97,d+1.73,2.4,'slate',A);z+=.12
   elif kind not in ('student','ancillary','dining','civilLab'):
    splitroof(M,p,h,'campus')
   elif kind in ['dining','civilLab']:
    for j in (-1,0,1):
     equipment(M,j*8,1.94,h)
   if kind=='student':
    # Rear gallery connecting the auditorium to the shared wing
    room(M,624.8-x,59.67-y,56.34,11.96,0,13.8,'snow','ribbon',3)
  M.finish(props=info(b))
 log('campus fabric built')
