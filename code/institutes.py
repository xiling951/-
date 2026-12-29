"""Photographic massing for the larger SEU teaching and laboratory complexes."""
from parts import *
from landmarks import stairs,pot
def jizhong(root):
 b=catalog[300030325];c=group_for(b,root)
 # The plan is a court with a low two-sided raised walkway to the west range.
 M=Mesh('01 / 纪忠楼 · 主楼',c,(-333,-63,0))
 for x,y,w,d,i in [(0,-19.8,84.49,17.58,0),(0,19.76,83.68,16.71,1),(-33.59,.05,15.3,22.3,2),(33.69,.15,16.91,22.68,3),(51.48,-1.38,19.34,23.12,4)]:
  h=22.28 if i<4 else 18.64
  room(M,x,y,w,d,.15,h,'stone','jizhong',5 if i<4 else 4)
  M.hip(x,y,h+.68,w+1.79,d+1.93,2.26 if i<2 else 1.64,'slate')
 M.finish(props=info(b))
 M=Mesh('02 / 纪忠楼 · 竖向采光厅与雨棚',c,(-333,-63,0))
 for s in [-1,1]:
  M.box(s*4.59,-29.11,12.42,1.95,2.27,24.72,'stone')
  M.box(s*4.59,-29.4,1.63,2.24,2.32,3.13,'concrete2')
  M.box(s*4.62,-30.41,3.7,.45,.57,.84,'lamp')
 M.box(0,-29.2,12.04,8.07,2.47,23.56,'night')
 for j in range(16):
  M.box(0,-30.41,1.08+1.4*j,7.21,.39,1.31,pane())
  M.box(0,-30.68,1.76+1.4*j,7.57,.09,.113,'silver')
 for k in [-1,0,1]:M.box(k*2.09,-30.68,12.61,.087,.19,20.06,'silver')
 M.box(0,-28.79,24.65,13.68,6.48,.78,'light')
 M.hip(0,-28.78,25.11,13.91,6.72,1.79)
 M.box(0,-31.85,4.87,15.14,6.44,.36,'al')
 for i in range(-4,5):M.box(i*1.67,-31.76,4.51,.13,6.45,.47,'frame')
 M.box(-39.69,-29.36,11.46,5.47,1.57,21.85,'stone')
 M.box(-36.01,-29.08,11.79,2.18,1.44,19.88,'blue')
 for j in range(3):M.box(-39.64,-30.19,17.67-j*2.48,1.75,.24,1.75,'bronze')
 M.box(0,-32.13,.62,16.2,4.25,1.04,'tile')
 stairs(M,0,-34.2,15,2.16,.92,5,.22)
 M.finish()
 label(c,'竖额 · 纪忠楼','纪忠楼',-372.64,-93.43,15.17,1.21,6.21,'brass',vertical=True)
 M=Mesh('03 / 西配楼 · 架空连桥',c,(-411,-49,0))
 for x,y,w,d in [(0,9.84,30.41,46.64),(-15.17,-24.78,60.8,21.51)]:
  room(M,x,y,w,d,.19,19.05,'stone','campus',4)
  M.hip(x,y,19.84,w+1.61,d+1.61,2.1)
 room(M,26.18,-21.38,22.32,4.22,4.6,9.02,'snow','ribbon',2)
 for s in (-1,1):M.cyl(26+s*8,-21.31,.11,.44,4.56,'concrete',12)
 M.finish()
def tower_top(M,x,y,z,w,d,tint='al'):
 M.box(x,y,z+.21,w,d,.42,'roof')
 for sign in (-1,1):
  M.box(x+sign*(w/2-.17),y,z+1.13,.37,d,2.47,tint)
  M.box(x,y+sign*(d/2-.17),z+1.13,w,.37,2.47,tint)
 for j in (-1,0,1):equipment(M,x+w*.27*j,y,z+.42)
