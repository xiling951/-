from landmarks import *

def arena(root):
 b=catalog[630686644];c=group_for(b,root);base=(700,-133,0)
 M=Mesh('01 / 主馆 · 台基、环廊与玻璃筒体',c,base)
 M.cyl(0,0,.1,47.6,6.35,'night',108)
 M.cyl(0,0,6.15,50.6,.78,'concrete',108)
 M.cyl(0,0,6.91,50.42,.36,'light',108)
 M.cyl(0,0,7.11,42.15,7.74,'night',108)
 for j in range(108):
  a=tau*j/108;u=cos(a);v=sin(a)
  M.box(47.64*u,47.64*v,3.45,.15,.16,5.57,'al',a)
  if j%3==0:M.box(46*u,46*v,10.77,1.21,2.48,7.14,'stone',a)
  M.box(42.29*u,42.29*v,10.72,.29,.19,7.25,'al',a)
  M.rod((50*u,50*v,7.2),(50*u,50*v,8.41),.055,'silver',6)
  for z in (7.62,8.2,8.39):
   M.rod((50*u,50*v,z),(50*cos(a+tau/108),50*sin(a+tau/108),z),.05,'silver',6)
 M.finish(props=info(b))
 M=Mesh('02 / 银色分瓣幕墙 · 金属肋带',c,base)
 # Recessed glass cylinder behind the rhythm of tapering aluminium petals.
 M.cyl(0,0,12.08,45.3,15.47,'night',144,50.31)
 M.cyl(0,0,27.43,50.31,1.09,'frame',144,47.58)
 M.cyl(0,0,28.45,47.58,1.33,'al',144,18.31)
 M.cyl(0,0,29.75,18.27,.32,'silver',108,18)
 M.cyl(0,0,30.07,17.53,.47,'blue',72,14.67)
 M.cyl(0,0,30.54,14.66,.28,'al',72,14.45)
 def section(a,offset=0.):
  return [((r+offset)*cos(a),(r+offset)*sin(a),z) for r,z in ((44.1,11.84),(46.13,12.26),(47.24,13.04),(51.9,25.64),(51.93,26.47),(51.43,27.9),(50.29,28.62),(48.41,29.12),(45.18,29.15))]
 for j in range(24):
  a=j*tau/24
  for k in range(8):
   a0=a+(k+.35)*tau/192;a1=a+(k+1.289)*tau/192
   # The order of the two profiles gives an outward normal.
   M.loft(section(a1),section(a0),'silver' if k%3 else 'al',False,False)
   if k in [0,7]:
    aa=a0 if k==0 else a1
    M.loft(section(aa,-.82),section(aa),'frame',False,False)
   for dr in [0,.46]:
    aa=a0+dr*tau/192
    M.rod((47.27*cos(aa),47.27*sin(aa),13.05),(51.95*cos(aa),51.95*sin(aa),25.74),.052,'al',5)
  if j%2==0:
   M.rod((18*cos(a),18*sin(a),30.07),(45.32*cos(a),45.32*sin(a),29.23),.095,'silver',6)
 for i in range(16):
  x=-12.58+i*1.68
  M.rod((x,-9.31,30.84),(x,9.31,30.84),.084,'silver',6)
 M.finish()
 M=Mesh('03 / 四座副馆 · 采光条与连桥',c,base)
 for sy in [-1,1]:
  for sx in [-1,1]:
   x=sx*49.6;y=sy*59.23
   M.box(x,y,5.51,76.4,23.92,10.52,'stone')
   M.box(x,y,10.96,78,25.18,.6,'light')
   M.box(x,y,11.35,74.98,23.1,.28,'grove')
   M.box(x,y,11.49,73.98,22.45,.18,'lawn')
   for k in (-1,1):M.box(x+36.19*k,y,11.74,.25,22.45,.56,'concrete')
   for j in range(14):
    xx=sx*(14.76+j*5.34)
    for k in [-1,1]:
     M.box(xx,y+12.04*k,5.78,3.42,.22,7.4,'blue')
     M.box(xx,y+12.25*k,6.61,3.44,.24,.12,'al')
     M.box(xx-1.8,y+12.14*k,5.78,.48,.46,7.54,'snow')
    for z in [-1,1]:
     M.box(xx,y+z*10.7,11.78,5.17,.76,.44,'hedge')
     if j in [3,9]:M.box(xx,y+z*6.05,11.66,2.48,6.16,.35,'roof')
   for j in range(4):M.box(sx*87.92,y-8.12+5.4*j,5.2,.33,3.29,8.34,'night')
   M.box(x*1.35,sy*42.3,4.13,9.8,10.2,7.8,'blue')
   M.box(x*1.35,sy*42.3,8.21,10.85,10.94,.54,'snow')
 for side in [1,-1]:
  B=Mesh('东阶 · 环廊入口' if side==1 else '西阶 · 环廊入口',c,base,side*pi*.5)
  B.box(0,-52.5,3.48,39.8,16.17,6.86,'concrete')
  B.box(0,-52.67,7.02,40.55,16.58,.48,'tile')
  stairs(B,0,-60.93,31,17.49,7,39,.256)
  for k in [-1,1]:
   for a in [5,9,13,17]:
    B.box(k*a,-47,8.83,1.37,1.59,4.5,'snow')
   B.box(20.6*k,-59.42,3.18,1.25,21.3,5.8,'hedge')
  B.finish()
 M.finish()
 log('arena built')
