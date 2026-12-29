"""Small mesh and material vocabulary. Only Blender, mathutils and bundled NumPy are required."""
import bpy, json, math, random, os, time, sys
from math import *
from pathlib import Path
from mathutils import Vector, Matrix, Euler
from mathutils.geometry import tessellate_polygon
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'; BUILD=ROOT/'build';WORK=ROOT/'work';REVIEW=ROOT/'review'
for path in [BUILD,WORK,REVIEW]:path.mkdir(exist_ok=True)
plan=json.loads((DATA/'campus.json').read_text(encoding='utf8'))
catalog={i['id']:i for i in plan['buildings']}
start=time.perf_counter()
rng=random.Random(6721);rnd=rng.uniform;choice=rng.choice
def log(*txt):print('STUDIO %6.1f'%(time.perf_counter()-start),*txt,flush=True)
def srgb(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
def color(h):
 return tuple(srgb(int(h[i:i+2],16)/255) for i in [0,2,4])+(1.,)
def blank():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.preferences.filepaths.save_version=0
 bpy.context.scene.name='东南大学 · 九龙湖 / Campus'
 s=bpy.context.scene
 s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
 s['版权 / source']=plan['meta']['attribution']
 s['数据说明']='公开轮廓与照片重建的外景沙盘，楼高为估算。未做实地测量。'
 s['朝向']='局部坐标以图书馆为中心，Y 指向中轴北侧。'
 s['城市']='南京 · 江宁'
def col(name,parent=None):
 if name in bpy.data.collections:return bpy.data.collections[name]
 c=bpy.data.collections.new(name);(parent or bpy.context.scene.collection).children.link(c)
 return c
def link(obj,collection):
 collection.objects.link(obj);return obj
def anchor(name,loc,parent,rot=0):
 o=link(bpy.data.objects.new(name,None),parent)
 o.location=loc;o.rotation_euler.z=rot;o.empty_display_type='PLAIN_AXES';o.empty_display_size=.35
 return o
import surfaces
mats={};scales={};tex={}
def pattern(name,mode,tone,scale=1.,hue=None,N=512):
 # Original repeatable surfaces in linear space, then pack a lossless map inside the .blend.
 rng=np.random.default_rng(993);n=N
 b=np.array(color(tone)[:3],dtype='f')
 y,x=np.indices((n,n),dtype='f')/n
 pixels=np.ones((n,n,4),dtype='f')
 def noise(freq):
  # Low frequency periodic bilinear value noise + a high-frequency mineral grain.
  a=rng.uniform(-1,1,(freq,freq)).astype('f')
  ix=(x*freq).astype(int);iy=(y*freq).astype(int);fx=x*freq-ix;fy=y*freq-iy
  return (a[iy,ix]*(1-fx)+a[iy,(ix+1)%freq]*fx)*(1-fy)+(a[(iy+1)%freq,ix]*(1-fx)+a[(iy+1)%freq,(ix+1)%freq]*fx)*fy
 grit=rng.normal(0,1,(n,n)).astype('f')
 lum=1+noise(8)*.024+noise(48)*.038+grit*.028
 if mode in ['slab','pave','plank','titanium','roof','brick','pave2']:
  a,d,groove,change={'pave':(6,9,.012,.11),'slab':(4,7,.012,.042),'pave2':(9,12,.019,.076),'plank':(2,22,.042,.13),'titanium':(12,2,.018,.038),'roof':(19,4,.04,.07),'brick':(8,19,.038,.14)}[mode]
  u=x*a+(np.floor(y*d)%2*.5 if mode in ['brick','pave2','plank'] else 0);v=y*d
  lum+=rng.uniform(-change,change,(d,a))[np.floor(v).astype(int),np.floor(u).astype(int)%a]
  lum+=np.where((u%1<groove)|(v%1<groove),-.26,0)
  lum+=np.where((u%1>1-groove)|(v%1>1-groove),.069,0)
  if mode=='plank':lum+=.11*np.sin(y*1100+noise(16)*5)
  if mode=='roof':lum+=.2*np.sin((u%1)*tau)
 elif mode=='turf':
  lum+=noise(4)*.135+noise(13)*.095+noise(70)*.10+grit*.122
 elif mode=='fairway':
  lum+=noise(20)*.068+noise(56)*.09+grit*.09+.05*np.sin(tau*x*4)
 elif mode=='asphalt':lum+=noise(5)*.04+grit*.087
 elif mode=='ripple':lum+=noise(8)*.12+noise(32)*.09+noise(64)*.13+noise(128)*.07
 elif mode=='glass':lum+=noise(6)*.055+(.5-y)*.2
 pixels[:,:,:3]=np.clip(lum[:,:,None]*b,0.,1.)
 im=bpy.data.images.new(name,n,n,alpha=False)
 im.pixels.foreach_set(pixels.reshape(-1));im.update();im.pack()
 return im
def mat(key,name,tone,rough=.67,metal=.0,mode=None,unit=6.,bump=0,emit=0):
 m=bpy.data.materials.new(name);m.use_nodes=True
 raw=color(tone);m.diffuse_color=raw;m.roughness=rough;m.metallic=metal
 nt=m.node_tree;ns=nt.nodes;L=nt.links
 bs=ns.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=raw;bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 if emit:
  bs.inputs['Emission Color'].default_value=raw;bs.inputs['Emission Strength'].default_value=emit
 if key in surfaces.stock:
  surfaces.apply(key,m,raw,scales)
 elif mode:
  im=pattern('JHL / '+name,mode,tone)
  t=ns.new('ShaderNodeTexImage');t.image=im;t.location=(-670,230);t.extension='REPEAT';t.label='内置纹理 · '+name
  L.new(t.outputs['Color'],bs.inputs['Base Color']);scales[key]=unit
  if bump:
   n=ns.new('ShaderNodeBump');n.location=(-235,-100);n.inputs['Strength'].default_value=bump;n.inputs['Distance'].default_value=.044 if mode!='ripple' else .39
   L.new(t.outputs['Color'],n.inputs['Height']);L.new(n.outputs['Normal'],bs.inputs['Normal'])
 mats[key]=m
 return m
def palette():
 for args in [
 ('smokeleaf','红叶石楠 · 新叶','453531',.78),('russet','红叶石楠 · 紫叶','503932',.76),
 ('grove','林下草地','506e39',.92,0,'turf',28,.14),
 ('jogging','环湖 · 彩色铺装','ab6e54',.79,0,'asphalt',6,.19),
 ('rosepetal','月季 · 朱砂','ce2845',.69),('rosepink','月季 · 粉蝶','f79b9b',.71),('roseyellow','月季 · 杏黄','f3c451',.64),
 ('lotmark','泊位标线','e7e1c9',.74),('traffic','站台 · 东大绿','006658',.42,.13),
 ('limestone','清水浅砂石 · 门廊','e2ddd2',.58),
 ('gilded','鎏金 · 额枋','efc978',.22,.67,None,1,0,.22),
 ('coral','铜红 · 波形冠','b65f3e',.45,.31),
 ('steelglass','玻璃 · 天光反射','5c7482',.176,.48),
 ('aquaglass','玻璃 · 青碧','5295a4',.17,.31),
 ('frost','雾青 · 铝板','69acb2',.34,.26),
 ('cedar','木格栅与长椅 · 防腐木','a46937',.54,.05,'plank',2.7,.19),
 ('stone','金陵米灰 · 石灰石','d7cebb',.65,0,'slab',5.8,.24),
 ('snow','暖白 · 预制墙板','ede9df',.56,0,'slab',6.3,.18),
 ('warm','浅砂岩','caac8b',.66,0,'slab',5.8,.18),
 ('light','象牙白 · 压顶','f1ece0',.49),('concrete','花岗石 · 基座','a8a39a',.63,0,'slab',5.6,.26),
 ('concrete2','深灰分缝石材','766f66',.64,0,'slab',5.8,.17),
 ('pink','陶土 · 立面','bf683f',.56,0,'brick',4.2,.28),
 ('brick','赭红 · 窑砖','904439',.66,0,'brick',3.6,.25),
 ('red','焦廷标馆 · 朱漆','b72e26',.39,.12),('ochre','琥珀黄','dc8c26',.53,.08),
 ('teal','生医楼 · 青绿','49a996',.4,.16),('lime','青柠绿','a8be67',.35,.17),
 ('al','阳极氧化铝','bac3c2',.34,.53,'titanium',8.6,.09),('silver','喷砂银','dce1de',.31,.43),
 ('frame','深色窗框','384546',.42,.49),('bronze','古铜','714422',.34,.63),('brass','鎏金','ecb750',.25,.7,None,1,0,.16),
 ('coal','墨色屋檐','343942',.53,.22),('shadow','檐口阴影','262626',.6),
 ('slate','黛青 · 坡屋面','495461',.48,.11,'roof',7.2,.4),('deck','木栈道','a0734b',.76,0,'plank',4.1,.33),
 ('tile','银灰 · 地砖','c1bab0',.61,0,'pave',7.2,.23),('tile2','暖灰 · 条石','d6c9b3',.63,0,'pave2',8.5,.19),
 ('road','沥青路面','565759',.76,0,'asphalt',12,.35),('cycle','砖红慢行道','ad795b',.78,0,'brick',4,.21),
 ('line','热熔白线','f2ede0',.58),('goldline','交通黄线','f1c75a',.6),('path','草坪步道','ddd2bc',.76,0,'pave',7.2,.23),
 ('field','混合草甸','638349',.91,0,'turf',47,.25),('lawn','大草坪 · 细叶草','589638',.89,0,'fairway',97,.25),
 ('pitch','足球场','448966',.82,0,'fairway',57,.14),('pitch2','草地条纹','539271',.83),
 ('rubber','塑胶跑道','b35039',.85),('court','球场海蓝','377d85',.83),('clay','球场浅陶','cd7348',.88),
 ('water','九龙湖 · 湖绿','336d65',.103,.36,'ripple',8.4,.35),
 ('bank','驳岸 · 淡砂砾','aaa080',.89,0,'asphalt',8,.31),
 ('shell','泳馆 · 红陶色拱顶','b95232',.52,0,'titanium',6,.14),('night','玻璃 · 深色','1c3340',.21,.34),('blue','玻璃 · 烟蓝','41647a',.20,.31),
 ('cyan','玻璃 · 湖蓝','577e89',.2,.39),('blind','玻璃 · 暖帘','9c9179',.28,.3),
 ('lamp','照明 · 琥珀','ffe5a0',.37,.03,None,1,0,1.4),
 ('roof','屋面砂浆','8e8c82',.82,0,'pave',10,.19),('solar','光伏板 · 靛蓝','263958',.22,.36),
 ('ink','底座 · 石墨蓝','173139',.37,.32),('felt','展台 · 雾青','94a8a5',.88),
 ('caramel','底座 · 边条','bf8b48',.3,.59),('black','底座 · 沟槽','1a252a',.5),
 ('bark','香樟树皮','594530',.81),('paleBark','银杏树干','76674d',.86),
 ('hedge','小叶黄杨','426231',.85,0,'turf',3.0,.25),('iris','鸢尾','8b80a8',.66),
 ('flame','秋菊','e28b32',.6),('rust','枫红','b4492e',.7),('petal','花瓣','ede9cb',.74),
 ('seat','看台座椅','427a9e',.5),('ox','铁锈红','6f392b',.52,.2),
 ]:mat(*args)
 # Fade the distant end of the neutral studio floor into the white-blue horizon.
 floor=mats['felt'].node_tree
 N=floor.nodes;L=floor.links
 pos=N.new("ShaderNodeNewGeometry");pos.location=(-982,-277)
 radial=N.new('ShaderNodeVectorMath');radial.operation='LENGTH';radial.location=(-746,-292)
 L.new(pos.outputs['Position'],radial.inputs[0])
 amp=N.new('ShaderNodeMapRange');amp.location=(-521,-291)
 amp.inputs[1].default_value=1477;amp.inputs[2].default_value=4440
 L.new(radial.outputs['Value'],amp.inputs[0])
 haze=N.new('ShaderNodeEmission');haze.inputs[0].default_value=color('d8e7ef');haze.inputs[1].default_value=1.75;haze.location=(-201,-219)
 mix=N.new('ShaderNodeMixShader');mix.location=(228,-43)
 L.new(amp.outputs[0],mix.inputs[0]);L.new(N['Principled BSDF'].outputs[0],mix.inputs[1]);L.new(haze.outputs[0],mix.inputs[2])
 N['Material Output'].location=(481,0)
 L.new(mix.outputs[0],N['Material Output'].inputs[0])
 for key in ('night','blue','cyan','blind','aquaglass','steelglass'):
  bs=mats[key].node_tree.nodes['Principled BSDF']
  bs.inputs['Coat Weight'].default_value=.53;bs.inputs['Coat Roughness'].default_value=.14
 log('materials',len(mats))
def quad_uv(u,v):return ((0,0),(u,0),(u,v),(0,v))
def signed(pts):return sum(x*y1-y*x1 for (x,y),(x1,y1) in zip(pts,pts[1:]+pts[:1]))*.5
def xy(p,a=0):return (p[0]*cos(a)-p[1]*sin(a),p[0]*sin(a)+p[1]*cos(a))
def rotation(a):return ((cos(a),-sin(a),0),(sin(a),cos(a),0),(0,0,1))
def place(p,ang=0):return Matrix.Translation(p)@Matrix.Rotation(ang,4,'Z')
class Mesh:
 def __init__(self,title,c,base=(0,0,0),angle=0,parent=None):
  self.title=title;self.c=c;self.base=base;self.angle=angle;self.parent=parent
  self.v=[];self.f=[];self.ms=[];self.ids={};self.uv=[];self.smooth=[]
 def face(self,idx,m,uv=None,soft=False):
  if m not in self.ids:self.ids[m]=len(self.ids)
  if soft:self.smooth.append(len(self.f))
  self.f.append(idx);self.ms.append(self.ids[m])
  if uv is not None:self.uv.extend(uv)
  elif m not in scales:self.uv.extend([(0.,0.)]*len(idx))
  else:
   v=self.v;u=v[idx[0]];a=v[idx[1]];b=v[idx[-1]];n=Vector((a[0]-u[0],a[1]-u[1],a[2]-u[2])).cross(Vector((b[0]-u[0],b[1]-u[1],b[2]-u[2])))
   d=max(range(3),key=lambda j:abs(n[j]));i,j=((1,2),(0,2),(0,1))[d];s=scales[m]
   self.uv.extend((v[k][i]/s,v[k][j]/s) for k in idx)
 def verts(self,vs):
  k=len(self.v);self.v.extend(vs);return k
 def patch(self,p,m,uv=None,soft=False):
  n=self.verts(p);self.face(tuple(range(n,n+len(p))),m,uv,soft)
 def box(self,x,y,z,w,d,h,m,ang=0,tilt=0):
  if min(w,d,h)<=.0001:return
  a=w*.5;b=d*.5;e=h*.5
  vs=((-a,-b,-e),(a,-b,-e),(a,b,-e),(-a,b,-e),(-a,-b,e),(a,-b,e),(a,b,e),(-a,b,e))
  if tilt:
   co=cos(tilt);si=sin(tilt);vs=[(u,v*co-q*si,v*si+q*co) for u,v,q in vs]
  if ang:co=cos(ang);si=sin(ang);k=self.verts([(x+co*u-si*v,y+si*u+co*v,z+q)for u,v,q in vs])
  else:k=self.verts([(x+u,y+v,z+q) for u,v,q in vs])
  for t in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:self.face(tuple(k+p for p in t),m)
 def poly(self,p,z,h,m,cap=None):
  p=list(p)
  if p[-1]==p[0]:p=p[:-1]
  if len(p)<3:return
  if signed(p)<0:p=p[::-1]
  if h<.0001:self.patch([(x,y,z)for x,y in p],m);return
  k=self.verts([(x,y,t)for t in (z,z+h)for x,y in p]);n=len(p)
  self.face(tuple(range(k+n-1,k-1,-1)),m);self.face(tuple(range(k+n,k+2*n)),cap or m)
  for j in range(n):
   a=k+j;b=k+(j+1)%n
   self.face((a,b,b+n,a+n),m)
 def rod(self,a,b,r,m,n=8,r2=None,soft=False):
  if dist(a,b)<.0001:return
  a=Vector(a);b=Vector(b);u=(b-a).normalized();v=u.orthogonal().normalized();w=u.cross(v)
  basis=[(v*cos(tau*i/n)+w*sin(tau*i/n)) for i in range(n)]
  k=self.verts([tuple(a+q*r) for q in basis]+[tuple(b+q*(r if r2 is None else r2))for q in basis])
  self.face(tuple(range(k+n-1,k-1,-1)),m);self.face(tuple(range(k+n,k+2*n)),m)
  for i in range(n):
   c=k+i;d=k+(i+1)%n;self.face((c,d,d+n,c+n),m,soft=soft)
 def cyl(self,x,y,z,r,h,m,n=16,rt=None,soft=False):
  self.rod((x,y,z),(x,y,z+h),r,m,n,rt,soft)
 def line(self,p,w,z,h,m):
  for a,b in zip(p,p[1:]):
   self.box((a[0]+b[0])*.5,(a[1]+b[1])*.5,z+h*.5,dist(a,b)+.015,w,h,m,atan2(b[1]-a[1],b[0]-a[0]))
 def ring(self,x,y,z,r,width,m,n=64,start=0,span=tau):
  for i in range(n):
   a=start+span*i/n;b=start+span*(i+1)/n
   self.patch([(x+t*cos(v),y+t*sin(v),z)for t,v in ((r-width/2,a),(r+width/2,a),(r+width/2,b),(r-width/2,b))],m)
 def loft(self,p,q,m,soft=False,closed=True):
  n=len(p);assert n==len(q)
  k=self.verts(p+q)
  for i in range(n if closed else n-1):
   a=k+i;b=k+(i+1)%n;self.face((a,b,b+n,a+n),m,soft=soft)
 def hip(self,x,y,z,w,d,h,m='slate',ang=0):
  sk=.35
  a=w*.5;b=d*.5
  p=[(-a,-b),(a,-b),(a,b),(-a,b)]
  hh=min(a,b)-sk
  q=[(-a+hh,-b+hh),(a-hh,-b+hh),(a-hh,b-hh),(-a+hh,b-hh)]
  to=lambda p,t:[(x+u*cos(ang)-v*sin(ang),y+u*sin(ang)+v*cos(ang),z+t) for u,v in p]
  self.loft(to(p,0),to(q,h),m);self.patch(to(q,h),m)
  self.box(x,y,z-.16,w,d,.33,'light',ang)
  self.box(x,y,z+h+.06,2*(a-hh)+.15,2*(b-hh)+.15,.15,'coal',ang)
 def finish(self,bevel=0,props=None):
  if not self.v:return None
  geo=bpy.data.meshes.new(self.title)
  geo.from_pydata(self.v,[],self.f)
  for m in self.ids:geo.materials.append(mats[m])
  geo.polygons.foreach_set('material_index',np.asarray(self.ms,dtype=np.int32))
  if self.smooth:
   soft=np.zeros(len(self.f),dtype=bool);soft[self.smooth]=True;geo.polygons.foreach_set('use_smooth',soft)
  if set(self.ids).intersection(scales):
   uvs=geo.uv_layers.new(name='建筑 UV',do_init=False)
   uvs.data.foreach_set('uv',np.asarray(self.uv,dtype=np.float32).ravel())
  geo.update()
  ob=link(bpy.data.objects.new(self.title,geo),self.c)
  ob.location=self.base;ob.rotation_euler[2]=self.angle
  if self.parent:ob.parent=self.parent
  if props:
   for k,v in props.items():ob[k]=v
  if bevel:
   mod=ob.modifiers.new('细部倒角 · Edge','BEVEL');mod.width=bevel;mod.segments=2;mod.limit_method='ANGLE';mod.harden_normals=True
  self.v=[];self.f=[];self.ms=[];self.uv=[];self.smooth=[];self.ids={}
  return ob
def info(b):
 return {'建筑名':b['name'],'OSM_way':b['id'],'建模等级':b['grade'],'参考层数':b['floors'],'高度依据':b['height_ref'],'平面面积 m²':b['area']}
def group_for(b,root):
 c=col(str(b['id'])[-5:]+' · '+b['name'],root)
 c['轮廓来源']='OSM way '+str(b['id']);return c
fonts={}
def label(c,title,txt,x,y,z,w,h,m='brass',ang=0,vertical=False,calligraphy=False,flat=False,depth=.055):
 # Convert lettering to actual outline geometry so the project has no system font dependency.
 key='STXINGKA.TTF' if calligraphy else 'simkai.ttf'
 if key not in fonts:
  f=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/key
  if not f.exists():f=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/'simhei.ttf'
  fonts[key]=bpy.data.fonts.load(str(f)) if f.is_file() else bpy.data.fonts.get('Bfont')
 font=fonts[key]
 data=bpy.data.curves.new(title,'FONT');data.body='\n'.join(txt) if vertical else txt
 if font:data.font=font
 data.resolution_u=3;data.align_x='CENTER';data.align_y='CENTER';data.space_line=1.2;data.space_character=1.08;data.extrude=.008
 o=link(bpy.data.objects.new('tmp',data),c)
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg)
 mesh=bpy.data.meshes.new_from_object(ev,depsgraph=dg)
 bpy.data.objects.remove(o,do_unlink=True);bpy.data.curves.remove(data)
 n=len(mesh.vertices)
 if n<3:raise RuntimeError('Missing font: '+txt)
 xyz=np.empty(n*3,dtype='f');mesh.vertices.foreach_get('co',xyz);xyz=xyz.reshape((-1,3))
 low=xyz.min(axis=0);high=xyz.max(axis=0);xyz-=(high+low)*.5;xyz*=np.array([w,h,depth])/np.maximum(high-low,.00001)
 mesh.vertices.foreach_set('co',xyz.ravel());mesh.materials.append(mats[m]);mesh.name=title
 ob=link(bpy.data.objects.new(title,mesh),c);ob.location=(x,y,z);ob.rotation_euler=(0 if flat else pi/2,0,ang);ob['铭文']=txt
 return ob
def pane():
 return choice(('blue','blue','night','night','cyan','blue','night','blue','cyan','blind'))
def facade_strip(M,a,b,z,height,depth,material,back=0):
 x,y=a;u,v=b;length=dist(a,b)
 if length<.04:return
 nx=(v-y)/length;ny=(x-u)/length
 M.box((x+u)/2+nx*back,(y+v)/2+ny*back,z+height/2,length,depth,height,material,atan2(v-y,u-x))
def panel(M,cx,cy,z,w,h,ang,material,off=.01):
 ex,ey=cos(ang),sin(ang)
 x=cx+off*ey;y=cy-off*ex
 u=w*.5*ex;v=w*.5*ey
 M.patch([(x-u,y-v,z),(x+u,y+v,z),(x+u,y+v,z+h),(x-u,y-v,z+h)],material)
