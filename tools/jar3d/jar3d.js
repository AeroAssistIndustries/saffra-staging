import * as T from 'three';

const V={
  her:{top:[0xf7,0xf3,0xf9],mid:[0xe6,0xcf,0xea],base:[0xcf,0x9f,0xd8],glow:0xD5B5D8},
  him:{top:[0xf2,0xf7,0xf8],mid:[0xc4,0xe2,0xe6],base:[0x86,0xc4,0xcf],glow:0xA7C9CC}
};
// stock 400 cc round PET packer, 45-400 neck (cm). 2.87 in diameter, 5.1 in tall.
const R=3.645,H=12.95,CAPR=2.43,CAPH=1.2,CAPY=11.85,CIRC=22.9,LW=22.225,LH=7.9375,LY=1.0;
const PANX=[1.075,3.22,5.57,7.8].map(x=>x*2.54);   // panel centres along the label
function lathe(prof,N=160,uv=null){ // prof: [[r,y],...]
  const pos=[],uvs=[],idx=[],W=N+1;
  prof.forEach(([r,y],j)=>{for(let i=0;i<=N;i++){const t=i/N*Math.PI*2;pos.push(r*Math.sin(t),y,r*Math.cos(t));uvs.push(i/N,j/(prof.length-1))}});
  for(let j=0;j<prof.length-1;j++)for(let i=0;i<N;i++){const a=j*W+i,b=a+1,c=a+W,d=c+1;idx.push(a,b,c,b,d,c)}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('uv',new T.Float32BufferAttribute(uvs,2));g.setIndex(idx);g.computeVertexNormals();
  const n=g.attributes.normal;for(let j=0;j<prof.length;j++){const a=j*W,b=a+N;const x=(n.getX(a)+n.getX(b))/2,y=(n.getY(a)+n.getY(b))/2,z=(n.getZ(a)+n.getZ(b))/2,l=Math.hypot(x,y,z)||1;n.setXYZ(a,x/l,y/l,z/l);n.setXYZ(b,x/l,y/l,z/l)}
  return g;
}
function arc(cx,cy,r,a0,a1,n=10){const o=[];for(let i=0;i<=n;i++){const a=a0+(a1-a0)*i/n;o.push([cx+r*Math.cos(a),cy+r*Math.sin(a)])}return o}
const SHOULDER=(()=>{const o=[];for(let i=0;i<=16;i++){const t=i/16*Math.PI/2;o.push([2.3+(R-2.3)*Math.cos(t),9.35+1.55*Math.sin(t)])}return o})();
const BODY=[[0,0.12],[2.9,0.1],...arc(R-.4,.4,.4,-Math.PI/2,0,8),[R,9.35],...SHOULDER,[2.3,11.0],[2.42,11.05],[2.42,11.25],[2.2,11.3],[2.2,H],[1.95,H]];
function sleeve(r,y0,y1,t0,t1,N=220){ // label: part of a cylinder, u 0..1 left to right seen from outside
  const pos=[],uvs=[],idx=[],nor=[];
  for(let j=0;j<=1;j++)for(let i=0;i<=N;i++){const t=t0+(t1-t0)*i/N;pos.push(r*Math.sin(t),j?y1:y0,r*Math.cos(t));nor.push(Math.sin(t),0,Math.cos(t));uvs.push(i/N,j)}
  for(let i=0;i<N;i++){const a=i,b=i+1,c=i+N+1,d=c+1;idx.push(a,b,c,b,d,c)}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('normal',new T.Float32BufferAttribute(nor,3));g.setAttribute('uv',new T.Float32BufferAttribute(uvs,2));g.setIndex(idx);return g;
}
function sealGeo(){ // 30 mm round head on the cap, 12 mm tail over the edge, down the side and onto the shoulder
  const top=CAPY+CAPH+.012,pos=[],uvs=[],idx=[],IW=3.0,IL=6.2,hw=.6;
  // head: disc, centred on the cap
  const c0=0;pos.push(0,top,0);uvs.push(.5,1-1.5/IL);const HN=64;
  for(let i=0;i<=HN;i++){const a=i/HN*Math.PI*2;pos.push(1.5*Math.sin(a),top,1.5*Math.cos(a));uvs.push(.5+1.5*Math.sin(a)/IW,1-(1.5+1.5*Math.cos(a))/IL)}
  for(let i=0;i<HN;i++)idx.push(c0,c0+1+i,c0+2+i);
  // tail path along the meridian: [radius, y] by distance s from the head centre
  const path=[];const e=.012;
  for(let s=1.38;s<CAPR-.08;s+=.1)path.push([s,top,s,0]);
  arc(CAPR-.1,top-.1,.1+e,Math.PI/2,0,6).forEach(([r,y],i)=>path.push([r,y,CAPR-.08+i*.026,1]));
  let s0=CAPR+.08;for(let y=top-.12;y>CAPY;y-=.12)path.push([CAPR+e,y,s0+(top-.12-y),1]);
  s0+=CAPH-.12;const sh0=[CAPR+e,CAPY],sh1=[2.62,10.85];const d=Math.hypot(sh1[0]-sh0[0],sh1[1]-sh0[1]);
  for(let i=1;i<=4;i++)path.push([sh0[0]+(sh1[0]-sh0[0])*i/4,sh0[1]+(sh1[1]-sh0[1])*i/4,s0+d*i/4,1]);
  s0+=d;let prev=sh1;
  for(const [r,y] of SHOULDER.slice().reverse()){if(y>=10.85)continue;const dd=Math.hypot(r-prev[0],y-prev[1]);s0+=dd;prev=[r,y];if(s0>IL-1.5)break;path.push([r+e*1.5,y,s0,1])}
  const b0=pos.length/3,M=8;
  path.forEach(([r,y,sd,wrap])=>{for(let k=0;k<=M;k++){const t=-hw+2*hw*k/M;
    if(wrap){const a=t/r;pos.push(r*Math.sin(a),y,r*Math.cos(a))}else pos.push(t,y,Math.sqrt(Math.max(0,r*r-0))+0);
    uvs.push(.5+t/IW,1-(1.5+sd)/IL)}});
  for(let j=0;j<path.length-1;j++)for(let k=0;k<M;k++){const a=b0+j*(M+1)+k,b=a+1,c=a+M+1,d2=c+1;idx.push(a,b,c,b,d2,c)}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('uv',new T.Float32BufferAttribute(uvs,2));g.setIndex(idx);g.computeVertexNormals();return g;
}