def swim(root):
 b=catalog[851764288];c=group_for(b,root)
 M=Mesh('01 / 游泳馆 · 七跨交叉拱壳',c,(805,4,0))
 # Intersections of one long vault and seven transverse vaults, built on the exact
 # normalized diagonals of each bay. Edges and glazing are separate from the shell.
 half=7.65;span=21.5;base=2.09;rise=14.47;nx=24
 M.box(0,0,.35,128,54,.24,'tile')
 M.box(0,0,1.12,half*14+.08,span*2+.08,1.84,'concrete')
 t=[-cos(pi*k/nx) for k in range(nx+1)]
 def ht(x):return base+rise*sqrt(max(0,1-x*x))
 def glazing(path,reverse):
  for p,q in zip(path,path[1:]):
   a=[(p[0],p[1],1.98),(q[0],q[1],1.98),q,p]
   M.patch(a[::-1] if reverse else a,'blue')
   M.rod(p,q,.23,'silver',8)
  x,y,_=path[0];X,Y,_=path[-1];w=dist((x,y),(X,Y));n=round(w/1.8)
  for j in range(1,n):
   u=j/n
   M.rod((x+(X-x)*u,y+(Y-y)*u,1.94),(x+(X-x)*u,y+(Y-y)*u,ht(2*u-1)),.081,'silver',6)
  for z in (5.25,8.43,11.62,14.81):
   r=sqrt(1-((z-base)/rise)**2)*.5
   M.rod((x+(X-x)*(.5-r),y+(Y-y)*(.5-r),z),(x+(X-x)*(.5+r),y+(Y-y)*(.5+r),z),.068,'silver',6)
 for i in range(7):
  xx=(i-3)*half*2
  def point(u,v):return (xx+half*u,span*v,ht(min(abs(u),abs(v))))
  for j in range(nx):
   p=[point(u,t[j])for u in t];q=[point(u,t[j+1])for u in t]
   for k in range(nx):
    a0,a1,b0,b1=p[k],p[k+1],q[k],q[k+1]
    if (k+j)==nx-1:
     M.patch([a0,a1,b0],'shell');M.patch([a1,b1,b0],'shell')
    else:
     M.patch([a0,a1,b1],'shell');M.patch([a0,b1,b0],'shell')
  for s in [-1,1]:
   glazing([point(u,s)for u in t],s==1)
   for a,b1 in zip(t,t[1:]):
    tip=lambda tt:(xx+half*tt,span*tt*s,ht(tt)+.159)
    M.rod(tip(a),tip(b1),.169,'light',8,soft=True)
   M.box(xx-half,span*s,1.25,.66,.6,2.5,'snow')
   M.box(xx+half,span*s,1.25,.66,.6,2.5,'snow')
   if i==(0 if s<0 else 6):glazing([point(s,v)for v in t],s<0)
 for x in [-1,1]:
  for u in [-1,1]:
   M.box(x*7*half,u*6.1,3.7,.31,10.38,3.3,'cyan')
 M.finish(props=info(b))
 M=Mesh('02 / 泳馆 · 门廊及铺地',c)
 stairs(M,805,-17.5,13.8,3.18,1.55,9,.47)
 M.box(805,-18.68,5.68,14.19,2.9,.25,'silver')
 M.finish()

