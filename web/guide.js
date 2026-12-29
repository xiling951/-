import {chart,mapClose} from './chart.js';
import {el,plan,clamp} from './graphics.js';
const icons={
 sun:'M12 1v3m0 16v3M1 12h3m16 0h3M4.2 4.2l2 2m11.6 11.6 2 2M4.2 19.8l2-2M17.8 6.2l2-2M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0',
 evening:'M2 17h20M5 21h14M6 17a6 6 0 0 1 12 0M12 3v4m-9 1 3 3m15-3-3 3',
 moon:'M21 14A9 9 0 0 1 10 3 9.4 9.4 0 1 0 21 14Z',
 rain:'M4 14a4 4 0 0 1 1-8a7 7 0 0 1 13 2a3 3 0 0 1 1 6M8 13l-1 4m6-4-1 4m6-4-1 4m-7 3-.4 2m5.5-2-.5 2',
 snow:'M12 1v22M3 6l18 12M3 18 21 6M9 3l3 3 3-3M9 21l3-3 3 3M3 10l4-1-1-4M18 19l-1-4 4-1M3 14l4 1-1 4M18 5l-1 4 4 1',
 chev:'M5 9l7 7 7-7',full:'M3 9V3h6m6 0h6v6m0 6v6h-6M9 21H3v-6',about:'M12 11v6m0-10v.2M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0',
 left:'M15 5l-7 7 7 7',right:'M9 5l7 7-7 7',close:'M5 5l14 14M19 5 5 19',
 search:'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0M15 15l6 6',
 map:'M2 5l7-3 6 3 7-3v17l-7 3-6-3-7 3ZM9 2v17m6-14v17',
 cube:'M12 2l9 5v10l-9 5-9-5V7ZM3 7l9 5 9-5M12 12v10',
 walk:'M11 4a2 2 0 1 1 4 0 2 2 0 1 1-4 0ZM5 13l1-4 6-2 4 5 4 1M12 7l-2 7 5 3 1 5M10 14l-2 5-5 2',
 film:'M2 7q0-2 2-2h10q2 0 2 2v10q0 2-2 2H4q-2 0-2-2zM16 10l6-4v12l-6-4',
 spark:'M10 2l2.5 7.5L20 12l-7.5 2.5L10 22l-2.5-7.5L1 12l6.5-2.5zM19 2v6m-3-3h6m-3 12v5m-2.5-2.5h5'
};
const icon=key=>'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+icons[key]+'"/></svg>';
export const names=['校区全景','李文正图书馆','月牙湾','图书馆门廊','扇形草坪','九曲桥','九龙湖体育馆','焦廷标馆','游泳馆','至善亭','人文社科综合楼','桃园宿舍','校区总平面','公共教学区','月牙湾','体育组团','图书馆中庭','北部教研楼','大草坪','图书馆西侧','南北中轴','纪忠楼','能环科研综合楼','东大门','兰园宿舍','钟山书院','桃园北食堂','社科楼湖岸','桃园运动场','橘园宿舍','南大门','生医科研综合楼','至善亭藻井','李文正图书馆题匾','阶前花境','九曲桥上','教八站','宿迁玫瑰园','中心湖畔','体育馆台阶','公共教学楼','梅园中庭','教学楼八','中央大道','中轴鸟瞰','中央大道花园','金智楼','计算机楼','田家炳楼','软件楼','梅园食堂','橘园食堂','桃园食堂','电子电工实验楼'];
const rows=plan.blocks.slice().sort((a,b)=>a.n.localeCompare(b.n,'zh'));
export const inside=([x,y],P)=>{let a=false;for(let i=0,j=P.length-1;i<P.length;j=i++){
 const [X,Y]=P[i],[u,v]=P[j];if((Y>y)!=(v>y)&&x<(u-X)*(y-Y)/(v-Y)+X)a=!a;
}return a;};
export const atBlock=p=>plan.blocks.find(b=>Math.abs(p[0]-b.p[0])<174&&Math.abs(p[1]-b.p[1])<138&&inside(p,b.shell));
export const title=(n,t,d)=>{el('shotNo').textContent=n;el('here').textContent=t;el('description').textContent=d;};
let timeId;
export function note(text,t=2250){clearTimeout(timeId);el('notify').hidden=false;el('notify').textContent=text;timeId=setTimeout(()=>el('notify').hidden=true,t)}
export function close(){
 mapClose();
 for(const s of ['manual','places','skyList'])el(s).hidden=true;
 el('weather').setAttribute('aria-expanded','false');
}
export function pin(p){el('pin')?.setAttribute('transform','translate('+p[0]+' '+(-p[1])+')');}
export function guide(api){
 document.querySelectorAll('[data-icon]').forEach(n=>n.innerHTML=icon(n.dataset.icon));
 const onclick=(id,cb)=>el(id).addEventListener('click',cb);
 const skies=['晴日','夕照','蓝调','雪景','雨夜'],symbols=['sun','evening','moon','snow','rain'];
 skies.forEach((name,i)=>{
  const b=document.createElement('button');b.innerHTML='<i>'+icon(symbols[i])+'</i>'+name;
  if(!i)b.classList.add('sel');el('skyList').append(b);
  b.onclick=()=>{
   el('weather').querySelector('i').innerHTML=icon(symbols[i]);el('weather').querySelector('span').textContent=name;
   [...el('skyList').children].forEach(e=>e.classList.toggle('sel',e===b));close();api.sky(i);
  };
 });
 onclick('weather',()=>{const v=el('skyList').hidden;close();el('skyList').hidden=!v;el('weather').setAttribute('aria-expanded',String(v))});
 onclick('about',()=>{const v=el('manual').hidden;close();el('manual').hidden=!v});
 onclick('closeManual',close);onclick('closePlaces',close);
 onclick('full',async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{note('当前浏览器不支持全屏，可按 H 隐藏界面')}});
 let view=true;
 function display(){
  const q=el('query').value.toLowerCase().trim();
  const panel=el('list');panel.replaceChildren();panel.scrollTop=0;
  el('toViews').classList.toggle('sel',view);el('toBuildings').classList.toggle('sel',!view);
  function item(callback,name,desc,k,url,sel){
   const b=document.createElement('button');b.className=sel?'sel':'';
   if(url){const img=document.createElement('img');img.alt='';img.src=url;b.append(img)}
   const n=document.createElement('span');n.className='n';n.textContent=name;
   const meta=document.createElement('span');meta.className='meta';meta.textContent=k+'  ·  '+desc;
   n.append(meta);b.append(n);b.onclick=()=>{close();callback()};panel.append(b);
  }
  if(view)plan.shots.forEach(([i,name],k)=>{
   if(!(name+names[k]+i).toLowerCase().includes(q))return;
   item(()=>api.jump(k),names[k],name.split(' · ').at(-1),i,window.THUMBS[k],api.current()===k);
  });
  else rows.forEach(b=>{
   if(!(b.n+b.id).toLowerCase().includes(q))return;
   item(()=>api.building(b),b.n,b.f+' 层参考　约 '+Math.round(b.a)+' m²',b.kl,null,false)
  });
  if(!panel.children.length){
   const p=document.createElement('button');p.textContent='没有匹配项，切换到'+(view?'建筑目录':'摄影机位');p.onclick=()=>{view=!view;display()};panel.append(p);
  }
 }
 chart((p,num,id)=>{
  if(num!==null){close();api.jump(num);return;}
  const b=id===null?atBlock(p):plan.blocks.find(k=>k.id===id);
  if(!b&&!inside(p,plan.border))return;
  close();if(b)api.building(b);else api.point(p);
 });
 onclick('guide',()=>{const v=el('places').hidden;close();if(v){el('places').hidden=false;el('query').value='';view=true;display();el('resetZoom').click()}});
 el('query').oninput=()=>{
  let q=el('query').value.trim().toLowerCase();
  if(q&&!plan.shots.some(([i,n],k)=>(i+n+names[k]).toLowerCase().includes(q)))view=false;
  display();
 };
 el('query').onkeydown=e=>{if(e.key==='Enter')el('list').firstElementChild?.click()};
 onclick('toViews',()=>{view=true;display()});onclick('toBuildings',()=>{view=false;display()});
 el('scene').addEventListener('pointerdown',close);
 for(const n of ['orbit','walk','tour','burst','back','next'])onclick(n,()=>{close();api[n]()});
}
