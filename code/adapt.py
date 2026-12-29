"""Modular static meshes reworked from dongbaiwei's CC BY 4.0 scene, and Poly Haven CC0.
Only positions, face indices and material slot names are read. Coordinates are metric, Z up.
"""
from craft import *
src=ROOT/'assets'
meta=json.loads((src/'architecture.json').read_text('utf-8'))
arc=np.load(src/'architecture.npz',allow_pickle=False)
credit='© dongbaiwei · 东南大学九龙湖校区数字重建 v1.0.0 · CC BY 4.0 · https://github.com/dongbaiwei/SEU-Jiulonghu'
# Replace the donor palette with the local exterior shaders and apply real-world UV scale.
mapping={}
for key,title in {
 'stone':'暖灰 墙脚 Beige Cream', 'snow':'暖白石 象牙 亭石 亭石白 Ivory', 'concrete':'水泥 亭石影 石影 露台 亭石脚 Base',
 'concrete2':'暗缝 墙缝 石牌 Stone', 'frame':'竖梃 黑钛 蓝钢 Slate Pewter', 'tile2':'广场 花岗岩',
 'tile':'地砖', 'light':'雪铝 Pale','bronze':'古铜带 Bronze 铜脊', 'brass':'铜字 字金 Amber', 'silver':'铝边 格栅 Zinc',
 'bark':'树干 亭木背 棕', 'deck':'亭木 亭木亮', 'rust':'锈铜 赤陶 Clay 亭木榫', 'ochre':'嵌石',
 'blue':'蓝玻璃 玻璃 高窗 Glass Blue', 'night':'深蓝玻璃 背光窗 缝 店面', 'cyan':'青玻璃 反射玻璃 钢蓝玻璃',
 'blind':'灰玻璃 暖窗 入口透光 透光中庭', 'lamp':'门灯 灯', 'teal':'青绿 叶绿侧面','lime':'雾绿 叶绿竖板',
 'lawn':'中轴草甸','hedge':'黄杨 Hedge','香樟0':'深叶','香樟1':'青叶 Sage','朴树2':'嫩叶','flame':'红花'
}.items():
 for s in title.split():mapping[s]=key
remap={
 'pavilion':{'亭石':'limestone','亭石白':'snow','亭石影':'stone','暗缝':'concrete2'},
 'social':{'暖灰':'silver','暖白石':'snow','雪铝':'light','背光窗':'steelglass','玻璃':'blue','灰玻璃':'steelglass','反射玻璃':'cyan'},
 'terrace':{'暖灰':'silver','反射玻璃':'steelglass','暖窗':'cyan','雪铝':'light','暖白石':'snow','玻璃':'blue','竖梃':'al'},
 'crest':{'锈铜':'coral','铜脊':'ox','赤陶':'coral'},
 'library':{'暖白石':'limestone','象牙':'snow','暖灰':'stone','钢蓝玻璃':'steelglass','反射玻璃':'cyan','玻璃':'blue'},
 'entry':{'暖白石':'limestone','铜字':'gilded','缝':'shadow'},
 'green':{'青绿':'teal','青玻璃':'aquaglass','雾绿':'frost','叶绿竖板':'lime'},
 'bio':{'青玻璃':'aquaglass','玻璃':'steelglass','叶绿竖板':'lime','叶绿侧面':'teal','青绿':'frost'},
 'tablet':{'石牌':'frame','字金':'gilded'},
 'court':{'墙脚':'concrete','暖灰':'stone','广场':'tile2','地砖':'tile','蓝钢':'silver','黄杨':'香樟1','嫩叶':'朴树1'},
 'coffer':{'亭木':'cedar','亭木背':'bronze','亭木亮':'caramel','亭木榫':'ox'},
}
def arrays(k):
 return [arc[k+'_'+i]for i in ('v','i','l','m')]
