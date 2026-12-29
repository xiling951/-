"""Export the built-in Blender glTF representation. Vegetation is re-instanced by compact.py."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from craft import *
from lighting import SHOTS
bpy.ops.wm.open_mainfile(filepath=str(BUILD/'九龙湖校区.blend'))
s=sorted(bpy.data.scenes,key=lambda s:s.name)[0];bpy.context.window.scene=s;s.frame_set(1)
from credits import CREDIT
from collections import defaultdict
from planting import foliage
bpy.context.view_layer.update()
maps=WORK/'maps';maps.mkdir(exist_ok=True)
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0
settings=s.render.image_settings;settings.color_depth='8';settings.quality=89;settings.compression=40
items=defaultdict(list);samples={}
for o in list(s.objects):
 k=o.get('prototype')
 if not k:continue
 assert not o.parent and abs(o.rotation_euler.x)+abs(o.rotation_euler.y)<.001
 items[k].append([*o.location,o.rotation_euler.z,*o.scale])
 samples[k]=o
assert len(items)>20
for mat0 in bpy.data.materials:
 if 'plant' in mat0:mats[mat0['plant']]=mat0
for k,o in samples.items():
 if k=='plant_canopy':
  q=foliage('canopy',s.collection,lite=True);log('lite leaves',len(q.data.polygons))
 else:q=link(bpy.data.objects.new('实例 / '+k,o.data),s.collection)
 q.name='实例 / '+k;q['分组原型']=k
 if o.get('几何来源'):q['几何来源']=o['几何来源']
 q['数量']=len(items[k])
(WORK/'instance-plan.json').write_text(json.dumps(items,ensure_ascii=False,separators=(',',':')),'utf8')
def rgba(im):
 arr=np.empty(len(im.pixels),dtype='f');im.pixels.foreach_get(arr)
 return arr.reshape((-1,4))
def baked(tex,arr,title,alpha=False):
 im=bpy.data.images.new(title+' temp',*tex.image.size,alpha=alpha,float_buffer=True)
 if alpha:im.alpha_mode='PREMUL';arr[:,:3]*=arr[:,3,None]
 im.pixels.foreach_set(arr.ravel());im.update()
 settings.file_format='PNG'if alpha else 'JPEG';settings.color_mode='RGBA'if alpha else 'RGB'
 fp=maps/(title+('.png' if alpha else '.jpg'))
 im.save_render(str(fp),scene=s);bpy.data.images.remove(im,do_unlink=True)
 tex.image=bpy.data.images.load(str(fp),check_existing=False)
 tex.image.name=title
 if alpha:tex.image.alpha_mode='STRAIGHT'
for j,m in enumerate(bpy.data.materials):
 if not m.use_nodes:continue
 N=m.node_tree.nodes;L=m.node_tree.links;bs=N.get('Principled BSDF')
 if bs is None:continue
 for edge in list(bs.inputs['Normal'].links):
  if edge.from_node.type!='NORMAL_MAP':L.remove(edge)
 if 'PBR资产' in m:
  tex=N['Scan'];pix=rgba(tex.image)
  pix[:,:3]=np.clip(pix[:,:3]*np.array(m['反射率增益'])+np.array(m['反射率底色']),0,1)
  baked(tex,pix,'PH_%02d_'%j+m['PBR资产'])
  L.new(tex.outputs[0],bs.inputs['Base Color'])
  bs.inputs['Base Color'].default_value=(1,1,1,1)
 if m.get('树种调色')and '杉木' in m.name:
  tex=N['diff'];pix=rgba(tex.image);pix[:,3]=rgba(N['alpha'].image)[:,0]
  baked(tex,pix,'Atlas_fir',True)
 if m.get('plant')=='potted_plant_02_pot':
  tex=N['diff'];baked(tex,rgba(tex.image),'Clay_vessel')
 if 'plant' in m and N.get('alpha') is not None:
  tex=N['diff'];pix=rgba(tex.image);pix[:,3]=rgba(N['alpha'].image)[:,0]
  baked(tex,pix,'Cutout_'+m['plant'],True)
  L.new(tex.outputs[1],bs.inputs['Alpha'])
  bs.inputs['Base Color'].default_value=(1,1,1,1)
  for edge in list(bs.inputs['Emission Color'].links):L.remove(edge)
  bs.inputs['Emission Strength'].default_value=0
bpy.context.view_layer.update()
for o in s.objects:
 if o.type in {'MESH','EMPTY'} and not o.get('tree') and not o.get('skip_glb') and not o.get('prototype'):o.select_set(True)
 elif o.select_get():o.select_set(False)
chosen=[o for o in s.objects if o.select_get()]
# Native meshes retain editable n-gons. Split the affected faces only in the temporary export scene,
# so Blender can calculate the MikkTSpace tangents needed by the captured normal maps.
import bmesh
ng=0
for mesh in set(o.data for o in chosen if o.type=='MESH'):
 if not mesh.uv_layers or not any(m and m.use_nodes and m.node_tree.nodes.get('Tangent') for m in mesh.materials):continue
 nv=np.empty(len(mesh.polygons),'i');mesh.polygons.foreach_get('loop_total',nv)
 if nv.max()<=4:continue
 bm=bmesh.new();bm.from_mesh(mesh)
 bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4],ngon_method='BEAUTY')
 bm.to_mesh(mesh);bm.free();mesh.update()
 ng+=1
log('exporting',len(chosen),'tangent prep',ng)
assert len([o for o in chosen if 'OSM_way' in o])==201
bpy.ops.export_scene.gltf(filepath=str(WORK/'shell.glb'),export_format='GLB',export_animations=False,
 export_materials='EXPORT',export_image_format='AUTO',export_texcoords=True,export_normals=True,export_extras=True,export_tangents=True,
 export_apply=False,export_cameras=False,use_selection=True,use_active_scene=True,
 export_yup=True,export_lights=False,export_copyright=CREDIT)
(WORK/'shots.json').write_text(json.dumps(SHOTS,ensure_ascii=False),encoding='utf8')
log('core export',(WORK/'shell.glb').stat().st_size)
# Encode the generated reflectance samples for glTF's sRGB base-color convention.
# Use Blender's own linear float -> Standard display transform in an isolated buffer.
maps=WORK/'maps';maps.mkdir(exist_ok=True)
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
rows={}
for i,im in enumerate(list(bpy.data.images)):
 if not im.name.startswith('JHL / '):continue
 pixels=np.empty(len(im.pixels),dtype='f');im.pixels.foreach_get(pixels)
 img=bpy.data.images.new('glTF color transform',*im.size,alpha=False,float_buffer=True)
 img.pixels.foreach_set(pixels);img.update()
 file='%02d.png'%i;img.save_render(str(maps/file),scene=s)
 bpy.data.images.remove(img,do_unlink=True);rows[im.name]=file
(maps/'index.json').write_text(json.dumps(rows,ensure_ascii=False),encoding='utf8')
log('colour maps',len(rows))
