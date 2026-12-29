"""Post-process the Blender export for glTF. Restore foliage as native GPU instances.
This module preserves the OSM ids, Chinese object names and hierarchy of Blender's building meshes.
"""
from pathlib import Path
import json, struct, math, random, ast
import numpy as np
from math import pi,tau,cos,sin
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1];WORK=ROOT/'work';BUILD=ROOT/'build'
def read_glb(path):
 with open(path,'rb')as f:
  magic,version,total,length,tag=struct.unpack('<4sIII4s',f.read(20))
  assert magic==b'glTF'and version==2 and total==path.stat().st_size and tag==b'JSON'
  d=json.loads(f.read(length));bn,t=struct.unpack('<I4s',f.read(8));assert t==b'BIN\0'
  data=f.read(bn);assert len(data)==bn
 return d,data
def write_glb(path,g,binary):
 g['buffers']=[{'byteLength':len(binary)}]
 data=json.dumps(g,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf8')
 data+=b' '*(-len(data)%4);binary+=b'\x00'*(-len(binary)%4)
 with open(path,'wb')as f:
  f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(data)+len(binary),len(data),b'JSON'));f.write(data)
  f.write(struct.pack('<I4s',len(binary),b'BIN\0'));f.write(binary)
 print(path.name,path.stat().st_size)
def foliage(kind,variant):
 # Static low detail trees for glTF use textured branch cards, not closed ellipsoids.
 R=random.Random(5723+41*list(palette).index(kind)+variant);U=R.uniform
 bark=[];bn=[];bi=[];leaves=[];ln=[];li=[];uv=[]
 pine=kind=='杉木';willow=kind=='垂柳'
 def wood(a,b,r,h):
  x,y,z=a;X,Y,Z=b;k=len(bark)
  for p,q,t,w in [(x,y,z,r),(X,Y,Z,h)]:
   for j in range(5):
    u=j*tau/5;bark.append((p+w*cos(u),t,-q-w*sin(u)));bn.append((cos(u),0,-sin(u)))
  for j in range(5):
   A=k+j;B=k+(j+1)%5;bi.extend([A,B,B+5,A,B+5,A+5])
 wood((0,0,0),(0,0,8.45),.199,.039)
 def sprig(x,y,z,dir,roll,slant,r,w):
  k=len(leaves);u0=cos(dir);v0=sin(dir)
  a=(u0*cos(slant),v0*cos(slant),sin(slant));b=(-v0*cos(roll)-u0*sin(roll)*sin(slant),u0*cos(roll)-v0*sin(roll)*sin(slant),cos(slant)*sin(roll))
  # Symmetric crown lighting with per-card normals biased to the sky.
  nx=.25*x+.098*u0;ny=.25*y+.098*v0;nz=(z-4.78)*.32+.43;length=math.sqrt(nx*nx+ny*ny+nz*nz)or 1
  for s,t in [(-r,-w),(r,-w),(r,w),(-r,w)]:
   leaves.append((x+s*a[0]+t*b[0],z+s*a[2]+t*b[2],-y-s*a[1]-t*b[1]))
   ln.append((nx/length,nz/length,-ny/length))
  uv.extend([(.625,.809),(.625,.439),(.988,.439),(.988,.809)] if pine else [(.137,.473),(.999,.473),(.999,.012),(.137,.012)])
  li.extend([k,k+1,k+2,k,k+2,k+3])
 for j in range(12):
  u=j/11;a=2.39996*j+U(-.19,.19)+variant*1.19
  radius=U(.86,1.12)*((1.36-1.15*u)if pine else 2.06*(1-.85*u)*(.78 if kind=='金叶'else 1.18 if willow else 1.))
  x=radius*cos(a);y=radius*sin(a);z=(2.16+6.86*u if pine else 4.34+4.32*u)+U(-.54,.39)
  wood((0,0,z-(.41 if pine else 2.09)),(x,y,z),.101,.037)
  for k in range(11):
   b=tau*k/11+U(-.64,.64);amp=U(.21,1.45)*(1.-.45*u)*(.61 if pine else 1)
   r=U(.845,1.451)*(.75 if pine else 1.)
   sprig(x+amp*cos(b),y+amp*sin(b),z+U(-.58,.91),b,U(-1.53,1.53),U(-.66,.8) if not pine else U(.1,.96),r,r*(.931 if pine else .66))
  if willow and j<8:
   for v in range(6):
    b=a+U(-.53,.53);sprig(x+.89*cos(b),y+.89*sin(b),z-1.19,b,U(-1.48,1.48),-1.36,1.618,.421)
 return (bark,bn,bi,None),(leaves,ln,li,uv)