def assembled(title,c,v,idx,length,mid,ids,base=(0.,0.,0.),props=None,source=credit):
 v=np.asarray(v,dtype='f');idx=np.asarray(idx,dtype='i');length=np.asarray(length,dtype='i');mid=np.asarray(mid,dtype='i')
 geo=bpy.data.meshes.new(title)
 geo.vertices.add(len(v));geo.loops.add(len(idx));geo.polygons.add(len(mid))
 geo.vertices.foreach_set('co',(v-np.asarray(base,dtype='f')).ravel())
 geo.loops.foreach_set('vertex_index',idx)
 geo.polygons.foreach_set('loop_start',(np.cumsum(length)-length).astype('i'))
 # Strip repeated palette entries so the GLB preserves material sharing.
 unique=list(dict.fromkeys(ids))
 for m in unique:geo.materials.append(mats[m])
 geo.polygons.foreach_set('material_index',np.array([unique.index(s) for s in ids],dtype='i')[mid])
 geo.update(calc_edges=True)
 geo.polygons.foreach_set('use_smooth',np.zeros(len(mid),dtype=bool))
 geo.update()
 if set(ids).intersection(scales):
  normals=np.empty(3*len(mid),dtype='f');geo.polygons.foreach_get('normal',normals)
  dim=np.repeat(np.abs(normals.reshape((-1,3))).argmax(axis=1),length)
  scale=np.repeat(np.array([scales.get(s,5.0)for s in ids],dtype='f')[mid],length)
  q=v[idx];uv=np.empty((len(idx),2),dtype='f')
  uv[:,0]=np.where(dim==0,q[:,1],q[:,0])/scale
  uv[:,1]=np.where(dim==2,q[:,1],q[:,2])/scale
  geo.uv_layers.new(name='米制石材与分缝',do_init=False).data.foreach_set('uv',uv.ravel())
 ob=link(bpy.data.objects.new(title,geo),c);ob.location=base
 for k,value in (props or {}).items():ob[k]=value
 ob['几何来源']=source
 ob['改动']='静态化、按校园中轴配准、重做材质和纹理坐标、合并同材质分组、增加周边细节'
 return ob
def piece(k,c,num=1,b=None,offset=(0.,0.,0.),drop=(),only=(),rename=None):
 f=meta[k];v,idx,length,mid=arrays(k)
 v=v+np.array(offset,dtype='f')
 ids=[x.split(' · ')[-1]for x in f['mats']]
 if only or drop or k=='entry':
  mask=np.array([x not in drop and (not only or x in only) for x in ids])[mid]
  if k=='entry':
   # The upstream CC BY mesh uses a solid canopy. Remove precisely its slab and
   # underside decoration from the hash-pinned asset, then rebuild the paired light slots.
   assert ids[mid[204]]=='暖白石' and ids[mid[656]]=='缝'
   mask[204:656]=False
  keep=idx[np.repeat(mask,length)];which,sub=np.unique(keep,return_inverse=True);v=v[which];idx=sub.ravel().astype('i');length=length[mask];mid=mid[mask]
  indexes,mid=np.unique(mid,return_inverse=True);ids=[ids[t]for t in indexes]
 groups=[remap.get(k,{}).get(key,mapping.get(key)) for key in ids]
 assert None not in groups,(k,list(zip(ids,groups)))
 name='%02d / '%num+(rename or f['name'])
 base=(*b['xy'],0) if b else (*list(np.mean([v.max(0),v.min(0)],axis=0)[:2]),0)
 ob=assembled(name,c,v,idx,length,mid,groups,base,info(b) if b else None)
 ob['构件编号']=k
 return ob
