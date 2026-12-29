"""An original instanced tree library for the campus. Units inside a prototype are metres at 10 m."""
from craft import *
species={
 '香樟':('214734','365e38','4b763b','719348','8fab57'),
 '金叶':('806126','ba7c21','de9e24','ebb73b','e8c951'),
 '朴树':('324229','5d672e','728b3c','96a940','b1b750'),
 '垂柳':('334c2c','4f7127','688d37','7fa740','a2b34f'),
 '乌桕':('823323','a5381f','cc5125','e67328','dc9133'),
 '杉木':('1f3a34','2a4d3c','306040','48704a','648654')
}
def leaves():
 for s,colors in species.items():
  for j,c in enumerate(colors):
   key=s+str(j);mat(key,'林相 · '+key,c,.84)
 mats['叶0']=mats['香樟2'];mats['叶2']=mats['朴树3']
def clump(M,c,r,fn,U,ns=7,nt=4,rough=.22,smooth=False):
 # Uneven foliage cushions: vary radii and stagger latitude rings; explicitly triangulate caps.
 x,y,z=c;rx,ry,rz=r
 p=[(x+rx*U(-.21,.21),y+ry*U(-.21,.21),z-rz)]
 for j in range(1,nt):
  v=pi*(j/nt-.5)
  for i in range(ns):
   t=tau*(i+.5*(j%2)+U(-.117,.117))/ns
   e=cos(v)*U(1-rough,1+rough)
   p.append((x+rx*e*cos(t),y+ry*e*sin(t),z+rz*(sin(v)+U(-rough*.47,rough*.47))))
 p.append((x+rx*U(-.28,.28),y+ry*U(-.28,.28),z+rz))
 idx=M.verts(p)
 for i in range(ns):
  a=idx+1+i;b=idx+1+(i+1)%ns
  M.face((idx,b,a),fn(-1),soft=smooth)
  for j in range(nt-2):
   tint=fn(j/(nt-2)-.46)
   M.face((a,b,b+ns),tint,soft=smooth);M.face((a,b+ns,a+ns),tint,soft=smooth)
   a+=ns;b+=ns
  M.face((a,b,idx+len(p)-1),fn(1),soft=smooth)
def branch(M,p,q,width,r,bark='bark',n=6):
 M.rod(p,q,width,bark,n,r,True)
def leafy(kind):
 key='树叶图集 / '+kind
 if key in mats:return key
 from planting import surface
 base=surface('fir_tree_01_twig' if kind=='杉木' else 'jacaranda_tree_leaves')
 m=mats[base].copy();m.name=key;mats[key]=m;scales[key]=1.
 gain={'香樟':(.79,1.09,.81),'朴树':(1.21,1.44,.73),'垂柳':(1.33,1.84,.65),'杉木':(.66,1.13,.86),'乌桕':(2.74,.66,.33),'金叶':(3.23,1.87,.39)}[kind]
 n=m.node_tree.nodes;l=m.node_tree.links;bs=n['Principled BSDF']
 vec=n.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.inputs[1].default_value=gain;vec.location=(-385,511)
 l.new(n['diff'].outputs[0],vec.inputs[0]);l.new(vec.outputs[0],bs.inputs[0]);l.new(vec.outputs[0],bs.inputs['Emission Color'])
 bs.inputs['Emission Strength'].default_value=.168
 m.diffuse_color=color(species[kind][2])
 m['树种调色']=list(gain);del m['plant']
 return key