function loadImg(src){return new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=no;i.src=src})}
async function labelMaps(base,variant,TW){
  const [art,mask]=await Promise.all([loadImg(base+'label-'+variant+'.webp'),loadImg(base+'mask-'+variant+'.webp')]);
  const TH=Math.round(TW*LH/LW), mk=()=>{const c=document.createElement('canvas');c.width=TW;c.height=TH;return c};
  const ca=mk(),cm=mk(),cc=mk(),co=mk();
  const xa=ca.getContext('2d',{willReadFrequently:true}),xm=cm.getContext('2d',{willReadFrequently:true});
  xa.drawImage(art,0,0,TW,TH); xm.drawImage(mask,0,0,TW,TH);
  const A=xa.getImageData(0,0,TW,TH).data,M=xm.getImageData(0,0,TW,TH).data;
  const C=new ImageData(TW,TH),O=new ImageData(TW,TH),c=C.data,o=O.data,v=V[variant];
  const px=TW*1.075/8.75,py=TH*.62/3.125,pr=TW*31/840;
  const lerp=(a,b,t)=>a+(b-a)*t, sm=t=>t*t*(3-2*t);
  for(let y=0;y<TH;y++){
    const t=y/TH; // 0 top
    const g1=sm(Math.min(1,Math.max(0,(t-.30)/.45))), g2=sm(Math.min(1,Math.max(0,(t-.68)/.32)));
    for(let x=0;x<TW;x++){
      const i=(y*TW+x)*4, f=M[i]/255, w=M[i+1]/255, a=A[i+3]/255;
      let r=lerp(lerp(v.top[0],v.mid[0],g1),v.base[0],g2),g=lerp(lerp(v.top[1],v.mid[1],g1),v.base[1],g2),b=lerp(lerp(v.top[2],v.mid[2],g1),v.base[2],g2);
      let ir=26+44*g1, ro=18+14*g1, me=255;
      if(f>0){ // holographic foil: rainbow sweep
        const dx=x-px,dy=y-py,inP=dx*dx+dy*dy<pr*pr*1.08;
        const hh=inP?((dx*.8+dy)/pr*.42+.15*Math.sin(dy/pr*3.1)):(x/TW*7+y/TH*2.2);
        const h=((hh%1)+1)%1*6, k=h|0, q=h-k, hi=255, lo=inP?188:170;
        const ch=[[hi,lerp(lo,hi,q),lo],[lerp(hi,lo,q),hi,lo],[lo,hi,lerp(lo,hi,q)],[lo,lerp(hi,lo,q),hi],[lerp(lo,hi,q),lo,hi],[hi,lo,lerp(hi,lo,q)]][k%6];
        r=lerp(r,ch[0],f);g=lerp(g,ch[1],f);b=lerp(b,ch[2],f);ir=lerp(ir,255,f);ro=lerp(ro,14,f);
      }
      if(w>0){r=lerp(r,250,w);g=lerp(g,250,w);b=lerp(b,250,w);me=lerp(me,0,w);ro=lerp(ro,120,w);ir=lerp(ir,0,w)}
      if(a>0){r=lerp(r,A[i],a);g=lerp(g,A[i+1],a);b=lerp(b,A[i+2],a);me=lerp(me,0,a);ro=lerp(ro,105,a);ir=lerp(ir,0,a)}
      c[i]=r;c[i+1]=g;c[i+2]=b;c[i+3]=255; o[i]=ir;o[i+1]=ro;o[i+2]=me;o[i+3]=255;
    }
  }
  cc.getContext('2d').putImageData(C,0,0); co.getContext('2d').putImageData(O,0,0);
  const map=new T.CanvasTexture(cc),orm=new T.CanvasTexture(co);
  map.colorSpace=T.SRGBColorSpace; orm.colorSpace=T.NoColorSpace;
  [map,orm].forEach(t=>{t.wrapS=T.RepeatWrapping;t.anisotropy=8;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter});
  return {map,orm};
}

