from craft import *
# ID, camera title, eye, look-at, lens. Negative lens indicates an orthographic field width.
SHOTS=[
 ('01','全景 · 校区沙盘',(-958,-1820,1730),(169,-78,0),-2610),
 ('02','李文正图书馆 · 中轴',(-3,-365,155),(-2,-18,23),36),
 ('03','月牙湾 · 南立面',(-.65,-190,3.97),(-.19,-41,12.81),29.5),
 ('04','李文正图书馆 · 门廊',(-16.7,-104.3,4.07),(1.8,-52,12.87),27),
 ('05','中轴 · 扇形草坪',(-310,-629,319),(0,-137,4),43),
 ('06','九曲桥与纪忠楼',(-77,75,54),(-298,-45,1),44),
 ('07','体育馆 · 东侧', (881,-97,29),(698,-136,9),31),
 ('08','焦廷标馆', (614,-45,4.2),(647,26,8.45),21),
 ('09','游泳馆 · 连续拱顶',(895,-75,50),(807,5,6),33),
 ('10','至善亭 · 南面',(-12.1,287,2.04),(-1,308.4,5.82),27),
 ('11','人文社科综合楼 · 湖岸',(-413,161,86),(-245,299,34),33),
 ('12','桃园宿舍与体育场',(1114,401,205),(819,269,0),41),
 ('13','校区总平面',(173,-92,2600),(173,-92,0),-2390),
 ('14','教学楼组群 · 东区',(176,-214,134),(380,-7,4),40),
 ('15','月牙湾 · 东南大学',(-10,-211,14),(-1,-47,11),35),
 ('16','体育组团 · 斜俯瞰',(912,-389,214),(702,-69,5),40),
 ('17','图书馆 · 中庭与屋面',(159,-184,179),(0,-10,11),40),
 ('18','教研楼 · 南京蓝',(436,78,183),(265,373,15),30),
 ('19','大草坪 · 轴线远眺',(-2,-490,203),(-2,-125,6),29),
 ('20','图书馆和西侧湖面',(-207,-333,179),(-1,-30,1),33),
 ('21','南望 · 校园轴线',(-7,561,242),(-2,75,0),42),
 ('22','纪忠楼 · 近景',(-400,-129,4.3),(-349,-91,10.7),26),
 ('23','能环科研综合楼',(-345,-428,76),(-454,-314,22),29),
 ('24','东大门', (1046,-131.52,2.35),(1016,-131.52,3.66),20),
 ('25','兰园宿舍', (775,392,125),(649,524,15),29),
 ('26','钟山书院 · 院落',(-637,211,98),(-554,303,4),36),
 ('27','桃园北食堂',(629,130,45),(594,217,6),30),
 ('28','人文社科综合楼 · 近水',(-401,167,19.5),(-230,293,28),32),
 ('29','运动场 · 林荫', (980,10,94),(973,193,0),33),
 ('30','橘园宿舍', (-732,-490,39),(-609,-604,8),35),
 ('31','南大门 · 校名石',(-5.3,-786.4,2.01),(-5,-730,6.88),27.6),
 ('32','生医科研综合楼',(113,319,32),(199,436,23),32),
 ('33','至善亭 · 仰观藻井',(-.3,306.5,2.17),(-.3,308.91,9.61),16.3),
 ('34','李文正图书馆 · 题匾',(-.9,-65.91,6.12),(-.09,-50,11.83),18),
 ('35','图书馆 · 阶前花境',(58,-156,32),(-9,-67,6),28),
 ('36','九曲桥 · 水上转折',(-178.4,57.51,2.19),(-188,36.72,4.96),26),
 ('37','教八站与两江东路',(524.1,69.54,2.01),(540.2,75.12,1.94),30),
 ('38','宿迁玫瑰园',(559,-441.91,9.14),(545,-412,1.14),26),
 ('39','中心湖 · 观景平台',(-344,169,2.04),(-360,183,3.64),24),
 ('40','九龙湖体育馆 · 台阶',(798,-139,5.44),(697,-133,13.63),23),
 ('41','公共教学楼 · 檐下',(395,-121,12.04),(340,-83,10.77),27),
 ('42','梅园宿舍 · 林间',(560,-657,16.25),(609,-672,4.89),25),
 ('43','两江东路 · 教学楼八',(511,116,8.42),(477,82,11.56),23),
 ('44','中央大道 · 秋色',(-34.53,-675.2,2.06),(-36.77,-621.14,5.74),33),
 ('45','中轴 · 自南向北',(-4.25,-997,322),(-2,-321,1),40),
 ('46','中央大道 · 圆形铺装',(-17,-544,31),(-4,-486,1),32),
 ('47','金智楼 · 角塔',(33.62,-472.7,11.51),(76,-432.73,13.35),23),
 ('48','计算机楼 · 门厅',(-35.82,-482.2,10.96),(-82,-431,13.38),25),
 ('49','田家炳楼 · 正面',(343,-549,13.34),(309,-499,11.88),24),
 ('50','软件楼 · 院落',(-73,-536,26),(-104,-462,11.45),31),
 ('51','梅园食堂 · 入口',(633.86,-489.72,2.56),(634.91,-468.76,4.76),24),
 ('52','橘园食堂 · 白廊',(-602,-534,2.44),(-593.38,-515.89,4.86),19.8),
 ('53','桃园食堂 · 入口',(615.88,87.29,2.45),(614.59,101,4.11),17.45),
 ('54','电子电工实验楼',(70.4,-525,14.14),(96,-468,10.94),25)]