def access(g,binary,values,dtype,ty,target=None,normalize=False,lim=False):
 arr=np.asarray(values,dtype=dtype);v={'buffer':0,'byteOffset':len(binary),'byteLength':arr.nbytes}
 if target:v['target']=target
 g['bufferViews'].append(v);binary.extend(arr.tobytes());binary.extend(b'\0'*(-len(binary)%4))
 a={'bufferView':len(g['bufferViews'])-1,'componentType':{'<f4':5126,'<u2':5123,'<u4':5125,'u1':5121}[dtype],'count':len(arr),'type':ty}
 if normalize:a['normalized']=True
 if lim:
  a['min']=np.atleast_1d(arr.min(axis=0)).tolist();a['max']=np.atleast_1d(arr.max(axis=0)).tolist()
 g['accessors'].append(a)
 return len(g['accessors'])-1
def core(g,raw):
 oldviews=g['bufferViews'];oldacc=g['accessors']
 g['accessors']=[];g['bufferViews']=[]
 vmap={};amap={};binary=bytearray()
 def copyview(i):
  if i not in vmap:
   v=oldviews[i].copy();offset=v.get('byteOffset',0)
   v['byteOffset']=len(binary);binary.extend(raw[offset:offset+v['byteLength']])
   binary.extend(b'\0'*(-len(binary)%4));vmap[i]=len(g['bufferViews']);g['bufferViews'].append(v)
  return vmap[i]
 def copyaccess(i):
  if i not in amap:
   a=oldacc[i].copy()
   a['bufferView']=copyview(a['bufferView'])
   amap[i]=len(g['accessors']);g['accessors'].append(a)
  return amap[i]
 # Preserve original tangent normal maps. Only procedural colour maps need gamma conversion.
 rows=json.loads((WORK/'maps/index.json').read_text('utf8'))
 for im in g['images']:
  if im['name'] not in rows:
   im['bufferView']=copyview(im['bufferView']);continue
  pix=(WORK/'maps'/rows[im['name']]).read_bytes()
  im['bufferView']=len(g['bufferViews']);im['mimeType']='image/png'
  g['bufferViews'].append({'buffer':0,'byteOffset':len(binary),'byteLength':len(pix)})
  binary.extend(pix);binary.extend(b'\0'*(-len(binary)%4))
 for m in g['materials']:
  if m.get('name','').startswith('近景林木') and m.get('alphaMode')=='BLEND':
   m.update(alphaMode='MASK',alphaCutoff=.37,doubleSided=True)
  if 'normalTexture' in m:
   tex=g['textures'][m['normalTexture']['index']]
   assert 'nor_gl'in g['images'][tex['source']]['name']
 for m in g['meshes']:
  for p in m['primitives']:
   if 'normalTexture' not in g['materials'][p['material']]:p['attributes'].pop('TANGENT',None)
   if not g['materials'][p['material']]['pbrMetallicRoughness'].get('baseColorTexture'):
    p['attributes'].pop('TEXCOORD_0',None)
   for k,i in list(p['attributes'].items()):p['attributes'][k]=copyaccess(i)
   p['indices']=copyaccess(p['indices'])
 return binary
