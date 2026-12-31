const W=1100,D=Math.SQRT1_2,tilt=8.78/Math.sqrt(200+8.78**2)
let U=tilt,V=Math.sqrt(1-U*U),S=W/11.95,ox=0,oy=0,oz=1.72
const project=([x,y],z=0)=>[550+D*(x-ox+y-oy)*S,550+((x-ox-y+oy)*D*U-(z-oz)*V)*S]
function inverse(x,y){let a=(x-550)*D/S,b=((y-550)/S-oz*V)*D/U;return [ox+a+b,oy+a-b]}
const screen=$('play'),ctx=screen.getContext('2d'),offscreen=document.createElement('canvas')
offscreen.width=offscreen.height=W
const out=offscreen.getContext('2d'),pix=out.createImageData(W,W),pixels=new Uint32Array(pix.data.buffer),depth=new Int32Array(W*W)
let roomDepth,door,meshes=M.parts
async function load(){
 const buf=Uint8Array.from(atob('@@motion.gz@@'),s=>s.charCodeAt(0))
 let bytes=new Uint8Array(await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()),n=bytes.length/2
 const data=new Int16Array(n)
 for(let i=0;i<n;i++)data[i]=bytes[i]|bytes[i+n]<<8
 roomDepth=data.subarray(0,W*W)
 for(let i=1;i<W*W;i++)roomDepth[i]+=roomDepth[i-1]
 let o=W*W
 for(let m of meshes){m.tris=data.subarray(o,o+m[2]);o+=m[2]}
 let prev=[]
 function read(){
  let q=new Map(),len=data[o++]
  for(let i=0;i<len;i++){
   let id=data[o++],count=meshes[id][1]*3,v=data.subarray(o,o+count)
   if(prev[id])for(let k=0;k<count;k++)v[k]+=prev[id][k]
   q.set(id,v);prev[id]=v;o+=count
  }
  return q
 }
 door=read()
 for(let it of Object.values(items))for(let a of it.samples)a.mesh=read()
 if(o!==n)throw Error('Mesh data')
}
const tmp=new Float32Array(20000),norm=new Float32Array(20000),lum=new Float32Array(6800)
function drawPart(id,a,b,t,X,Y,Z,c,s){
 let m=typeof id==="object"?id:meshes[id],color=m[0],T=m.tris,r=color[0],g=color[1],blue=color[2],N=a.length
 let v=tmp
 for(let i=0;i<N;i+=3){
  let x=(a[i]+t*(b[i]-a[i]))/5800,y=(a[i+1]+t*(b[i+1]-a[i+1]))/5800
  v[i]=X-ox+c*x-s*y;v[i+1]=Y-oy+c*y+s*x;v[i+2]=Z+(a[i+2]+t*(b[i+2]-a[i+2]))/5800-oz
 }
 const flat=m[3]
 if(!flat){
  norm.fill(0,0,N)
  for(let k=0;k<T.length;k+=3){
   let ia=T[k]*3,ib=T[k+1]*3,ic=T[k+2]*3
   let u=v[ib]-v[ia],w=v[ib+1]-v[ia+1],h=v[ib+2]-v[ia+2],x=v[ic]-v[ia],y=v[ic+1]-v[ia+1],z=v[ic+2]-v[ia+2]
   let nx=w*z-h*y,ny=h*x-u*z,nz=u*y-w*x
   for(let j=0;j<3;j++){let l=T[k+j]*3;norm[l]+=nx;norm[l+1]+=ny;norm[l+2]+=nz}
  }
 }
 let day=fitting?1:lightValue,sleep=fitting?0:nightValue
 for(let i=0;i<N;i+=3){
  let x=v[i],y=v[i+1],z=v[i+2]
  v[i]=549.5+D*(x+y)*S;v[i+1]=549.5+((x-y)*D*U-z*V)*S;v[i+2]=-2000*(D*V*(x-y)+U*z)
  let nx=norm[i],ny=norm[i+1],nz=norm[i+2],iv=1/Math.sqrt(nx*nx+ny*ny+nz*nz+1e-20)
  let d1=Math.max(0,(-.49*nx+.3*ny+.82*nz)*iv),d2=Math.max(0,(.48*nx-.8*ny+.34*nz)*iv)
  lum[i/3]=flat?.99:(.669+.285*d1+.225*d2+.067*day+.045*nz*iv)*(id===meshes.body?1:1.04)
 }
 let dr=(.965+day*.035-.52*sleep)*r,dg=(.886+day*.114-.36*sleep)*g,db=(.996-.068*day-.205*sleep)*blue
 for(let k=0;k<T.length;k+=3){
  if(id===5){const col=dye[k/3]||color;dr=(.965+day*.035-.52*sleep)*col[0];dg=(.886+day*.114-.36*sleep)*col[1];db=(.996-.068*day-.205*sleep)*col[2]}
  let A=T[k],B=T[k+1],C=T[k+2],ai=3*A,bi=3*B,ci=3*C
  let X0=v[ai],Y0=v[ai+1],z=v[ai+2],xb=v[bi],yb=v[bi+1],xc=v[ci],yc=v[ci+1]
  let a=xb-X0,b=xc-X0,c=yb-Y0,d=yc-Y0,det=a*d-c*b
  if(Math.abs(det)<.00001)continue
  let x0=Math.max(0,Math.ceil(Math.min(X0,xb,xc))),x1=Math.min(W-1,Math.floor(Math.max(X0,xb,xc)))
  let y0=Math.max(0,Math.ceil(Math.min(Y0,yb,yc))),y1=Math.min(W-1,Math.floor(Math.max(Y0,yb,yc)))
  for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){
   let u=((x-X0)*d-(y-Y0)*b)/det,w=((y-Y0)*a-(x-X0)*c)/det,h=1-u-w
   if(u<-.00001||w<-.00001||h<-.00001)continue
   let i=y*W+x,dd=z*h+v[bi+2]*u+v[ci+2]*w
   if(dd>depth[i]+1)continue
   depth[i]=dd
   let l=lum[A]*h+lum[B]*u+lum[C]*w
   pixels[i]=(255<<24)|(Math.min(255,db*l)<<16)|(Math.min(255,dg*l)<<8)|Math.min(255,dr*l)
  }
 }
}
function frameAt(it,f){
 let p=it.samples,j=1
 while(j<p.length-1&&p[j][0]<f)j++
 let a=p[j-1],b=p[j]
 return [a,b,clamp((f-a[0])/(b[0]-a[0]))]
}
let G,style={},dye=[],wearing=[],fitting=false,spin=0,originalDepth
async function loadKit(){
 const raw=Uint8Array.from(atob('@@models.gz@@'),s=>s.charCodeAt(0))
 G=await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))).json()
 for(let [t,col,v,T] of G.parts)wearing.push({tag:t,v,arr:new Float32Array(v.length),0:col,tris:T})
}
function change(vals){
 const keys=Object.keys(G.options)
 for(let [j,k] of keys.entries())style[k]=[0,1,2].includes(vals[k]??vals[j])?(vals[k]??vals[j]):0
 dye=[]
 for(let [k,index,colors,labels] of G.skin.slice().reverse())if(style[k]===index)
  for(let i=0;i<labels.length;i++)if(labels[i])dye[i]=colors[labels[i]]
}
function basis(A,B,t,ids){
 let [r,l,b,f]=ids.map(i=>[0,1,2].map(j=>A[3*i+j]+t*(B[3*i+j]-A[3*i+j])))
 let unit=v=>{let d=Math.hypot(...v)||1;return v.map(x=>x/d)}
 let cross=([x,y,z],[u,v,w])=>[y*w-z*v,z*u-x*w,x*v-y*u]
 let x=unit(r.map((a,j)=>a-l[j])),z=unit(cross(x,b.map((a,j)=>a-f[j])))
 return [x,cross(z,x),z,r.map((a,j)=>(a+l[j]+b[j]+f[j])/4)]
}
function dress(A,B,t,X,Y,Z,c,s){
 let axes={}
 for(let m of wearing){
  let [k,i,n,cap]=m.tag
  if(style[k]!==i||cap&&style.Hat)continue
  let [x,y,z,p]=axes[n]??=basis(A,B,t,G.anchors[n])
  let a=m.arr,v=m.v
  for(let j=0;j<v.length;j+=3)for(let u=0;u<3;u++)
   a[j+u]=p[u]+x[u]*v[j]+y[u]*v[j+1]+z[u]*v[j+2]
  drawPart(m,a,a,0,X,Y,Z,c,s)
 }
}
function render(k,f,P,ang,gait=1){
 const it=items[k],mobile=k==='walk'||k==='idle'
 let [a,b,t]=frameAt(it,f),theta=mobile?(ang-45)*Math.PI/180:it.turn
 let X=mobile?P[0]:it.x,Y=mobile?P[1]:it.y,Z=mobile?ground(P)-.053:it.dz,c=Math.cos(theta),s=Math.sin(theta)
 let foot=mobile?P:feet(it,a,b,t)
 ctx.clearRect(0,0,W,W);pixels.fill(0)
 if(fitting){depth.fill(100000);Z=0}
 else {depth.set(roomDepth);drawRoute()}
 let onBed=k==='bed'&&a[2]<0,onChair=k==='desk'&&a[1]<-.33
 let [u,v]=project(foot,onBed?.838:onChair?.556:fitting?.053:ground(foot))
 ctx.save();ctx.translate(u,v);ctx.scale(1,fitting?.15:.49)
 let radius=fitting?180:(onBed?89:onChair?37:53)*S/92
 let gr=ctx.createRadialGradient(0,0,0,0,0,radius)
 gr.addColorStop(0,'rgba(23,11,49,0.57)');gr.addColorStop(.49,'rgba(37,12,40,0.28)');gr.addColorStop(1,'rgba(21,11,44,0)')
 ctx.fillStyle=gr;ctx.fillRect(-radius,-radius,2*radius,2*radius);ctx.restore()
 if(!fitting&&k!=='cold'&&fridge)for(let [id,q] of door)drawPart(id,q,q,0,...fridge)
 let show=t<.5?a.mesh:b.mesh
 for(let [id,m] of show){
  let A=a.mesh.get(id)||m,B=b.mesh.get(id)||m
  if(mobile&&gait<1&&meshes[id][4]==='Buddy • Body'){
   let r=items.idle.samples[0].mesh.get(id)
   for(let j=0;j<r.length;j++)mixPos[j]=r[j]+(A[j]+(B[j]-A[j])*t-r[j])*gait
   A=B=mixPos.subarray(0,r.length)
  }
  drawPart(id,A,B,t,X,Y,Z,c,s)
  if(id===5)dress(A,B,t,X,Y,Z,c,s)
 }
 out.putImageData(pix,0,0);ctx.drawImage(offscreen,0,0)
}
const mixPos=new Float32Array(20000)
function studio(){
 let old=[U,V,S,ox,oy,oz]
 U=.108;V=Math.sqrt(1-U*U);S=343;ox=oy=0;oz=1.21
 render('idle',12,[0,0],45+spin)
 ;[U,V,S,ox,oy,oz]=old
}
