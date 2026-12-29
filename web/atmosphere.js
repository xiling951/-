import * as T from 'three';
import {Reflector} from 'three/examples/jsm/objects/Reflector.js';
export const clouds=[
'varying vec3 v;',
'uniform vec3 horizon,zenith;',
'uniform float overcast,glow;',
'float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*vec3(.1031,.11369,.13787));q+=dot(q,q.yzx+19.19);return fract((q.x+q.y)*q.z);}',
'float noise(vec2 p){vec2 i=floor(p);vec2 f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),mix(hash(i+vec2(0.,1.)),hash(i+1.),f.x),f.y);}',
'float field(vec2 p){float f=0.;float a=.5;mat2 R=mat2(.86,-.51,.51,.86);for(int i=0;i<5;++i){f+=a*noise(p);p=R*p*2.07+vec2(8.,9.);a*=.52;}return f;}',
'void main(){vec3 ray=normalize(v);float f=pow(smoothstep(-.04,.71,ray.y),.59);vec3 c=mix(horizon,zenith,f);',
'vec2 q=ray.xz*(2.65/max(ray.y+.052,.035));float w=field(q+17.52);float density=smoothstep(.512-overcast*.23,.744-overcast*.21,w)*smoothstep(-.018,.155,ray.y);',
'vec3 mist=mix(horizon*.876,horizon*1.34,w);c=mix(c,mist,density*.74);',
'float spot=pow(max(0.,dot(ray,normalize(vec3(-.77,.49,.63)))),14.);c+=vec3(1.22,.847,.42)*spot*glow;',
'gl_FragColor=vec4(c,1.);',
'#include <tonemapping_fragment>',
'#include <colorspace_fragment>',
'}'].join('\n');
export function lake(mesh,scene){
 const base=mesh.geometry.clone().translate(0,.69,0).rotateX(Math.PI/2);
 const shade=Reflector.ReflectorShader;
 const custom={name:'九龙湖 · 水面倒影',uniforms:{...shade.uniforms,drizzle:{value:0},ripples:{value:null}},
 vertexShader:shade.vertexShader.replace('varying vec4 vUv;','varying vec4 vUv;varying vec3 wp;')
 .replace('vUv = textureMatrix','wp=(modelMatrix*vec4(position,1.)).xyz;vUv = textureMatrix'),
 fragmentShader:[
 'uniform vec3 color;uniform sampler2D tDiffuse;uniform sampler2D ripples;uniform float drizzle;',
 'varying vec4 vUv;varying vec3 wp;',
 'void main(){vec2 t=wp.xz;vec3 dir=normalize(cameraPosition-wp);',
 'vec2 wave=vec2(texture2D(ripples,t*.122).r,texture2D(ripples,t.yx*.056+vec2(.44,.133)).g);',
 'wave=(wave-vec2(.155,.232))*.009+vec2(sin(t.x*1.02+t.y*2.47),cos(t.y*3.76-t.x*1.91))*.00042;',
 'float dist=distance(cameraPosition,wp);vec2 off=wave*(.86+drizzle)*clamp(54./dist,.27,1.8);',
 'vec2 p=clamp(vUv.xy/vUv.w+off,.003,.997);vec3 ref=texture2D(tDiffuse,p).rgb;',
 'float k=.243+.588*pow(1.-clamp(dir.y,0.,1.),2.26);vec3 water=mix(color,ref*vec3(.72,.9,.93),k);',
 'gl_FragColor=vec4(water,1.);',
 '#include <tonemapping_fragment>','#include <colorspace_fragment>','}'].join('\n')};
 const sheet=new Reflector(base,{color:0x285f63,textureWidth:1024,textureHeight:640,clipBias:.0022,multisample:0,shader:custom});
 sheet.material.uniforms.ripples.value=mesh.material.map;
 sheet.rotation.x=-Math.PI/2;sheet.position.y=-.69;sheet.renderOrder=100;scene.add(sheet);mesh.visible=false;
 return sheet;
}
export function rainfall(){
 const v=new Float32Array(6*2850);
 for(let i=0;i<v.length;i+=6){
  const x=(Math.random()-.5)*65,y=Math.random()*38,z=(Math.random()-.5)*65;
  v.set([x,y,z,x-.048,y-.479-Math.random()*.42,z+.021],i);
 }
 const geo=new T.BufferGeometry();geo.setAttribute('position',new T.BufferAttribute(v,3).setUsage(T.DynamicDrawUsage));
 const rain=new T.LineSegments(geo,new T.LineBasicMaterial({color:0xbee7fa,opacity:.275,transparent:true,depthWrite:false}));
 rain.frustumCulled=false;rain.visible=false;
 return rain;
}
export function shower(rain,camera,dt,d){
 const scale=Math.min(21,Math.max(1,d/47)),a=rain.geometry.attributes.position;
 rain.scale.setScalar(scale);rain.position.copy(camera.position);rain.position.y-=12*scale;
 for(let i=0;i<a.array.length;i+=6){
  const h=dt*(24+(i%11)*1.24);
  a.array[i+1]-=h;a.array[i+4]-=h;
  if(a.array[i+1]<-1){a.array[i+1]+=38;a.array[i+4]+=38;}
 }
 a.needsUpdate=true;
}