def canopy(g,binary,plan):
 groups=defaultdict(list)
 for x,y,h,k,j,a in plan['trees']:groups[k,j].append((x,y,h,a))
 inst='EXT_mesh_gpu_instancing';g.setdefault('extensionsUsed',[]).append(inst)
 g.setdefault('extensionsRequired',[]).append(inst)
 ma=len(g['materials'])
 g['materials'].append({'name':'林相 · 树干','pbrMetallicRoughness':{'metallicFactor':0,'roughnessFactor':.84,'baseColorFactor':[.139,.071,.042,1]}})
 # Bake fir branch cards separately. The diffuse+opacity image for deciduous trees is shared with near plantings.
 leaf=next(m['pbrMetallicRoughness']['baseColorTexture']['index'] for m in g['materials'] if m['name'].endswith('jacaranda_tree_leaves'))
 pic=(WORK/'maps'/'Atlas_fir.png').read_bytes()
 g['images'].append({'bufferView':len(g['bufferViews']),'name':'Fir · Poly Haven','mimeType':'image/png'})
 g['bufferViews'].append({'buffer':0,'byteOffset':len(binary),'byteLength':len(pic)})
 binary.extend(pic);binary.extend(b'\0'*(-len(binary)%4))
 fir=len(g['textures']);g['textures'].append({'source':len(g['images'])-1,'sampler':g['textures'][leaf].get('sampler',0)})
 hues={'香樟':(.737,1,.692),'朴树':(.936,1,.527),'垂柳':(.863,1,.614),'杉木':(.617,1,.8),'乌桕':(1,.255,.141),'金叶':(1,.623,.196)}
 colors={}
 for kind,hue in hues.items():
  t=fir if kind=='杉木'else leaf;colors[kind]=len(g['materials'])
  g['materials'].append({'name':'林相 · 树冠 · '+kind,'alphaMode':'MASK','alphaCutoff':.318,'doubleSided':True,'pbrMetallicRoughness':{'metallicFactor':0,'roughnessFactor':.85,'baseColorTexture':{'index':t},'baseColorFactor':[*hue,1.]}})
 for (k,j),items in groups.items():
  title='林相 / '+k+' '+str(j+1);mesh={'name':title,'primitives':[]}
  for v,n,idx,uv in foliage(k,j):
   attrs={'POSITION':access(g,binary,v,'<f4','VEC3',34962,lim=True),'NORMAL':access(g,binary,n,'<f4','VEC3',34962)}
   if uv is not None:attrs['TEXCOORD_0']=access(g,binary,uv,'<f4','VEC2',34962)
   mesh['primitives'].append({'attributes':attrs,'indices':access(g,binary,idx,'<u2','SCALAR',34963),'material':ma if uv is None else colors[k]})
  g['meshes'].append(mesh)
  pos=[[x,.012,-y]for x,y,h,a in items]
  rot=[[0,sin(a/2),0,cos(a/2)]for x,y,h,a in items]
  scale=[[h*.1]*3 for x,y,h,a in items]
  poses={key:access(g,binary,d,'<f4',t,34962)for key,d,t in [('TRANSLATION',pos,'VEC3'),('ROTATION',rot,'VEC4'),('SCALE',scale,'VEC3')]}
  g['scenes'][0]['nodes'].append(len(g['nodes']))
  g['nodes'].append({'name':title,'mesh':len(g['meshes'])-1,'extensions':{inst:{'attributes':poses}}})
def amenities(g,binary):
 items=json.loads((WORK/'instance-plan.json').read_text('utf8'))
 for node in g['nodes']:
  key=node.get('extras',{}).get('分组原型')
  if not key:continue
  assert not any(k in node for k in ('matrix','translation','rotation','scale'))
  rows=items.pop(key)
  pos=[[x,z,-y]for x,y,z,*rest in rows]
  rot=[[0,sin(a/2),0,cos(a/2)]for x,y,z,a,*rest in rows]
  scale=[[i,k,j]for x,y,z,a,i,j,k in rows]
  attrs={key:access(g,binary,d,'<f4',t,34962) for key,d,t in [('TRANSLATION',pos,'VEC3'),('ROTATION',rot,'VEC4'),('SCALE',scale,'VEC3')]}
  node['name']='细节 / '+key;node['extensions']={'EXT_mesh_gpu_instancing':{'attributes':attrs}}
 assert not items,sorted(items)
if __name__=='__main__':
 plan=json.loads((ROOT/'data'/'campus.json').read_text('utf8'))
 palette=ast.literal_eval((ROOT/'code'/'arbor.py').read_text('utf8').split('species=')[1].split('def leaves')[0].strip())
 g,raw=read_glb(WORK/'shell.glb')
 binary=core(g,raw);del raw
 canopy(g,binary,plan)
 amenities(g,binary)
 write_glb(BUILD/'九龙湖校区.glb',g,binary)
