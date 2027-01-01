{
const $=i=>document.getElementById(i), still=matchMedia('(prefers-reduced-motion: reduce)'), RAD=Math.PI/180;
const D=JSON.parse($('data').textContent), {FL,RM,C}=D;   // written by explore.cjs: sizes as on the drawings, positions in metres, the same cameras the pictures were made with
const size=r=>r.size, room=id=>RM.find(r=>r.id===id);

// ---- camera maths shared by pins and panoramas
const HN=C.n, HREST=C.rest;
const camHero=i=>{const a=(C.a0+C.span*i/(HN-1))*RAD;return{p:[C.t[0]+C.R*Math.sin(a),C.y,C.t[2]+C.R*Math.cos(a)],t:C.t,fov:36,sx:-.06,sy:.05}};
const camMap=f=>({p:[C.mx,FL[f].y+C.up,C.mz+C.back],t:[C.mx,FL[f].y,C.mz],fov:40,sx:C.msx,sy:0});
function project(c,q){                                 // world point -> 0..1 on the 16:9 plate
  const s=(a,b)=>a.map((v,i)=>v-b[i]),dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],x=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],nm=a=>a.map(v=>v/Math.hypot(...a));
  const F=nm(s(c.t,c.p)),R=nm(x(F,[0,1,0])),U=x(R,F),v=s(q,c.p),z=dot(v,F),k=.5/Math.tan(c.fov*RAD/2);
  return[.5+(dot(v,R)/z*k-c.sx)*9/16,.5-dot(v,U)/z*k+c.sy];
}
// ---- plate placement: how the 16:9 picture sits in the window in each view
const stage=$('stage'),plate=$('plate'),tall=()=>innerWidth/innerHeight<1.1;
function place(v){
  const W=innerWidth,H=innerHeight;let w=Math.max(W,H*16/9),h=w*9/16,x=(W-w)/2,y=(H-h)/2;
  if(v==='hero'&&tall()){h=H*.64;w=h*16/9;x=W/2-w*.47;y=0}
  if(v==='map'){if(tall()){w=W/.64;h=w*9/16;x=-w*.105;y=Math.max(56,(H*.54-h)/2+20)}else x=Math.min(0,Math.max(W-w,(W-370)/2-w*.41))}
  return{x,y,w,h};
}
let box;
function put(v,ms=0){box=place(v);plate.style.transition=ms?`transform ${ms}ms cubic-bezier(.65,0,.35,1)`:'none';plate.style.width='1600px';plate.style.height='900px';plate.style.transform=`translate(${box.x}px,${box.y}px) scale(${box.w/1600})`;plate.classList.toggle('edge',tall()&&v!=='room')}

// ---- hero arc
const hc=$('hero').getContext('2d'),fr=[];let hi=HREST,shown=-1;
const heroImg=i=>fr[i]||(fr[i]=Object.assign(new Image(),{decoding:'async',onload(){if(Math.abs(i-hi)<3)drawHero()},src:`hero/${String(i).padStart(2,'0')}.webp${D.v}`}));
const okImg=i=>fr[i]&&fr[i].complete&&fr[i].naturalWidth;
function drawHero(){let i=Math.round(hi),b=-1;for(let d=0;d<HN&&b<0;d++)b=okImg(i-d)?i-d:okImg(i+d)?i+d:-1;if(b>=0&&b!==shown){hc.drawImage(fr[b],0,0,1280,720);shown=b}if(S.v==='hero')pinAt()}
async function loadArc(){for(const st of[8,4,2,1]){const L=[];for(let i=0;i<HN;i+=st)if(!fr[i])L.push(i);for(let k=0;k<L.length;k+=6)await Promise.all(L.slice(k,k+6).map(i=>{const m=heroImg(i);return m.complete?0:new Promise(r=>{m.addEventListener('load',r);m.addEventListener('error',r)})}));if(st===2&&(innerWidth<700||navigator.connection?.saveData))break}}
let spinId=0;
function spin(to,ms){cancelAnimationFrame(spinId);to=Math.max(0,Math.min(HN-1,to));if(still.matches||!ms){hi=to;drawHero();return Promise.resolve()}
  const a=hi,t0=performance.now();return new Promise(r=>{const f=t=>{const u=Math.min(1,(t-t0)/ms);hi=a+(to-a)*(1-(1-u)**3);drawHero();u<1?spinId=requestAnimationFrame(f):r()};spinId=requestAnimationFrame(f);setTimeout(r,ms+400)})}

