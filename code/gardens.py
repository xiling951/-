"""Courtyard-scale details and original, movable street furniture."""
from arbor import *
def bench(M,x,y,angle=0):
 def piece(u,v,z,w,d,h,m):
  X,Y=xy((u,v),angle);M.box(x+X,y+Y,z,w,d,h,m,angle)
 for s in (-1,1):
  piece(s*1.01,0,.417,.133,.61,.41,'frame')
  piece(s*1.01,.28,.793,.082,.112,.789,'frame')
 for j in range(6):piece(0,.119*j-.28,.667,2.63,.105,.093,'deck')
 for j in range(3):piece(0,.25,.84+j*.144,2.61,.104,.126,'deck')
def pole(M,x,y,h=5.39):
 M.cyl(x,y,.183,.237,.39,'concrete2',10,.169)
 M.cyl(x,y,.43,.108,h-.62,'frame',10,.074)
 M.cyl(x,y,h-.21,.142,.14,'brass',12,.27)
 M.cyl(x,y,h-.07,.27,.47,'lamp',12,.373)
 M.cyl(x,y,h+.4,.578,.069,'frame',14)
 M.cyl(x,y,h+.46,.544,.14,'bronze',14,.13)
def bed(M,x,y,w,d,flowers=False,color='flame'):
 M.box(x,y,.32,w,d,.42,'concrete')
 M.box(x,y,.548,w+.1,d+.09,.111,'tile2')
 M.box(x,y,.609,w-.46,d-.46,.08,'bark')
 M.box(x,y,.771,w-.75,d-.71,.37,'hedge')
 if not flowers:return
 n=round(w/.641)
 for i in range(n):
  u=x+(.5+i-n*.5)*w/n
  # mini masses catch raking sun along the two longitudinal edges.
  clump(M,(u,y-d/2+.69,1.03),(.49,.69,rnd(.32,.62)),lambda a:choice(['叶0','香樟1','朴树2']),rnd,5,3)
  clump(M,(u,y+d/2-.78,1.03),(.52,.66,rnd(.39,.56)),lambda a:choice(['朴树2','香樟1','香樟2']),rnd,5,3)
  for j in range(5):
   v=y-d*.5+rnd(.26,.76)
   clump(M,(u+rnd(-.36,.36),v,rnd(1.03,1.57)),(.117,.123,.163),lambda t:color,rnd,4,2)
def lake_steps(c):
 M=Mesh('03 / 月牙湾 · 亲水台阶',c)
 # Follow the concave stretch of the shore rather than replacing it by a circle.
 p=next(p for p in plan['banks'] if -155>min(x[1]for x in p)>-192)
 q=[Vector(i) for i in p if -33<i[0]<28 and -165<i[1]<-145]
 q=sorted(q,key=lambda t:t.x)
 def step(a,s):return a+(a-Vector((-2.8,-132))).normalized()*s
 for i in range(5):
  t=.58*i-.17
  for u,v in zip(q,q[1:]):
   M.poly([tuple(step(pt,r)) for pt,r in ((u,t),(v,t),(v,t+.61),(u,t+.61))],-.91,1.145-i*.164,'concrete','tile2')
 for i in [-1,1]:
  for k in range(3):
   M.box(-2.7+i*24.76,-149.18-k*.89,.31-.101*k,4.26,1.35,1.34,'concrete')
   M.box(-2.7+i*24.76,-149.18-k*.89,1.02-.101*k,4.38,1.39,.15,'light')
  for x in [24,37,58,70,104,137,172]:pole(M,-2.7+i*x,-141.4,4.42)
 M.finish()
def bicycle(M,x,y,a,color):
 def p(u,v,z):
  X,Y=xy((u,v),a);return x+X,y+Y,z+.195
 def bar(r,s,m='frame',w=.021):M.rod(p(*r),p(*s),w,m,5)
 for j in [-1,1]:
  def at(t):return (.52*j+.328*cos(t),0,.332+.328*sin(t))
  for k in range(15):
   pt=at(k*tau/15);bar(pt,at((k+1)*tau/15),'coal',.022)
   if k%3==0:bar(pt,(.52*j,0,.332),'silver',.009)
 for u,v in [((-.52,0,.332),(-.12,0,.86)),((-.52,0,.332),(0,0,.31)),((0,0,.31),(.31,0,.756)),((.31,0,.756),(-.12,0,.86)),((-.12,0,.91),(0,0,.31)),((.52,0,.332),(.241,0,1.024))]:
  bar(u,v,color,.027)
 bar((.241,-.255,1.024),(.241,.255,1.024),'frame',.033)
 bar((-.052,0,.95),(-.24,0,.95),'coal',.051)
 bar((0,0,.29),(.079,-.2,.033),'frame',.018)
def gardens(root):
 c=col('07  ·  广场景观与街具',root)
 M=Mesh('02 / 广场两翼 · 季相花境',c)
 for s in (-1,1):
  for y in [-65,-84,-103,-113]:
   bed(M,101*s,y,30.82,4.37,True,'flame' if y==-84 else 'petal')
  for x in [86,114,139,171]:
   pole(M,s*x,-140.57,4.7)
   bed(M,s*x,-135,21.3,5.33,False)
 M.finish()
 M=Mesh('04 / 阅读长椅与庭院灯',c)
 for s in [-1,1]:
  for x in [83.5,121]:
   for y in [-61,-81,-101,-116]:
    pole(M,-2+x*s,y)
   for y in [-73,-89]:bench(M,-2+(x+5.1)*s,y,pi if y==-73 else 0)
  for i in range(11):pole(M,-3+15.4*s,-406-i*28,5.76)
  for i in range(5):pole(M,-2+14.8*s,137+27*i,4.97)
  for j in range(6):
   x=700+s*(23+j*15)
   for y in [-76.3,-191.1]:pole(M,x,y,5.68)
  for i in range(4):bench(M,-1.9+s*15.33,292+10.91*i,s*pi/2)
  for i in range(5):bench(M,700+s*(21+i*16),-187.3,0)
 for x in range(-451,-271,26):pole(M,x,-112)
 for x in range(596,705,21):
  pole(M,x,-14.49,4.8)
  bench(M,x+4.47,-11.1)
 for x in range(741,870,21):pole(M,x,-28.9,4.61)
 M.finish()
 M=Mesh('05 / 自行车与停放架',c)
 for x,y in [(-79,-70.15),(79,-70.15),(126,-117),(-315,-103),(608,9.8),(761,-20.96),(784,-20.96),(570,-101.55)]:
  for j in range(9):
   X=x+(j-4)*.75
   M.box(X,y+.61,.49,.046,.73,.51,'frame')
   if rng.random()>.14:bicycle(M,X,y,rnd(1.1,1.6),choice(['ochre','teal','blue','silver','pink']))
 M.finish()
 M=Mesh('06 / 教研与运动组团 · 绿岛和矮篱',c)
 for x,y in [(600,-9),(684,-12),(791,-74),(790,-190),(609,-190),(609,-74),(-362,-104),(-303,-104),(-422,-104)]:
  bed(M,x,y,21.34,3.7,True,'petal' if x<0 else 'flame')
 for s in [-1,1]:

  for j in range(4):
   xx=-2+s*24;yy=152+j*26
   bed(M,xx,yy,11.42,10.42)
  for j in range(3):
   x=804+j*10;y=-133+s*27
   bed(M,x,y,7.06,4.45,True,'rust')
 for i in range(7):
  for y in (-191.18,-75.89):
   x=700+26.3*(i-3)
   bed(M,x,y,15.11,3.25)
 M.finish()
 log('gardens and street furniture built')
