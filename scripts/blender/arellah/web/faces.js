// Different women out of one Arellah: the head is bent in space, so skin, lids, eyes, brows, teeth and hair all move together,
// and the face shapes (blink, speech) are bent the same way. No extra model file.
import * as T from "three"; import {clone} from "three/addons/utils/SkeletonUtils.js";
export const WOMEN=[
 {name:"Yuvarlak yüz",skin:"#fff4ea",hair:"#43302a",brow:"#a58c7c",eye:["#1d0f07","#7a4a24"],shirt:"#c9d3dc",bang:1,bun:0,tail:1,
  headW:1.035,jaw:7,chinY:5,chinW:1.5,cheek:3,cheekZ:2,noseW:1.22,tipY:3,tipZ:-3,bridge:-2,mouthW:.95,lips:1.25,eyeS:1.02,eyeX:1,eyeTilt:0,browY:2,browTilt:-.24,browT:.9},
 {name:"Uzun yüz",skin:"#f3d9c2",hair:"#1b1513",brow:"#7a675c",eye:["#23292e","#8f9ba3"],shirt:"#58708a",bang:0,bun:1,tail:0,
  headW:.94,jaw:-3,chinY:-7,chinW:1,cheek:-1,cheekZ:-2,noseW:1,tipY:-3,tipZ:1,bridge:2,mouthW:1.08,lips:1.05,eyeS:.93,eyeX:-1,eyeTilt:-.06,browY:1,browTilt:-.1,browT:.72},
 {name:"Güçlü çene",skin:"#a9775a",hair:"#120e0d",brow:"#6e5c52",eye:["#140a05","#5a3620"],shirt:"#c58a5a",bang:0,bun:1,tail:1,
  headW:1.01,jaw:8,chinY:-3,chinW:1.6,cheek:4,cheekZ:2,noseW:1.45,tipY:1,tipZ:-3,bridge:-3,mouthW:1.18,lips:1.6,eyeS:.92,eyeX:1,eyeTilt:.05,browY:1,browTilt:-.2,browT:1},
 {name:"Çekik göz",skin:"#f8e0c6",hair:"#7d4a38",brow:"#b98d74",eye:["#1c2c1c","#7f9a68"],shirt:"#6f8a76",bang:1,bun:1,tail:0,
  headW:1.02,jaw:3,chinY:2,chinW:1.2,cheek:6,cheekZ:3,noseW:1.12,tipY:2,tipZ:-4,bridge:-5,mouthW:.88,lips:1.1,eyeS:.84,eyeX:2,eyeTilt:.22,browY:4,browTilt:-.06,browT:.8}];
const op=(c,r,d=[0,0,0],s=[1,1,1],t=0)=>({c,r,d,s,t}), mm=.001;
function ops(w){ return [
 op([0,1.69,0],[.4,.075,.4],[0,0,0],[w.headW,1,1]),
 op([.05,1.625,.02],[.04,.026,.05],[w.jaw*mm,0,0]),
 op([0,1.594,.065],[.028,.017,.035],[0,w.chinY*mm,0],[w.chinW,1,1]),
 op([.052,1.666,.05],[.022,.019,.028],[w.cheek*mm,0,w.cheekZ*mm]),
 op([0,1.660,.088],[.017,.011,.02],[0,w.tipY*mm,w.tipZ*mm],[w.noseW,1,1]),
 op([0,1.686,.082],[.010,.015,.02],[0,0,w.bridge*mm]),
 op([0,1.633,.08],[.030,.010,.025],[0,0,(w.lips-1)*3*mm],[w.mouthW,w.lips,1]),
 op([.032,1.693,.055],[.019,.013,.035],[w.eyeX*mm,0,0],[w.eyeS,w.eyeS,1+(w.eyeS-1)*.5],w.eyeTilt),
 op([.034,1.717,.07],[.026,.008,.03],[0,w.browY*mm,0],[1,w.browT,1],w.browTilt)]; }
function bend(L,x,y,z,o){ const g=x<0?-1:1, a=x*g, m=Math.min(1,a/.012); let X=a,Y=y,Z=z; if(y>1.5) for(const q of L){ const u=a-q.c[0],v=y-q.c[1],w=z-q.c[2], k=Math.exp(-.5*((u/q.r[0])**2+(v/q.r[1])**2+(w/q.r[2])**2)); if(k<1e-4) continue; X+=k*(q.d[0]*m+(q.s[0]-1)*(q.c[0]?u*m:a)); Y+=k*(q.d[1]+(q.s[1]-1)*v+q.t*u); Z+=k*(q.d[2]+(q.s[2]-1)*w); } o[0]=X*g; o[1]=Y; o[2]=Z; return o; }
function shape(g,L){ const n=g.clone(), P=g.attributes.position, N=g.attributes.normal, p=n.attributes.position, nn=n.attributes.normal, o=[0,0,0],a=[0,0,0],b=[0,0,0],c=[0,0,0],e=4e-4, v=new T.Vector3(), J=new T.Matrix3();
 for(let i=0;i<P.count;i++){ const x=P.getX(i),y=P.getY(i),z=P.getZ(i); if(y<1.5) continue; bend(L,x,y,z,o); p.setXYZ(i,...o); bend(L,x+e,y,z,a); bend(L,x,y+e,z,b); bend(L,x,y,z+e,c); J.set(a[0]-o[0],b[0]-o[0],c[0]-o[0],a[1]-o[1],b[1]-o[1],c[1]-o[1],a[2]-o[2],b[2]-o[2],c[2]-o[2]).invert().transpose(); v.fromBufferAttribute(N,i).applyMatrix3(J).normalize(); nn.setXYZ(i,v.x,v.y,v.z);
  (g.morphAttributes.position||[]).forEach((M,k)=>{ const dx=M.getX(i),dy=M.getY(i),dz=M.getZ(i); if(dx||dy||dz){ bend(L,x+dx,y+dy,z+dz,a); n.morphAttributes.position[k].setXYZ(i,a[0]-o[0],a[1]-o[1],a[2]-o[2]); } }); } return n; }
