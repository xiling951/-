"""Physically scaled repeatable architectural materials. Poly Haven scans under CC0.
Keep original files and a blendable tint. All resources are packed in the resulting .blend.
"""
from pathlib import Path
import bpy, numpy as np, json
D=Path(__file__).resolve().parents[1]/'assets'/'PBR'
# key -> source, repeat length in metres, texture contrast, bump weight, relief depth
stock={
 'smokeleaf':('leafy_grass',1.67,.89,.36,.038),
 'russet':('leafy_grass',1.61,.84,.37,.037),
 'road':('clean_asphalt',4.35,.82,.27,.018),
 'concrete':('granite_tile_04',3.15,.71,.23,.026),
 'concrete2':('granite_tile',3.2,.65,.25,.026),
 'path':('concrete_pavement',2.35,.86,.29,.036),
 'tile':('concrete_pavement',3.45,.74,.18,.019),
 'tile2':('granite_tile_03',2.42,.72,.27,.018),
 'cycle':('brick_pavement_04',2.35,.76,.28,.03),
 'stone':('stone_tile_wall',3.45,.75,.22,.022),
 'limestone':('stone_tile_wall',4.5,.7,.23,.021),
 'snow':('painted_plaster_wall',3.15,.44,.12,.014),
 'brick':('brick_wall_003',1.61,.65,.39,.038),
 'pink':('red_sandstone_tiles',2.32,.69,.17,.021),
 'slate':('grey_roof_tiles',2.73,.62,.44,.07),
 'bank':('white_sandstone_blocks_02',1.96,.67,.46,.053),
 'lawn':('leafy_grass',13.5,.53,.29,.033),
 'field':('grass_ground',12.4,.58,.27,.044),
 'hedge':('leafy_grass',1.85,.7,.39,.036),
}
catalog=json.loads((D/'sources.json').read_text('utf8'))
memo={}
def fetch(name,norm=False):
 code=name+'_normal' if norm else name
 if code in memo:return memo[code]
 rec=catalog[name]['normal'if norm else 'color']
 im=bpy.data.images.load(str(D/rec['file']),check_existing=True)
 im.name='PH / '+code
 im.colorspace_settings.name='Non-Color' if norm else 'sRGB'
 im.pack()
 if norm:avg=[.5,.5,1]
 else:
  pix=np.empty(len(im.pixels),dtype='f');im.pixels.foreach_get(pix)
  avg=pix.reshape((-1,4))[::17,:3].mean(axis=0).tolist()
 memo[code]=im,avg
 return im,avg
def apply(key,m,raw,scale):
 name,width,contrast,strength,depth=stock[key];scale[key]=width
 nt=m.node_tree;n=nt.nodes;l=nt.links
 bs=n['Principled BSDF'];bs.location=(0,200);n['Material Output'].location=(340,200)
 src,average=fetch(name)
 tex=n.new('ShaderNodeTexImage');tex.image=src;tex.name='Scan';tex.label='Poly Haven  /  '+name;tex.location=(-885,280)
 # Match the local stone palette while retaining the grooves, mineral grain and stain variation.
 gain=[raw[i]*contrast/max(average[i],.010) for i in range(3)];offset=[raw[i]*(1.-contrast)for i in range(3)]
 vm=n.new('ShaderNodeVectorMath');vm.operation='MULTIPLY_ADD';vm.name='StoneTone';vm.label='校色 · 漫反射与环境色';vm.location=(-476,305)
 l.new(tex.outputs[0],vm.inputs[0]);vm.inputs[1].default_value=gain;vm.inputs[2].default_value=offset
 l.new(vm.outputs[0],bs.inputs['Base Color'])
 m['PBR资产']=name;m['来源']='https://polyhaven.com/a/'+name;m['许可']='CC0';m['重复尺度 m']=width
 m['反射率增益']=gain;m['反射率底色']=offset
 if 'normal' in catalog[name]:
  im,_=fetch(name,True)
  t=n.new('ShaderNodeTexImage');t.image=im;t.name='Tangent';t.label='Poly Haven  /  OpenGL';t.location=(-885,-121)
  normal=n.new('ShaderNodeNormalMap');normal.location=(-473,-98);normal.inputs[0].default_value=min(.9,strength*2.16)
  l.new(t.outputs['Color'],normal.inputs['Color'])
 else:
  normal=n.new('ShaderNodeBump');normal.location=(-473,-98);normal.inputs['Distance'].default_value=depth;normal.inputs['Strength'].default_value=strength
  l.new(tex.outputs[0],normal.inputs['Height'])
 l.new(normal.outputs['Normal'],bs.inputs['Normal'])
 if key in ('field','lawn','hedge'):
  # Break up tiling at the scale of entire lawns without changing the physical blade texture.
  xyz=n.new('ShaderNodeNewGeometry');xyz.location=(-1491,677)
  noise=n.new('ShaderNodeTexNoise');noise.location=(-1212,773);noise.inputs['Scale'].default_value=.025 if key!='hedge'else .6
  noise.inputs['Detail'].default_value=4.25;noise.inputs['Roughness'].default_value=.695
  l.new(xyz.outputs['Position'],noise.inputs['Vector'])
  ramp=n.new('ShaderNodeValToRGB');ramp.location=(-932,760);r=ramp.color_ramp
  r.elements[0].position=.22;r.elements[0].color=(.39,.57,.52,1)
  r.elements[1].position=.77;r.elements[1].color=(1.62,1.32,.91,1)
  l.new(noise.outputs[0],ramp.inputs[0])
  vm2=n.new('ShaderNodeVectorMath');vm2.operation='MULTIPLY';vm2.location=(-325,678)
  l.new(vm.outputs[0],vm2.inputs[0]);l.new(ramp.outputs[0],vm2.inputs[1]);l.new(vm2.outputs[0],bs.inputs[0])
