import * as T from "three";
import {GLTFLoader} from "three/examples/jsm/loaders/GLTFLoader.js";
import {V,C,xyz,el,clamp,mix,ease,control,touch,plan,stage,camera,setSky,init,draw,ray,resize} from './graphics.js';
import {names,inside,atBlock,guide,note,title,close,pin} from './guide.js';
let orbit,mode='orbit',current=0,motion=null,start=0,exhibit,mixer,shotNow=-1,prior=0;
let yaw=0,pitch=0,drag=null,walking=false;const held=new Set();
const clock=()=>performance.now()/1000;
const asArray=p=>[p.x,-p.z];const elapse=(a,b,t)=>a.clone().lerp(b,t);
let stopFlag=false,lastUpdate=0;
const narrow=()=>Math.min(1,camera.aspect/1.18);
function makePose(eye,look,lens,video=false){
 const e=xyz(eye),t=xyz(look);
 const aspect=camera.aspect,dir=e.clone().sub(t).normalize();
 let fov;
 if(lens<0){
  const w=-lens*(video?1:1.073),ht=w/(video?16/9:1.5);
  fov=15.3;const d=Math.max(ht*1.05,w/aspect)*.5/Math.tan(fov*Math.PI/360);
  e.copy(t).addScaledVector(dir,d);
 }else{
  fov=T.MathUtils.radToDeg(Math.atan(18/lens/Math.min(aspect,video?16/9:1.5))*2);
  if(fov>91){const d=e.distanceTo(t);e.copy(t).addScaledVector(dir,d*Math.tan(fov*Math.PI/360)/Math.tan(91*Math.PI/360));fov=91;}
 }
 return {e,t,f:fov};
}
function setPose({e,t,f}){
 camera.position.copy(e);orbit.target.copy(t);camera.fov=f;camera.lookAt(t);camera.updateProjectionMatrix();control.changed=true;
}
function remember(){return {e:camera.position.clone(),t:orbit.target.clone(),f:camera.fov}}
function fly(p,ms=.99){
 if(matchMedia('(prefers-reduced-motion: reduce)').matches)ms=0;
 if(!ms){motion=null;setPose(p);orbit.update();return}
 motion={a:remember(),b:p,at:clock(),ms};
 orbit.enabled=false;control.changed=true;
}
function move(t){
 const m=motion;if(!m)return;
 const k=clamp((t-m.at)/m.ms);let u=ease(k);
 const eye=elapse(m.a.e,m.b.e,u);
 eye.y+=Math.sin(Math.PI*u)*Math.min(257,m.a.e.distanceTo(m.b.e)*.086);
 setPose({e:eye,t:elapse(m.a.t,m.b.t,u),f:mix(m.a.f,m.b.f,u)});
 if(k===1){motion=null;if(mode==='orbit'){orbit.enabled=true;orbit.update()}else if(mode==='burst'){start=t}}
}
function enter(name){
 if(mode==='orbit'&&name!=='orbit')prior=current;
 mode=name;exhibit.visible=mode==='burst';motion=null;
 orbit.enabled=mode==='orbit';held.clear();drag=null;
 el('scene').classList.toggle('walking',mode==='walk');document.body.classList.toggle('walk',mode==='walk');
 el('pad').hidden=!(touch&&mode==='walk');
 for(const key of ['orbit','tour','walk','burst'])el(key).classList.toggle('on',mode===key);
 el('tour').querySelector('span').textContent=mode==='tour'?'停止':'飞览';
 el('burst').querySelector('span').textContent=mode==='burst'?'重新绽放':'水晶爆破';
 el('tip').textContent=({orbit:'拖动旋转　·　滚轮缩放　·　右键平移',tour:'十段运镜　·　再次点飞览返回',walk:'WASD 移动　·　拖动转身　·　Shift 加速',burst:'虚拟展品　·　按 E 重播　·　Esc 返回'})[mode];
 control.changed=true;
}
function jump(index,duration=.92){
 current=(index+plan.shots.length)%plan.shots.length;
 const [i,n,e,t,l]=plan.shots[current];
 enter('orbit');fly(makePose(e,t,l),duration);
 title(i+'　/　'+plan.shots.length,names[current],current===0?'南京 · 江宁':n==='钟山书院 · 院落'?'院落布局 · 方案示意':n);
 pin(t);
}
function orbitMode(){
 if(mode==='orbit'&&!motion&&current!==0){jump(0);return}
 if(mode==='walk'){
  const eye=camera.position.clone(),dir=new V(Math.sin(yaw),0,-Math.cos(yaw));
  enter('orbit');const t=eye.clone().addScaledVector(dir,20);t.y=4;
  fly({e:eye.addScaledVector(dir,-58).add(new V(17,52,0)),t,f:43},.66);
  title('FREE VIEW','自由视角','拖动旋转，点击地点切换机位');
 }else if(mode!=='orbit')jump(prior);
 else if(motion){motion=null;orbit.enabled=true;orbit.update()}
}
function showBuilding(b){
 enter('orbit');current=plan.shots.findIndex(s=>s[1].includes(b.n));if(current<0)current=0;
 let r=Math.max(...b.shell.map(([x,y])=>Math.hypot(x-b.p[0],y-b.p[1])),b.h*.82,14);
 const [x,y]=b.p;
 fly(makePose([x+.97*r,y-1.96*r,b.h+.99*r],[x,y,.37*b.h],31));
 title(b.kl,b.n,(b.kind==='academy'?'院落方案示意':b.f+' 层参考')+' · '+b.h+' m'+(b.basis.includes('估算')?' 估算':''));pin(b.p);
}
function point(p){
 enter('orbit');const [x,y]=p;
 fly(makePose([x+101,y-194,169],[x,y,5],31));
 title('FREE VIEW','自由视角','双击建筑查看名称');pin(p);
}
function overBridge([x,y]){
 return plan.bridges.some(([name,pts,w])=>pts.slice(1).some(([u,v],i)=>{
  const [a,b]=pts[i],dx=u-a,dy=v-b;
  const t=clamp(((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy));
  return Math.hypot(a+t*dx-x,b+t*dy-y)<w*.5+1.32;
 }));
}
const bins=new Map();
for(const row of plan.footings){
 const [z,l,t,r,u]=row;
 for(let i=Math.floor(l/8);i<=Math.floor(r/8);i++)for(let j=Math.floor(t/8);j<=Math.floor(u/8);j++){
  const k=i*1000+j;if(!bins.has(k))bins.set(k,[]);bins.get(k).push(row);
 }
}
function footing(x,y){
 const g=bins.get(Math.floor(x/8)*1000+Math.floor(y/8));
 if(g)for(const [z,l,t,r,u,s]of g)if(x>=l&&x<=r&&y>=t&&y<=u&&inside([x,y],s))return z;
 return null;
}
const onDeck=([x,y])=>plan.decks.some(([X,Y,a])=>{
 const U=(x-X)*Math.cos(a)+(y-Y)*Math.sin(a),V=(y-Y)*Math.cos(a)-(x-X)*Math.sin(a);
 return Math.abs(U)<8.4&&V>=-3.76&&V<=3.79;
});
function valid(p){
 const [x,y]=p;const b=atBlock(p);
 const pavilion=b?.kind==='monument';
 if(pavilion){
  const u=Math.abs(x+.295),v=Math.abs(y-308.646);
  if(Math.hypot(u,v)<1.19||u>1.9&&u<5.55&&v>1.9&&v<5.55)return false;
 }else if(b)return false;
 const south=x>-50&&x<42&&y<-716&&y>-782.8;
 if(!inside(p,plan.border)&&!south)return false;
 if(Math.abs(x+.07)<7.7&&y<-734.8&&y>-741.4)return false;
 if(Math.abs(x)<19.7&&Math.abs(x)>10.56&&y>-72&&y<-48)return false;
 if(Math.abs(x)<15&&y<-147&&y>-161&&footing(x,y)!==null)return true;
 return !plan.lakes.some(r=>inside(p,r))||inside(p,plan.lakes.at(-1))||overBridge(p)||onDeck(p);
}
function level(x,y){
 const z=footing(x,y);if(z!==null)return z+1.714;
 if(Math.abs(x)<12&&y>-72.2&&y<-46)return 4.284+3.8*clamp((y+71.9)/13.76);
 if(Math.abs(x-635.4)<11.83&&y>3.26&&y<23)return 2.04+4.55*clamp((y-3.26)/11.41);
 if(Math.abs(x-805)<7.15&&y>-20.68&&y<-17.5)return 2.2+1.55*clamp((y+20.68)/3.18);
 if(onDeck([x,y]))return 2.045;
 if(overBridge([x,y]))return 2.18;
 return 1.91;
}
function walkingLook(){
 pitch=clamp(pitch,-1.14,1.25);
 camera.rotation.order='YXZ';camera.rotation.y=-yaw;camera.rotation.x=pitch;camera.rotation.z=0;
 camera.getWorldDirection(orbit.target);orbit.target.multiplyScalar(26).add(camera.position);
 control.changed=true;
}
function walkMode(){
 if(mode==='walk'){orbitMode();return}
 let [x,y]=asArray(camera.position),[a,b]=asArray(orbit.target);
 if(mode==='burst'||current===0||current===12||current===3){x=0;y=-113;a=0;b=-49}
 else if(current===30){x=-5.3;y=-771.9;a=-5.5;b=-727}
 else if(current===32){x=-.3;y=304.05;a=-.3;b=308.646}
 else if(current===35){x=-178.8;y=56.83;a=-181.95;b=37.4}
 else if(!valid([x,y])||camera.position.y>80){
  let found=false;
  for(const radius of [52,77,110,135,175]){
   for(const ang of [0,.46,-.46,1.57,-1.57,Math.PI]){
    const px=a+Math.sin(ang)*radius,py=b-Math.cos(ang)*radius;
    if(valid([px,py])){x=px;y=py;found=true;break}
   }
   if(found)break;
  }
  if(!found){x=0;y=-113;a=0;b=-49}
 }
 enter('walk');camera.position.set(x,level(x,y),-y);
 camera.fov=touch?78:67;
 yaw=Math.atan2(a-x,b-y);pitch=current===32?.99:.135;walkingLook();
 title('WALK','自由步行',touch?'方向键移动，拖动转身':'WASD 走动，拖动转身');pin([x,y]);
}
function step(dt){
 let f=Number(held.has('KeyW')||held.has('ArrowUp'))-Number(held.has('KeyS')||held.has('ArrowDown'));
 let s=Number(held.has('KeyD')||held.has('ArrowRight'))-Number(held.has('KeyA')||held.has('ArrowLeft'));
 if(!s&&!f)return;
 const v=(held.has('ShiftLeft')||held.has('ShiftRight')?22:6.4)*dt/Math.hypot(s,f);
 let [x,y]=asArray(camera.position);
 const dx=(Math.sin(yaw)*f+Math.cos(yaw)*s)*v,dy=(Math.cos(yaw)*f-Math.sin(yaw)*s)*v;
 if(valid([x+dx,y]))x+=dx;if(valid([x,y+dy]))y+=dy;
 camera.position.set(x,mix(camera.position.y,level(x,y),1-Math.exp(-29*dt)),-y);walkingLook();
 if(!el('places').hidden)pin([x,y])
}
function tour(){
 if(mode==='tour'){orbitMode();return}
 enter('tour');shotNow=-1;start=clock();
}
function touring(t){
 let f=(t-start)*24;
 for(let j=0;j<plan.movie.length;j++){
  const [name,N,e,a,l,E,A,L]=plan.movie[j];
  if(f>=N){f-=N;continue}
  if(shotNow!==j){shotNow=j;title('飞览　'+String(j+1).padStart(2,'0')+' / '+plan.movie.length,name,'东南大学 · 九龙湖校区');pin(a)}
  const u=clamp(f/(N-1));const v=.67*u+.33*ease(u);
  const tween=(x,y)=>x.map((e,i)=>mix(e,y[i],v));
  setPose(makePose(tween(e,E),tween(a,A),mix(l,L,v),true));return;
 }
 jump(prior);
}
function burst(){
 const replay=mode==='burst';
 enter('burst');mixer.setTime(0);start=clock();
 fly(makePose([-5.23,-110.71,4.43],[0,-98,5.72],23.5,true),replay?0:.94);
 title('INTERACTIVE　/　06 s','水晶爆破','图书馆广场 · 可复原展品');pin([0,-98]);
}
function handleInput(){
 window.addEventListener('resize',()=>{resize();if(mode==='orbit'&&!motion&&current>=0)jump(current,0)});
 window.addEventListener('keydown',e=>{
  if(e.code==='Escape'){if(!el('manual').hidden||!el('places').hidden||!el('skyList').hidden){close();el('query').blur();return}document.body.classList.remove('clean');orbitMode();return}
  if(e.target.tagName==='INPUT'||e.ctrlKey||e.altKey||e.metaKey)return;
  if(e.code.startsWith('Arrow'))e.preventDefault();
  if(e.repeat)return;
  held.add(e.code);
  if(e.code==='KeyM')el('guide').click();
  if(e.code==='KeyR'){close();jump(0)}
  if(e.code==='KeyF')el('full').click();
  if(e.code==='KeyH'){close();document.body.classList.toggle('clean')}
  if(e.code==='KeyE'){close();burst()}
  if(e.code==='KeyV'){close();walkMode()}
  if(e.code==='KeyT'){close();tour()}
  if(mode==='orbit'){
   if(e.code==='ArrowLeft')jump(current-1);if(e.code==='ArrowRight')jump(current+1);
  }
 });
 window.addEventListener('keyup',e=>held.delete(e.code));window.addEventListener('blur',()=>{held.clear();drag=null});
 const c=el('scene').querySelector('canvas');
 c.addEventListener('pointerdown',e=>{
  if(motion&&mode==='orbit'){motion=null;orbit.enabled=true;}
  if(mode!=='walk')return;c.setPointerCapture(e.pointerId);drag={x:e.clientX,y:e.clientY,id:e.pointerId};
 });
 c.addEventListener('pointermove',e=>{
  if(!drag||drag.id!==e.pointerId)return;
  yaw+=(e.clientX-drag.x)*(touch?.006:.004);pitch-=(e.clientY-drag.y)*.004;
  drag.x=e.clientX;drag.y=e.clientY;walkingLook();
 });
 for(let name of ['pointerup','pointercancel','lostpointercapture'])c.addEventListener(name,()=>drag=null);
 c.addEventListener('dblclick',e=>{
  if(mode!=='orbit')return;
  const p=ray(e.clientX,e.clientY);if(!p)return;
  const q=asArray(p);const b=atBlock(q);if(b)showBuilding(b);else if(inside(q,plan.border))point(q);
 });
 el('pad').querySelectorAll('button').forEach(b=>{
  b.onpointerdown=e=>{e.preventDefault();b.setPointerCapture(e.pointerId);held.add(b.dataset.key)};
  b.onpointerup=b.onpointercancel=b.onlostpointercapture=()=>held.delete(b.dataset.key);
 });
}
let last=clock();
function drawLoop(){
 const t=clock(),dt=clamp(t-last,0,.11);last=t;
 if(motion)move(t);
 else if(mode==='tour')touring(t);
 else if(mode==='walk')step(dt);
 else if(mode==='burst'&&t-start<6.18){mixer.setTime(Math.min(t-start,6));control.changed=true;}
 if(control.changed||control.weather>=3){
  if(mode==='orbit'&&!motion){
   orbit.target.y=Math.max(.5,orbit.target.y);camera.position.y=Math.max(1.6,camera.position.y);
  }
  draw(orbit.target,camera.position.distanceTo(orbit.target),dt);
 }
 requestAnimationFrame(drawLoop);
}
async function boot(){
 orbit=await init();
 const bytes=Uint8Array.fromBase64?Uint8Array.fromBase64(window.JADE):Uint8Array.from(atob(window.JADE),s=>s.charCodeAt(0));
 const raw=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
 const data=await new GLTFLoader().parseAsync(raw,'');window.JADE=null;
 exhibit=data.scene;stage.add(exhibit);mixer=new T.AnimationMixer(exhibit);
 for(const clip of data.animations){const action=mixer.clipAction(clip);action.setLoop(T.LoopRepeat,Infinity);action.play();}
 console.info('CRYSTAL_READY clips='+data.animations.length);
 guide({jump,orbit:orbitMode,walk:walkMode,tour,burst,back:()=>jump(current-1),next:()=>jump(current+1),point,building:showBuilding,sky:setSky,current:()=>current});
 handleInput();
 const shotFromLink=()=>plan.shots.findIndex(s=>s[0]===location.hash.slice(1));
 const first=shotFromLink();jump(first<0?3:first,0);drawLoop();
 window.addEventListener('hashchange',()=>{const id=shotFromLink();if(id>=0)jump(id)});
 el('wait').style.opacity='0';setTimeout(()=>el('wait').remove(),550);
}
boot().catch(e=>{console.error(e);el('waitText').textContent='加载失败，请使用支持 WebGL 2 的新版 Edge 或 Chrome 打开完整文件';el('bar').style.background='#e69060';});