def camname(r):return r[0]+' '+r[1]
def view(o,eye,aim,lens):
 o.location=eye
 o.rotation_euler=(Vector(aim)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
 c=o.data;c.clip_end=15000;c.clip_start=.25;c.lens=abs(lens) if lens>0 else 44
 if lens<0:c.type='ORTHO';c.ortho_scale=-lens
 c.passepartout_alpha=.94;c.display_size=4.8
def clouds(s,n,l,bg):
 # Physical sky illuminates the geometry. A camera-only procedural sky controls contrast.
 def add(t,x,y):
  a=n.new('ShaderNode'+t);a.location=(x,y);return a
 coord=add('TexCoord',-1530,-368)
 sep=add('SeparateXYZ',-1230,-241);l.new(coord.outputs['Generated'],sep.inputs[0])
 heights=add('ValToRGB',-936,-264);hr=heights.color_ramp
 hr.elements[0].position=0.;hr.elements[0].color=color('d8e7ef')
 hr.elements[1].position=.86;hr.elements[1].color=color('295b96')
 t=hr.elements.new(.27);t.color=color('73a4d5');t=hr.elements.new(.55);t.color=color('4983c3')
 l.new(sep.outputs[2],heights.inputs[0])
 factor=add('VectorMath',-1312,-672);factor.operation='MULTIPLY';factor.inputs[1].default_value=(2.6,2.6,6.81)
 l.new(coord.outputs['Generated'],factor.inputs[0])
 fluff=add('TexNoise',-1070,-677);fluff.inputs['Scale'].default_value=2.89;fluff.inputs['Detail'].default_value=6;fluff.inputs['Roughness'].default_value=.58
 l.new(factor.outputs['Vector'],fluff.inputs[0])
 wisps=add('ValToRGB',-784,-638);r=wisps.color_ramp;r.interpolation='EASE'
 r.elements[0].position=.528;r.elements[1].position=.699;r.elements[1].color=(.84,.84,.84,1)
 l.new(fluff.outputs['Fac'],wisps.inputs[0])
 mx=add('MixRGB',-487,-368);mx.inputs[2].default_value=(1.51,1.49,1.44,1)
 l.new(wisps.outputs[0],mx.inputs[0]);l.new(heights.outputs[0],mx.inputs[1])
 bg2=add('Background',-225,-363);bg2.inputs[1].default_value=1.75
 l.new(mx.outputs[0],bg2.inputs[0])
 ray=add('LightPath',-216,484);mix=add('MixShader',107,-119)
 l.new(ray.outputs[0],mix.inputs[0]);l.new(bg.outputs[0],mix.inputs[1]);l.new(bg2.outputs[0],mix.inputs[2])
 out=next(a for a in n if a.type=='OUTPUT_WORLD');out.location=(383,-113)
 l.new(mix.outputs[0],out.inputs[0])
def lights():
 s=bpy.context.scene
 s.render.engine='CYCLES';s.cycles.samples=48;s.cycles.use_denoising=True
 s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2;s.cycles.transparent_max_bounces=6
 s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.023
 s.cycles.sample_clamp_indirect=5
 s.render.resolution_x=2400;s.render.resolution_y=1600;s.render.resolution_percentage=100
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
 s.render.film_transparent=False
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.26
 s.world=bpy.data.worlds.new('湖光 · 秋日晴空')
 w=s.world;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links
 bg=n.get('Background');bg.inputs[1].default_value=.212
 sky=n.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_disc=False
 sky.sun_elevation=radians(34);sky.sun_rotation=radians(135)
 sky.air_density=1.06;sky.dust_density=1.1;sky.ozone_density=1.17
 sky.location=(-470,180);l.new(sky.outputs[0],bg.inputs[0])
 clouds(s,n,l,bg)
 c=col('90  ·  光照与视点')
 data=bpy.data.lights.new('暖阳 · 西南','SUN');d=link(bpy.data.objects.new('日光 · 35°',data),c)
 data.energy=8.1;data.color=color('ffe8c7')[:3];data.angle=radians(1.84)
 d.location=(-220,-310,300);d.rotation_euler=Vector((.86,.63,-.81)).to_track_quat('-Z','Y').to_euler()
 for r in SHOTS:
  title=camname(r);o=link(bpy.data.objects.new(title,bpy.data.cameras.new(title)),c)
  view(o,*r[2:])
  if r[0]=='01':s.camera=o
 return s
def gpu(s):
 pref=bpy.context.preferences.addons['cycles'].preferences
 for api in ['OPTIX','CUDA']:
  try:
   pref.compute_device_type=api;pref.refresh_devices()
   if not any(d.type==api for d in pref.devices):continue
   for d in pref.devices:d.use=(d.type==api)
   s.cycles.device='GPU';log('Cycles',api,[(d.name,d.type) for d in pref.devices if d.use]);return
  except Exception as e:log(str(e))
 s.cycles.device='CPU';log('Cycles CPU')
def render(s,shots,size,samples,folder=REVIEW):
 folder.mkdir(exist_ok=True,parents=True);gpu(s)
 if s.cycles.device=='GPU' and bpy.context.preferences.addons['cycles'].preferences.compute_device_type=='OPTIX':s.cycles.denoiser='OPTIX'
 s.render.resolution_x=size;s.render.resolution_y=round(size*2/3);s.cycles.samples=samples
 s.render.use_persistent_data=True
 for k in shots:
  r=next(v for v in SHOTS if v[0]==k)
  s.camera=bpy.data.objects[camname(r)]
  s.render.filepath=str(folder/(k+'.png'))
  log('rendering',s.render.filepath);bpy.ops.render.render(write_still=True)
  log('finished',k)