function studio(renderer){
  const s=new T.Scene();
  const dome=new T.Mesh(new T.SphereGeometry(60,48,24),new T.ShaderMaterial({side:T.BackSide,
    vertexShader:'varying vec3 p;void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:`varying vec3 p;void main(){float h=p.y;
      vec3 lo=vec3(.035,.012,.03),mid=vec3(.25,.24,.30),hi=vec3(.02,.02,.045);
      vec3 c=mix(lo,mid,smoothstep(-.55,-.02,h));c=mix(c,vec3(.75,.72,.82),smoothstep(-.06,.0,h)*(1.-smoothstep(.0,.10,h)));
      c=mix(c,hi,smoothstep(.06,.5,h));
      float a=atan(p.z,p.x);
      float band=smoothstep(-.35,.0,h)*(1.-smoothstep(.0,.55,h));
      c+=vec3(.70,.42,.78)*pow(max(0.,cos(a-2.3)),8.)*band*1.5;
      c+=vec3(.28,.60,.68)*pow(max(0.,cos(a+0.5)),8.)*band*1.5;
      gl_FragColor=vec4(c,1.);}`}));
  s.add(dome);
  const box=(w,h,col,k,pos)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:new T.Color(col).multiplyScalar(k),side:T.DoubleSide}));
    m.position.set(...pos);m.lookAt(0,5,0);s.add(m);return m};
  box(22,40,0xffffff,10,[-24,20,30]);     // key softbox, front left
  box(3,50,0xffffff,14,[16,12,36]);       // thin front strip
  box(5,46,0xe6d3ea,12,[34,10,4]);        // lavender strip right
  box(4,44,0xbfe3e8,11,[-34,8,-8]);       // blue strip left
  box(44,12,0xffffff,5,[0,46,4]);         // top
  box(12,5,0xffd9a0,4,[10,-8,30]);        // low warm kicker
  box(4,40,0xffffff,9,[8,12,-38]);        // back rim
  box(3,40,0xffffff,9,[-20,12,-34]);      // back rim 2
  box(90,90,0xb48cc0,1.3,[0,-26,0]);      // floor bounce
  const pm=new T.PMREMGenerator(renderer); const rt=pm.fromScene(s,.015); pm.dispose();
  s.traverse(o=>{if(o.geometry)o.geometry.dispose();if(o.material)o.material.dispose()});
  return rt.texture;
}

async function sealMaps(base,variant){
  const img=await loadImg(base+'seal-'+variant+'.webp');const c=document.createElement('canvas');c.width=img.width;c.height=img.height;c.getContext('2d').drawImage(img,0,0);
  const o=document.createElement('canvas');o.width=300;o.height=620;const x=o.getContext('2d');x.fillStyle='rgb(110,46,165)';x.fillRect(0,0,300,620);   // R irid, G rough, B metal
  x.fillStyle='rgb(0,120,0)';x.fillRect(72,72,156,156);x.fillRect(100,332,100,96);
  const map=new T.CanvasTexture(c),orm=new T.CanvasTexture(o);map.colorSpace=T.SRGBColorSpace;map.anisotropy=8;return {map,orm};
}
function buildJar(maps,seal,variant){
  const g=new T.Group();
  const pet=new T.MeshPhysicalMaterial({color:0xf7f5f8,metalness:0,roughness:.22,clearcoat:.6,clearcoatRoughness:.12,sheen:.3,envMapIntensity:.85});
  const body=new T.Mesh(lathe(BODY),pet); g.add(body);
  const gap=(CIRC-LW)/CIRC*Math.PI*2, t0=-(PANX[0]/CIRC)*Math.PI*2, t1=t0+LW/CIRC*Math.PI*2;
  const label=new T.Mesh(sleeve(R+.012,LY,LY+LH,t0,t1),new T.MeshPhysicalMaterial({
    map:maps.map,metalnessMap:maps.orm,roughnessMap:maps.orm,iridescenceMap:maps.orm,metalness:1,roughness:1,
    iridescence:1,iridescenceIOR:1.9,iridescenceThicknessRange:[240,520],clearcoat:.7,clearcoatRoughness:.04,envMapIntensity:1.2}));
  g.add(label);
  const satin=new T.MeshStandardMaterial({color:0xf2f0f4,metalness:0,roughness:.35});
  for(const ty of [11.75,12.15,12.55]){const th=new T.Mesh(new T.TorusGeometry(2.22,.06,8,96),satin);th.rotation.x=Math.PI/2;th.rotation.z=ty;th.position.y=ty;g.add(th)}
  const foil=new T.MeshPhysicalMaterial({color:0xffffff,metalness:1,roughness:.24,iridescence:.5,iridescenceIOR:1.8});
  const inner=new T.Mesh(new T.CylinderGeometry(2.2,2.2,.03,72),foil);inner.position.y=H+.016;g.add(inner);
  const tab=new T.Mesh(new T.CylinderGeometry(.42,.42,.03,32,1,false,0,Math.PI),foil);tab.position.set(2.18,H+.016,0);tab.rotation.y=-Math.PI/2;g.add(tab);
  const tint=new T.Color(V[variant].glow);
  const capMat=new T.MeshPhysicalMaterial({color:new T.Color(0xf4f4f8).lerp(tint,.08),metalness:1,roughness:.16,clearcoat:.6,clearcoatRoughness:.08,envMapIntensity:1.3});
  const lid=new T.Group(); const y0=CAPY,y1=CAPY+CAPH;
  const cp=[[CAPR-.02,y0-.001],[CAPR,y0+.03],[CAPR,y1-.1],...arc(CAPR-.1,y1-.1,.1,0,Math.PI/2,8),[0,y1]];
  lid.add(new T.Mesh(lathe(cp,128),capMat));
  const under=new T.Mesh(new T.CircleGeometry(CAPR-.02,64),new T.MeshStandardMaterial({color:0xdedbe2,metalness:.2,roughness:.6,side:T.DoubleSide}));under.rotation.x=Math.PI/2;under.position.y=y0+.3;lid.add(under);
  const sm=new T.Mesh(sealGeo(),new T.MeshPhysicalMaterial({map:seal.map,metalnessMap:seal.orm,roughnessMap:seal.orm,iridescenceMap:seal.orm,metalness:1,roughness:1,iridescence:1,iridescenceIOR:2.2,iridescenceThicknessRange:[300,620],transparent:true,alphaTest:.5,side:T.DoubleSide,envMapIntensity:1.35}));
  sm.rotation.y=.5; lid.add(sm);
  g.add(lid); g.userData={lid,body};
  return g;
}

function shadowTex(){
  const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d');
  const g=x.createRadialGradient(128,128,8,128,128,128);g.addColorStop(0,'rgba(10,2,8,.62)');g.addColorStop(.45,'rgba(10,2,8,.28)');g.addColorStop(1,'rgba(10,2,8,0)');
  x.fillStyle=g;x.fillRect(0,0,256,256);return new T.CanvasTexture(c);
}
function halo(color,rad=6.3){
  const g=new T.Group();
  const m=new T.MeshBasicMaterial({color:new T.Color(color).multiplyScalar(1.6),transparent:true,opacity:.9});
  g.add(new T.Mesh(new T.TorusGeometry(rad,.028,8,220),m));
  const m2=new T.MeshBasicMaterial({color:new T.Color(color),transparent:true,opacity:.28});
  g.add(new T.Mesh(new T.TorusGeometry(rad*1.13,.012,8,220),m2));
  const moon=new T.Mesh(new T.SphereGeometry(.26,32,16),new T.MeshPhysicalMaterial({color:0xffffff,metalness:1,roughness:.12,iridescence:1,iridescenceIOR:2.2}));
  moon.position.set(rad,0,0); g.add(moon); g.userData.moon=moon;
  g.rotation.set(Math.PI/2-.22,0,-.2);
  return g;
}

export async function mount(el,opt={}){
  const o=Object.assign({variant:'her',base:'img/',tex:2048,interactive:true,auto:true,rot:-.5,halo:true,shadow:true,dpr:Math.min(2,window.devicePixelRatio||1),fov:24,duo:false,lift:0,elev:.12,zoom:1},opt);
  const renderer=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:!!o.still,powerPreference:'high-performance'});
  renderer.setPixelRatio(o.dpr); renderer.toneMapping=T.ACESFilmicToneMapping; renderer.toneMappingExposure=o.exposure||1.12; renderer.outputColorSpace=T.SRGBColorSpace;
  el.appendChild(renderer.domElement); renderer.domElement.style.cssText='display:block;width:100%;height:100%;touch-action:pan-y;cursor:grab';
  const scene=new T.Scene(); scene.environment=studio(renderer);
  const cam=new T.PerspectiveCamera(o.fov,1,1,200);
  const rig=new T.Group(); scene.add(rig);
  const jars={}; const names=o.duo?['her','him']:[o.variant];
  for(const n of names){ jars[n]=buildJar(await labelMaps(o.base,n,o.tex),await sealMaps(o.base,n),n); rig.add(jars[n]); }
  let current=o.variant;
  const cy=(CAPY+CAPH)/2;
  const sh=shadowTex(); const shadows=[];
  const addShadow=(x,z,s)=>{const m=new T.Mesh(new T.PlaneGeometry(s,s),new T.MeshBasicMaterial({map:sh,transparent:true,depthWrite:false}));m.rotation.x=-Math.PI/2;m.position.set(x,-.02,z);scene.add(m);shadows.push(m)};
  let hl=null;
  if(o.duo){
    jars.her.position.set(-4.25,0,.3); jars.her.rotation.y=.3; jars.him.position.set(4.25,0,-.3); jars.him.rotation.y=-.3;
    if(o.shadow){addShadow(-4.25,.3,15);addShadow(4.25,-.3,15)}
    if(o.halo){hl=halo(0xE6D3EA,9.4);hl.position.y=10.4;scene.add(hl)}
  }else{
    rig.rotation.y=o.rot; if(o.shadow)addShadow(0,0,15);
    if(o.halo){hl=halo(V[o.variant].glow,5.6);hl.position.y=10.4;scene.add(hl)}
  }
  // other variant kept ready for swap in single mode
  const state={drag:false,x:0,vel:0,target:o.rot,t:0,open:0,openT:o.lift,run:true,vis:true};
  function size(){const w=el.clientWidth||o.w||600,h=el.clientHeight||o.h||800;renderer.setSize(w,h,false);cam.aspect=w/h;
    const tn=2*Math.tan(T.MathUtils.degToRad(o.fov/2));let d;
    if(o.still){const span=o.duo?23.5:13.6;d=Math.max(span/tn,(o.duo?12:13.6)/(tn*cam.aspect),15.5/tn)/o.zoom}
    else d=Math.max(18.2/tn,15.2/(tn*cam.aspect))/o.zoom*(1+.16*state.open);
    cam.position.set(0,cy+d*Math.sin(o.elev),d*Math.cos(o.elev)); cam.lookAt(0,cy+(o.still?.2:-.35)+state.open*(o.still?0:.9),0); cam.updateProjectionMatrix();}
  size();
  function frame(dt){
    state.t+=dt;
    if(!o.duo){
      if(!state.drag){ if(o.auto&&!state.hold)state.target+=dt*.32; state.target+=state.vel; state.vel*=.93; }
      rig.rotation.y+=(state.target-rig.rotation.y)*Math.min(1,dt*9);
    }
    state.open+=(state.openT-state.open)*Math.min(1,dt*5);
    if(!o.still&&Math.abs(state.openT-state.open)>.002)size();
    for(const n in jars){const l=jars[n].userData.lid;l.position.y=state.open*(o.still?3.4:2.3);l.rotation.y=state.open*.9}
    if(hl){hl.rotation.y=state.t*.25;const mo=hl.userData.moon;const a=state.t*.6+(o.moon||0);mo.position.set(Math.cos(a)*(o.duo?9.4:5.6),Math.sin(a)*(o.duo?9.4:5.6),0)}
    if(o.float&&!o.duo)rig.position.y=Math.sin(state.t*1.1)*.12;
    renderer.render(scene,cam);
  }
  let last=0,raf=0;
  function loop(ts){raf=0;const dt=Math.min(.05,(ts-last)/1000||.016);last=ts;frame(dt);if(state.run&&state.vis)raf=requestAnimationFrame(loop)}
  const kick=()=>{if(!raf&&state.run&&state.vis){last=performance.now();raf=requestAnimationFrame(loop)}};
  if(o.still){frame(0)}else{
    const c=renderer.domElement;
    if(o.interactive&&!o.duo){
      c.addEventListener('pointerdown',e=>{state.drag=true;state.x=e.clientX;state.vel=0;c.setPointerCapture(e.pointerId);c.style.cursor='grabbing'});
      c.addEventListener('pointermove',e=>{if(!state.drag)return;const dx=e.clientX-state.x;state.x=e.clientX;state.target+=dx*.011;state.vel=dx*.0022});
      const up=()=>{state.drag=false;c.style.cursor='grab'};c.addEventListener('pointerup',up);c.addEventListener('pointercancel',up);
    }
    new ResizeObserver(()=>{size();if(!raf)frame(0)}).observe(el);
    new IntersectionObserver(es=>{state.vis=es[0].isIntersecting;kick()},{threshold:.05}).observe(el);
    document.addEventListener('visibilitychange',()=>{state.run=!document.hidden;kick()});
    kick();
  }
  const api={
    renderer,scene,cam,frame,
    face(i){const base=Math.round(rig.rotation.y/(Math.PI*2))*Math.PI*2;state.target=base-(PANX[i]-PANX[0])/CIRC*Math.PI*2;state.vel=0;state.hold=true;kick()},
    spin(on){state.hold=!on;o.auto=on;kick()},
    lid(open){state.openT=open?1:0;kick()},
    turn(d){state.target+=d;state.hold=true;kick()},
    async variant(n){ if(o.duo||n===current)return; if(!jars[n]){jars[n]=buildJar(await labelMaps(o.base,n,o.tex),await sealMaps(o.base,n),n)}
      rig.remove(jars[current]);rig.add(jars[n]);current=n; if(hl){hl.children[0].material.color.set(V[n].glow).multiplyScalar(1.6);hl.children[1].material.color.set(V[n].glow)} state.target+=Math.PI*2;kick()},
    set(t,rot,open){state.t=t;if(rot!=null){rig.rotation.y=rot;state.target=rot}if(open!=null){state.open=open;state.openT=open}frame(0)}
  };
  return api;
}