def social(root):
 b=catalog[1056927538];c=group_for(b,root)
 # Central wing, full-height upper block and the hollow weather screen, whose cap is 87 m.
 M=Mesh('01 / 人文社科综合楼 · 18 层主塔',c,(-249.5,317,0))
 room(M,0,0,44.1,30.14,.24,80.86,'snow','cool',18)
 M.box(0,0,81.18,44.22,30.33,.37,'roof')
 M.box(0,0,83.77,38,19.8,4.93,'concrete2')
 for sign in [-1,1]:
  for k in range(33):
   M.box(k*1.226-19.62,sign*10.13,84.16,.29,1.07,5.68,'pink')
  for k in range(17):
   M.box(sign*19.68,k*1.226-9.81,84.16,1.03,.29,5.68,'pink')
 for i in [-1,0,1]:equipment(M,i*10,0,84.38)
 M.finish(props=info(b))
 M=Mesh('02 / 红陶基座 · 临水悬挑',c,(-232,295,0))
 M.cyl(5.21,-15.77,.18,18.88,14.2,'night',64)
 for j in range(84):
  a=j*tau/84
  M.box(5.21+19.05*cos(a),-15.77+19.05*sin(a),7.34,.73,.17,14.12,'pink',a)
 room(M,-38,-2,18.87,37.33,0,13.91,'concrete','ribbon',3,False,-.34)
 room(M,-47,26,53.04,22,.25,11.18,'night','ribbon',2)
 room(M,-43,26,57.15,24.26,11.69,17.38,'stone','cool',4)
 room(M,-53,26,46.31,20.54,29.49,12.84,'snow','cool',3)
 M.box(-38,-2,13.98,20.07,38.74,.57,'pink',-.34)
 M.finish()
 M=Mesh('03 / 湖岸翼楼 · 四段退台',c,(-195,297,0))
 room(M,0,0,49.89,69.86,.17,13.82,'brick','ribbon',3)
 room(M,-19.17,-21.28,86.26,26.26,14.46,13.13,'light','cool',3)
 room(M,-2.85,13.71,55.95,42.89,14.64,13.18,'light','cool',3)
 # Heights taper from north-east to south-west.
 for j,(x,y,w,d,z,h,n) in enumerate([
   (-2.84,2.44,56.11,65.41,28.5,13,3),(-3.17,8.68,55.56,52.76,42.13,13,3),
   (-3.42,14.11,55.14,40.88,55.82,13.26,3),(-.9,22.39,48.82,23.62,69.68,8.1,2)]):
  room(M,x,y,w,d,z,h,'snow','cool',n)
  for k in range(10):
   M.box(x+(k-4.5)*4.63,y-d*.5+1.89,z+h+.51,3.33,.73,.57,'hedge')
  if j==3:tower_top(M,x,y,z+h,32,14)
 M.finish()
def energy(root):
 b=catalog[1056927534];c=group_for(b,root)
 for k,(x,y,w,d,n,h) in enumerate([(-478,-331,31.47,88.78,14,58.8),(-422,-296,29.12,61.31,11,46.8)]):
  M=Mesh(('01 / 能环科研楼 · 西翼','02 / 能环科研楼 · 东翼')[k],c,(x,y,0))
  room(M,0,0,w,d,.23,h,'silver','checked',n)
  for s in [-1,1]:
   M.box(0,s*(d/2+.48),h*.5,w+.74,1.03,h,'al')
   M.box(1.8,s*(d/2+.99),h*.5,10.74,.4,h-2.36,'blue')
   for j in range(n):
    M.box(1.8,s*(d/2+1.27),j*h/n+.81,10.69,.18,.52,'frame')
  tower_top(M,0,3.7,h+.23,w*.68,d*.65)
  M.finish(props=info(b) if not k else {})
 M=Mesh('03 / 能环楼 · 红色连桥',c,(-449,-315,0))
 room(M,0,0,29.93,16.99,7.37,5.51,'al','ribbon',1)
 M.box(0,0,12.98,31.12,18.78,.43,'red')
 for i in (-1,1):
  for j in (-1,1):
   M.rod((1,6*i,0),(1+8*j,6*i,7.42),.41,'frame',10)
 M.finish()