def library(root):
 b=catalog[300030310];c=group_for(b,root)
 piece('library',c,1,b,rename='李文正图书馆 · 四角塔、柱列与内院')
 piece('crown',c,2);piece('entry',c,3);piece('steps',c,4,drop=('青叶',));piece('court',c,5,drop=('树干','青叶','深叶','嫩叶','蓝钢','门灯','红花','黄杨'))
 M=Mesh('06 / 双开缝雨棚 · 天光、金属线槽与嵌灯',c,(-.044,-51.23,0),-.00118)
 for x,w in [(-11.026,4.93),(0,9.318),(11.026,4.93)]:
  M.box(x,0,13.621,w,9.553,1.054,'limestone')
  M.box(x,0,14.166,w,.995*9.553,.046,'concrete')
  for j in range(-2,3):
   u=x+j*w/5
   M.box(u,0,13.08,.106,9.35,.034,'frame')
   for y in (-3.66,-.98,2.5):
    M.cyl(u,y,13.023,.106,.056,'frame',12)
    M.cyl(u,y,13.014,.073,.027,'lamp',10)
  for j in range(-2,3):
   M.box(x+(j+.39)*w/5,-4.782,13.63,.023,.029,1.008,'concrete')
 for s in [-1,1]:
  M.box(6.613*s,-4.391,13.621,3.904,.777,1.054,'limestone')
  M.box(6.613*s,3.857,13.621,3.91,1.831,1.054,'limestone')
  for j in range(6):M.box(s*(5.06+.593*j),3.711,13.01,.082,1.411,.176,'al')
  M.box(6.613*s,2.954,13.448,3.903,.067,.418,'silver')
 M.finish()
 M=Mesh('07 / 门厅 · 双扇玻璃门与不锈钢拉手',c)
 for j in range(-3,4):
  x=-.045+j*1.62
  M.box(x,-48.177,7.995,1.58,.073,3.21,'blue' if j%2 else 'steelglass')
  for s in (-1,1):
   M.box(x+s*.775,-48.25,7.96,.056,.081,3.17,'al')
   M.box(x+s*.41,-48.28,7.54,.74,.024,.054,'gilded')
   M.box(x+s*.252,-48.36,7.65,.037,.05,.86,'silver')
   for z in (7.33,7.97):M.box(x+s*.252,-48.31,z,.042,.14,.045,'silver')
  for z in (6.403,9.591):M.box(x,-48.23,z,1.62,.12,.081,'al')
 for s in (-1,1):
  M.box(7.36*s,-48.06,7.58,1.33,.16,1.93,'frame')
  M.box(7.36*s,-48.158,7.58,1.225,.057,1.822,'tile2')
  for j in range(6):M.box(7.36*s,-48.192,7.88-.114*j,.87-.046*(j%2),.018,.037,'ink')
  for j in range(3):M.box(7.36*s,-48.192,7.15-.079*j,.79,.017,.02,'concrete')
  label(c,'门厅 · 告示','开放时间' if s>0 else '读者须知',7.36*s,-48.203,8.18,.91,.23,'ink',depth=.015)
 M.finish()
def pavilion(root):
 b=catalog[1315047648];c=group_for(b,root);x=-.295;y=308.646
 piece('pavilion',c,1,b);piece('coffer',c,2);piece('terraceP',c,3,drop=('树干','青叶','深叶','嫩叶','黄杨'));piece('tablet',c,4)
 M=Mesh('05 / 至善亭 · 年轮铜案与八角回纹',c,(x,y,0))
 for z,r,h,r2,m in [(.807,.88,.071,.88,'bronze'),(.878,.82,.13,.711,'brass'),(1.008,.7,.17,.642,'bronze'),(1.178,.643,.77,.618,'cedar'),(1.948,.63,.239,.88,'bronze'),(2.185,.91,.074,.91,'brass'),(2.259,.913,.041,.906,'bronze')]:
  M.cyl(0,0,z,r,h,m,56,r2)
 for j in range(24):
  a=tau*j/24;M.box(.632*cos(a),.632*sin(a),1.573,.031,.023,.81,'brass',a)
  M.box(.764*cos(a),.764*sin(a),2.306,.069,.014,.014,'gilded',a)
 for k in range(8):
  a=k*pi/4
  for r in (.43,.59):
   M.box(r*cos(a),r*sin(a),2.305,.022,.826*r,.016,'brass',a)
 for r in (.31,.69,.82,.877):M.ring(0,0,2.308,r,.018,'gilded',64)
 # Bronze gable rosette inspired by the eight-fold geometry of the ceiling.
 for side in (-1,1):
  def medallion(t,r,d):return (r*cos(t),side*d,11.312+r*sin(t))
  for j in range(48):
   a=j*tau/48;b=(j+1)*tau/48
   M.patch([medallion(a,.591,5.12),medallion(a,.71,5.12),medallion(b,.71,5.12),medallion(b,.591,5.12)],'bronze')
   M.patch([medallion(a,.61,5.106),medallion(b,.61,5.106),(0,side*5.108,11.312)],'cedar')
   if j%2==0:M.rod(medallion(a,.628,5.142),medallion(a,.699,5.141),.013,'gilded',5)
  for j in range(8):
   a=j*tau/8
   M.patch([medallion(a,.076,5.185),medallion(a-.298,.306,5.208),medallion(a,.558,5.159),medallion(a+.298,.306,5.17)],'brass')
  M.rod((0,side*5.12,11.312),(0,side*5.228,11.312),.114,'gilded',16)
 M.finish()
 label(c,'铜案 · 止于至善','止于至善',x,y,2.32,.77,.166,'gilded',flat=True,calligraphy=True,depth=.014)
