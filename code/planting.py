"""Near-field flora from selected CC0 Poly Haven specimens. Two distances share the same planting plan."""
from craft import *
from adapt import assembled
from arbor import clump
D=ROOT/'assets'/'plant'
kit=np.load(D/'kit.npz',allow_pickle=False)
def surface(name,cut=True):
 if name in mats:return name
 color0='608139' if cut else '755640'
 m=mat(name,'近景林木 · '+name,color0,.76 if cut else .89)
 m.use_backface_culling=False
 nt=m.node_tree;N=nt.nodes;L=nt.links
 bs=N['Principled BSDF'];bs.inputs['Specular IOR Level'].default_value=.22
 if cut:
  try:m.surface_render_method='DITHERED'
  except Exception:pass
 for ch in (['diff','alpha'] if cut else ['diff']):
  file=next(D.glob(name+'_'+ch+'_1k.*'));im=bpy.data.images.load(str(file),check_existing=True)
  im.name='Flora / '+name+'_'+ch;im.pack()
  t=N.new('ShaderNodeTexImage');t.image=im;t.name=ch;t.location=(-708,280 if ch=='diff' else -105)
  if ch=='diff':
   L.new(t.outputs[0],bs.inputs['Base Color'])
   if cut:
    L.new(t.outputs[0],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=.093
  else:
   im.colorspace_settings.name='Non-Color'
   mask=N.new('ShaderNodeMath');mask.operation='GREATER_THAN';mask.inputs[1].default_value=.349;mask.location=(-325,-178)
   L.new(t.outputs[0],mask.inputs[0]);L.new(mask.outputs[0],bs.inputs['Alpha'])
 m['来源']='Poly Haven · CC0 1.0';m['plant']=name
 return name
def sample(k):
 return tuple(kit[k+'_'+i]for i in 'vilu')
def foliage(key,c,lite=False):
 base='https://polyhaven.com/a/'
 if key!='canopy':
  s=key[:-1]
  v,i,l,uv=sample(key);slots=np.zeros(len(l),'i');m=[surface(s)]
 else:
  s='jacaranda_tree'
  m=[surface('jacaranda_tree_trunk',False),surface('jacaranda_tree_branches',False),surface('jacaranda_tree_leaves')]
  vv=[];ii=[];ll=[];uu=[];ss=[];count=0
  for n,name in enumerate(['jacaranda_tree0','twigs']):
   v,i,l,uv=sample(name)
   if lite:
    # Preserve the largest branching silhouette, grouping nearby bark vertices.
    first,inv=np.unique(np.rint(v/(.166 if n==0 else .289)),axis=0,return_index=True,return_inverse=True)[1:]
    indices=inv.ravel()[i];start=np.cumsum(l)-l;keep=np.zeros(len(l),bool)
    for num in np.unique(l):
     tri=indices[start[l==num,None]+np.arange(num)]
     keep[l==num]=(np.diff(np.sort(tri,axis=1),axis=1)>0).all(axis=1)
    chosen=np.repeat(keep,l);uv=uv[chosen];l=l[keep]
    kept,i=np.unique(indices[chosen],return_inverse=True);v=v[first[kept]];i=i.ravel()
   vv.append(v);ii.append(i+count);ll.append(l);uu.append(uv);ss.append(np.full(len(l),n));count+=len(v)
  rng=np.random.default_rng(2905)
  pts=kit['scatter'];cells=np.unique(np.rint(pts/(1.11 if lite else .353)),axis=0,return_index=True)[1]
  pos=pts[cells];length=len(pos)
  # Two low-curvature leaflets per sampled volume, preserving the source's uneven crown.
  # Each leaflet uses its matching alpha-masked portion of the original atlas.
  for d in range(1 if lite else 2):
   a=rng.uniform(-pi,pi,length)
   up=rng.uniform(-.66,.83,length);axis=np.stack([np.cos(a),np.sin(a),up],axis=1);axis/=np.linalg.norm(axis,axis=1)[:,None]
   side=np.stack([np.sin(a),-np.cos(a),rng.uniform(-1.7,1.7,length)],axis=1)
   side-=np.sum(side*axis,axis=1)[:,None]*axis;side/=np.linalg.norm(side,axis=1)[:,None]
   radius=rng.uniform(.41,.75,length)*(2.42 if lite else 1.)
   A=axis*radius[:,None];B=side*(radius*.545)[:,None]
   C=pos+rng.normal(0,.096,(length,3))
   lift=np.zeros_like(C);lift[:,2]=rng.uniform(-.13,.16,length)
   # UV coordinates of the long upper leaflet in the Jacaranda atlas.
   block=np.stack([C-A-B,C-B+lift,C+A-B,C+A+B,C+B+lift,C-A+B],axis=1).reshape(-1,3)
   faces=(np.arange(length)[:,None]*6+np.array([0,1,4,5,1,2,3,4])[None,:]+count)
   uv=np.tile(np.array([[.137,.526],[.568,.526],[.568,.991],[.137,.991],[.568,.526],[.998,.526],[.998,.991],[.568,.991]]),(length,1))
   vv.append(block);ii.append(faces.ravel());ll.append(np.full(length*2,4));uu.append(uv);ss.append(np.full(length*2,2));count+=len(block)
  v=np.vstack(vv);i=np.concatenate(ii);l=np.concatenate(ll);uv=np.vstack(uu);slots=np.concatenate(ss)
  # Treat this as a foliage silhouette, not a species survey. Narrow the crown to suit an avenue.
  v[:,0]*=.791;v[:,1]*=.741
 ob=assembled('苗圃 / '+key,c,v,i,l,slots,m,source='Poly Haven · CC0 · '+base+s)
 ob.data.uv_layers.new(name='原始叶片图集',do_init=False).data.foreach_set('uv',np.asarray(uv,'f').ravel())
 if key=='canopy':
  ob.data.polygons.foreach_set('use_smooth',(slots<2))
 ob['改动']='树冠按枝叶密度重采样，近景以叶片图集表现。灌木与花丛筛选细节等级后重新排布。'
 return ob
def specimen(key,c):
 extras=np.load(D/'specimens.npz',allow_pickle=False)
 name='potted_plant_02' if key=='potted' else key[:-1]
 def read(j):return tuple(extras[name+str(j)+'_'+t] for t in 'vilu')
 if key=='potted':
  v,i,l,uv=read(0);v2,i2,l2,uv2=read(1)
  slots=np.concatenate([np.zeros(len(l),'i'),np.ones(len(l2),'i')])
  names=[surface(name+'_pot',False),surface(name+'_leaves')]
  i=np.concatenate((i,i2+len(v)));l=np.concatenate((l,l2));v=np.vstack((v,v2));uv=np.vstack((uv,uv2))
 else:
  v,i,l,uv=read(int(key[-1]));slots=np.zeros(len(l),'i');names=[surface(name)]
 ob=assembled('绿化 / '+name,c,v,i,l,slots,names,source='Poly Haven · CC0 · https://polyhaven.com/a/'+name)
 ob.data.uv_layers.new(name='植物图集',do_init=False).data.foreach_set('uv',np.asarray(uv,'f').ravel())
 ob['改动']='提取姿态、选配花盆和叶片、简化材质、适配校园植物尺度'
 return ob
def install(parent,proof=False):
 c=col('10  ·  近景绿化与花境',parent)
 trees=col('01 / 乔木 · 广场和滨水',c);bush=col('02 / 灌木 · 花坛',c);flower=col('03 / 时花 · 阶前和湖畔',c)
 R=random.Random(22451);U=R.uniform
 bank={};counts={};positions=[]
 def put(key,p,size=1.,a=None):
  cl=trees if key=='canopy' else bush if key.startswith('shrub') else flower
  if key not in bank:
   ob=specimen(key,cl) if key.startswith(('fern_','grass_medium','potted'))else foliage(key,cl);bank[key]=ob;counts[key]=0
  else:ob=link(bank[key].copy(),cl)
  counts[key]+=1
  cat='树冠' if key=='canopy'else '矮灌' if cl==bush else '时花'
  ob.name='近景 · '+cat+' · %s · %03d'%(key[-1],counts[key])
  ob.location=p;ob.rotation_euler.z=U(0,tau) if a is None else a
  ob.scale=size if isinstance(size,tuple)else (size,)*3
  ob['prototype']='plant_'+key;ob['类别']=cat
  return ob
 def tree(x,y,z,h,r=1):
  sc=h/19.32;put('canopy',(x,y,z-.075),(sc*r*U(.91,1.07),sc*r*U(.89,1.06),sc))
  positions.append([x,y,z,h])
 def shrub(x,y,z,m=1):
  return put('shrub_02'+str(R.randrange(3)),(x,y,z-.025),m)
 def bloom(x,y,z,scale=1):
  key=R.choice(['flower_empodium1','flower_gazania2','flower_gazania0','flower_empodium0','flower_gazania1'])
  put(key,(x,y,z),scale)
 M=Mesh('花坛 · 低矮绿篱与壤土',c)
 for side in [-1,1]:
  for y in [-57.03,-67.03]:
   for j,u in enumerate([20.5,28.,38.,49.,59.,68.]):
    x=-.084+u*side
    M.box(x,y,1.679,5.14,4.98,.154,'hedge')
    tree(x,y,1.67,U(7.45,10.9)if j else 7.83,.823 if j<2 else 1.05)
    for q in range(9):
     a=q*tau/9;shrub(x+1.91*cos(a),y+1.92*sin(a),1.71,U(.37,.86))
  for x,w in [(32.,26.),(61.,23.)]:
   x=x*side-.08
   for y,base in [(-99.43,1.585),(-121.48,1.05),(-127.31,1.055)]:
    M.box(x,y,base+.114,w,2.43,.247,'hedge')
    for j in range(round(w/.935)):
     u=x-w*.5+.51+j*.935
     shrub(u,y+U(-.63,.45),base+.14,U(.53,1.06))
     if y<-125:
      for a in [-.19,.24]:bloom(u+a,y-1.08+U(-.1,.15),base+.234,U(1.68,2.81))
     if j%3==0:
      shrub(u,y+.69,base+.16,U(.49,.83))
      if y>-120:
       for t in [-.35,.25]:bloom(u+t,y-.937,base+.228,U(1.33,2.22))
  for u in [86,99,113]:
   for yy in [-66,-86,-103]:tree(u*side,yy,.77,U(7.2,11.3))
  for j in range(7):
   x=side*(18.1+U(-.87,.64));y=-73.+j*2.4
   shrub(x,y,1.4,U(.9,1.76))
  for j in range(7):
   x=side*(18.4+U(-.6,1.6));y=286.+j*7.83
   tree(x,y,.21,U(7.7,11.2))
   for k in range(4):shrub(x+U(-2.3,2.3),y+U(-3,3),.18,U(.67,1.76))
  for j in range(18):
   x=side*(11.95+U(.0,.72));y=294.52+j*1.62
   shrub(x,y,.183,U(.58,1.13))
  for j in range(12):bloom(side*(10.9+U(-.67,.54)),293.9+j*.44,.20,U(1.47,2.22))
  for j in range(6):
   tree(-5+side*(31+j*5.41),-760.5,.18,U(6.3,9.7),.85)
 for j in range(6):
  tree(234.12,405.99+10.95*j,.145,U(6.9,9.27),.67)
 for j in range(27):shrub(202.5+j,398.9,1.06,U(.62,1.19))
 for x in [-357.2,-339.,-321.2,-303.1,-285.]:
  for y in [288.5,295.43]:
   tree(x,y,.84,U(6.6,8.67),.83)
 for j in range(7):tree(-357.6+j*10.84,344.83,.035,U(5.2,9.22))
 for j in range(31):shrub(-359.05+j*1.93,282.51,1.06,U(.71,1.67))
 for side in [-1,1]:
  for j,(y,z) in enumerate([(-60,5.45),(-65.01,4.53),(-70.01,3.30)]):
   x=side*15.94-.052
   M.box(x,y,z+.082,4.61,4.51,.167,'hedge')
   for m in range(14):
    a=tau*m/14;put('fern_02'+str(m%2),(x+1.81*cos(a),y+1.8*sin(a),z+.169),U(1.08,1.94))
   for m in range(7):shrub(x+U(-1,1),y+U(-1,1),z+.11,U(1.31,2.56))
   for m in range(14):bloom(x-1.8+.279*m,y-2.055+U(-.11,.07),z+.194,U(2.,3.1))
  for x,y,z in [(3.95,-49.44,6.376),(5.79,-49.44,6.376),(8.35,-51.83,6.376),(10.32,-72.64,2.578),(16.18,-75.04,2.58)]:
   put('potted',(side*x-.065,y,z),1.77 if z<3 else 1.54)
  for y in [-99.45,-121.5,-127.35]:
   for x,w in [(32.,26.),(61.,23.)]:
    for m in range(round(w/.684)):
     u=side*(x-w*.5+.36+.684*m)-.07
     put('fern_02'+str(m%2),(u,y+U(-.37,.49),1.803 if y>-108 else 1.28),U(.748,1.622))
  for j in range(14):
   for k in (-1,1):
    y=308.6+side*(10.14+U(-.78,.78))
    x=(8.33+.52*j)*k
    put('grass_medium_010',(x,y,.196),U(2.,4.11))
  for i in range(17):
   x=side*10.46+U(-1.17,1.22);y=297.76+1.353*i
   put('fern_021',(x,y,.21),U(.93,1.83))
 for x0,y0 in [(596.24,-663.13),(661.5,-663.33),(596.72,-598.62),(661.53,-598.68),(731.76,-664.01),(797.4,-664.71),(732.36,-600.01),(797.81,-600.3)]:
  for sign in [-1,1]:
   for dx in [-19.11,18.81]:
    x=x0+dx;y=y0+sign*6.85
    tree(x-3.12,y,.824,U(5.33,6.94),.752)
    for j in range(6):put('fern_020',(x+.87*j-1.86,y+.2*sign,.927),U(1.31,1.94))
 for x,y,a in plan['public']['decks']:
  for sign in [-1,1]:
   for j in range(15):
    u,v=xy((sign*(9.41+.47*j),U(-3.21,-1.36)),a)
    put('grass_medium_010',(x+u,y+v,.036),U(2.96,5.24))
  for j in range(18):
   u,v=xy((U(-8.25,8.25),U(-6.31,-4.14)),a)
   put('fern_02'+str(j%2),(x+u,y+v,.057),U(1.04,1.84))
 from neighborhood import portals
 for side in [-1,1]:
  edges=[-409.3,-433.54,-454.09,-475.57,-498.47,-520.4,-541.63,-562.05,-580.07]
  for i,(top,bottom)in enumerate(zip(edges,edges[1:])):
   xp=-4.258+side*(16.28 if i in (3,4)else 13.51)
   for j in range(12):
    y=bottom+2.87+j*(top-bottom-5.74)/11
    put('shrub_021',(xp+side*U(1.94,2.45),y,.426),(U(1.193,1.65),U(1.24,1.7),U(.391,.68)))
 for key in ['meiyuan','juyuan','taoyuan']:
  cx,cy,w,z,stair=portals[key]
  for side in [-1,1]:
   a=cx+(w*.5+1.815)*side
   for j in range(5):shrub(a+U(-.6,.6),cy-1.32+U(-.27,.27),.777,U(.67,1.09))
   for j in range(8):bloom(a-.78+.222*j,cy-1.884+U(-.1,.1),.795,U(1.81,2.86))
 for key in ['cse','jinzhi','tian','e2','soft']:
  cx,cy,w,z,stair=portals[key]
  for side in [-1,1]:
   a=cx+side*(w*.5+1.04)
   put('potted',(a,cy-1.103,.126),1.71)
 for side in [-1,1]:
  for j,y in enumerate([-448,-465,-488,-509,-531,-552]):
   for i in range(9):
    u=(16.28 if j in (2,3)else 13.51)*side-4.258
    put('fern_020',(u-side*2.28,y+(i-4)*.927,.492),U(1.14,1.77))
 M.finish()
 (WORK/'gardens.json').write_text(json.dumps({'counts':counts,'canopy':positions},ensure_ascii=False),'utf8')
 log('gardens',counts)
