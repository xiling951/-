import {installLabels,markings} from './map-labels.js';
import {plan,el,clamp} from './graphics.js';
const d=p=>'M'+p.map(([x,y])=>x+' '+(-y)).join('L');
const shape=(rings,fill,more='')=>rings.length?'<path fill="'+fill+'" fill-rule="evenodd" d="'+rings.map(p=>d(p)+'z').join('')+'" '+more+'/>':'';
const road=(p,w,c)=>'<path fill="none" stroke="'+c+'" stroke-width="'+w+'" stroke-linecap="round" d="'+d(p)+'"/>';
const label=(x,y,i,name)=>'<g class="land" data-jump="'+(i-1)+'" transform="translate('+x+' '+(-y)+')"><circle r="10"/><text y="-19">'+name+'</text></g>';
const escape=t=>t.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const show=t=>el('places').classList.toggle('atlas',t);
export function mapClose(){show(false);el('expand').setAttribute('aria-pressed','false');}
export function chart(callback){
 const svg=el('plan'),g=plan.regions;
 let display=shape([plan.border],'#dde6ce','stroke="#8ca487" stroke-width="4"');
 for(let [k,c]of [['garden','#c2d9a9'],['meadow','#bfd797'],['trees','#adca9d'],['brush','#a3bf90'],['plaza','#eae6d5'],['walk','#fffef8'],['jog','#ce9875'],['cycle','#dbab87'],['parkroads','#edead9'],['water','#76afb9'],['asphalt','#fffefa'],['cars','#cfd1c9'],['bike','#cbded4']]){
  display+=shape(g[k],c,k==='asphalt'?'stroke="#adb9a9" stroke-width="1.7"':'');
 }
 display+=markings(plan);
 for(const [i,kind,x,y,w,h,a]of plan.sports){
  const r=kind==='track'?w/2:2;
  const rect=(W,H,R,C)=>'<rect x="'+(-W/2)+'" y="'+(-H/2)+'" width="'+W+'" height="'+H+'" rx="'+R+'" fill="'+C+'" stroke="#f4efdf" stroke-width=".92"/>';
  display+='<g transform="translate('+x+' '+(-y)+') rotate('+(-a*180/Math.PI)+')">'+rect(w,h,r,kind==='track'?'#c37c5e':kind==='stands'?'#fff7e9':'#82ae9f')+(kind==='track'?rect(w-19,h-19,r-10,'#82b48c'):'')+'</g>';
 }
 for(let [_,p,w] of plan.bridges)display+=road(p,w+2,'#faf2d8');
 for(let [x,y,a]of plan.decks)display+='<rect width="17" height="8" x="-8.5" y="-4" transform="translate('+x+' '+(-y)+') rotate('+(-a*180/Math.PI)+')" fill="#c9986d"/>';
 // Group tree marks into two paths to avoid thousands of interactive DOM nodes.
 display+='<g class="folia" opacity=".59">';
 for(let f of [false,true]){
  const p=plan.treePoints.filter(q=>['金叶','乌桕'].includes(q[3])===f).map(([x,y,h])=>'M'+x+' '+(-y)+'h.1').join('');
  display+='<path d="'+p+'" stroke="'+(f?'#ce9445':'#82a46b')+'" stroke-width="5.8" stroke-linecap="round" fill="none"/>';
 }
 display+='</g>';
 for(const b of plan.blocks){
  const col=b.kl==='专题塑形'||b.kl==='开源构件改造'?'#336864':b.kind==='dorm'?'#a88f72':'#78928d';
  display+='<g class="building" data-id="'+b.id+'"><title>'+escape(b.n)+'</title>'+shape([b.shell],col,'stroke="#f9f7e9" stroke-width="1.1"')+'</g>';
 }
 display+='<g class="landmarks">'+plan.landmarks.map(tuple=>label(...tuple)).join('')+'</g>';
 display+='<g id="micro"></g>';
 display+='<g id="pin"  transform="translate(0 0)"><circle r="56" fill="#fff" fill-opacity=".41"/><circle r="23" fill="#ce552d" stroke="white" stroke-width="7"/></g>';
 svg.innerHTML=display;
 const key=el('expand'),labels=installLabels(svg,plan);
 let tick=0;
 let cx=155,cy=97,width=2014,drag=null,slipped=false;
 const points=new Map();let pinch=null;
 function refresh(w,a=cx,b=cy){
  width=clamp(w,160,2030);
  const expanded=el('places').classList.contains('atlas'),aspect=svg.clientHeight/Math.max(svg.clientWidth,1);
  const h=width*(expanded?Math.max(1560/1985,aspect):1560/1985);
  cx=width>1950?155:clamp(a,-818+.415*width,1149-.415*width);cy=h>1542?91:clamp(b,-697+.415*h,876-.415*h);
  svg.setAttribute('viewBox',[cx-width/2,cy-h/2,width,h].join(' '));
  cancelAnimationFrame(tick);
  if(expanded)tick=requestAnimationFrame(()=>{
   const k=svg.getScreenCTM()?.a;
   if(k>0&&el('places').classList.contains('atlas'))labels(k,[cx,cy,svg.clientWidth/k,svg.clientHeight/k]);
  });
  else{
   el('pin').querySelector('circle').setAttribute('r',56);
   el('pin').querySelector('circle+circle').setAttribute('r',23);
   el('pin').querySelector('circle+circle').setAttribute('stroke-width',7);
  }
 }
 function point(e){
  const p=svg.createSVGPoint();p.x=e.clientX;p.y=e.clientY;return p.matrixTransform(svg.getScreenCTM().inverse());
 }
 function zoom(r,p){
  const k=clamp(width*r,160,2030)/width;refresh(width*k,p?p.x+(cx-p.x)*k:cx,p?p.y+(cy-p.y)*k:cy);
 }
 key.onclick=()=>{
  const opening=!el('places').classList.contains('atlas');
  show(opening);key.setAttribute('aria-pressed',String(opening));
  refresh(opening&&innerWidth<720?832:2020,155,97);
 };
 el('zoomIn').onclick=()=>zoom(.68);el('zoomOut').onclick=()=>zoom(1.47);
 el('resetZoom').onclick=()=>refresh(2020,155,97);
 svg.onwheel=e=>{if(!el('places').classList.contains('atlas'))return;e.preventDefault();zoom(e.deltaY>0?1.22:.82,point(e))};
 svg.onpointerdown=e=>{
  slipped=false;if(!el('places').classList.contains('atlas'))return;
  points.set(e.pointerId,[e.clientX,e.clientY]);
  if(points.size===2){
   const [[x,y],[u,v]]=[...points.values()];pinch={distance:Math.max(7,Math.hypot(x-u,y-v)),width};
   drag=null;slipped=true;return;
  }
  drag=[e.clientX,e.clientY,cx,cy,e.pointerId];
 };
 svg.onpointermove=e=>{
  if(points.has(e.pointerId))points.set(e.pointerId,[e.clientX,e.clientY]);
  if(pinch&&points.size===2){
   const [[x,y],[u,v]]=[...points.values()];refresh(pinch.width*pinch.distance/Math.max(7,Math.hypot(x-u,y-v)));return;
  }
  if(!drag||drag[4]!==e.pointerId)return;
  const x=e.clientX-drag[0],y=e.clientY-drag[1];
  if(Math.hypot(x,y)<4&&!slipped)return;
  if(!slipped)svg.setPointerCapture(e.pointerId);slipped=true;
  const scale=svg.getScreenCTM().a;refresh(width,drag[2]-x/scale,drag[3]-y/scale);
 };
 svg.onpointerup=svg.onpointercancel=svg.onlostpointercapture=e=>{drag=null;points.delete(e.pointerId);if(points.size<2)pinch=null;};
 svg.onclick=e=>{
  if(slipped)return;
  const p=point(e),tag=e.target.closest('[data-jump]'),bld=e.target.closest('[data-id]');
  callback([p.x,-p.y],tag?+tag.dataset.jump:null,bld?+bld.dataset.id:null);
 };
 window.addEventListener('resize',()=>{if(el('places').classList.contains('atlas'))refresh(width)});
 refresh(2014);
}
