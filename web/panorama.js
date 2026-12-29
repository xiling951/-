'use strict';
const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)];
const scenes=JSON.parse($('#scenes').textContent);$('#scenes').remove();
const d2r=Math.PI/180,clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),two=v=>('0'+v).slice(-2);
let canvas=$('#sphere'),at=0,current=null,loading=0,pan=0,tilt=0,zoom=1,spin=false,raf=0,then=0,high=0;
const raster=(src,max)=>{
 if(src.naturalWidth<=max)return src;
 const tmp=document.createElement('canvas');tmp.width=max;tmp.height=max/2;
 const c=tmp.getContext('2d');c.imageSmoothingQuality='high';c.drawImage(src,0,0,tmp.width,tmp.height);return tmp;
};
function hardware(gl){
 const compile=(kind,src)=>{
  const s=gl.createShader(kind);gl.shaderSource(s,src);gl.compileShader(s);
  if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s;
 };
 const prog=gl.createProgram();
 gl.attachShader(prog,compile(gl.VERTEX_SHADER,'#version 300 es\nout vec2 xy;void main(){vec2 p=vec2((gl_VertexID<<1)&2, gl_VertexID&2);xy=2.*p-1.;gl_Position=vec4(xy,0.,1.);}'));
 gl.attachShader(prog,compile(gl.FRAGMENT_SHADER,'#version 300 es\nprecision highp float;\n'+
 'in vec2 xy;out vec4 outColor;uniform vec2 axes;uniform vec4 look;uniform sampler2D sky;'+
 'void main(){vec2 t=xy*axes;float v=t.y*look.w+look.z;float w=look.w-t.y*look.z;'+
 'vec3 d=normalize(vec3(t.x*look.y+w*look.x,v,w*look.y-t.x*look.x));'+
 'vec2 uv=vec2(.5+atan(d.x,d.z)/6.28318530718,.5-asin(clamp(d.y,-1.,1.))/3.14159265359);'+
 'vec2 dx=dFdx(uv),dy=dFdy(uv);dx.x-=round(dx.x);dy.x-=round(dy.x);'+
 'outColor=textureGrad(sky,uv,dx,dy);}'));
 gl.linkProgram(prog);if(!gl.getProgramParameter(prog,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(prog));
 gl.useProgram(prog);
 const u=gl.getUniformLocation(prog,'axes'),v=gl.getUniformLocation(prog,'look');
 const texture=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,texture);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.REPEAT);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
 return {
  type:'webgl2',
  load(img){
   const limit=Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE),matchMedia('(pointer:coarse)').matches?4096:6144);
   const src=raster(img,limit);
   gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,src);gl.generateMipmap(gl.TEXTURE_2D);
   if(gl.getError()!==gl.NO_ERROR)throw Error('Texture allocation');
  },
  draw(x,y,s,c,t,d){
   const density=Math.min(2,devicePixelRatio,3400/innerWidth,2070/innerHeight);
   fit(Math.round(innerWidth*density),Math.round(innerHeight*density));
   gl.viewport(0,0,canvas.width,canvas.height);gl.uniform2f(u,x,y);gl.uniform4f(v,s,c,t,d);gl.drawArrays(gl.TRIANGLES,0,3);
  }
 };
}
// Lower resolution inverse projection for browsers with GPU acceleration turned off.
function software(){
 const ctx=canvas.getContext('2d',{alpha:false});
 const src=document.createElement('canvas');src.width=3072;src.height=1536;
 const a=src.getContext('2d',{willReadFrequently:true});let tex;
 return {
  type:'canvas',
  load(img){a.drawImage(img,0,0,3072,1536);tex=new Uint32Array(a.getImageData(0,0,3072,1536).data.buffer)},
  draw(x,y,s,c,t,d){
   const active=touches.size||spin,scale=Math.min(devicePixelRatio,Math.sqrt((active?158000:1120000)/innerWidth/innerHeight));
   const w=Math.floor(innerWidth*scale),h=Math.floor(innerHeight*scale);
   fit(w,h);
   const data=ctx.createImageData(w,h),out=new Uint32Array(data.data.buffer);let i=0;
   for(let j=0;j<h;j++){
    const yy=(1-(2*j+1)/h)*y,v=yy*d+t,q=d-yy*t;
    for(let k=0;k<w;k++){
     const xx=((k*2+1)/w-1)*x;
     const u=(4608+Math.atan2(xx*c+q*s,q*c-xx*s)*1536/Math.PI)%3072;
     const dy=768-Math.asin(v/Math.sqrt(1+xx*xx+yy*yy))*1536/Math.PI;
     out[i++]=tex[Math.min(1535,dy|0)*3072+(u|0)];
    }
   }
   ctx.putImageData(data,0,0);
  }
 }
}
function fit(w,h){if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}}
function replace(){const c=canvas.cloneNode(false);canvas.replaceWith(c);canvas=c}
let mode;
try {
 const gl=canvas.getContext('webgl2',{antialias:false,alpha:false,depth:false,stencil:false,preserveDrawingBuffer:false});
 if(!gl)throw Error('no webgl');
 mode=hardware(gl);
}catch{replace();mode=software()}
const touches=new Map();
function visibility(key,pressed){$(key).setAttribute('aria-pressed',String(pressed))}
function map(open){$('#mapCard').hidden=!open;visibility('#map',open)}
function auto(play){spin=play;then=0;visibility('#turn',play);update()}
function home(){pan=0;tilt=current?.pitch||0;zoom=1;auto(false);update()}
function clean(hide){document.body.classList.toggle('clean',hide);$('#restore').hidden=!hide;map(false)}
function magnify(v){zoom=clamp(v,.76,3.35);update()}
function factors(){
 const ar=innerWidth/innerHeight;
 const x=Math.tan((current?.fov||80)*d2r/2)*Math.min(1,Math.max(.58,ar*1.34))/zoom;
 const y=Math.min(1.9,x/ar);
 return [y*ar,y];
}
function update(){if(!raf)raf=requestAnimationFrame(draw)}
function draw(tick){
 raf=0;if(!current)return;
 if(spin){if(then)pan+=Math.min(70,tick-then)*.005;then=tick;update()}
 const lat=tilt*d2r,lon=pan*d2r;
 mode.draw(...factors(),Math.sin(lon),Math.cos(lon),Math.sin(lat),Math.cos(lat));
 $('#magnify').textContent=zoom.toFixed(1)+'×';
 const az=((current.yaw+pan-3.66)%360+360)%360;
 $('#dial').style.transform='rotate('+(-az)+'deg)';
 $('#bearing').textContent=String(Math.round(az)%360)+'°';
 canvas.dataset.view=current.id;
}
function bind(){
 const gap=()=>{const [[x,y],[a,b]]=[...touches.values()];return Math.max(8,Math.hypot(x-a,y-b))};
 canvas.onpointerdown=e=>{
  if(e.button!==0)return;
  map(false);auto(false);canvas.setPointerCapture(e.pointerId);touches.set(e.pointerId,[e.clientX,e.clientY]);canvas.focus({preventScroll:true})
 };
 canvas.onpointermove=e=>{
  if(!touches.has(e.pointerId))return;
  const [x,y]=touches.get(e.pointerId),dual=touches.size===2,g=dual?gap():0;
  touches.set(e.pointerId,[e.clientX,e.clientY]);
  if(dual){magnify(zoom*gap()/g);return}
  if(touches.size!==1)return;
  const [a,b]=factors();
  pan-=Math.atan(a)*(e.clientX-x)*2/(innerWidth*d2r);
  tilt=clamp(tilt+Math.atan(b)*(e.clientY-y)*2/(innerHeight*d2r),-89.85,89.85);
  update()
 };
 canvas.onpointerup=canvas.onlostpointercapture=canvas.onpointercancel=e=>{touches.delete(e.pointerId);update()};
 canvas.onwheel=e=>{e.preventDefault();magnify(zoom*Math.exp(-clamp(e.deltaY,-150,150)*.00165))};
 canvas.ondblclick=()=>magnify(zoom>1.45?1:1.8);
 canvas.onwebglcontextlost=e=>{e.preventDefault();auto(false);fallback();openView(at)};
}
function fallback(){replace();mode=software();current=null;touches.clear();bind()}
bind();
let pending;
async function openView(i){
 const rev=++loading;map(false);auto(false);
 at=(i+scenes.length)%scenes.length;const item=scenes[at],img=new Image();
 clearTimeout(pending);pending=setTimeout(()=>{$('#status').hidden=false;$('#status').textContent='正在打开'+item.name+'…'},360);
 img.decoding='async';img.src=item.image;
 try{
  await img.decode();if(loading!==rev)return;
  try{mode.load(img)}catch{fallback();mode.load(img)}
  img.removeAttribute('src');
  current=item;canvas.dataset.mode=mode.type;
  $('h1').textContent=item.title;
  $('#counter').textContent='360°　 /　 '+two(at+1)+'　·　'+scenes.length;
  $('#tip').textContent=item.note;
  $('title').textContent=item.title+' · 九龙湖校区全景';
  for(const selector of ['nav button','#atlas button'])all(selector).forEach((b,n)=>b.setAttribute('aria-current',String(at===n)));
  const el=$('nav [aria-current=true]'),strip=$('nav');
  strip.scrollTo({left:el.offsetLeft-strip.offsetLeft-(strip.clientWidth-el.offsetWidth)/2,behavior:'instant'});
  clearTimeout(pending);$('#status').hidden=true;home();
 }catch(e){
  if(loading===rev){clearTimeout(pending);$('#status').hidden=false;$('#status').textContent='未能打开此画面，请切换到其他视点。';console.error(e)}
 }
}
scenes.forEach((item,i)=>{
 const b=document.createElement('button'),a=new Image(),s=document.createElement('span');
 b.title=item.title;a.alt='';a.src=item.thumb;s.textContent=item.name;
 b.dataset.id=item.id;b.append(a,s);b.onclick=()=>openView(i);$('nav').append(b);
 const pt=document.createElement('button');pt.textContent=two(i+1);pt.title=item.name;pt.setAttribute('aria-label',item.name);
 pt.onclick=()=>openView(i);$('#atlas').append(pt)
});
function points(){
 const r=$('#atlas').getBoundingClientRect();
 const offset={'04':[-20,8],'34':[14,-8],'10':[-14,10],'33':[12,-13],'39':[-11,-3],'36':[-4,4],'08':[5,-8],'37':[-8,-3],'19':[-14,-3],'47':[12,-6],'51':[8,10],'38':[-10,-5],'52':[-4,2],'44':[-6,1]};
 all('#atlas button').forEach((pt,i)=>{
  const {id,eye:[x,y]}=scenes[i], [dx,dy]=offset[id]||[0,0];
  pt.style.left='calc('+(50+(x-173)/2390*100)+'% + '+dx+'px)';
  pt.style.top='calc('+(50-(y+92)/2390*150)+'% + '+dy+'px)';
  pt.style.setProperty('--line',Math.hypot(dx,dy)+'px');
  pt.style.setProperty('--rot',Math.atan2(-dx,dy)+'rad');
 });
}
points();
function toggle(){clean(!document.body.classList.contains('clean'))}
$('#map').onclick=()=>map($('#mapCard').hidden);
$('#turn').onclick=()=>auto(!spin);$('#reset').onclick=home;
$('#plus').onclick=()=>magnify(zoom*1.22);$('#minus').onclick=()=>magnify(zoom/1.22);
$('#prev').onclick=()=>openView(at-1);$('#next').onclick=()=>openView(at+1);
$('#clean').onclick=toggle;$('#restore').onclick=toggle;
$('#full').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{clean(true)}};
$('nav').onwheel=e=>{if(Math.abs(e.deltaY)>Math.abs(e.deltaX)){e.preventDefault();$('nav').scrollLeft+=e.deltaY}};
window.onresize=()=>{points();update()};
window.onkeydown=e=>{
 if(e.altKey||e.metaKey||e.ctrlKey)return;
 const k=e.key.toLowerCase();
 if(k===' '&&e.target.tagName==='BUTTON')return;
 const actions={arrowleft:()=>openView(at-1),arrowright:()=>openView(at+1),arrowup:()=>{tilt=clamp(tilt+8,-89.8,89.8);update()},arrowdown:()=>{tilt=clamp(tilt-8,-89.8,89.8);update()},
  ' ':()=>auto(!spin),'+':()=>magnify(zoom*1.22),'-':()=>magnify(zoom/1.22),escape:()=>{clean(false);map(false);auto(false)},r:home,h:toggle,m:()=>$('#map').click(),f:()=>$('#full').click()};
 if(actions[k]){e.preventDefault();actions[k]()}
};
window.onhashchange=()=>openView(Math.max(0,scenes.findIndex(p=>p.id===location.hash.slice(1))));
window.onhashchange();
