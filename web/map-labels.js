// Letter sizes are in screen pixels. Road labels lie on the OSM centre lines.
// Prioritized, collision-checked labels keep the small-screen view readable.
const escaped=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const width=s=>Array.from(s).reduce((n,c)=>n+(c.charCodeAt(0)>255?1:.64),0);
function roadNames(paths){
 const segments=[];
 for(const [,name,p]of paths)if(name&&p.length>1){
  const lengths=p.map((a,i)=>i?dist(a,p[i-1]):0),total=lengths.reduce((u,v)=>u+v,0);
  if(total<54)continue;
  function at(f){
   let acc=total*f;
   for(let j=1;j<p.length;j++){
    if(acc>lengths[j]){acc-=lengths[j];continue}
    const t=acc/(lengths[j]||1);
    return p[j-1].map((v,k)=>v+(p[j][k]-v)*t)
   }return p.at(-1);
  }
  for(const f of [.5,.24,.76,.08,.92]){
   const delta=Math.min(.075,35/total);
   const a=at(f-delta),b=at(f+delta),[x,y]=at(f);
   if(dist(a,b)<1.64*delta*total)continue;
   let angle=Math.atan2(a[1]-b[1],b[0]-a[0])*180/Math.PI;
   if(angle>90)angle-=180;else if(angle< -90)angle+=180;
   segments.push({name,x,y,angle,total,priority:total*(f===.5?1:f===.24||f===.76?.72:.52)});
  }
 }
 return segments.sort((a,b)=>b.priority-a.priority);
}
export function installLabels(svg,plan){
 const roads=roadNames(plan.paths);
 const blocks=plan.blocks.filter(b=>!/[·]\d+/.test(b.n)).sort((a,b)=>b.a-a.a);
 const notes=document.getElementById('micro');
 const unit=document.getElementById('mapUnit');
 const land=svg.querySelector('.landmarks'),pin=svg.querySelector('#pin');
 const parks=plan.parks.filter(([,k])=>k==='cars').concat(plan.parks.filter(([,k])=>k==='bike'));
 function draw(pixels,box){
  if(!box||!pixels)return;
  const [cx,cy,w,h]=box;
  const factor=1/pixels,small=svg.clientWidth<710;
  const len=[500,250,100,50,25,10,5].find(v=>v*pixels<=(small?84:117))||5;
  unit.style.width=(len*pixels)+'px';unit.textContent=len+' m';
  svg.classList.toggle('detail',pixels>.95);
  const clipped=(x,y,pad=20)=>Math.abs(x-cx)*pixels>w*pixels*.5+pad||Math.abs(y-cy)*pixels>h*pixels*.5+pad;
  let txt='';const seen=[];
  function reserve(x,y,xlen,ylen,force=false){
   if(!force&&seen.some(([X,Y,W,H])=>Math.abs(x-X)<W+xlen+factor*4&&Math.abs(y-Y)<H+ylen+factor*3))return false;
   seen.push([x,y,xlen,ylen]);return true;
  }
  const fmt=n=>n.toFixed(3);
  const entered=pin.transform.baseVal.getItem(0).matrix;
  pin.querySelector('circle').setAttribute('r',fmt(18*factor));
  pin.querySelector('circle+circle').setAttribute('r',fmt(7*factor));
  pin.querySelector('circle+circle').setAttribute('stroke-width',fmt(2*factor));
  reserve(entered.e,entered.f,factor*11,factor*11,true);
  const font=small?12.3:14;
  const simple=pixels<.84;
  for(const [j,[x,y,num,name]]of plan.landmarks.entries()){
   const g=land.children[j];
   let hide=clipped(x,-y,95);
   if(num===37&&pixels>.51)hide=true;
   if(!simple&&![36,31,19,38,24,14,18].includes(num))hide=true;
   if(pixels>1.25&&[14,18].includes(num))hide=true;
   if(!hide&&pixels<.265&&!([4,36,7,31,10,38,22,25,12,30,42,11,19].includes(num)))hide=true;
   if(!hide)hide=!reserve(x,-y-9*factor,width(name)*font*.52*factor,14*factor,num===4&&pixels>.26);
   g.style.display=hide?'none':'';
   if(!hide){
    g.setAttribute('transform','translate('+x+' '+(-y)+') scale('+fmt(factor*font/32)+')');
    g.style.fontSize='32px'
   }
  }
  function text(x,y,name,cls,sz,angle=0,more=''){
   txt+='<text class="'+cls+'" transform="translate('+fmt(x)+' '+fmt(-y)+') rotate('+fmt(angle)+') scale('+fmt(factor)+')" font-size="'+sz+'" '+more+'>'+escaped(name)+'</text>';
  }
  if(pixels>.51){
   for(const [,name,x,y] of plan.stop)if(!clipped(x,-y)&&reserve(x,-y,27*factor,9*factor)){
    txt+='<g data-jump="36" class="station" transform="translate('+x+' '+(-y)+') scale('+fmt(factor)+')"><rect x="-29" y="-10" width="58" height="20" rx="5"/><text y="1.5" font-size="12">'+escaped(name)+'</text></g>';
   }
   const size=small?11.6:12.6;
   for(const b of blocks){
    let [x,y]=b.p;const name=b.n.replace('东南大学九龙湖校区','');
    if(clipped(x,-y,100)||b.a*pixels*pixels<470)continue;
    const len=width(name);
    if(!reserve(x,-y,len*size*.5*factor+factor*1,size*.59*factor))continue;
    text(x,y,name,'buildingLabel',size,0,'data-id="'+b.id+'"');
   }
  }
  if(pixels>.40){
   const placed=[];
   for(const {x,y,angle,total,name}of roads){
    if(name==='九曲桥'||clipped(x,-y,-10)||total*pixels<85||placed.some(t=>t.name===name&&dist([x,y],[t.x,t.y])*pixels<382))continue;
    const sz=small?10.6:11.4,width=sz*name.length*.595;
    const ca=Math.abs(Math.cos(angle*Math.PI/180)),sa=Math.abs(Math.sin(angle*Math.PI/180));
    if(!reserve(x,-y,(width*ca+6.5*sa)*factor,(width*sa+6.5*ca)*factor))continue;
    placed.push({name,x,y});text(x,y,name,'roadName',sz,angle)
   }
  }
  if(pixels>1.05)for(const [,type,x,y]of parks){
   if((type==='bike'&&pixels<1.5)||clipped(x,-y)||!reserve(x,-y,10*factor,10*factor))continue;
   txt+='<g transform="translate('+x+' '+(-y)+') scale('+fmt(factor)+')" class="parkDot"><rect x="-8" y="-8" width="16" height="16" rx="3" fill="'+(type==='cars'?'#47718c':'#459287')+'"/><text y="1" font-size="11">'+(type==='cars'?'P':'骑')+'</text></g>';
  }
  notes.innerHTML=txt;
 }
 return draw;
}
export function markings(plan){
 const zebra=plan.crossings.map(([x,y,a,w])=>'<g transform="translate('+x+' '+(-y)+') rotate('+(-a*180/Math.PI)+')"><path d="M0 '+(-w/2)+'v'+w+'" fill="none" stroke="#a3b5a9" stroke-width="4.7" stroke-dasharray=".61 .66"/></g>').join('');
 // The garden rectangles and paving rings use the same dimensions as neighborhood.axis().
 const breaks=[409.3,433.54,454.09,475.57,498.47,520.4,541.63,562.05,580.07];
 let garden='<g class="parterre" transform="translate(-4.258 0)">';
 for(let i=0;i<breaks.length-1;i++)for(let side of [-1,1]){
  const x=side*([3,4].includes(i)?16.28:13.51)-2.59;
  garden+='<rect x="'+x+'" y="'+(breaks[i]+2.18)+'" width="5.18" height="'+(breaks[i+1]-breaks[i]-4.35)+'" fill="#ad7658" stroke="#649265" stroke-width="1.32"/>';
 }
 garden+='<g transform="translate(0 497.55)"><circle r="12.8" fill="#f8efda" stroke="#ae9263" stroke-width=".7"/>';
 for(let r of [11.1,8.41,5.96,3.06])garden+='<circle r="'+r+'" fill="none" stroke="#b49571" stroke-width="1.12" stroke-dasharray="'+(Math.PI*r/20)+' '+(Math.PI*r/20)+'"/>';
 garden+='<circle r="1.68" fill="#995f44"/></g></g>';
 return '<g class="crossing">'+zebra+'</g>'+garden;
}
