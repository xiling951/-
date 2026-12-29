import * as T from "three";
import {clouds,lake,rainfall,shower} from './atmosphere.js';
import {GLTFLoader} from "three/examples/jsm/loaders/GLTFLoader.js";
import {OrbitControls} from "three/examples/jsm/controls/OrbitControls.js";
export const V=T.Vector3, C=T.Color;
export const xyz=([x,y,z])=>new V(x,z,-y);
export const el=id=>document.getElementById(id);
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const mix=(x,y,t)=>x+(y-x)*t;
export const ease=t=>t*t*(3-2*t);
export const touch=matchMedia('(pointer:coarse)').matches;
export const plan=window.CAMPUS;
export const stage=new T.Scene();
export const camera=new T.PerspectiveCamera(52,1,.1,36000);
export const control={changed:true,focus:new V(0,0,0),weather:0};
let gl,orbit,sun,sky,dome,floor,snow,rain,hemi,fill,blocks,water,reflection;
const snowpack={value:0};
const batches=[];let lastFocus=new V(20000,0,20000),lastRange=0;
let shadowAnchor=new V(1e6,0,0),extent=-1;
const materials=new Set(),mBase=new Map(),treeBatches=[];
const weather=[
 [0x6498c5,0xd7e5ed,0xffdeb8,0xfff6e9,2.02,2.71,0x9fb9b9,1.015],
 [0x655b89,0xffcb83,0xffac63,0xe7c3c7,1.55,2.67,0x938a85,1.04],
 [0x233756,0x7e95b2,0x94bdff,0xc5d7fc,1.04,1.42,0x354f5f,.85],
 [0x8cabc3,0xe3eff5,0xeaf4ff,0xe7f3ff,2.08,1.96,0xc1d3dc,1.12],
 [0x122236,0x42586a,0x99c7fc,0xa2cceb,.83,1.02,0x243947,.87]
];
function scenery(){
 const uni={glow:{value:.26},overcast:{value:0},horizon:{value:new C()},zenith:{value:new C()}};
 sky=new T.ShaderMaterial({uniforms:uni,side:T.BackSide,depthWrite:false,fog:false,
 vertexShader:'varying vec3 v;void main(){v=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:clouds});
 dome=new T.Mesh(new T.SphereGeometry(23000,36,22),sky);dome.frustumCulled=false;dome.renderOrder=500;stage.add(dome);rain=rainfall();stage.add(rain);
 floor=new T.Mesh(new T.PlaneGeometry(32000,32000),new T.MeshStandardMaterial({color:0xd7dfdc,roughness:.95}));floor.rotation.x=-Math.PI/2;floor.position.y=-32.77;floor.receiveShadow=true;stage.add(floor);
 stage.fog=new T.Fog(0xe8e8d8,1200,6200);
 hemi=new T.HemisphereLight(0xfff6df,0xa7beb9,2.18);stage.add(hemi);
 fill=new T.DirectionalLight(0xc4e2fc,.54);fill.position.set(350,400,-1200);stage.add(fill);
 sun=new T.DirectionalLight(0xffe5bb,3.18);stage.add(sun,sun.target);
 sun.castShadow=true;sun.shadow.mapSize.setScalar(touch?1536:3072);sun.shadow.bias=-.000075;sun.shadow.normalBias=.062;sun.shadow.radius=1.3;
 const flake=new Float32Array(3*3200);
 for(let i=0;i<flake.length;i+=3){flake[i]=(Math.random()-.5)*164;flake[i+1]=Math.random()*90;flake[i+2]=(Math.random()-.5)*164;}
 const geo=new T.BufferGeometry();geo.setAttribute('position',new T.BufferAttribute(flake,3));
 snow=new T.Points(geo,new T.PointsMaterial({color:0xffffff,transparent:true,opacity:.84,depthWrite:false,size:.115}));
 snow.frustumCulled=false;stage.add(snow);
}
function prep(data){
 blocks=data.scene;stage.add(blocks);
 blocks.traverse(n=>{
  if(!n.isMesh)return;
  n.castShadow=true;n.receiveShadow=true;
  if(n.isInstancedMesh){
   const forest=n.material.name.startsWith('林相 · 树冠 · ');
   if(forest)treeBatches.push(n);
   n.computeBoundingSphere();batches.push([n,n.instanceMatrix.array.slice(),forest||n.material.name==='林相 · 树干']);
  }
  const ma=n.material;
  if(materials.has(ma))return;materials.add(ma);
  if(ma.map)ma.map.anisotropy=Math.min(4,gl.capabilities.getMaxAnisotropy());
  const nm=ma.name;
  if(/湖绿/.test(nm)){water=n;ma.color.multiply(new C(0x99cad2));ma.roughness=.31;ma.metalness=.21;}
  if(ma.alphaTest>0){
   ma.onBeforeCompile=shader=>{
    shader.uniforms.frostDepth=snowpack;
    shader.fragmentShader='uniform float frostDepth;\n'+shader.fragmentShader.replace('#include <opaque_fragment>',
     'vec3 north=inverseTransformDirection(normal,viewMatrix);float whiteCoat=frostDepth*(.57+.38*max(north.y,0.));outgoingLight=mix(outgoingLight,vec3(.853,.944,1.03)*(.77+.31*max(north.y,0.)),whiteCoat);\n#include <opaque_fragment>');
   };
   ma.alphaTest=.26;ma.metalness=0;ma.roughness=.87;ma.emissiveMap=ma.map;ma.emissive.copy(ma.color);ma.emissiveIntensity=.254;
   if(/林相 · 树冠/.test(nm)){
    ma.alphaTest=.192;
    ma.color.multiplyScalar(1.52);
    if(/乌桕|金叶/.test(nm))ma.color.r*=2.088;
   }
  }
  if(/玻璃/.test(nm)){
   ma.metalness=.051;ma.roughness=.26;
   ma.onBeforeCompile=s=>{
    s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',
     'float viewF=pow(1.-abs(dot(normalize(normal),normalize(vViewPosition))),2.5);float skyF=smoothstep(-0.21,0.61,inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix).y);outgoingLight=mix(outgoingLight,vec3(.45,.67,.85),(.045+.29*viewF+.179*skyF)*min(1.,length(outgoingLight)*2.6));\n#include <opaque_fragment>');
   }
  }
  if(/喷砂银|阳极氧化铝/.test(nm))ma.metalness=.21;
  mBase.set(ma,[ma.color.clone(),ma.emissive.clone(),ma.emissiveIntensity,ma.roughness,ma.metalness]);
 });
 if(water&&!touch&&gl.extensions.has('EXT_color_buffer_float'))reflection=lake(water,stage);
 const count=treeBatches.reduce((v,n)=>v+n.count,0);
 if(count!==plan.trees)throw Error('植被实例数量异常 '+count);
 console.info('CAMPUS_READY nodes='+blocks.children.length+' instances='+count+' prototypes='+treeBatches.length+' blocks='+plan.blocks.length);
}
export function setSky(index){
 const w=weather[index];control.weather=index;
 sky.uniforms.glow.value=[.23,.82,.038,.061,.017][index];sky.uniforms.overcast.value=[.04,.23,.31,.83,1.26][index];
 rain.visible=index===4;snowpack.value=index===3?1:0;
 if(reflection){reflection.material.uniforms.drizzle.value=index===4?.94:0;reflection.material.uniforms.color.value.set([0x2f6565,0x425c62,0x1b3343,0x487283,0x1b3547][index]);}
 sky.uniforms.horizon.value.set(w[1]).multiplyScalar(1.34);sky.uniforms.zenith.value.set(w[0]);
 hemi.color.set(w[3]);hemi.intensity=w[4];hemi.groundColor.set(index===2?0x788ba0:0xaebdb7);
 sun.color.set(w[2]);sun.intensity=w[5];fill.intensity=index===2?.26:.52;
 floor.material.color.set(w[6]);gl.toneMappingExposure=w[7];
 stage.fog.color.set(w[1]);snow.visible=index===3;
 for(const ma of materials){
  const [base,emit,level,rough,metal]=mBase.get(ma);ma.roughness=rough;ma.metalness=metal;ma.color.copy(base);ma.emissive.copy(emit);ma.emissiveIntensity=level;
  if(index===4&&/铺装|沥青|石材|步道|条石|钢琴|地砖|花岗|木栈道/.test(ma.name)){
   ma.roughness=.19;ma.metalness=.21;ma.color.multiplyScalar(.67);
  }
  if(index===3&&/沥青|路侧|明渠|石材|暖灰|林下草地|环湖|砖红慢行道|树冠|叶片|leaves|shrub|草甸|草地|足球|草坪|球场|树冠|铺地|混合|银灰|地砖|金陵米灰|坡屋面|压顶|砂浆/.test(ma.name)){
   ma.color.multiplyScalar(1.4); ma.emissive.set(0xc8dce6);ma.emissiveIntensity=ma.alphaTest>0?.17:ma.vertexColors?.47:.61;
  }
  if([1,2,4].includes(index)){
   const s=index===2?1:index===4?1.17:.16;
   if(/玻璃/.test(ma.name)){ma.emissive.set(/暖帘|烟蓝/.test(ma.name)?0xffc378:0x6996c6);ma.emissiveIntensity=s*(ma.name.includes('烟蓝')?.81:.31);}
   else if(/鎏金|照明/.test(ma.name)){ma.emissive.set(0xffc866);ma.emissiveIntensity=2.12*s;}
  }
 }
 extent=-1;control.changed=true;
}
function trimInstances(d){
 const range=d<195?1:d<535?2:3;
 if(lastRange===range&&(range===3||lastFocus.distanceTo(camera.position)<24))return;
 lastRange=range;lastFocus.copy(camera.position);
 for(const [mesh,bank,forest] of batches){
  const attr=mesh.instanceMatrix,out=attr.array;
  const limit=(forest?520:286)*(range===2?2.58:1);
  let j=0;
  if(range===3){out.set(bank);j=bank.length}
  else for(let i=0;i<bank.length;i+=16){
   const x=bank[i+12]-camera.position.x,z=bank[i+14]-camera.position.z;
   if(x*x+z*z>limit*limit)continue;
   for(let k=0;k<16;k++)out[j++]=bank[i+k];
  }
  mesh.count=j/16;mesh.visible=j>0;attr.needsUpdate=true;
 }
 gl.shadowMap.needsUpdate=true;
}
function lightFrustum(target,d){
 const radius=d>700?1325:d>215?429:158;
 if(radius===extent&&target.distanceTo(shadowAnchor)<.36*radius)return;
 shadowAnchor.copy(target);
 if(radius===1325)shadowAnchor.set(161,0,95);
 extent=radius;
 const low=control.weather===1;
 sun.target.position.copy(shadowAnchor);sun.position.copy(shadowAnchor).add(new V(-.77,low?.44:.98,low?.15:.65).normalize().multiplyScalar(radius*2.38));
 const c=sun.shadow.camera;c.left=c.bottom=-radius;c.top=c.right=radius;c.near=1;c.far=radius*5;c.updateProjectionMatrix();
 sun.shadow.normalBias=radius*.00014;gl.shadowMap.needsUpdate=true;
}
export function draw(target,d,dt){
 control.changed=false;
 trimInstances(d);
 lightFrustum(target,d);
 if(rain.visible)shower(rain,camera,dt,d);
 if(reflection){
  const near=!touch&&d<650&&camera.position.y>-.5&&camera.position.x<330;
  reflection.visible=near;water.visible=!near;
 }
 const offset=clamp((d-1550)/2290)*(.079*clamp((innerWidth/innerHeight-.78)*1.87));
 if(offset>0)camera.setViewOffset(innerWidth,innerHeight,0,offset*innerHeight,innerWidth,innerHeight);
 else if(camera.view?.enabled)camera.clearViewOffset();
 camera.near=Math.max(.055,d>1500?.18*d:d>145?.024*d:.006*d);
 camera.far=Math.max(26800,d+18000);camera.updateProjectionMatrix();dome.position.copy(camera.position);
 stage.fog.near=d+600;stage.fog.far=d+(control.weather===3?2400:4800);
 if(snow.visible){
  const z=clamp(d/64,1,42);
  snow.position.copy(target);snow.position.y-=z*27;snow.scale.setScalar(z);snow.material.size=z*.211;
  let p=snow.geometry.attributes.position;
  for(let i=0;i<p.count;i++){
   let y=p.array[i*3+1]-dt*(3.61+(i%17)*.123);
   p.array[i*3+1]=y<0?y+90:y;p.array[i*3]+=dt*.26;
   if(p.array[i*3]>82)p.array[i*3]=-82;
  }
  p.needsUpdate=true;
 }
 gl.render(stage,camera)
}
export function resize(){
 camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();
 gl.setPixelRatio(Math.min(devicePixelRatio,touch?1.35:1.65,Math.sqrt(3600000/(innerWidth*innerHeight))));
 gl.setSize(innerWidth,innerHeight);control.changed=true;
}
export async function init(){
 gl=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance',alpha:false});
 el('scene').append(gl.domElement);resize();
 gl.toneMapping=T.ACESFilmicToneMapping;
 gl.outputColorSpace=T.SRGBColorSpace;gl.shadowMap.enabled=true;gl.shadowMap.type=T.PCFSoftShadowMap;gl.shadowMap.autoUpdate=false;
 orbit=new OrbitControls(camera,gl.domElement);orbit.maxPolarAngle=2.99;orbit.enableDamping=false;orbit.minDistance=4.3;orbit.maxDistance=19800;
 orbit.screenSpacePanning=false;orbit.rotateSpeed=.72;orbit.zoomSpeed=1.23;
 orbit.addEventListener('change',()=>control.changed=true);
 scenery();
 el('bar').style.width='28%';el('waitText').textContent='正在读取建筑和地形';
 const pack=el('pack');
 const bytes=Uint8Array.fromBase64?Uint8Array.fromBase64(pack.textContent):Uint8Array.from(atob(pack.textContent),z=>z.charCodeAt(0));
 pack.remove();
 const raw=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
 el('bar').style.width='62%';el('waitText').textContent='正在布置树木与湖景';
 const data=await new GLTFLoader().parseAsync(raw,'');prep(data);
 setSky(0);el('bar').style.width='99%';el('waitText').textContent='进入校园';
 return orbit;
}
export function ray(x,y){
 const p=new T.Raycaster();p.setFromCamera(new T.Vector2(2*x/innerWidth-1,1-2*y/innerHeight),camera);
 const targets=blocks.children.filter(o=>o.isMesh&&!o.isInstancedMesh);
 return p.intersectObjects(targets,true)[0]?.point;
}
