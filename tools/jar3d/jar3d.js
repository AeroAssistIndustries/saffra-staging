import * as T from 'three';

const V={
  her:{top:[0xf7,0xf3,0xf9],mid:[0xe6,0xcf,0xea],base:[0xcf,0x9f,0xd8],glow:0xD5B5D8},
  him:{top:[0xf2,0xf7,0xf8],mid:[0xc4,0xe2,0xe6],base:[0x86,0xc4,0xcf],glow:0xA7C9CC}
};
// slim square jar: 62 x 62 mm, body 110 mm, cap 22 mm (cm)
const HW=3.1,R=.9,H=11,LID=2.2,GAP=.07,LW=22.86,LH=9.906;

function rsq(hw,r,s){ // point+normal on rounded square perimeter, s from front centre going +x
  const L=2*(hw-r),a=Math.PI*r/2,P=4*L+4*a; s=((s%P)+P)%P;
  const segs=[[L/2,0],[a,1],[L,2],[a,3],[L,4],[a,5],[L,6],[a,7],[L/2,8]];
  let i=0; while(s>segs[i][0]&&i<8){s-=segs[i][0];i++}
  const c=hw-r; let x,z,nx,nz;
  const arc=(cx,cz,a0)=>{const t=a0+s/r;nx=Math.sin(t);nz=Math.cos(t);x=cx+r*nx;z=cz+r*nz};
  switch(i){
    case 0:x=s;z=hw;nx=0;nz=1;break;
    case 1:arc(c,c,0);break;
    case 2:x=hw;z=c-s;nx=1;nz=0;break;
    case 3:arc(c,-c,Math.PI/2);break;
    case 4:x=c-s;z=-hw;nx=0;nz=-1;break;
    case 5:arc(-c,-c,Math.PI);break;
    case 6:x=-hw;z=-c+s;nx=-1;nz=0;break;
    case 7:arc(-c,c,Math.PI*1.5);break;
    default:x=-c+s;z=hw;nx=0;nz=1;
  }
  return [x,z,nx,nz];
}
function perim(hw,r){return 8*(hw-r)+2*Math.PI*r}
// swept rounded-square solid. prof: [[inset,y],...] bottom to top. v0,v1: y range mapped to texture v
function prism(prof,v0,v1,bulge=0,N=128,cap=true){
  const ymid=(prof[0][1]+prof[prof.length-1][1])/2,yh=(prof[prof.length-1][1]-prof[0][1])/2;
  const pos=[],uv=[],idx=[];
  const P0=perim(HW,R);
  prof.forEach(([ins,y])=>{
    const hw=HW-ins,r=Math.max(.04,R-ins),P=perim(hw,r);
    for(let i=0;i<=N;i++){
      const f=i/N-.125, p=rsq(hw,r,f*P);
      const c=hw-r,q=Math.abs(p[2])>.99?p[1]/c:(Math.abs(p[3])>.99?p[0]/c:1),yy=(y-ymid)/yh,B=bulge*Math.max(0,1-q*q)*(.55+.45*Math.max(0,1-yy*yy));
      pos.push(p[0]+p[2]*B,y,p[1]+p[3]*B); uv.push(i/N,Math.min(1,Math.max(0,(y-v0)/(v1-v0))));
    }
  });
  const W=N+1;
  for(let j=0;j<prof.length-1;j++)for(let i=0;i<N;i++){
    const a=j*W+i,b=a+1,c=a+W,d=c+1; idx.push(a,b,c,b,d,c);
  }
  if(cap){ [[0,-1],[prof.length-1,1]].forEach(([j,dir])=>{
    const y=prof[j][1],c0=pos.length/3; pos.push(0,y,0); uv.push(.5,dir>0?1:0);
    const hw=HW-prof[j][0],r=Math.max(.04,R-prof[j][0]),P=perim(hw,r);
    for(let i=0;i<=N;i++){const p=rsq(hw,r,(i/N-.125)*P);pos.push(p[0],y,p[1]);uv.push(.5,dir>0?1:0)}
    for(let i=0;i<N;i++){ if(dir>0)idx.push(c0,c0+1+i,c0+2+i); else idx.push(c0,c0+2+i,c0+1+i) }
  });}
  const g=new T.BufferGeometry();
  g.setAttribute('position',new T.Float32BufferAttribute(pos,3));
  g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
  g.setIndex(idx); g.computeVertexNormals();
  // weld seam normals
  const n=g.attributes.normal;
  for(let j=0;j<prof.length;j++){const a=j*W,b=a+N;
    const x=(n.getX(a)+n.getX(b))/2,y=(n.getY(a)+n.getY(b))/2,z=(n.getZ(a)+n.getZ(b))/2,l=Math.hypot(x,y,z)||1;
    n.setXYZ(a,x/l,y/l,z/l);n.setXYZ(b,x/l,y/l,z/l)}
  return g;
}
function bevel(y0,y1,b){ // profile with rounded edges both ends
  const o=[],K=6;
  for(let k=0;k<=K;k++){const t=k/K*Math.PI/2;o.push([b*(1-Math.sin(t)),y0+b*(1-Math.cos(t))])}
  for(let k=K;k>=0;k--){const t=k/K*Math.PI/2;o.push([b*(1-Math.sin(t)),y1-b*(1-Math.cos(t))])}
  return o;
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
  const px=TW*.125,py=TH*.92/3.9,pr=TW*37/864;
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
      if(a>0){const lum=A[i]*.3+A[i+1]*.59+A[i+2]*.11,k=w>.5?.25:(lum<62?.42:.8);r=lerp(r,A[i]*k,a);g=lerp(g,A[i+1]*k,a);b=lerp(b,A[i+2]*k,a);me=lerp(me,0,a);ro=lerp(ro,175,a);ir=lerp(ir,0,a)}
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
  const box=(w,h,col,k,pos)=>{const cc=new T.Color(col).multiplyScalar(k);cc.setRGB(Math.min(1,cc.r),Math.min(1,cc.g),Math.min(1,cc.b));const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:cc,side:T.DoubleSide}));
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
  const o=document.createElement('canvas');o.width=200;o.height=290;const x=o.getContext('2d');x.fillStyle='rgb(120,40,170)';x.fillRect(0,0,200,290);   // R irid, G rough, B metal
  x.fillStyle='rgb(0,120,0)';x.fillRect(22,43,156,156);x.fillRect(16,219,168,58);
  const map=new T.CanvasTexture(c),orm=new T.CanvasTexture(o);map.colorSpace=T.SRGBColorSpace;map.anisotropy=8;return {map,orm};
}
function quad(x0,x1,y0,y1,z,v0,v1){ // faces -z (the back of the jar)
  const g=new T.BufferGeometry();
  g.setAttribute('position',new T.Float32BufferAttribute([x1,y0,z, x0,y0,z, x0,y1,z, x1,y1,z],3));
  g.setAttribute('uv',new T.Float32BufferAttribute([0,v0, 1,v0, 1,v1, 0,v1],2));
  g.setAttribute('normal',new T.Float32BufferAttribute([0,0,-1,0,0,-1,0,0,-1,0,0,-1],3));g.setIndex([0,1,2,0,2,3]);return g;
}
function buildJar(maps,seal,variant){
  const g=new T.Group(), m0=(H-LH)/2;
  // plinth: a dark recessed foot, so the jar seems to float
  const dark=new T.MeshStandardMaterial({color:0x120e16,metalness:1,roughness:.3});
  const foot=new T.Mesh(prism([[.34,-.16],[.3,-.12],[.3,.06]],0,1,0),dark); g.add(foot);
  const body=new T.Mesh(prism(bevel(0,H,.2),m0,H-m0,.035),new T.MeshPhysicalMaterial({
    map:maps.map,metalnessMap:maps.orm,roughnessMap:maps.orm,iridescenceMap:maps.orm,metalness:1,roughness:1,
    iridescence:1,iridescenceIOR:1.9,iridescenceThicknessRange:[240,520],clearcoat:.3,clearcoatRoughness:.05,envMapIntensity:1.3}));
  g.add(body);
  const satin=new T.MeshStandardMaterial({color:0xe9e6ee,metalness:.9,roughness:.32});
  const neck=new T.Mesh(new T.CylinderGeometry(2.6,2.6,1.4,72),satin); neck.position.y=H+.7; g.add(neck);
  for(const ty of [.45,.78,1.1]){const th=new T.Mesh(new T.TorusGeometry(2.62,.06,8,96),satin);th.rotation.x=Math.PI/2;th.rotation.z=ty;th.position.y=H+ty;g.add(th)}
  const foil=new T.MeshPhysicalMaterial({color:0xffffff,metalness:1,roughness:.22,iridescence:.6,iridescenceIOR:1.8});
  const inner=new T.Mesh(new T.CylinderGeometry(2.56,2.56,.03,72),foil);inner.position.y=H+1.41;g.add(inner);
  const tab=new T.Mesh(new T.CylinderGeometry(.45,.45,.03,32,1,false,0,Math.PI),foil);tab.position.set(2.5,H+1.4,0);tab.rotation.y=-Math.PI/2;g.add(tab);
  const collar=new T.Mesh(prism([[.12,H-.02],[.12,H+GAP+.02]],0,1,0,240,false),dark); g.add(collar);
  const y0=H+GAP,y1=y0+LID;
  const lp=bevel(y0,y1,.2);
  lp.splice(7,0,[0,y0+.42],[.045,y0+.445],[0,y0+.47]);   // one fine engraved line
  const tint=new T.Color(V[variant].glow);
  const lidMat=new T.MeshPhysicalMaterial({color:new T.Color(0xffffff).lerp(tint,.1),metalness:1,roughness:.045,iridescence:1,iridescenceIOR:2.1,iridescenceThicknessRange:[340,340],clearcoat:1,clearcoatRoughness:.02,envMapIntensity:1.45});
  const lid=new T.Group(); lid.add(new T.Mesh(prism(lp,0,1,.035),lidMat));
  const holo=new T.MeshPhysicalMaterial({color:new T.Color(0xffffff).lerp(tint,.35),metalness:1,roughness:.1,iridescence:1,iridescenceIOR:2.3,iridescenceThicknessRange:[480,480],envMapIntensity:1.5});
  const dome=new T.Mesh(new T.SphereGeometry(.8,48,24,0,Math.PI*2,0,Math.PI/2),holo); dome.scale.y=.3; dome.position.y=y1-.005; lid.add(dome);
  const ring=new T.Mesh(new T.TorusGeometry(1.5,.045,12,96),holo); ring.rotation.x=Math.PI/2; ring.scale.set(1,.62,1); ring.rotation.z=.5; ring.position.y=y1+.025; lid.add(ring);
  const rim=new T.Mesh(new T.TorusGeometry(2.3,.022,10,96),holo); rim.rotation.x=Math.PI/2; rim.position.y=y1+.01; lid.add(rim);
  // authenticity seal: 20 x 29 mm on the back, QR on the cap, code on the jar
  const sMat=new T.MeshPhysicalMaterial({map:seal.map,metalnessMap:seal.orm,roughnessMap:seal.orm,iridescenceMap:seal.orm,metalness:1,roughness:1,iridescence:1,iridescenceIOR:2.2,iridescenceThicknessRange:[300,620],transparent:true,alphaTest:.5,envMapIntensity:1.35});
  const zb=-(HW+.045), top=y0+2.06+.03, seam=20.6/29;
  lid.add(new T.Mesh(quad(-1,1,y0+.03,top,zb,1-seam,1),sMat));
  g.add(new T.Mesh(quad(-1,1,H-.84+.03,H+.03,zb,0,1-seam),sMat));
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
  const o=Object.assign({variant:'her',base:'img/',tex:2048,interactive:true,auto:true,rot:-.5,halo:true,shadow:true,dpr:Math.min(1.5,window.devicePixelRatio||1),fov:24,duo:false,lift:0,elev:.12,zoom:1},opt);
  const renderer=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:!!o.still,powerPreference:'high-performance'});
  renderer.setPixelRatio(o.dpr); renderer.toneMapping=T.ACESFilmicToneMapping; renderer.toneMappingExposure=o.exposure||1.12; renderer.outputColorSpace=T.SRGBColorSpace;
  el.appendChild(renderer.domElement); renderer.domElement.style.cssText='display:block;width:100%;height:100%;touch-action:pan-y;cursor:grab';
  const scene=new T.Scene(); scene.environment=studio(renderer);
  const cam=new T.PerspectiveCamera(o.fov,1,1,200);
  const rig=new T.Group(); scene.add(rig);
  const jars={}; const names=o.duo?['her','him']:[o.variant];
  for(const n of names){ jars[n]=buildJar(await labelMaps(o.base,n,o.tex),await sealMaps(o.base,n),n); rig.add(jars[n]); }
  let current=o.variant;
  const cy=(H+GAP+LID)/2;
  const sh=shadowTex(); const shadows=[];
  const addShadow=(x,z,s)=>{const m=new T.Mesh(new T.PlaneGeometry(s,s),new T.MeshBasicMaterial({map:sh,transparent:true,depthWrite:false}));m.rotation.x=-Math.PI/2;m.position.set(x,-.02,z);scene.add(m);shadows.push(m)};
  let hl=null;
  if(o.duo){
    jars.her.position.set(-4.1,0,.4); jars.her.rotation.y=.36; jars.him.position.set(4.1,0,-.4); jars.him.rotation.y=-.36;
    if(o.shadow){addShadow(-4.1,.4,14);addShadow(4.1,-.4,14)}
    if(o.halo){hl=halo(0xE6D3EA,9.0);hl.position.y=H+GAP+LID*.5;scene.add(hl)}
  }else{
    rig.rotation.y=o.rot; if(o.shadow)addShadow(0,0,15);
    if(o.halo){hl=halo(V[o.variant].glow,5.4);hl.position.y=H+GAP+LID*.5;scene.add(hl)}
  }
  // other variant kept ready for swap in single mode
  const state={drag:false,x:0,vel:0,target:o.rot,t:0,open:0,openT:o.lift,zoom:0,zoomT:0,run:true,vis:true};
  function size(){const w=el.clientWidth||o.w||600,h=el.clientHeight||o.h||800;renderer.setSize(w,h,false);cam.aspect=w/h;
    const tn=2*Math.tan(T.MathUtils.degToRad(o.fov/2));let d;
    if(o.still){const span=o.duo?22:12.6;d=Math.max(span/tn,(o.duo?12:12.6)/(tn*cam.aspect),16.4/tn)/o.zoom}
    else d=Math.max(19.2/tn,14.6/(tn*cam.aspect))/o.zoom*(1+.16*state.open)/(1+.42*state.zoom);
    const ev=o.still?o.elev:o.elev*(1-.75*state.zoom);
    const ty=cy+(o.still?.2:-.35-.75*state.zoom)+state.open*(o.still?0:.9); cam.position.set(0,ty+d*Math.sin(ev)-(o.still?.2:0),d*Math.cos(ev)); cam.lookAt(0,ty,0); cam.updateProjectionMatrix();}
  size();
  function frame(dt){
    state.t+=dt;
    if(!o.duo){
      if(!state.drag){ if(o.auto&&!state.hold)state.target+=dt*.32; state.target+=state.vel; state.vel*=.93; }
      rig.rotation.y+=(state.target-rig.rotation.y)*Math.min(1,dt*9);
    }
    state.open+=(state.openT-state.open)*Math.min(1,dt*5);
    const zd=state.zoomT-state.zoom; state.zoom+=zd*Math.min(1,dt*4.5);
    if(!o.still&&(Math.abs(state.openT-state.open)>.002||Math.abs(zd)>.002))size();
    if(hl)hl.visible=state.zoom<.3;
    for(const n in jars){const l=jars[n].userData.lid;l.position.y=state.open*(o.still?3.6:2.3);l.rotation.y=state.open*.9}
    if(hl){hl.rotation.y=state.t*.25;const mo=hl.userData.moon;const a=state.t*.6+(o.moon||0);mo.position.set(Math.cos(a)*(o.duo?9.0:5.4),Math.sin(a)*(o.duo?9.0:5.4),0)}
    if(o.float&&!o.duo)rig.position.y=Math.sin(state.t*1.1)*.12*(1-state.zoom);
    renderer.render(scene,cam);
  }
  let last=0,raf=0;
  function loop(ts){raf=0;const dt=Math.min(.05,(ts-last)/1000||.016);last=ts;frame(dt);if(state.run&&state.vis)raf=requestAnimationFrame(loop)}
  const kick=()=>{if(!raf&&state.run&&state.vis){last=performance.now();raf=requestAnimationFrame(loop)}};
  if(o.still){frame(0)}else{
    const c=renderer.domElement;
    if(o.interactive&&!o.duo){
      c.addEventListener('pointerdown',e=>{state.zoomT=0;state.drag=true;state.x=e.clientX;state.vel=0;c.setPointerCapture(e.pointerId);c.style.cursor='grabbing'});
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
    face(i){const base=Math.round(rig.rotation.y/(Math.PI*2))*Math.PI*2;state.target=base-i*Math.PI/2;state.vel=0;state.hold=true;state.zoomT=1;state.openT=0;kick()},
    spin(on){state.hold=!on;o.auto=on;kick()},
    lid(open){state.openT=open?1:0;state.zoomT=0;kick()},
    turn(d){state.target+=d;state.hold=true;kick()},
    async variant(n){ if(o.duo||n===current)return; if(!jars[n]){jars[n]=buildJar(await labelMaps(o.base,n,o.tex),await sealMaps(o.base,n),n)}
      rig.remove(jars[current]);rig.add(jars[n]);current=n;state.zoomT=0;state.hold=false; if(hl){hl.children[0].material.color.set(V[n].glow).multiplyScalar(1.6);hl.children[1].material.color.set(V[n].glow)} state.target+=Math.PI*2;kick()},
    set(t,rot,open){state.t=t;if(rot!=null){rig.rotation.y=rot;state.target=rot}if(open!=null){state.open=open;state.openT=open}frame(0)}
  };
  return api;
}
