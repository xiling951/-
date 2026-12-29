"""Native, editable camera moves. Shot boundaries are timeline markers bound to cameras."""
from lighting import *
# The still cameras remain independent. Focal lengths in mm. Negative values mean orthographic width.
CUTS=[
 ('秋光 · 校园',100,(-1280,-1845,1828),(170,-81,1),-2960,(-699,-1971,1570),(168,-76,2),-2720),
 ('中央大道',84,(-12,-564,47),(-4,-481,0),36,(-4,-529,32),(-4,-469,0),34),
 ('计算机楼与软件楼',78,(-53,-516,24.5),(-95,-431,11.67),33,(-29.4,-486,17.4),(-80,-430,12.26),29),
 ('扇形草坪',92,(-199,-657,327),(-1,-118,3),32,(-55,-533,206),(-2,-81,8),36),
 ('李文正图书馆',100,(-19,-139,5.7),(3,-51,12.81),32,(3,-117,4.2),(0,-51,13.6),31),
 ('九曲湖影',96,(-90,118,81),(-263,-7,2),33,(-65,66,61),(-248,-15,4),34),
 ('桥上回望',88,(-178.38,57.5,2.19),(-208,32.54,5.45),25,(-178.38,57.5,2.19),(-183.4,24.87,4.56),27),
 ('人文社科综合楼',86,(-431,179,89),(-248,304,41),30,(-385,130,89),(-243,302,37),29),
 ('教学组团',82,(188,-211,147),(391,-12,6),34,(248,-185,124),(409,1,8),32),
 ('橘园食堂',78,(-604,-534.1,2.76),(-594.27,-515.24,5.02),20,(-595.44,-532.34,3.12),(-593.33,-515.18,5.19),18),
 ('九龙湖体育馆',92,(957,-242,110),(696,-114,10),37,(928,-144,63),(694,-119,11),35),
 ('七拱红顶',90,(915,-79,55),(818,0,8),34,(891,-99,51),(800,6,6),30),
 ('至善亭',80,(-12.81,281.2,3.93),(-.98,308.53,6.21),29,(-5.37,284.5,2.37),(-.86,308.4,5.83),26),
 ('中轴回望',102,(139,238,169),(-4,-50,0),34,(29,409,249),(-2,-31,5),36)]
def new_scene(main,title):
 f=bpy.data.scenes.new(title)
 for c in main.collection.children:
  if not c.name.startswith('90'):f.collection.children.link(c)
 sun=next(o for o in main.objects if o.type=='LIGHT')
 f.collection.objects.link(sun)
 f.world=main.world
 f.render.engine='CYCLES';f.render.resolution_x=1920;f.render.resolution_y=1080;f.render.resolution_percentage=100
 f.render.fps=24;f.render.image_settings.file_format='PNG';f.render.image_settings.color_mode='RGB'
 f.cycles.max_bounces=4;f.cycles.diffuse_bounces=2;f.cycles.glossy_bounces=2;f.cycles.samples=24;f.cycles.use_denoising=True;f.cycles.adaptive_threshold=.034
 f.cycles.sample_clamp_indirect=6
 f.view_settings.view_transform=main.view_settings.view_transform
 f.view_settings.look=main.view_settings.look;f.view_settings.exposure=main.view_settings.exposure
 f['版权 / source']=plan['meta']['attribution']
 f.render.filepath='//output/'+('film/' if '02' in title else 'fx/')
 return f
def linear(ob):
 if not ob.animation_data or not ob.animation_data.action:return
 for fc in ob.animation_data.action.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='LINEAR'
def animate(main):
 s=new_scene(main,'02 · 飞越九龙湖 / Film');f=1
 rack=col('92  ·  航拍分镜',s.collection)
 for number,(name,N,cam0,look0,lens0,cam1,look1,lens1) in enumerate(CUTS,1):
  na='%02d · '%number+name
  ob=link(bpy.data.objects.new('运镜 '+na,bpy.data.cameras.new('运镜 '+na)),rack)
  for j in range(11):
   t=j/10;u=.67*t+.33*t*t*(3-2*t)
   k=f+round(t*(N-1))
   origin=Vector(cam0).lerp(Vector(cam1),u);look=Vector(look0).lerp(Vector(look1),u)
   view(ob,origin,look,lens0+(lens1-lens0)*u)
   ob.keyframe_insert('location',frame=k)
   ob.keyframe_insert('rotation_euler',frame=k)
   ob.data.keyframe_insert('ortho_scale' if lens0<0 else 'lens',frame=k)
  linear(ob);linear(ob.data)
  marker=s.timeline_markers.new(na,frame=f);marker.camera=ob
  if number==1:s.camera=ob
  f+=N
 s.frame_end=f-1;s.frame_set(1)
 s['影片说明']='14 个原生摄影机镜头，时间轴标记绑定切镜，空格播放。画幅为 16:9，帧率为 24 fps。'
 log('film frames',s.frame_end)
 return s