def tracks(c):
 M=Mesh('01 / 三处田径场 · 分道和标线',c)
 def capsule(x,y,a,r,straight,n=26):
  p=[]
  for k in (1,-1):
   for j in range(n+1):
    phi=j*pi/n+(0 if k==1 else pi)
    u,v=xy((r*cos(phi),r*sin(phi)+k*straight/2),a);p.append((x+u,y+v))
  return p
 for i,role,x,y,w,d,a in plan['sports']:
  if role!='track':continue
  L=83.7
  M.poly(capsule(x,y,a,44.26,L),.032,.14,'tile')
  M.poly(capsule(x,y,a,42.72,L),.176,.068,'rubber')
  M.poly(capsule(x,y,a,32.6,L),.246,.027,'pitch')
  for j in range(9):
   R=32.62+j*1.22
   p=capsule(x,y,a,R+.076,L);q=capsule(x,y,a,R-.076,L)
   M.loft([(u,v,.287)for u,v in p],[(u,v,.287)for u,v in q],'line')
  def rect(u,v,z,W,D,m='line'):
   X,Y=xy((u,v),a);M.box(x+X,y+Y,z,W,D,.016,m,a)
  for j in range(6):rect(0,-45.9+j*17.6,.29,62.7,8.8,'pitch2')
  for q in [-1,1]:
   rect(q*30,0,.312,.19,103)
   rect(0,q*51.5,.314,60,.2)
   rect(0,q*35,.314,38.5,.185)
   for k in (-1,1):rect(19.25*k,q*43.3,.315,.164,16.6)
   rect(0,q*51.85,2.39,7.57,.22)
   for g in (-1,1):
    u,v=xy((3.79*g,q*51.85),a);M.cyl(x+u,y+v,.25,.095,2.15,'line',6)
  rect(0,0,.32,60,.16)
  # Offset the staggered starts, orient the goals, netting and goal areas to the field.
  for j in range(8):
   rect(33.23+j*1.22,-33.72+j*3.84,.287,1.16,.157)
  for s in [-1,1]:
   for side in [-1,1]:
    rect(side*9.16,s*48.82,.337,.16,5.52)
    rect(side*3.79,s*52.68,.34,.114,1.73)
   rect(0,s*46.07,.333,18.48,.17)
   rect(0,s*40.17,.338,.27,.27)
   def p(u,v,z):
    X,Y=xy((u,v*s),a);return x+X,y+Y,z
   for j in range(32):
    u=(j-15.5)*.24
    M.rod(p(u,51.85,2.38),p(u,53.51,.321),.014,'line',4)
   for j in range(1,11):rect(0,s*(51.85+.15*j),2.38-.187*j,7.51,.022)
   for j in range(6):
    X,Y=xy((s*44.785,(j-2.5)*25.63),a)
    M.cyl(x+X,y+Y,.164,.115,11.82,'silver',7,.081)
    M.box(x+X,y+Y,12.24,.36,2.37,.93,'frame',a)
    for k in range(4):
     u,v=xy((-s*.19,.577*(k-1.5)),a);M.box(x+X+u,y+Y+v,12.24,.069,.52,.72,'light',a)
  M.ring(x,y,.318,9.12,.18,'line',54)
 M.finish()
 M=Mesh('02 / 篮球、网球、排球场地',c)
 def court(x,y,w,h,a,mode):
  def rect(u,v,W,H,z,m='line'):
   X,Y=xy((u,v),a);M.box(x+X,y+Y,z,W,H,.024,m,a)
  rect(0,0,w-.19,h-.19,.12,'court' if mode in ['basketball','tennis'] else 'clay')
  W,H=w*.795,h*.845
  if mode=='tennis':
   W,H=min(10.97,w*.79),min(23.77,h*.85)
   rect(0,0,W,H,.145,'seat')
  if mode in ['volleyball','multi','beachvolleyball']:
   W,H=min(9.38,w*.74),min(18.5,h*.82)
   rect(0,0,W,H,.14,'rubber' if mode=='multi' else 'clay')
  for k in [-1,1]:
   rect(k*W*.5,0,.16,H,.185);rect(0,k*H*.5,W,.165,.186)
   if mode=='tennis':
    rect(k*W*.371,0,.127,H,.189);rect(0,k*H*.267,W*.75,.147,.183)
   if mode in ('multi','volleyball'):rect(0,k*3,W,.124,.188)
   if mode=='basketball':
    rect(0,k*(H*.5-2.67),4.72,5.24,.156,'clay')
    X,Y=xy((0,k*(H*.5-5.31)),a)
    M.ring(x+X,y+Y,.181,1.75,.124,'line',22)
    X,Y=xy((0,k*(H*.5+.61)),a)
    M.cyl(x+X,y+Y,.1,.078,3.43,'frame',6)
    M.box(x+X,y+Y,3.39,1.92,.188,1.19,'light',a)
    R,T=xy((0,k*(H*.5+.22)),a)
    M.ring(x+R,y+T,3.05,.257,.052,'red',16)
    for j in range(8):
     t=j*tau/8
     M.rod((x+R+.237*cos(t),y+T+.237*sin(t),3.05),(x+R+.151*cos(t+.45),y+T+.151*sin(t+.45),2.71),.009,'line',3)
    for j in [-.271,.271]:rect(j,k*(H*.5+.501),.032,.024,3.263,'red')
    rect(0,k*(H*.5+.504),.619,.017,3.42,'red')
    r,v=xy((0,k*(H*.5-1.16)),a);M.ring(x+r,y+v,.196,min(W*.467,6.64),.09,'line',28,a+(-pi if k==1 else 0),pi)
   else:
    X,Y=xy((k*W*.5,0),a)
    M.cyl(x+X,y+Y,.153,.061,1.61,'silver',6)
  rect(0,0,W,.13,.167)
  if mode=='basketball':M.ring(x,y,.181,1.92,.133,'line',24)
  else:
   for j in range(6):rect(0,0,W,.021,.46+j*.203,'frame')
   for j in range(1,round(W/.33)):
    u,v=xy((W*(j/round(W/.33)-.5),0),a);M.cyl(x+u,y+v,.37,.011,1.33,'frame',4)
   rect(0,0,W,.11,1.74)
   if mode=='tennis':rect(0,0,.14,H*.53,.182)
 for i,role,x,y,w,h,a in plan['sports']:
  if role=='track':continue
  if role=='stands':
   for j in range(14):
    u,v=xy((j*1.21-8,0),a);M.box(x+u,y+v,.312+(14-j)*.245,1.23,h-.4,.49*(14-j),'seat' if j%4 else 'concrete',a)
   for q in range(14):
    for j in range(17):
     u,v=xy((q*1.21-8.37,(j-8)*7.61),a)
     M.box(x+u,y+v,.576+(14-q)*.49,.18,6.76,.467,'silver' if (j//3+q//4)%4==0 else 'blue',a)
   for j in range(12):
    u,v=xy((-8,j*11.5-63),a);M.cyl(x+u,y+v,.2,.35,11.5,'silver',8)
   M.box(x,y,11.73,24,139,.84,'light',a,.023)
   continue
  nx,ny=max(1,round(w/19)),max(1,round(h/33))
  for j in range(nx):
   for k in range(ny):
    u,v=xy((w*((j+.5)/nx-.5),h*((k+.5)/ny-.5)),a)
    court(x+u,y+v,w/nx,h/ny,a,role)
 M.finish()