def social(root):
 b=catalog[1056927538];c=group_for(b,root)
 piece('social',c,1,b,rename='人文社科综合楼 · 竖向遮阳与转角窗')
 piece('terrace',c,2);piece('crest',c,3);piece('boardwalk',c,4,drop=('树干','青叶','深叶','嫩叶'))
def bio(root):
 b=catalog[1056927537];c=group_for(b,root)
 piece('bio',c,1,b);piece('green',c,2);piece('bioplaza',c,3,drop=('树干','青叶','深叶','嫩叶'))
def gateway(root):
 for key,idx in [('west',300020032),('east',300020037)]:
  b=catalog[idx];c=group_for(b,root);piece(key,c,1,b)
  p0,p1=((-52.13,-743.11),(-26.83,-743.8)) if key=='west'else ((14.99,-742.34),(39.15,-742.46))
  width=dist(p0,p1);ang=atan2(p1[1]-p0[1],p1[0]-p0[0])
  M=Mesh('02 / 门房 · 窗框、台基与金属挑檐',c,(*p0,0),ang)
  for j in range(19):
   u=width*j/18
   M.box(u,-.067,2.082,.078,.102,2.363,'frame')
   if j%3==0:M.box(u,-.128,2.085,.147,.201,2.448,'silver')
   if j<18:
    w=width/18;M.box(u+.5*w,-.042,2.093,w-.084,.058,2.25,['night','blue','steelglass','blue'][j%4])
  for z in [.92,2.71,3.239]:M.box(width/2,-.121,z,width+.201,.112,.078,'al')
  M.box(width/2,-.199,.862,width+.289,.46,.113,'stone')
  M.box(width/2,-.427,3.88,width+.963,.714,.138,'frame')
  M.box(width/2,-.684,3.79,width+.931,.199,.061,'lamp')
  for j in range(8):M.box(width/2,-.732,4.023+.042*j,width+.897,.157,.016,'concrete')
  M.finish()
 c=col('南校门 · 门廊与校名石',root)
 piece('stone',c);piece('southCN',c,2);piece('southEN',c,3)
def roundels(c):
 for i in range(3):piece('island'+str(i+1),c,10+i,offset=(0,0,.087))
def street_seats(c,where):
 vs=[];indices=[];sizes=[];slots=[];n=0
 for k in [0,1,2,3,8,9,10,11,12]:
  v,i,l,m=arrays('seat'+str(k))
  vs.append(v+[1.16,0,0]);indices.append(i+n);sizes.append(l);slots.append(np.full(len(m),1 if k in (11,12)else 0));n+=len(v)
 o=assembled('阅读椅 · 01',c,np.vstack(vs),np.concatenate(indices),np.concatenate(sizes),np.concatenate(slots),['frame','cedar'],source='Poly Haven · Modular Street Seating · CC0 · https://polyhaven.com/a/modular_street_seating')
 o['prototype']='furniture_bench'
 o['改动']='选配木座与靠背、重组脚座、实景调色、沿步道布置'
 for j,(x,y,angle,z)in enumerate(where):
  a=link(o.copy(),c) if j else o
  a.name='阅读椅 · %02d'%(j+1);a.location=(x,y,z);a.rotation_euler.z=angle
