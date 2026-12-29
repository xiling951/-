from craft import *

def stairs(M,cx,y,width,run,height,n,base=.25,rail=True,sides=True):
 # Descends towards -Y, with independent tread caps, stone stringers and welded rails.
 for j in range(n):
  z=height*(1-j/n);cy=y-run*(j+.5)/n
  M.box(cx,cy,base+z*.5,width,run/n+.003,z,'concrete')
  M.box(cx,cy-.023,base+z-.018,width+.048,run/n+.061,.063,'tile2')
  if sides:
   for s in (-1,1):M.box(cx+s*(width*.5+.48),cy,base+(z+.49)*.5,.935,run/n+.006,z+.49,'stone')
 for s in (-1,1):
  if sides:
   M.box(cx+s*(width*.5+.476),y-run*.5,base+height*.5+.61,1.06,hypot(run,height)+.14,.17,'snow',0,atan2(height,run))
  if rail:
   for x in ([.263,.48] if width>18 else [.46]):
    u=cx+s*x*width
    for j in range(0,n+1,3):
     t=j/n
     M.cyl(u,y-run*t,base+height*(1-t),.051,1.083,'silver',8)
    for h in (.61,1.06):
     M.rod((u,y,base+height+h),(u,y-run,base+h),.055 if h>1 else .026,'silver',8)
def pot(M,x,y,z,r):
 M.cyl(x,y,z,.7*r,r,'bronze',14,.98*r)
 M.cyl(x,y,z+r*.93,r*.99,.115,'brass',14)
 M.cyl(x,y,z+r, .9*r,.07,'bark',14)
 for j in range(21):
  a=tau*j/21;dx=cos(a)*r;dy=sin(a)*r;h=r*rnd(.7,1.54)
  p0=(x,y,z+r);p1=(x+dx*.6-dy*.15,y+dy*.6+dx*.15,z+r+h*.82)
  p2=(x+dx*1.46,y+dy*1.46,z+r+h*.67);p3=(x+dx*.55+dy*.14,y+dy*.55-dx*.14,z+r+h*.96)
  M.patch([p0,p3,p2,p1],choice(['hedge','叶2','叶0']))
