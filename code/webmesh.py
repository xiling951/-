"""Prepare a draw-call batched web copy. Original .glb stays editable by object."""
from compact import *
import copy
def quaternion(q):
 x,y,z,w=q
 return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]],dtype='f')
def run():
 src,buf=read_glb(BUILD/'九龙湖校区.glb')
 g={k:copy.deepcopy(v) for k,v in src.items() if k not in ['accessors','bufferViews','nodes','meshes','scenes','buffers']}
 g.update(accessors=[],bufferViews=[],meshes=[],nodes=[],scenes=[dict(name='九龙湖 · 浏览器',nodes=[])],scene=0)
 out=bytearray()
 def view(i):
  b=src['bufferViews'][i];s=b.get('byteOffset',0)
  assert 'byteStride' not in b
  return memoryview(buf)[s:s+b['byteLength']]
 def get(i):
  a=src['accessors'][i];size={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
  dt={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
  d=np.frombuffer(view(a['bufferView']),dtype=dt,count=size*a['count'],offset=a.get('byteOffset',0))
  return d.reshape(a['count'],size)if size>1 else d
 for im in g['images']:
  data=view(im['bufferView'])
  im['bufferView']=len(g['bufferViews'])
  g['bufferViews'].append({'byteOffset':len(out),'buffer':0,'byteLength':len(data)})
  out.extend(data);out.extend(b'\0'*(-len(out)%4))
 def addnode(name,prims,ext=None):
  g['scenes'][0]['nodes'].append(len(g['nodes']))
  node={'name':name,'mesh':len(g['meshes'])}
  if ext:node['extensions']=ext
  g['nodes'].append(node);g['meshes'].append({'name':name,'primitives':prims})
 def make(mat,v,n,f,uv=None,c=None):
  a={'POSITION':access(g,out,v,'<f4','VEC3',34962,lim=True),'NORMAL':access(g,out,n,'<f4','VEC3',34962)}
  if uv is not None:a['TEXCOORD_0']=access(g,out,uv,'<f4','VEC2',34962)
  if c is not None:a['COLOR_0']=access(g,out,c,'u1','VEC4',34962,True)
  assert f.max()<len(v)
  return {'material':mat,'indices':access(g,out,f,'<u4'if len(v)>65534 else '<u2','SCALAR',34963),'attributes':a}
 groups=defaultdict(list)
 def visit(index,R,t):
  nd=src['nodes'][index];name=nd.get('name','')
  assert not any(k in nd for k in ('scale','matrix'))
  t=t+R@np.array(nd.get('translation',[0,0,0]),dtype='f')
  R=R@quaternion(nd.get('rotation',[0,0,0,1]))
  for ch in nd.get('children',[]):visit(ch,R,t)
  if 'mesh' not in nd:return
  shared=nd.get('extensions',{}).get('EXT_mesh_gpu_instancing')
  if shared:
   prims=[];ext=copy.deepcopy(nd['extensions']);ins=ext['EXT_mesh_gpu_instancing']['attributes']
   for key,i in list(ins.items()):ins[key]=access(g,out,get(i),'<f4',src['accessors'][i]['type'],34962)
  for p in src['meshes'][nd['mesh']]['primitives']:
   a=p['attributes'];v=get(a['POSITION'])@R.T+t;n=get(a['NORMAL'])@R.T
   f=get(p['indices']);mat=p['material']
   uv=get(a['TEXCOORD_0']) if 'TEXCOORD_0' in a else None
   if shared:
    prims.append(make(mat,v,n,f,uv,get(a['COLOR_0']) if 'COLOR_0' in a else None))
   else:groups[mat].append((v,n,f,uv))
  if shared:addnode(name,prims,ext)
 for root in src['scenes'][0]['nodes']:visit(root,np.eye(3,dtype='f'),np.zeros(3,dtype='f'))
 for mat,grp in groups.items():
  pos=0;idxs=[]
  for v,n,f,u in grp:
   idxs.append(f.astype('uint32')+pos);pos+=len(v)
  arrays=lambda i:np.concatenate([r[i]for r in grp])
  P,N=arrays(0),arrays(1);idx=np.concatenate(idxs)
  uv=np.concatenate([u if u is not None else np.zeros((len(v),2),'f')for v,n,f,u in grp]) if any(r[3] is not None for r in grp) else None
  pr=make(mat,P,N,idx,uv);addnode(src['materials'][mat]['name'],[pr])
 assert sum(src['accessors'][p['indices']]['count']for m in src['meshes']for p in m['primitives'])==sum(g['accessors'][p['indices']]['count']for m in g['meshes']for p in m['primitives'])
 print('web meshes',len(g['meshes']))
 write_glb(WORK/'web.glb',g,out)
 # Only building labels/landscape lines needed by the visitor map.
 plan=json.loads((ROOT/'data/campus.json').read_text('utf8'));bld=plan['buildings']
 def simplify(sh):
  return [[round(v,1) for v in p]for p in sh]
 points=[dict(n=b['name'],h=b['h'],f=b['floors'],id=b['id'],kind=b['kind'],kl=b['grade'],basis=b['height_ref'],a=b['area'],p=b['xy'],shell=simplify(b['shell']))for b in bld]
 data=dict(shots=json.loads((WORK/'shots.json').read_text('utf8')),blocks=points,border=simplify(plan['border']),lakes=[simplify(p) for p in plan['banks']],roads=plan['axes'],trees=len(plan['trees']))
 from diagram import diagram,footings
 data.update(diagram(plan));data['footings']=footings(ROOT)
 data.update(paths=plan['public']['paths'],parks=plan['public']['icons'],bridges=plan['bridges'],sports=plan['sports'],decks=plan['public']['decks'],stop=plan['public']['bus'],canopyCount=json.loads((WORK/'gardens.json').read_text('utf8'))['counts']['canopy'])
 (WORK/'webplan.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf8')
if __name__=='__main__':run()