// ---- 360 room viewer: one full-screen quad that samples the panorama (rows 15% to 85% of the sphere)
const gl=$('gl').getContext('webgl2',{alpha:false,antialias:false,powerPreference:'low-power'});let look={y:0,p:0,z:1},prog,uni,glOn=false,need=false;
if(gl){const sh=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);return o};prog=gl.createProgram();
  gl.attachShader(prog,sh(gl.VERTEX_SHADER,`#version 300 es
  out vec2 q;void main(){q=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);gl_Position=vec4(q,0.,1.);}`));
  gl.attachShader(prog,sh(gl.FRAGMENT_SHADER,`#version 300 es
  precision highp float;in vec2 q;out vec4 c;uniform sampler2D t;uniform vec2 k,a;const float PI=3.14159265;
  void main(){vec3 d=normalize(vec3(q*k,-1.));float s=sin(a.y),o=cos(a.y);d=vec3(d.x,d.y*o-d.z*s,d.y*s+d.z*o);float u=atan(d.x,-d.z)+a.x;
  c=vec4(textureLod(t,vec2(u/(2.*PI)+.5,(.5-asin(clamp(d.y,-1.,1.))/PI-.15)/.7),0.).rgb,1.);}`));
  gl.linkProgram(prog);gl.useProgram(prog);uni={k:gl.getUniformLocation(prog,'k'),a:gl.getUniformLocation(prog,'a')};gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE)}
function drawPano(){if(need)return;need=true;requestAnimationFrame(()=>{need=false;if(!gl||!glOn)return;const c=gl.canvas,d=Math.min(devicePixelRatio||1,2),W=Math.round(innerWidth*d),H=Math.round(innerHeight*d);if(c.width!==W||c.height!==H){c.width=W;c.height=H}
  const b=place('room'),ky=Math.tan(33*RAD)*innerHeight/b.h*look.z,lim=Math.max(0,62*RAD-Math.atan(ky));look.p=Math.max(-lim,Math.min(lim,look.p));gl.viewport(0,0,W,H);gl.uniform2f(uni.k,ky*W/H,ky);gl.uniform2f(uni.a,look.y,look.p);gl.drawArrays(gl.TRIANGLES,0,3)})}
const pano={},getPano=id=>pano[id]||(pano[id]=new Promise((ok,no)=>{const i=new Image();i.onload=()=>i.decode().then(()=>ok(i),()=>ok(i));i.onerror=()=>{delete pano[id];no(Error('panorama '+id))};i.src=`pano/${id}.webp${D.v}`}));
function aim(r){const d=r.t.map((v,i)=>v-r.p[i]);look={y:0,z:1,p:Math.atan2(d[1],Math.hypot(d[0],d[2]))}}
function widen(){if(!tall())return;const L=look,t0=performance.now(),f=t=>{const u=still.matches?1:Math.min(1,(t-t0)/900);L.z=1+.38*u*u*(3-2*u);drawPano();if(u<1&&L===look)requestAnimationFrame(f)};requestAnimationFrame(f)}
async function showRoom(r){aim(r);
  if(!gl){$('still').src=`thumb/${r.id}.webp${D.v}`;$('still').classList.add('on');return}
  const im=await getPano(r.id);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,im);glOn=true;drawPano()}

const wait=ms=>new Promise(r=>setTimeout(r,ms));
function dive(r){   // move in on the room's pin while its picture loads
  if(still.matches||!box)return wait(0);const q=project(camMap(r.f),r.pin),k=2.3,x=box.x+q[0]*box.w,y=box.y+q[1]*box.h;plate.style.transition='transform 620ms cubic-bezier(.5,0,.75,0)';plate.style.transform=`translate(${innerWidth/2-(x-box.x)*k}px,${innerHeight/2-(y-box.y)*k}px) scale(${box.w/1600*k})`;return wait(560)}
