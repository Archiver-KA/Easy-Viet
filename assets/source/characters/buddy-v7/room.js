const home=M.home,gym=M.gym,catalog=M.assets,deep=v=>JSON.parse(JSON.stringify(v)),origWalls=M.walls
const rad=d=>d*Math.PI/180,rot=([x,y],a)=>[x*Math.cos(a)-y*Math.sin(a),x*Math.sin(a)+y*Math.cos(a)],add=([x,y],[a,b])=>[x+a,y+b],sub=([x,y],[a,b])=>[x-a,y-b]
const find=(a,r=room)=>r.items.find(i=>i.asset===a)
const xy=o=>[o.matrix_world[0][3],o.matrix_world[1][3]],xy0=a=>xy(find(a,home)),yawOf=o=>Math.atan2(o.matrix_world[1][0],o.matrix_world[0][0])
const delta=(o,a=o.asset)=>yawOf(o)-yawOf(find(a,home)),at=(o,p,a=o.asset)=>add(xy(o),rot(sub(p,xy0(a)),delta(o,a)))
function bounds(o){
 const [lo,hi]=catalog[o.asset].bounds
 const points=[lo,hi,[lo[0],hi[1]],[hi[0],lo[1]]].map(p=>add(xy(o),rot(p,yawOf(o))))
 let xs=points.map(p=>p[0]),ys=points.map(p=>p[1])
 return [Math.min(...xs),Math.max(...xs),Math.min(...ys),Math.max(...ys)]
}
function move(o,p,a,h=o.height){
 let c=Math.cos(a),s=Math.sin(a)
 o.matrix_world=[[c,-s,0,p[0]],[s,c,0,p[1]],[0,0,1,h],[0,0,0,1]]
 o.pivot_cell=[(p[0]+3.6)/.3,(3.6-p[1])/.3];o.yaw_deg=a*180/Math.PI;o.height=h
}
let room,dx=0,dy=0,custom=false,fridge=null,mats=[]
function ground(p){
 let z=.003
 for(let o of mats){
  let [x,y]=rot(sub(p,xy(o)),-yawOf(o))
  z=Math.max(z,o.asset==='rug'?.003+.036*clamp(Math.min(1.93-Math.abs(x),2.19-Math.abs(y))*5)+.014*clamp((1.05-Math.hypot(x,y))*6):.05*clamp(Math.min(.74-Math.abs(x),1.36-Math.abs(y))*6))
 }
 return z
}
function feet(it,a,b,t){return add([it.x,it.y],rot(sub(lerp(a.slice(1),b.slice(1),t),it.orig),it.turn))}
function nearest(p){
 if(free(p))return p
 for(let j=1;j<330;j++){
  let r=j*.08
  for(let i=0;i<8*j;i++){
   let a=i*Math.PI/(4*j),q=[p[0]+r*Math.cos(a),p[1]+r*Math.sin(a)]
   if(free(q))return q
  }
 }
 return null
}
const links={bed:'bed',cold:'fridge',desk:'desk',tv:'tv',book:'case',tea:'coffee',plant:'snake',song:'radio',game:'tv',zen:'rug'}
let basePins,editing=false
function placeRoom(next){
 refreshLibrary(next);room=next
 dx=(room.size[0]-24)*.3;dy=(room.size[1]-24)*.3;ox=dx/2;oy=-dy/2;S=W/(11.95+.81*(dx+dy))
 const same=(a,b)=>b&&a.asset===b.asset&&a.matrix_world.every((r,i)=>r.every((n,j)=>Math.abs(n-b.matrix_world[i][j])<.0001))
 custom=!!(dx||dy||room.items.length!==home.items.length||!home.items.every(o=>same(o,room.items.find(v=>v.id===o.id))))
 mats=room.items.filter(o=>['rug','gym_mat'].includes(o.asset))
 const source=['console','fern','case','desk','chair','fridge','bed','cabinet','coffee','coffee','snake']
 M.walls=[]
 for(let o of room.items){
  if(catalog[o.asset].placement!=='floor'||o.asset==='gym_mat'||o.height>2.4)continue
  let i=source.indexOf(o.asset)
  if(i>=0&&Math.abs(delta(o))<.001){
   let [x,y]=sub(xy(o),xy0(o.asset))
   for(let [l,r,d,u] of origWalls.slice(i,i+(o.asset==='coffee'?2:1)))M.walls.push([l+x,r+x,d+y,u+y])
  }else{
   let [l,r,d,u]=bounds(o),g=catalog[o.asset].size[2]>1?.4:.31
   if(o.asset==='palm'&&same(o,find('palm',home)))continue
   M.walls.push([l-g,r+g,d-g,u+g])
  }
 }
 M.nodes=[]
 for(let [l,r,d,u] of M.walls)for(let x of [l-.027,r+.027])for(let y of [d-.027,u+.027])if(free([x,y]))M.nodes.push([x,y])
 basePins??=deep(hotspots)
 let F=find('fridge');fridge=F?[...at(F,[0,0]),F.height,Math.cos(delta(F)),Math.sin(delta(F))]:null
 for(let [k,it] of Object.entries(items)){
  it.orig??=[it.x,it.y];it.angle??=it.a;it.baseZ??=it.samples[0][3]
  let a=links[k],o=a&&find(a),p=o?at(o,it.orig):it.orig
  it.turn=o?delta(o):0;it.a=it.angle+it.turn*180/Math.PI
  it.block=a&&!o?'Thiếu '+catalog[a].name.toLowerCase():''
  if(k==='desk'&&o&&(!find('chair')||distance(at(o,xy0('chair')),xy(find('chair')))>.12||Math.cos(delta(find('chair'))-delta(o))<.99))it.block='Hãy đặt ghế ở đúng vị trí trước bàn.'
  if(!free(p)){
   if(['desk','cold','bed'].includes(k))it.block='Lối vào bị chắn. Hãy dời đồ ra xa.'
   else p=nearest(p)||p
  }
  ;[it.x,it.y]=p
  it.dz=k==='cold'||k==='bed'||k==='desk'?0:ground(p)-it.baseZ
  if(basePins[k]){
   let pin=$('pins').children[Object.keys(basePins).indexOf(k)]
   pin.hidden=!!it.block
   if(it.block){delete hotspots[k];continue}
   let xyz=hotspots[k]=[...at(o,basePins[k]),basePins[k][2]+o.height-find(a,home).height]
   let [x,y]=project(xyz,xyz[2]);pin.style.left=x/11+'%';pin.style.top=y/11+'%'
  }
 }
 scene();syncList()
}
function syncList(){for(let b of $('list').children){let it=items[b.dataset.key];b.title=it.block||it.name;b.classList.toggle('blocked',!!it.block)}}
function scene(){
 $('base').hidden=!custom
 for(let img of document.querySelectorAll('#stage img'))img.hidden=custom
 if(!custom){roomDepth=originalDepth;return}
 const bg=$('base').getContext('2d')
 depth.fill(100000);pixels.fill(0)
 const [dl,nl]=[lightValue,nightValue];lightValue=1;nightValue=0
 const lamps=[]
 function draw(c,VV,T,x=0,y=0,z=0,a=0){
  drawPart({0:c,tris:T},VV,VV,0,x,y,z,Math.cos(a),Math.sin(a))
 }
 function block(col,x,y,z,w,h,d){
  let v=[]
  for(let k of [-1,1])for(let [i,j] of [[-1,-1],[1,-1],[1,1],[-1,1]])v.push(i*w*2900,j*h*2900,k*d*2900)
  draw(col,v,[0,2,1,0,3,2,4,5,6,4,6,7,0,1,5,0,5,4,1,2,6,1,6,5,2,3,7,2,7,6,3,0,4,3,4,7],x,y,z)
 }
 for(let [name,col,v,t] of G.env.architecture){
  if(name==='Floor'||name==='Foundation')v=v.map((n,j)=>j%3===0?n+(n>0?dx*5800:0):j%3===1?n-(n<0?dy*5800:0):n)
  if(name==='Sky')col=time===0?[160,225,255]:[74,107,225]
  draw(col,v,t,name==='Wall • end.001'?dx:0,name==='Wall • end'?-dy:0)
 }
 if(dx)block([145,150,190],3.745+dx/2,3.675,2.24,dx,.15,4.64)
 if(dy)block([166,153,195],-3.675,-3.6-dy/2,2.24,.15,dy,4.64)
 for(let [z,h] of [[.083,.165],[4.55,.07]]){
  if(dx)block([103,92,143],3.695+dx/2,3.61,z,dx,.18,h)
  if(dy)block([103,92,143],-3.61,-3.665-dy/2,z,.18,dy,h)
 }
 for(let i=0;i<room.size[0];i++){
  let top=i>=24?3.6:-3.6,j=0
  while(top>-3.6-dy+.0001){
   let d=Math.min(top+3.6+dy,j?2.4:1.2+.3*(i%4)),col=planks[(13*i+7*j)%planks.length]
   block(col,-3.45+i*.3,top-d/2,-.034,.297,d-.004,.068);top-=d;j++
  }
 }
 for(let o of room.items){
  for(let [n,col,v,t] of G.env[o.asset]){
   if(n==='door'&&o===find('fridge'))continue
   if(['Frosted glass','Shade','Mushroom • glass','Task • glow'].includes(n)){
    let q=[0,0,0]
    for(let j=0;j<v.length;j++)q[j%3]+=v[j]*3/(5800*v.length)
    lamps.push([...add(xy(o),rot(q,yawOf(o))),q[2]+o.height])
    col=[255,232,177]
   }
   draw(col,v,t,...xy(o),o.height,yawOf(o))
  }
 }
 lightValue=dl;nightValue=nl
 const a=pix.data,step=D/S,offsets=[-4,4,-4400,4400,-15,15,-16500,16500,-9909,-9891,9909,9891]
 for(let j=0;j<W;j++)for(let i=0;i<W;i++){
  let k=j*W+i,d=depth[k];if(d===100000)continue
  let u=(i-550)*step,v=((j-550)*U/S-d*V/2000)*D,x=ox+u+v,y=oy+u-v,z=oz-(j-550)*V/S-d*U/2000
  let heat=0,ao=0
  for(let p of lamps){
   let ds=(x-p[0])**2+(y-p[1])**2+(z-p[2])**2
   heat+=.34/(ds+.20)
  }
  for(let n of offsets){
   let diff=d-depth[k+n]
   if(diff>(Math.abs(n)===4||Math.abs(n)===4400?135:425)&&diff<2100)ao++
  }
  let shadow=1-ao*.046,h=Math.min(1.75,heat)*(time===0?.29:time===1?.95:.34)
  let sky=Math.max(0,1.4-Math.hypot(x+3.65,y+1.09,Math.min(0,z-2))*.45)
  let l=time===0?1.07:time===1?.56:.25
  let p=k*4
  a[p]=shadow*(a[p]*(l+h*.86)+h*58+sky*15)
  a[p+1]=shadow*(a[p+1]*(l+h*.43)+h*31+sky*36)
  a[p+2]=shadow*(a[p+2]*(l*.87+.23+h*.12)+sky*80+(time===0?0:21))
 }
 roomDepth=depth.slice();bg.putImageData(pix,0,0)
 bg.globalCompositeOperation='lighter'
 for(let p of lamps){
  let [x,y]=project(p,p[2]),r=S*.79,g=bg.createRadialGradient(x,y,0,x,y,r)
  g.addColorStop(0,'#ff98418c');g.addColorStop(1,'#ff6c3400');bg.fillStyle=g;bg.fillRect(x-r,y-r,r*2,r*2)
 }
 bg.globalCompositeOperation='source-over'
}