function iris(tex,[dk,lt]){ const s=512, k=document.createElement("canvas"); k.width=k.height=s; const x=k.getContext("2d",{willReadFrequently:true}); x.drawImage(tex.image,0,0,s,s); const I=x.getImageData(0,0,s,s), D=I.data, h=q=>[1,3,5].map(i=>parseInt(q.slice(i,i+2),16)), A=h(dk), B=h(lt), st=(a,b,t)=>{ t=Math.min(1,Math.max(0,(t-a)/(b-a))); return t*t*(3-2*t); };
 for(let j=0;j<s;j++) for(let i=0;i<s;i++){ const q=4*(j*s+i), r=Math.hypot(i+.5-s/2,j+.5-s/2)/s, l=(D[q]*.3+D[q+1]*.59+D[q+2]*.11)/255, t=Math.min(1,Math.max(0,(l-.12)/.55)), pu=st(.046,.058,r), out=st(.12,.15,r); for(let c=0;c<3;c++){ const ir=(A[c]+(B[c]-A[c])*t)*pu; D[q+c]=ir*(1-out)+l*[242,236,231][c]*out; } }
 x.putImageData(I,0,0); const n=new T.CanvasTexture(k); n.flipY=tex.flipY; n.colorSpace=tex.colorSpace; n.wrapS=tex.wrapS; n.wrapT=tex.wrapT; n.anisotropy=8; return n; }
// short nape: the back hair also covers the skull, so it is gathered in, never removed
function crop(g){ const n=g.clone(), p=n.attributes.position; for(let i=0;i<p.count;i++){ const y=p.getY(i), t=Math.min(1,Math.max(0,(1.69-y)/.05)), k=t*t*(3-2*t), z=p.getZ(i); p.setXYZ(i,p.getX(i)*(1-.28*k),y+(1.655+(y-1.655)*.3-y)*k,z+(-.088+(z+.088)*.42-z)*k); } return n; }
// Teeth and tongue: bent with the head but never with the lips (fuller lips made long teeth), and a little smaller, drawn up to the gums and back.
const TEETH={up:[1.6455,.86,-.0025],low:[1.622,.84,-.0022]}; // [the gum they keep to, size, up or down], metres
function teeth(g,L,bones){ const n=shape(g,L.filter((q,i)=>i!==6)), p=n.attributes.position, S=g.attributes.skinIndex, W=g.attributes.skinWeight, C=new Float32Array(p.count*3), low=bones.map(b=>/JawRoot|Teeth02|Tongue/.test(b.name)); for(let i=0;i<p.count;i++){ let k=0; for(const c of ["X","Y","Z","W"]) if(low[S["get"+c](i)]) k+=W["get"+c](i); const [gum,size,by]=k>.5?TEETH.low:TEETH.up, x=p.getX(i),y=p.getY(i),z=p.getZ(i); const t=Math.min(1,Math.max(0,(Math.abs(x)-.011)/.012)), side=t*t*(3-2*t); p.setXYZ(i,x*(.95-.15*side),gum+(y-gum)*size+by+(k>.5?-.002:.0026)*side,z-.0015-.0045*side); const d=Math.min(1,Math.max(0,(z-.044)/.024)); C.fill(.10+.90*d*d*(3-2*d),i*3,i*3+3); } n.setAttribute("color",new T.BufferAttribute(C,3)); // (it is dark further back in a mouth)
  return n; }
export function woman(base,w,plain=false){ const L=ops(w), b=clone(base), G=new Map(), M=new Map(), I=new Map(), gone=[]; b.traverse(o=>{ if(!o.isMesh) return; const m=o.material.name;
  if((/^Bang/.test(o.name)&&!w.bang)||(/^Bun/.test(o.name)&&!w.bun)){ gone.push(o); return; }
  if(!/^(W_|AR_|Std_Skin_Arm|Std_Nails)/.test(m)){ if(!G.has(o.geometry)) G.set(o.geometry,/^(Custom_Teeth|CC_Base_Tongue)/.test(o.name)?teeth(o.geometry,L,o.skeleton.bones):shape(/^Real_Hair/.test(o.name)&&!w.tail?crop(o.geometry):o.geometry,L)); o.geometry=G.get(o.geometry); }
  if(!plain){ if(!M.has(o.material)){ const c=o.material.clone(); M.set(o.material,c); if(/^(Custom_Teeth|CC_Base_Tongue)/.test(o.name)) { c.vertexColors=true; c.roughness=1; c.roughnessMap=c.metalnessMap=null; c.metalness=0; if("specularIntensity" in c) c.specularIntensity=.15; } if(/^Std_(Skin|Nails)/.test(m)) c.color.set(w.skin); else if(m==="Teeth") c.color.set("#e6dccb"); else if(/^Hair_Transparency/.test(m)) c.color.set(w.hair); else if(/^Scalp/.test(m)) c.color.set(w.hair).multiplyScalar(.8); else if(/^Female_Angled/.test(m)) c.color.set(w.brow); else if(m==="W_tisort") c.color.set(w.shirt).multiplyScalar(1.5); else if(/^Std_(Eye|Cornea)_/.test(m)){ if(!I.has(c.map)) I.set(c.map,iris(c.map,w.eye)); c.map=I.get(c.map); } } o.material=M.get(o.material); } });
 for(const o of gone) o.removeFromParent(); return b; }