// ---- views and routing
let S={v:'',f:0,id:''},token=0,start=true;
const parse=h=>{h=h.replace('#','');const f=FL.findIndex(x=>x.id===h),r=room(h);return r?{v:'room',f:r.f,id:r.id}:f>=0?{v:'map',f,id:''}:{v:'hero',f:0,id:''}};
const nav=h=>{if(location.hash.slice(1)===h)return go(parse(h));location.hash=h||'house'};
function layers(v){$('hero').classList.toggle('on',v==='hero');$('mapImg').classList.toggle('on',v==='map');$('gl').classList.toggle('on',v==='room'&&!!gl);if(v!=='room'||gl)$('still').classList.remove('on')}
function chrome(v){for(const[i,k]of[['intro','hero'],['panel','map'],['roomUI','room'],['rail','room']])$(i).hidden=k!==v;$('pins').style.visibility=v&&v!=='room'?'':'hidden'}
const mapReady=f=>new Promise(r=>{const m=$('mapImg'),s=`map/${f}.webp${D.v}`;if(m.getAttribute('src')!==s)m.src=s;m.decode().then(r,r)});
async function go(n){
  const o=S,tk=++token;if(o.v===n.v&&o.f===n.f&&o.id===n.id)return;chrome('');const bz=setTimeout(()=>$('busy').classList.add('on'),350);
  try{
    if(n.v==='hero'){if(o.v==='map'){hi=HREST;shown=-1;drawHero()}}
    else if(n.v==='map'){if(o.v==='hero'&&!start)await spin(HREST,Math.min(500,Math.abs(hi-HREST)*20))
      if(tk===token)await mapReady(n.f)}
    else{const r=room(n.id);if(o.v==='map'&&o.f===n.f){const p=getPano(r.id).catch(()=>0);await dive(r);await p}
      else if(o.v==='room'){$('gl').classList.remove('on');await wait(still.matches?0:300)}
      if(tk===token)await showRoom(r).catch(()=>{$('still').src=`thumb/${r.id}.webp${D.v}`;$('still').classList.add('on')})}
  }finally{clearTimeout(bz);$('busy').classList.remove('on')}
  if(tk!==token)return;
  S=n;start=false;stage.className=n.v;put(n.v);layers(n.v);
  if(n.v!=='room')setTimeout(()=>{if(S.v!=='room')glOn=false},500);
  build();chrome(n.v);pinAt();if(n.v==='room')widen();
  const t=n.v==='hero'?'Outside the house':n.v==='map'?FL[n.f].n:room(n.id).n;$('say').textContent=t;document.title=(n.v==='hero'?'Explore':t+' ·')+' '+D.title;
  if(o.v)(n.v==='room'?$('roomName'):n.v==='map'?$('panel').querySelector('h2'):$('h')).focus({preventScroll:true});
  const same=RM.filter(r=>r.f===n.f);                 // fetch what the visitor is likely to want next, one at a time
  if(n.v==='map'&&!navigator.connection?.saveData){await getPano(same[0].id).catch(()=>0)}
}
function build(){
  $('pins').innerHTML='';const pin=(l,h,id)=>{const b=document.createElement('button');b.className='pin';b.textContent=l;b.onclick=()=>nav(h);b.dataset.id=id;$('pins').append(b)};
  if(S.v==='hero')FL.forEach(f=>pin(f.n,f.id,f.id));
  if(S.v==='map'){const F=FL[S.f],R=RM.filter(r=>r.f===S.f);R.forEach(r=>pin(r.n,r.id,r.id));
    $('panel').innerHTML=`<div class="tabs">${FL.map((f,i)=>`<button data-go="${f.id}"${i===S.f?' aria-current="true"':''}>${f.s}</button>`).join('')}</div><h2 tabindex="-1">${F.n}</h2><p>${F.d}</p><ul>${R.map(r=>`<li><button data-go="${r.id}"><img src="thumb/${r.id}.webp${D.v}" alt="" width="72" height="48"><span><b>${r.n}</b><small>${size(r)}</small></span><span aria-hidden="true">→</span></button></li>`).join('')}</ul>${F.rest.map(([n,z])=>`<div class="rest"><span>${n}</span><small>${z}</small></div>`).join('')}<p style="margin:16px 0 0"><button class="pill ghost" data-go="house">Back outside</button></p>`;
    $('panel').scrollTop=0;
    const hot=(id,on)=>document.querySelectorAll(`[data-id="${id}"],[data-go="${id}"]`).forEach(e=>e.classList.toggle('hot',on));
    R.forEach(r=>document.querySelectorAll(`[data-id="${r.id}"],li [data-go="${r.id}"]`).forEach(e=>{e.onpointerenter=()=>{hot(r.id,true);getPano(r.id).catch(()=>0)};e.onpointerleave=()=>hot(r.id,false)}))}
  if(S.v==='room'){const r=room(S.id);$('roomFloor').textContent=FL[r.f].n+' · '+size(r);$('roomName').textContent=r.n;$('roomNote').textContent=r.note;const i=RM.indexOf(r),nx=RM[(i+1)%RM.length];$('next').textContent='Next: '+nx.n;$('next').onclick=()=>nav(nx.id);$('back').onclick=()=>nav(FL[r.f].id);
    $('rail').innerHTML=RM.map(q=>`<button data-go="${q.id}"${q===r?' aria-current="true"':''}><img src="thumb/${q.id}.webp${D.v}" alt="" width="124" height="74"><span>${q.n}</span></button>`).join('');const c=$('rail').querySelector('[aria-current]'),R=$('rail');R.scrollTo(c.offsetLeft-R.clientWidth/2+60,c.offsetTop-R.clientHeight/2+37);getPano(nx.id).catch(()=>0)}
}
function pinAt(){if(S.v==='room'||!box)return;const c=S.v==='hero'?camHero(hi):camMap(S.f),set=[];
  document.querySelectorAll('.pin').forEach(b=>{const o=S.v==='hero'?FL.find(f=>f.id===b.dataset.id):room(b.dataset.id),q=project(c,o.pin),w=b.offsetWidth,h=b.offsetHeight;let x=box.x+q[0]*box.w-w/2,y=box.y+q[1]*box.h-h/2;
    x=Math.max(6,Math.min(innerWidth-w-6,x));for(let k=0;k<6;k++){const z=set.find(s=>x<s.x+s.w+4&&x+w+4>s.x&&y<s.y+s.h+4&&y+h+4>s.y);if(!z)break;y=z.y+z.h+5}
    set.push({x,y,w,h});b.style.transform=`translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`})}

