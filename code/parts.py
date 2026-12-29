from craft import *
def rect(x,y,w,d,a=0):
 return [(x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a)) for u,v in [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]]
def around(p):
 return zip(p,p[1:]+p[:1])
def outer(points):
 # Oriented bounding quadrilateral for a simple dormitory or hall.
 best=None
 for p,q in around(points):
  a=atan2(q[1]-p[1],q[0]-p[0])
  u,v=zip(*[xy(pt,-a)for pt in points]);w=max(u)-min(u);d=max(v)-min(v)
  if best is None or w*d<best[0]-.001:
   x,y=xy(((max(u)+min(u))*.5,(max(v)+min(v))*.5),a)
   if d>w:w,d=d,w;a+=pi/2
   best=(w*d,x,y,w,d,(a+pi/2)%pi-pi/2)
 return best[1:]
def room(M,x,y,w,d,z0,h,material='stone',style='campus',n=4,roof=True,angle=0):
 p=rect(x,y,w,d,angle);block(M,p,z0,h,n,material,style,roof)
def block(M,p,z,h,n,material='stone',style='campus',roof=True):
 if signed(p)<0:p=p[::-1]
 eave=z+h;level=h/n
 modern=style in ('fins','cool','green','checked','boxgrid','loggias','ribbon')
 base=style in ('dorm','campus','jizhong','teaching','simple')
 old=style in ('jizhong','teaching','campus')
 # spandrels, recessed glazed ground storey, and a shadow gap below the eaves
 if (old or style=='dorm') and n>2:
  M.poly(p,z,level-.05,'concrete2')
  M.poly(p,z+level-.05,h-level+.05,material,'roof')
 else:M.poly(p,z,h,material,'roof' if roof else material)
 for edge,(a,b) in enumerate(around(p)):
  L=dist(a,b)
  if L<.12:continue
  A=atan2(b[1]-a[1],b[0]-a[0]);ex=cos(A);ey=sin(A)
  def wall(u,f,w,d,g,ma,t):
   M.box(a[0]+u*ex+ey*t,a[1]+u*ey-ex*t,f+g/2,w,d,g,ma,A)
  def surface(u,f,w,g,ma,t=.041):
   panel(M,a[0]+u*ex,a[1]+u*ey,f,w,g,A,ma,t)
  def line(t,x,w,m,offset=.075):
   wall(L*.5,t,L+.21,x,w,m,offset)
  if roof:
   line(eave-.25,.61,.42,'light' if not modern else 'silver')
   if not modern and style!='link':line(eave-.56,.72,.18,'coal')
   if modern:line(eave+.08,.32,.57,'al')
  if L<1.8:continue
  if style=='link':
   if L<5.3:continue
   line(eave-.49,.45,.21,'concrete')
   for j in range(n):
    surface(L*.5,z+level*j+.72,L-.31,level-.93,'blue')
   for j in range(1,round(L/2)):wall(L*j/round(L/2),z,.108,.23,h,'silver',.056)
   continue
  if modern:
   modulation={'fins':2.14,'cool':2.42,'green':1.92,'checked':1.66,'boxgrid':3.25,'loggias':3.45,'ribbon':1.92}[style]
   count=max(1,round(L/modulation));size=L/count
   # One layer of continuous glazing plus non-coplanar opening panels.
   surface(L*.5,z+.12,L-.10,h-.24,'night',.035)
   for j in range(n):
    f=z+j*level
    if style in ('ribbon','cool','fins'):
     line(f+.07,.55,.44 if style!='ribbon' else .78,'silver' if style!='ribbon' else 'snow',.166)
    if style in ('loggias','boxgrid'):
     line(f+.09,1.17,.40,'snow',.47)
     line(f+1.02,.13,.092,'frame',.853)
     surface(L*.5,f+.42,L-.02,.57,'cyan' if style=='boxgrid' else 'concrete',.84)
    if style in ('green','checked'):
     surface(L*.5,f+.06,L-.1,.34,'al',.095)
    for k in range(count):
     u=size*(k+.5)
     shift={'fins':.67,'loggias':.42,'ribbon':.84,'cool':.51}.get(style,.39)
     g=level-shift-.16
     shade=choice(('blue','cyan','blue','night','blue'))
     if style=='green' and (k+3*(j//2))%6==0:shade='teal' if j%3 else 'lime'
     if style=='checked' and (k+3*j)%5 in (0,3):shade='lime' if k%3 else 'teal'
     if style=='loggias':shade=choice(('night','blue','blue','blind'))
     surface(u,f+shift,size-.146,g,shade,.07)
     if style=='fins' or (style=='cool' and j%2==0):
      surface(u,f+.68,size-.09,.68,'concrete2' if style=='fins' else 'blue',.091)
     if style=='boxgrid' and k%2==1:
      surface(u+size*.28,f+shift,.35,g,'light',.125)
   for k in range(count+1):
    if style in ('green','checked') and k%3:continue
    wid,dep={'fins':(.48,.68),'cool':(.25,.81),'loggias':(.25,1.27),'boxgrid':(.42,1.45),'ribbon':(.108,.27)}.get(style,(.088,.32))
    wall(size*k,z,wid,dep,h,'silver' if style not in ('loggias','boxgrid') else 'snow',dep*.46)
   if style in ('cool','fins','ribbon'):
    for k in [0,L]:wall(k,z,.67,.67,h+.18,'light',.36)
   continue
  if style=='dorm' or old:line(z+level-.19,.41,.35,'concrete',.068)
  gap=1.78 if old and L>16 else min(.75,L*.134)
  mult={'dorm':3.7,'campus':4.22,'teaching':4.25,'jizhong':4.92,'lab':3.26,'simple':3.86}.get(style,3.7)
  count=max(1,round((L-2*gap)/mult));step=(L-2*gap)/count
  if style=='dorm' and L<18.6:count=1;step=min(2.97,L*.5);gap=(L-step)/2
  if style=='teaching' and L<14.3 and L>6.8:
   for i in range(4):
    for j in range(3):surface(L/2+(j-1)*1.22,z+(i+1.37)*level,.73,.82,'night')
   continue
  if old and n>2:
   line(eave-level-.33,.38,.25,'light')
   surface(L/2,eave-level+.08,L-.07,level-.36,'concrete2')
  for k in range(count):
   u=gap+step*(k+.5)
   if old and L>11:
    wall(u-step*.5,z+.18,min(.78,.19*step),.55,h-level-.31,material,.21)
    if k==count-1:wall(u+step*.5,z+.18,min(.78,.19*step),.55,h-level-.31,material,.21)
   if style=='teaching' and L>19:
    wall(u-step*.435,z+level,step*.035,.373,h-level*2.06,'light',.21)
    if k==0:
     line(eave-level-.01,.897,.23,'concrete',.271)
     line(eave-.46,.94,.163,'stone',.224)
     for j in range(1,n-1):
      for uo in (.66,L-.66):
       for o in (-.246,.246):
        for vj in (1.04,1.68,2.32):surface(uo+o,z+j*level+vj,.243,.396,'concrete2',.091)
   if style=='dorm' and L>22 and k%3==0:
    wall(u-step*.5,z+level,.29,.47,h-level,material,.044)
   for j in range(n):
    f=z+level*j
    is_top=(old and j==n-1)
    w=min(3.26,step*(.76 if is_top else .58 if style=='dorm' else .68))
    hh=level*(.73 if is_top else .62 if style=='dorm' else .64)
    sill=f+(.75 if style=='dorm' else .87)
    if j==0 and abs(k-(count//2))<=.4 and L>18:
     w=min(3.88,step*.84);hh=level-.57;sill=f+.14
     wall(u,f+level-.53,w+.82,1.51,.22,'light',.69)
     if style in ('dorm','teaching','campus','jizhong'):
      for sig in (-1,1):
       wall(u+sig*(w*.5+.167),.15,.246,.71,level-.24,'concrete',.344)
      wall(u,.145,w+.91,1.86,.19,'tile2',.86)
      if style=='teaching':
       for t in range(5):wall(u+(t-2)*.69,.343,.044,.11,level-.66,'silver',.215)
    surface(u,sill,w,hh,'frame',.091)
    glass=pane()
    if style=='dorm' or style=='simple' or L<9:
     surface(u,sill+.105,w-.14,hh-.21,glass,.122)
     if style=='dorm':
      surface(u,sill+.068,.072,hh-.147,'frame',.143)
      surface(u,sill+hh*.721,w,.063,'frame',.143)
      if L>24 and j>0:
       surface(u,sill-.044,w+.13,.096,'light',.149)
       if k%4==1:
        wall(u,sill-.223,w+.31,.679,.151,'concrete',.326)
        wall(u,sill+.588,w+.26,.071,.059,'silver',.634)
        for t in [-.49,-.17,.17,.49]:surface(u+t*w,sill-.15,.046,.76,'frame',.655)
     if k%3==0 and L>24 and j>0 and style=='dorm':
      wall(u+step*.355,sill-.03,.76,.68,.56,'light',.331)
      surface(u+step*.355,sill+.046,.575,.389,'concrete2',.718)
      for delta in [.143,.244,.345]:surface(u+step*.355,sill+delta,.571,.023,'light',.723)
    else:
     for s in (-1,1):surface(u+s*w*.25,sill+.093,w*.5-.136,hh-.186,glass,.124)
     if old and L>15:
      surface(u,sill+.743*hh,w,.094,'frame',.157)
      wall(u,sill-.08,w+.22,.42,.14,'concrete',.17)
def lantern(M,x,y,datum,w=9.5,d=9,high=4.0,angled=0):
 def box(u,v,z,l,b,h,m):
  X,Y=xy((u,v),angled);M.box(x+X,y+Y,z,l,b,h,m,angled)
 box(0,0,datum-.65,w,d,1.46,'stone')
 box(0,0,datum+.18,w+.57,d+.57,.29,'light')
 box(0,0,datum+high*.5,w-1.24,d-1.24,high,'blue')
 for s in (-1,1):
  for t in (-1,1):box((w/2-.57)*s,(d/2-.57)*t,datum+high*.5,1.07,1.07,high,'concrete')
  for j in range(4):box((j-1.5)*(w-2.33)/4,(d/2-.52)*s,datum+high*.5,.11,.22,high,'frame')
 box(0,0,datum+high-.16,w+1.05,d+1.05,.35,'coal')
 M.hip(x,y,datum+high+.24,w+1.45,d+1.45,1.72,'slate',angled)
def equipment(M,x,y,z,angle=0,w=4.42):
 M.box(x,y,z+.86,w,2.83,1.72,'al',angle)
 M.box(x,y,z+1.77,w+.17,2.95,.11,'silver',angle)
 for u in (-.234*w,.234*w):
  U,V=xy((u,0),angle);M.cyl(x+U,y+V,z+1.81,.82,.19,'frame',10)
  M.cyl(x+U,y+V,z+2,.64,.07,'concrete',10)
