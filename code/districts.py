from parts import *
from landmarks import stairs
def lan(root):
 b=catalog[1056927550];c=group_for(b,root)
 M=Mesh('00 / 兰园 · 院落与裙房',c)
 M.poly(b['shell'],.081,.16,'concrete','tile')
 for x,y,w,d in [(682,507,44,17),(657,559,75,11),(674,462,18,15),(610,499,35,12)]:
  room(M,x,y,w,d,.23,6.48,'ochre','ribbon',1)
  M.box(x,y,5.76,w+.66,d+1.12,2.06,'ochre')
 for x,y,w,d in [(646,525,62,14),(658,487,39,11),(615,540,55,6)]:
  M.box(x,y,.36,w,d,.46,'hedge')
  M.box(x,y,.64,w-.41,d-.42,.33,'lawn')
 M.finish(props=info(b))
 # A whole group is recorded as one polygon. Staggered heights and short wings
 # preserve the circulation courts visible in the completion photograph.
 for k,(x,y,w,d,h,n,a) in enumerate([
   (641,583,116,21,49.6,15,.029),(716,557,21.5,75,36.12,11,.01),
   (687,540,37.21,19.76,36.12,11,.01),(640,500,70,18.61,33,10,0),
   (617,461,57,20.23,26.44,8,.119),(593,537,18.93,66.32,26.44,8,-.117),
   (650,465,16,26.4,26.4,8,.111)]):
  M=Mesh('兰园 · 体块 %02d'% (k+1),c,(x,y,0),a)
  room(M,0,0,w,d,.44,h,'snow','loggias',n)
  M.box(0,0,h+.45,w+2.91,d+2.91,.84,'snow')
  M.box(0,0,h+.91,w-1.88,d-1.88,.12,'roof')
  for i in (-1,1):
   tx=i*(w*.5-3.56)
   M.box(tx,0,h/2+.33,7.06,d+2.42,h,'snow')
   for j in range(n):
    M.box(tx,-d/2-1.28,2.18+j*h/n,1.61,.21,1.32,'blue')
   if w>24:equipment(M,tx,0,h+1.02)
  M.finish()
def peach(root):
 b=catalog[630686661];c=group_for(b,root)
 M=Mesh('01 / 桃园北食堂 · 餐厅与光伏屋顶',c,(592,227,0),.183)
 room(M,0,0,77.92,63.31,.2,10.62,'light','ribbon',2)
 M.box(-26,-26,6.16,14.79,15.33,11.83,'pink')
 M.box(-28,-33.65,6.1,7.8,.47,2.94,'frame')
 for j in range(6):
  M.box(-35+j*13.87,-31.91,5.7,.89,1.11,10.55,'pink')
 M.box(0,0,11.13,79.7,65.46,.79,'light')
 M.box(0,0,11.66,77.33,63.4,.28,'roof')
 for y in (-22,-8,6,20):
  for i in [-1,1]:
   for j in range(6):
    x=i*19.46+4.78*(j-2.5)
    M.box(x,y,12.7,4.72,7.14,.18,'solar',0,.201)
    M.box(x,y+3.01,12.61,.34,.62,1.62,'silver')
 for j in range(5):equipment(M,0,-21.13+10.11*j,11.75,pi*.5)
 M.box(2.61,-32.83,8.49,26.48,1.32,6,'snow')
 M.box(2.61,-34.79,4.41,27.88,7.61,.38,'light')
 stairs(M,2.61,-31.94,14.88,2.88,.65,4,.21,False,False)
 M.finish(props=info(b))
 u,v=xy((2.61,-33.57),.183)
 label(c,'题字 · 桃园北食堂','桃园北食堂',592+u,227+v,8.33,19.64,1.93,'red',.183)
def east(root):
 for k,i in enumerate([300162243,300162244]):
  b=catalog[i];c=group_for(b,root)
  x,y=b['xy'];M=Mesh(b['name']+' · 石门与玻璃值班室',c,(x,y,0))
  M.box(0,0,.29,11.56,16.88,.38,'tile')
  M.box(.18,0,2.92,8.56,15.62,4.96,'night')
  for j in range(4):
   M.box(-.21,-6.68+j*4.46,2.94,9.19,3.19,5.42,'concrete2')
   M.box(-.22,-6.68+j*4.46,5.59,9.22,3.23,.12,'coal')
  sign=(-1 if i==300162243 else 1)
  M.box(-.09,7.83*sign,3.91,9.93,1.99,2.66,'coal')
  M.box(-1.34,7.94*sign,2,4.83,2,2.97,'blue')
  M.box(-.14,8.41*sign,2.91,10.38,3.92,.25,'silver')
  M.finish(props=info(b))
  label(c,'东门 · 东南大学','东南大学',x+4.71,y+1.64*sign,3.59,5.26,1.09,'brass',pi/2,calligraphy=True)
 M=Mesh('东门 · 中岛与灯列',c,(1017,-131.64,0))
 for i in [-1,1]:
  M.box(i*1.4,0,.43,22.58,3.21,.45,'concrete')
  M.box(i*1.4,0,.72,21.62,2.74,.34,'hedge')
 M.box(0,0,1.23,8.75,3.71,1.68,'concrete')
 for i in [-1,1]:
  M.cyl(i*2.83,0,2.02,.135,2.76,'silver',10)
 for j in (-1,0,1):M.box(0,j*.75,4.81,6.12,.79,.19,'silver')
 for i in [-1,1]:
  M.cyl(6,i*21.56,.33,.158,11.9,'silver',10,.091)
  for s in [-1,1]:
   M.rod((6,i*21.56,11.83),(6,i*21.56+s*2.15,12.14),.072,'silver',6)
   M.box(6,i*21.56+s*2.16,12.11,.86,1.24,.28,'ink')
   M.box(6,i*21.56+s*2.16,11.99,.74,1.1,.09,'lamp')
 M.finish()
def academy(root):
 b=catalog[1488713409];c=group_for(b,root)
 M=Mesh('钟山书院 · 方案性院落',c,(-557.7,306.62,0))
 M.box(0,0,.18,101.1,91.14,.23,'tile2')
 for j,(x,y,w,d,n) in enumerate([(0,35,90,16,3),(-39,5,12,45,2),(39,0,14,54,3),(-13,0,15,54,2),
          (14,14,38,12,2),(21,-18,23,16,2),(-15,-34,61,14,2),(-27,5,14,5,1),(37,-34,21,14,1)]):
  h=n*4.19
  room(M,x,y,w,d,.31,h,'snow','campus' if n>1 else 'ribbon',n)
  M.box(x,y,h+.46,w+1.67,d+1.64,.33,'bronze')
  M.hip(x,y,h+.88,w+2.37,d+2.15,min(2.46,d*.19),'slate')
  for k in [-1,1]:
   M.rod((x+(w/2+.95)*k,y-d*.5-.91,h+.8),(x+(w/2+1.78)*k,y-d*.5-1.64,h+1.43),.14,'coal',8)
 for x,y,w,d in [(5,0,16,12),(8,-24,17,6),(-26,16,9,11),(-26,-5,9,11)]:
  M.box(x,y,.36,w,d,.25,'hedge')
  M.box(x,y,.5,w-1.22,d-1.31,.1,'field')
 M.box(23.37,0,.51,15.18,16.4,.34,'concrete')
 M.box(23.37,0,.74,14.53,15.84,.11,'water')
 o=M.finish(props=info(b));o['重建说明']='依据公开设计说明作院落群概念表达。施工状态及最终布置未核实。'
def districts(root):
 for fn in [lan,peach,east,academy]:fn(root)
 log('residential and gateway built')