def library(root):
 b=catalog[300030310];c=group_for(b,root)
 M=Mesh('01 / 南北阅览体 · 两座露天内院',c)
 # The two H-like light wells remain open to the ground.
 for x,y,w,d in [(0,-36.7,129.6,20.4),(0,37.4,129.6,21.2),(-53.1,.15,23.4,53.3),(53.1,.15,23.4,53.3),(0,.15,28.2,53.3)]:
  M.box(x,y,12.64,w,d,25.28,'stone')
  M.box(x,y,25.42,w+.22,d+.23,.45,'concrete')
  M.box(x,y,25.76,w-.3,d-.28,.34,'roof')
  for s in (-1,1):M.box(x,y+s*(d/2-.2),26.07,w,.35,.9,'stone')
  for s in (-1,1):M.box(x+s*(w*.5-.24),y,26.05,.34,d-.09,.9,'stone')
 for s in (-1,1):
  for y in (-26.48,26.78):
   for j in range(9):
    for k in range(5):
     M.box(s*(15.73+2.946*j),y+(1 if y<0 else -1)*.12,2.72+5.01*k,2.5,.24,3.38,pane())
  for x in (14.1,41.4):
   for j in range(17):
    for k in range(5):M.box((x+(.09 if x<15 else -.09))*s,-24.7+j*3.07,2.91+5*k,.21,2.56,3.36,pane())
  M.box(s*27.63,.08,.18,27,52,.28,'hedge')
  M.box(s*27.63,.09,.36,4.5,53,.13,'tile')
 M.finish(props=info(b))
 M=Mesh('02 / 阅览厅 · 隔热顶与天窗',c)
 for k in (-1,1):
  for x in range(-58,59,4):
   for y in [30.5,35.1,39.7,44.3]:
    M.box(x,k*y,26.39,3.83,4.25,.16,'solar',0,.091)
    M.box(x,k*y+1.84,26.1,3.58,.12,.65,'frame')
  for j in range(12):
   for i in range(4):
    x=k*(46.3+4.46*i);y=-23.2+j*4.19
    M.box(x,y,26.34,4.29,3.85,.21,'solar',0,.095)
 for i in range(5):
  for j in range(12):M.box(-9+i*4.5,-23.2+j*4.2,26.42,4.29,4.02,.3,'blue',0,.035)
 for x in (-12,-6,0,6,12):
  for y in (-27,27):M.box(x,y,26.88,4.6,2.1,1.8,'concrete2')
 M.finish()
 M=Mesh('03 / 立面 · 成对柱列与石材翼墙',c)
 for s in [-1,1]:
  for f in range(5):
   z=2.96+4.85*f
   for j in range(24):
    x=(11.61+j*2.032)*s
    M.box(x,-46.98,z,2.01,.13,4.49,pane())
    M.box(x+1.01*s,-47.1,z,.081,.18,4.55,'frame')
    M.box(x,-47.092,z+.89,2.03,.14,.1,'silver')
   M.box(35.2*s,-47.12,z+2.16,50.1,.52,.31,'frame')
  for j in range(7):
   x=s*(11.6+j*7.21)
   M.box(x,-47.51,13.12,3.52,1.46,25.48,'concrete2')
   for k in (-1,1):
    px=x+k*.987
    M.box(px,-48.27,13.17,1.65,3.4,25.48,'snow')
    M.box(px,-48.475,2.69,1.704,3.55,4.8,'stone')
    M.box(px,-48.52,5.13,1.764,3.59,.16,'light')
    M.box(px,-48.29,24.96,1.666,3.405,1.14,'stone')
   for u in (5.2,9.23,20.1):
    M.box(x+3.59*s,-47.88,u,3.8,2.06,.37,'light')
    M.box(x+3.59*s,-47.54,u-.37,3.8,1.39,.48,'concrete2')
  # Four taller corner pylons bookend both principal faces.
  for side in [-1,1]:
   x=61.66*s;y=45.61*side
   M.box(x,y,14.21,10.02,10.7,28.48,'stone')
   M.box(x,y,28.22,11.87,12.53,.53,'concrete2')
   M.box(x,y,28.74,13.06,13.51,.64,'light')
   M.box(x,y,29.63,10.51,11.15,1.38,'snow')
   M.box(x,y,30.31,10.7,11.39,.18,'light')
   for q in (-1,1):M.box(x+q*2.887,y+5.19*side,14.12,4.22,1.29,27.95,'snow')
   M.box(x,y+5.47*side,14.12,1.74,.26,27.95,'blue')
   for j in range(17):M.box(x,y+5.635*side,1.94+j*1.56,1.77,.095,.069,'silver')
 for s in (-1,1):
  M.box(0,s*47.16,25.44,119.2,6.27,.37,'concrete2')
  M.box(0,s*47.06,26.21,119.2,7.65,1.15,'snow')
  M.box(0,s*47.46,26.83,119.3,7.94,.18,'light')
  for j in range(93):M.box(-55.2+1.2*j,s*47.74,27.75,.201,4.85,1.97,'snow')
  for d in [45.3,50.1]:M.box(0,s*d,28.71,117.27,.24,.21,'light')
 M.finish()
 M=Mesh('04 / 两翼书库与北廊',c)
 for k in range(5):
  z=2.87+k*4.92
  for j in range(35):
   x=(j-17)*3.24;M.box(x,48.13,z,2.91,.29,3.95,pane())
   M.box(x,48.35,z,.11,.12,3.98,'frame')
  for j in range(18):M.box((j-8.5)*6.48,48.79,z,.73,1.74,5,'snow')
  M.box(0,48.69,z+2.03,113,1.47,.25,'light')
 for s in [-1,1]:
  for j in range(2):
   sign=(-1,1)[j]
   for f in range(5):
    z=2.97+4.87*f
    for i in range(9):
     M.box(s*64.88,sign*(17.6+i*2.66),z,.195,2.21,3.49,pane())
     M.box(s*65.06,sign*(17.6+i*2.66),z+.83,.21,2.24,.086,'frame')
    M.box(s*65.12,sign*28,z+1.85,.63,23.6,.29,'snow')
  x=81.65*s
  M.box(x,0,8.13,33.94,32.03,16.16,'stone')
  M.box(x,0,16.37,35.24,33.49,.71,'snow')
  M.box(x,0,16.79,32,30,.22,'roof')
  for k in (-1,1):
   M.box(x,k*15.71,16.93,34,.31,.52,'light')
   for j in range(8):
    for f in range(3):M.box(s*(66.64+j*3.1),16.09*k,3.13+f*5.03,2.76,.22,3.33,pane())
   M.box(94.32*s,14.27*k,8.95,8.71,7.11,17.93,'snow')
   M.box(94.32*s,17.89*k,8.82,1.62,.22,17.53,'blue')
   M.box(94.32*s,14.27*k,18.15,11.05,9.2,.49,'light')
   M.box(94.32*s,14.27*k,18.92,8.49,7.04,1.07,'stone')
  for j in range(7):
   for f in range(3):M.box(s*98.71,-8.82+j*2.94,3.36+f*5,.2,2.62,3.42,pane())
  for i in range(5):
   for j in range(6):M.box(s*(69+i*4.5),-11+j*4.31,17.19,4.29,4.04,.17,'solar',0,.08)
 M.finish()
 M=Mesh('05 / 入口 · 悬挑雨篷、玻璃幕墙',c)
 for i in range(-5,6):
  x=i*1.935
  for j in range(5):M.box(x,-46.983,7.04+j*4.09,1.918,.111,4.05,pane())
  M.box(x+.97,-47.13,15.16,.096,.18,20.43,'silver')
 for j in range(6):M.box(0,-47.14,5.06+j*4.08,22.48,.19,.116,'frame')
 for j in range(-3,4):
  M.box(j*1.53,-47.46,6.91,1.48,.29,3.61,'night')
  M.box(j*1.53-.745,-47.71,6.91,.071,.22,3.68,'silver')
  M.box(j*1.53-.54,-47.92,6.75,.055,.071,.77,'brass')
  M.box(j*1.53,-47.62,7.35,1.45,.07,.088,'brass')
 M.box(0,-47.67,8.79,10.78,.37,.19,'al')
 for s in (-1,1):
  for j in [6.08,9.72]:
   M.box(s*j,-48.4,15.4,1.47,3.59,20.33,'snow')
   M.box(s*j,-51.01,9.81,1.52,3.43,9.78,'stone')
  for z in [10.92,13.96]:M.box(0,-52.24,z,10.83,.167,.046,'brass')
 M.box(0,-51.24,15.02,26.8,10.6,1.08,'snow')
 M.box(0,-51.24,14.48,26.3,10.16,.147,'concrete')
 for j in range(-16,17):M.box(j*.79,-51.26,14.38,.076,9.84,.19,'frame')
 for j in range(-5,6):M.cyl(j*2.37,-55.5,14.22,.16,.11,'lamp',10)
 M.box(0,-51.94,12.44,10.82,.51,3.25,'shadow')
 for u in [-1,1]:M.box(4.95*u,-52,14.02,.158,.208,.89,'bronze')
 M.finish(.035)
 label(c,'李文正图书馆 · 金字','李文正图书馆',0,-52.311,12.48,9.68,1.75,'brass',calligraphy=True,depth=.14)
 M=Mesh('06 / 入馆广场 · 花岗石阶与栏杆',c)
 M.box(0,-51.57,2.66,25.52,9.76,4.97,'stone')
 M.box(0,-51.58,5.12,25.7,9.82,.119,'tile')
 stairs(M,0,-56.46,24.3,12.45,4.87,30,base=.292)
 for s in [-1,1]:
  for u in [5,9.97]:pot(M,s*u,-53.9,5.18,.79)
  M.box(s*12.63,-51.68,3.02,1.1,9.74,5.54,'stone')
  for j in range(2):
   x=s*(17.11+5.78*j)
   M.box(x,-54.7,1.21,5.68,9.07,1.95,'concrete')
   M.box(x,-54.7,2.57,5.68,8.82,1.08,'hedge')
 M.finish()
 log('library built')