// ---- input
$('floors').innerHTML=FL.map((f,i)=>`<button class="pill ${i?'ghost':'solid'}" data-go="${f.id}">${f.n}</button>`).join('');
document.addEventListener('click',e=>{const b=e.target.closest('[data-go]');if(b)nav(b.dataset.go)});
let P=null,vel=0;
stage.addEventListener('pointerdown',e=>{if(e.target.closest('.pin'))return;P={x:e.clientX,y:e.clientY};vel=0;cancelAnimationFrame(spinId);stage.setPointerCapture(e.pointerId);stage.classList.add('drag')});
stage.addEventListener('pointermove',e=>{if(!P)return;const dx=e.clientX-P.x,dy=e.clientY-P.y;P={x:e.clientX,y:e.clientY};turn(dx,dy);vel=dx});
const up=()=>{if(!P)return;P=null;stage.classList.remove('drag');if(still.matches)return;const g=()=>{if(P||Math.abs(vel)<.4)return;vel*=.92;turn(vel,0);spinId=requestAnimationFrame(g)};g()};
stage.addEventListener('pointerup',up);stage.addEventListener('pointercancel',up);
function turn(dx,dy){if(S.v==='hero'){hi=Math.max(0,Math.min(HN-1,hi-dx*.09*HN/81));drawHero()}else if(S.v==='room'){const k=2*Math.tan(33*RAD)/place('room').h;look.y-=dx*k;look.p+=dy*k;drawPano()}}
let glide=0;function step(d){if(S.v==='hero')return spin(hi+d*HN*.15,450);if(S.v!=='room')return;cancelAnimationFrame(glide);const a=look.y,t0=performance.now(),ms=still.matches?1:500;const f=t=>{const u=Math.min(1,(t-t0)/ms);look.y=a+d*.6*(1-(1-u)**3);drawPano();if(u<1)glide=requestAnimationFrame(f)};glide=requestAnimationFrame(f)}
$('lookL').onclick=()=>step(-1);$('lookR').onclick=()=>step(1);
addEventListener('keydown',e=>{if(e.key==='Escape'&&S.v!=='hero')nav(S.v==='room'?FL[S.f].id:'house');if(e.target.closest('#rail,#panel'))return;if(e.key==='ArrowLeft'){step(-1);e.preventDefault()}if(e.key==='ArrowRight'){step(1);e.preventDefault()}if(S.v==='room'&&/^Arrow(Up|Down)$/.test(e.key)){look.p+=e.key==='ArrowUp'?.12:-.12;drawPano();e.preventDefault()}});
addEventListener('hashchange',()=>go(parse(location.hash)));
addEventListener('resize',()=>{put(S.v||'hero');pinAt();drawPano()});
document.fonts?.ready.then(pinAt);
$('h').tabIndex=-1;put('hero');heroImg(HREST).addEventListener('load',()=>{shown=-1;drawHero();setTimeout(loadArc,300)},{once:true});
go(parse(location.hash));
window.__x={S:()=>S,look:()=>look,hi:()=>hi};
}