def grow(M,kind,idx,lite=False):
 seed=12003+723*list(species).index(kind)+idx*4
 R=random.Random(seed);U=R.uniform;la=R.choice;I=R.randint
 is_cedar=kind=='杉木';gold=kind=='金叶';willow=kind=='垂柳';bark='paleBark' if gold else 'bark'
 wid=U(.125,.218) if not is_cedar else .149
 u,v=U(-.29,.29),U(-.24,.24)
 if lite:
  M.cyl(0,0,0,wid,6.9,bark,5,wid*.45)
  for j in range(6):
   a=tau*j/5
   r=(.59 if is_cedar else 1.37) if j<5 else 0
   z=(4.44 if is_cedar else 5.8)+U(-.45,.36) if j<5 else 7.57
   w=1.11 if is_cedar else 1.86
   clump(M,(cos(a)*r,sin(a)*r,z),(w,w,2.57),lambda k:kind+str(round(2.28+k)),U,5,3,.21)
  return
 p=(0,0,-.04);hips=(u*.38,v*.38,2.47);q=(u,v,5.19)
 branch(M,p,hips,wid*1.24,wid,bark,9);branch(M,hips,q,wid,wid*.56,bark,8)
 branch(M,q,(1.3*u,1.32*v,9.3),wid*.61,.034,bark)
 for j in range(5):
  a=j*tau/5
  branch(M,(0,0,.68),(cos(a)*wid*2.47,sin(a)*wid*2.47,-.04),wid*.69,.07,bark)
 # Organize atlas cards around the live branch tips. Longitudinal UV follows the stem.
 key=leafy(kind)
 leaftile=((.137,.527),(.999,.527),(.999,.988),(.137,.988))
 firtiles=[((.625,.191),(.625,.561),(.988,.561),(.988,.191)),((.301,.21),(.301,.595),(.651,.595),(.651,.21))]
 def sprig(mid,axis,width,roll,uv):
  n=Vector(axis).normalized()
  side=n.cross(Vector((0.,0.,1.)))
  if side.length<.001:side=n.cross(Vector((0.,1.,0.)))
  side.normalize()
  side=(side*cos(roll)+side.cross(n)*sin(roll))*width
  a=Vector(mid);u=Vector(axis)
  M.patch([tuple(p)for p in (a-u-side,a+u-side,a+u+side,a-u+side)],key,uv)
 def crown(pt,r,base,leaflets):
  x,y,z=pt;rx,ry,rz=r
  for j in range(round(leaflets*1.55)):
   a=j*2.399964+U(-.29,.29);v=U(-.91,.98);rho=sqrt(1-v*v)*U(.37,1.016)
   xx=x+cos(a)*rx*rho;yy=y+sin(a)*ry*rho;zz=z+rz*v*.816
   s=U(.537,.865);b=a+U(-.88,.88)
   sprig((xx,yy,zz),(s*cos(b),s*sin(b),U(-.47,.49)+.27*v),s*.617,U(-1.56,1.56),leaftile)
 if is_cedar:
  for k in range(11):
   z=1.71+k*.662;rad=(2.11-.131*k)*U(.92,1.04)
   center=(u*z/5.7,v*z/5.7,z)
   for j in range(5):
    a=j*tau/5+k*1.61
    X=center[0]+cos(a)*rad*.75;Y=center[1]+sin(a)*rad*.75
    branch(M,center,(X,Y,z+.02),.084,.021,bark,5)
    for r in range(21):
     b=a+U(-.63,.63);t=rad*U(.22,1.04);s=U(.32,.72)
     sprig((center[0]+t*cos(b),center[1]+t*sin(b),z+U(-.22,.43)),(s*cos(b),s*sin(b),U(-.33,.25)),s*.76,U(-1.46,1.46),la(firtiles))
  for j in range(52):
   b=U(0,tau)
   sprig((1.4*u+.369*cos(b),1.4*v+.369*sin(b),U(8.48,9.53)),(.314*cos(b),.314*sin(b),.595),.384,U(-1.23,1.23),la(firtiles))
  return
 maxrad=U(2.41,3.12)*(1.18 if willow else .77 if gold else 1.)
 count=11 if willow else 13
 for k in range(count):
  t=k/(count-1);a=2.39996*k+idx*1.53+U(-.4,.4)
  w=(1-.57*t)*maxrad*U(.82,1.12)
  bx=u*(.49+t);by=v*(.49+t)
  z=U(2.28,3.41)+3.64*t
  p=(bx,by,z)
  elbow=(bx+w*.43*cos(a),by+w*.43*sin(a),z+U(.65,1.11))
  end=(bx+w*cos(a),by+w*sin(a),z+U(1.45,2.23))
  branch(M,p,elbow,wid*.66,wid*.47,bark);branch(M,elbow,end,wid*.48,.049,bark)
  for j in [-1,1]:
   A=a+j*U(.53,1.3);f=U(.43,.94);delta=U(.43,1.61)
   tip=(end[0]+cos(A)*f,end[1]+sin(A)*f,min(9.11,end[2]+delta))
   branch(M,elbow,tip,.063,.023,bark,5)
   r=U(1.02,1.63)*(1-.26*t)
   if gold:r*=.854
   crown(tip,(r,r*U(.83,1.07),r*U(.83,1.18)),U(1.21,2.76)+t*.79,32)
   if willow:
    for q in range(7):
     ang=A+U(-.68,.68);dx=cos(ang);dy=sin(ang)
     x,y,z=tip;x+=dx*U(.69,1.51);y+=dy*U(.69,1.51);z+=U(-.61,.14)
     length=min(z-1.36,U(1.47,3.84));wid2=U(.116,.272)
     for step in range(5):
      f=step/5.;g=(step+1)/5.
      point=lambda u,m:(x+dx*sin(u*pi*.876)*.35+dy*m*wid2*(1-u),y+dy*sin(u*pi*.876)*.35-dx*m*wid2*(1-u),z-length*u)
      sprig(point((f+g)/2,0),(dx*.1,dy*.1,-length*.144),wid2*1.27,U(-1.41,1.41),leaftile)
 crown((u,v,8.66),(1.67,1.68,1.59),3,55)
def trees(root):
 # One mesh per prototype, shared by all of its occurrences. No external assets or
 # geometry nodes are needed to transform an individual tree.
 typ={};collections={kind:col(kind+' · 共享网格',root)for kind in species}
 for i,(x,y,h,kind,j,a) in enumerate(plan['trees']):
  name=kind+' · '+str(i+1).zfill(4);c=collections[kind]
  if (kind,j) not in typ:
   M=Mesh('原型 / '+kind+' '+str(j+1),c);grow(M,kind,j)
   obj=M.finish();typ[kind,j]=obj.data
  else:obj=link(bpy.data.objects.new(name,typ[kind,j]),c)
  obj.name=name;obj['tree']=kind;obj['variant']=int(j)
  obj.location=(x,y,.012);obj.scale=(h*.1,h*.1,h*.1);obj.rotation_euler.z=a
 log('trees',len(plan['trees']),'prototypes',len(typ),'unique faces',sum(len(m.polygons) for m in typ.values()))