def electronics(root):
 b=catalog[1056927536];c=group_for(b,root)
 for k,(x,y,w,d,h,n) in enumerate([(328,490.27,58.28,29.17,63.18,15),(340.77,410.89,71.88,22.1,63.18,15),
    (368,448,21,53.1,13.36,3),(304.78,444,26.31,38.21,16.07,4),(386.6,486.87,57.03,21.23,9.15,2)]):
  M=Mesh('信息电子 · '+['北楼','南楼','连廊','西裙房','东裙房'][k],c,(x,y,0))
  room(M,0,0,w,d,.12,h,'snow','fins' if k<2 else 'ribbon',n)
  if k<2:
   tower_top(M,0,0,h+.12,w*.81,d*.79,'silver')
   for i in [-1,1]:
    for j in [-1,1]:
     M.box(i*w*.495,j*d*.49,h*.5,2.69,2.67,h,'snow')
   for j in [4,9,13]:M.box(0,0,4.2*j,w+1.87,d+1.95,.48,'light')
  M.finish(props=info(b) if k==0 else {})
def civil(root):
 b=catalog[1056927514];c=group_for(b,root)
 for i,y in enumerate([248.71,329.44]):
  M=Mesh('土木交通 · '+('南楼' if i==0 else '北楼'),c,(334,y,0))
  room(M,0,0,65.51,29.35,.21,55.46,'snow','boxgrid',13)
  M.hip(0,0,56.21,68.43,32.1,3.42)
  for j in [-1,1]:
   M.box(j*30.02,-14.86,27.55,6.24,2.35,55.29,'snow')
   M.box(j*30.02,14.86,27.55,6.24,2.35,55.29,'snow')
  M.box(28.13,-9.11,29.93,10.65,14.34,59.48,'snow')
  M.hip(28.13,-9.11,60.18,12.35,15.58,1.98)
  for j in range(13):
   for sign in [-1,1]:
    for y1 in [-10.6,-5.3,0,5.3,10.6]:
     M.box(sign*33.54,y1,2.52+j*4.19,.19,2.04,2.73,'blue')
    for s in [-1,1]:M.box(30.63*sign,s*16.29,2.52+j*4.19,1.24,.23,2.6,'blue')
  M.finish(props=info(b) if i==0 else {})
 M=Mesh('土木交通 · 围合低层',c,(339,289,0))
 room(M,18.5,0,20.56,51.53,.13,10.84,'stone','ribbon',2)
 room(M,-18.5,0,16.2,51.53,.13,10.84,'stone','ribbon',2)
 M.hip(18.5,0,11.27,22.89,53.78,2.89)
 M.hip(-18.5,0,11.27,18.47,53.78,2.59)
 M.finish()
 label(c,'院名 · 土木交通','土木交通',362,232.29,36.12,1.41,13.74,'bronze',vertical=True)
def bio(root):
 b=catalog[1056927537];c=group_for(b,root)
 M=Mesh('01 / 生医科研楼 · 青绿玻璃裙房',c,(200,437.99,0))
 room(M,0,0,62.2,77.16,.25,4.48,'night','ribbon',1)
 room(M,0,0,65.41,78.06,4.8,9.23,'teal','green',2)
 M.box(0,0,4.77,66.6,79.1,.62,'pink')
 M.finish(props=info(b))
 M=Mesh('02 / 生医科研楼 · 错缝色带',c,(200,456.5,0))
 room(M,0,0,64.48,39.54,14.55,36.79,'night','green',9)
 tower_top(M,0,0,51.41,52.2,22.71,'frame')
 for j in range(4):equipment(M,17.21-j*11.4,-41.81,14.09)
 M.finish()
def institutes(root):
 from adapt import social,bio
 for f in (jizhong,social,energy,electronics,civil,bio):f(root)
 log('institutes built')
