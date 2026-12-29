"""Reversible, stylized crystal break-apart exhibit. All animation consists of transform keys."""
from film import *
def exhibit(main):
 s=new_scene(main,'03 · 水晶爆破 / Crystal')
 c=col('93  ·  悬浮水晶 · 独立动画',s.collection)
 s.frame_end=144;s.frame_start=1;s.render.fps=24
 s['交互提示']='空格播放。第 31 帧开始绽放，144 帧完成复原。动画仅对数字装置生效。'
 for labeltxt,t in [('悬浮',1),('绽放',31),('飞散',47),('回收',86),('复原',130)]:s.timeline_markers.new(labeltxt,frame=t)
 camera=link(bpy.data.objects.new('装置 · 专用相机',bpy.data.cameras.new('装置 · 展示镜头')),c)
 view(camera,(-5.23,-110.71,4.43),(0,-98,5.72),23.5)
 s.camera=camera
 for key,hex_,strength,metal in [('孔雀绿','075760',.25,.53),('水泽','1098ab',.48,.5),('冰蓝','47d8de',1.15,.39),('霜光','c3fbfc',3.22,.29),('金沙','ffc447',1.43,.56)]:
  mat(key,'数字展品 · '+key,hex_,.176,metal,emit=strength)
 loc=(0,-98,1.109)
 M=Mesh('展台 · 悬浮环',c,loc)
 M.cyl(0,0,.258,1.47,.192,'ink',60,1.41)
 M.cyl(0,0,.45,1.41,.07,'brass',60,1.28)
 M.cyl(0,0,.52,1.28,.14,'frame',60,1.12)
 M.ring(0,0,.68,.86,.043,'霜光')
 for k in range(48):
  a=tau*k/48;M.box(1.06*cos(a),1.06*sin(a),.663,.11,.038,.031,'金沙' if k%6==0 else '水泽',a)
 M.finish()
 R=random.Random(2026);U=R.uniform
 center=Vector((0,-98,4.329));O=Vector((0,0,0))
 ring=lambda r,z,a:[Vector((r*cos(a+tau*j/8),r*sin(a+tau*j/8),z))for j in range(8)]
 levels=[ring(0,-1.95,0),ring(1.08,-.61,0),ring(1.11,.53,.17),ring(.54,1.154,.25),ring(0,1.92,0)]
 design=[]
 for k in range(len(levels)-1):
  for j in range(8):
   a=levels[k][j];b=levels[k][(j+1)%8];u=levels[k+1][j];v=levels[k+1][(j+1)%8]
   if k>0:design.append((a,b,v))
   if k<3:design.append((a,v,u))
 def ease(t):
  t=max(0,min(t,1));return t*t*(3-2*t)
 for j,(a,b,v) in enumerate(design):
  g=(a+b+v)*.25
  M=Mesh('碎晶 · %02d'%(j+1),c,center+g)
  ma=('孔雀绿','水泽','冰蓝','水泽','金沙','水泽','孔雀绿','冰蓝','水泽')[j%9]
  for face,m in [((a,b,v),ma),((a,O,b),'冰蓝'),((b,O,v),'孔雀绿'),((v,O,a),'水泽' if j%4 else '金沙')]:
   M.patch([tuple((w-g)*.964)for w in face],m)
  ob=M.finish()
  vec=g.normalized()
  vec.z*=.52;vec.normalize()
  push=vec*U(2.17,4.08);push.z=max(-1.72,push.z)
  spin=Vector((U(-2,2),U(-3,3),U(-4,4)))
  for k in [1,15,25,30]+list(range(31,130,3))+[130,137,144]:
   t=min(1,max(0,(k-30)/55));back=ease((k-83)/47)
   alpha=(1-(1-t)**3)*(1-back)
   ang=.83*sin((k-1)/143*tau)+.3
   point=Matrix.Rotation(ang,3,'Z')@g
   z=.14*cos((k-1)*tau/143*2)+1.41*sin(t*pi)*(1-back)
   off=point+push*alpha
   off.z=max(-2.12,off.z)
   ob.location=center+off+Vector((0,0,z))
   ob.rotation_euler=spin*alpha+Vector((0,0,ang))
   ob.scale=(1-alpha*.24,)*3
   for prop in ('location','rotation_euler','scale'):ob.keyframe_insert(prop,frame=k)
  linear(ob)
 for j in range(3):
  M=Mesh('粒子波纹 · %02d'%j,c,center)
  M.ring(0,0,0,1,.016,'冰蓝' if j<2 else '金沙',96)
  ob=M.finish()
  ob.rotation_euler=(.23+j*.45,.56-.52*j,.3*j)
  for f,scale in [(1,.0001),(29+j*3,.0001),(34+j*3,1.41),(44+j*3,4.73),(56+j*3,10.43),(63+j*3,15.41),(64+j*3,.0001),(144,.0001)]:
   ob.scale=(scale,)*3;ob.keyframe_insert('scale',frame=f)
 for i in range(39):
  a=i*2.39;r=U(1.27,4.91);h=U(-1.87,2.97)
  M=Mesh('星点 · %02d'%i,c)
  M.cyl(0,0,-.149,.001,.149,'金沙',4,.066);M.cyl(0,0,0,.066,.149,'霜光',4,.001)
  o=M.finish()
  for k,u,scale in [(1,.14,.0001),(30,.14,.0001),(41,.63,1),(61,1,.56),(81,1.09,.0001),(144,.14,.0001)]:
   o.location=center+Vector((cos(a)*r*u,sin(a)*r*u,(h+1.45-1.55*u)*u))
   o.scale=(scale,)*3;o.rotation_euler=(a,0,k*.1)
   for prop in ('location','rotation_euler','scale'):o.keyframe_insert(prop,frame=k)
  linear(o)
 s.frame_set(1)
 log('crystal shards',len(design))
 return s
