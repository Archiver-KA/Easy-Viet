const icons={
sun:'M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5M17 12a5 5 0 1 0-10 0 5 5 0 1 0 10 0',
lamp:'M8 3h8l4 11H4L8 3Zm4 11v7m-4 0h8m1-7v4',
moon:'M20.7 14A9 9 0 0 1 10 3.3 9.1 9.1 0 1 0 20.7 14Z',
play:'M6 4v16l13-8Z',pause:'M7 5v14M17 5v14',sound:'M3 9h4l5-5v16l-5-5H3zm13-1q4 4 0 8m3-11q6 7 0 14',mute:'M3 9h4l5-5v16l-5-5H3zm13 0 6 6m-6 0 6-6',
pin:'M19 10c0 5-7 12-7 12S5 15 5 10a7 7 0 0 1 14 0ZM14 10a2 2 0 1 1-4 0 2 2 0 1 1 4 0',
zoom:'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0Zm-2 5 6 6M7 10h6M10 7v6',back:'M3 8h5V3m8 0v5h5M3 16h5v5m8 0v-5h5',
book:'M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14',
cold:'M5 20V5q0-2 2-2h10q2 0 2 2v15H5ZM5 10h14M8 6v1m0 6v3m-1 4v2m10-2v2',
zen:'M15 5a3 3 0 1 1-6 0 3 3 0 1 1 6 0ZM2 16q5 0 7-5h6q2 5 7 5M9 15l-4 4q-1 3 6 1l6-2m-2-3 4 4q1 3-5 1',
song:'M3 14v-3a9 9 0 0 1 18 0v3M3 14q0-2 2-2h2v8H5q-2 0-2-2v-4Zm18 0q0-2-2-2h-2v8h2q2 0 2-2v-4Z',
tea:'M4 9h13v4q0 6-6 6h-1q-6 0-6-6ZM17 10h1a3 3 0 0 1 0 6h-2M3 22h16M7 3v2m4-3v3m4-2v2',
plant:'M12 21v-6Q2 17 3 6q9 0 9 9m0-3q0-10 10-10 0 10-10 10',
desk:'M3 4h18v13H3ZM8 21h8m-4-4v4M6 8l3 2-3 2m6 0h4',
bed:'M3 20V5m0 12h18v3m0-3v-5q0-3-3-3h-6v5M3 14h18M9 10a2 2 0 1 1-4 0 2 2 0 1 1 4 0',
phone:'M6 20V4q0-2 2-2h8q2 0 2 2v16q0 2-2 2H8q-2 0-2-2Zm5-2h2M10 5h4',
game:'M8 16q-7 9-6 0L4 8q1-4 8-2 7-2 8 2l2 8q1 9-6 0ZM6 11h4m-2-2v4m7-2h.5m2-2h.5',
bar:'M2 10v4m20-4v4M5 6h3v12H5ZM16 6h3v12h-3ZM8 12h8',
clean:'M20 2 11 12m-2-2 5 5-5 7-7-7Zm-3 3 5 5M16 21h6m-5-3h2',
tv:'M3 6h18v14H3Zm4-4 5 4 5-4M10 10l5 3-5 3Z',
chill:'M6 12V9q0-3 3-3h6q3 0 3 3v3m-12 3v-3q0-4-4-2v9h20v-9q-4-2-4 2v3H6Zm-2 4v2m16-2v2',
dance:'M9 17V6l11-3v12M9 10l11-3M9 18a3 2.5 0 1 1-6 0 3 2.5 0 1 1 6 0Zm11-3a3 2.5 0 1 1-6 0 3 2.5 0 1 1 6 0Z',
heart:'M12 21 3 12C-2 5 7 0 12 7c5-7 14-2 9 5Z',jump:'M4 10l8-8 8 8M12 2v15m-7 4h14',
stretch:'M4 6l8 6 8-6M8 21l4-9 4 9m-2-16a2 2 0 1 1-4 0 2 2 0 1 1 4 0',
wave:'M5 13 3 8q0-3 3-1l3 5-4-8q1-3 3-1l4 8-3-8q1-3 3-1l4 9-1-6q2-2 3 0l3 9c1 9-10 11-14 6l-5-5q-1-4 3-2l4 3',
win:'M5 21l3-9 6 6Zm7-12 4-6m0 10 5-3M6 4l2 2m10 12 3 1M3 9h1',
speak:'M4 11v2m4-7v12m4-16v20m4-16v12m4-9v6',
hello:'M4 20 5 16C-1 9 5 3 12 3c13 0 13 16 0 16q-2 0-4-1Zm4-9h.2m3.8 0h.2m3.8 0h.2',
like:'M3 10h4v11H3Zm4 1q6-5 6-9 5 0 2 7h5q3 0 0 6l-2 6H7',
view:'M3 3h18v18H3Zm9 0v18M3 11h18M7 7h1',
think:'M9 18v-2a7 7 0 1 1 6 0v2ZM10 22h4',
faint:'M10 8h1m3 0h1M6 13H2l3-4q0-7 8-7t8 8q0 4-4 7v5H8v-4',
shrug:'M19 14q3-2 3-5m-17 5Q2 12 2 9m14-1a4 4 0 1 1-8 0 4 4 0 1 1 8 0ZM6 21q0-11 6-5 6-5 6 5',
bow:'M7 7a3 3 0 1 1 6 0 3 3 0 1 1-6 0ZM3 18l5-5 7-2 5 9m-8-5 3 5',
giggle:'M3 12a9 9 0 1 0 18 0 9 9 0 1 0-18 0ZM7 10l2-1m6 0 2 1m-9 3h8q-4 8-8 0Z',
yawn:'M3 12a9 9 0 1 0 18 0 9 9 0 1 0-18 0ZM7 10h2m6 0h2m-3 5a2 2 0 1 0-4 0 2 2 0 1 0 4 0Z',
wow:'M3 12a9 9 0 1 0 18 0 9 9 0 1 0-18 0ZM8 8v2m8-2v2m-2 5a2 2 0 1 0-4 0 2 2 0 1 0 4 0Z'
}
const icon=k=>'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+icons[k]+'"/></svg>'
function label(el,key,name){el.innerHTML=icon(key);el.title=name;el.setAttribute('aria-label',name)}
const distance=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1])
function free([x,y]){return x>=-3.2&&x<=3.2+dx&&y>=-3.19-dy&&y<=3.16&&!M.walls.some(([l,r,d,u])=>x>l&&x<r&&y>d&&y<u)}
const lerp=(a,b,t)=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t]
function clear(a,b){
 let steps=Math.ceil(distance(a,b)*32)+1
 for(let i=0;i<=steps;i++)if(!free(lerp(a,b,i/steps)))return false
 return true
}
function route(a,b){
 if(clear(a,b))return [b]
 let N=[a,b,...M.nodes],cost=N.map(()=>Infinity),way=[[]],done=new Set()
 cost[0]=0
 while(1){
  let i=-1,best=Infinity
  for(let j=0;j<N.length;j++)if(!done.has(j)&&cost[j]<best){best=cost[j];i=j}
  if(i===-1)return []
  if(i===1)return way[i]
  done.add(i)
  N.forEach((p,j)=>{
   let c=best+distance(p,N[i])+.061
   if(!done.has(j)&&c<cost[j]&&clear(p,N[i])){way[j]=way[i].concat([p]);cost[j]=c}
  })
 }
}
let pos=[-.52,-.58],yaw=45,mode='idle',clip='idle',f=0,walk=0,auto=true,paused=false,speed=1,muted=true,goal=null,queue=null,points=[],seg,autoIdx=0,ready=false,zoom=false,lightValue=0,nightValue=0,time=1,activity='',showpins=true
const radio=new Audio('data:audio/mpeg;base64,@@radio.mp3@@')
radio.loop=true;radio.volume=.55
function sound(){
 let active=mode==='do'&&['dance','song'].includes(clip)
 if(editing||fitting||!active||paused||muted){radio.pause();if(!active)radio.currentTime=0}
 else radio.play().catch(()=>{muted=true;buttons()})
}
function status(){
 let k=goal?.k
 $('state').textContent=paused?'Tạm dừng':mode==='drive'?'Bàn phím':mode==='idle'?'Sẵn sàng':mode==='do'?'Đang thực hiện':mode==='turn'?'Đang xoay người':'Đang đi tới'
 $('activity').textContent=mode==='drive'?'Đi tự do':mode==='idle'?'Chào bạn!':k?items[k].name:'Vị trí đã chọn'
 for(let b of $('list').children)b.classList.toggle('on',b.dataset.key===k)
 $('queue').style.display=queue?'flex':'none'
 if(queue){$('queue').innerHTML='Tiếp theo · '+(queue.k?items[queue.k].name:'Đi tới điểm mới')+'<button aria-label="Hủy lệnh chờ">✕</button>';$('queue').lastChild.onclick=()=>{queue=null;status()}}
 $('auto').classList.toggle('on',auto);$('auto').setAttribute('aria-pressed',auto)
 $('pins').hidden=!showpins||mode==='do'
 sound()
}
function buttons(){
 label($('audio'),muted?'mute':'sound',muted?'Bật nhạc cho hoạt động nghe nhạc và nhảy':'Tắt nhạc')
 label($('pause'),paused?'play':'pause',paused?'Tiếp tục':'Tạm dừng')
 label($('points'),'pin','Điểm tương tác')
 label($('follow'),zoom?'back':'zoom',zoom?'Toàn phòng':'Xem gần Buddy')
 $('points').classList.toggle('on',showpins);$('audio').classList.toggle('on',!muted)
 $('speed').textContent=speed+'×'
}
function rotate(to){
 let diff=((to-yaw)%360+540)%360-180
 turnGait=mode==='move'?clamp(Math.min(f,seg.n-f)/3.6):mode==='drive'?stride:0;mode='turn';f=0;seg={start:yaw,diff,n:Math.max(1,Math.abs(diff)/8.7)};status()
}
function next(){
 while(points.length&&distance(pos,points[0])<.00001)points.shift()
 if(points.length){let q=points[0];rotate(Math.atan2(q[0]-pos[0],pos[1]-q[1])*180/Math.PI)}
 else if(goal.k)rotate(items[goal.k].a)
 else relax()
}
function relax(){
 goal=null;mode='idle';clip='idle';f=0;status()
 if(waitForEdit){waitForEdit=false;panel('edit');return}
 if(queue){const cmd=queue;queue=null;send(cmd)}
}
function send(cmd,manual=false){
 if(!ready)return
 if(manual){waitForEdit=false;keys.clear();auto=false;paused=false;buttons()}
 if(mode==='do'){queue=cmd;status();return}
 goal=cmd;points=route(pos,cmd.p)
 if(!points.length){relax();notice('Không có lối đi tới đây.');return}
 next()
}
function select(k,manual=true){let it=items[k];if(it.block){f=0;if(manual)notice(it.block);return}send({p:[it.x,it.y],k},manual)}
const keys=new Set(),dir={ArrowUp:[-1,1],ArrowRight:[1,1],ArrowLeft:[-1,-1],ArrowDown:[1,-1],KeyW:[-1,1],KeyD:[1,1],KeyA:[-1,-1],KeyS:[1,-1]}
let stride=0,turnGait=0
window.addEventListener('keydown',e=>{
 if(fitting||editing||!ready||!dir[e.code]||e.altKey||e.ctrlKey||e.metaKey)return
 e.preventDefault()
 keys.add(e.code)
 if(mode==='do'){queue=null;auto=false;paused=false;buttons();status()}
})
window.addEventListener('keyup',e=>keys.delete(e.code))
window.addEventListener('blur',()=>keys.clear())
function steering(dt){
 if(mode==='do'||(!keys.size&&mode!=='drive'))return false
 if(mode!=='drive'){
  stride=mode==='move'?1:0
  auto=false;mode='drive';goal=null;points=[];status()
 }
 let dx=0,dy=0
 for(let key of keys){dx+=dir[key][0];dy+=dir[key][1]}
 let n=Math.hypot(dx,dy),turn=0,rate=dt*speed
 if(n){
  turn=((Math.atan2(dx,-dy)*180/Math.PI-yaw)%360+540)%360-180
  yaw+=Math.sign(turn)*Math.min(Math.abs(turn),rate*255)
 }
 let desired=n&&Math.abs(turn)<58?1:0
 stride+=Math.sign(desired-stride)*Math.min(Math.abs(desired-stride),rate*7.5)
 if(stride>0){
  let rad=yaw*Math.PI/180,s=rate*1.14*stride
  let q=[pos[0]+Math.sin(rad)*s,pos[1]-Math.cos(rad)*s]
  if(clear(pos,q)){walk=(walk+24*s/.856)%24;pos=q}
  else stride=Math.max(0,stride-rate*14)
 }
 if(!keys.size&&stride<=0)relax()
 return true
}

function tick(dt){
 if(paused||editing||fitting)return
 if(steering(dt))return
 f+=dt*24*speed
 if(mode==='idle'){
  if(auto&&f>23)select(M.order[autoIdx++%M.order.length],false)
  else f%=120
 }else if(mode==='turn'){
  let t=clamp(f/seg.n);yaw=seg.start+seg.diff*t*t*(3-2*t)
  if(t>=1){
   f=0
   if(points.length){
    let d=distance(pos,points[0]);seg={start:pos,n:Math.max(5,d*21+4),d};mode='move'
   }else{mode='do';clip=goal.k}
   status()
  }
 }else if(mode==='move'){
  let n=seg.n,j=Math.min(n,f),a=Math.min(n/3,4)
  let s=(j<a?j*j/(2*a):j>n-a?(n-a)-(n-j)**2/(2*a):j-.5*a)/(n-a)
  let q=lerp(seg.start,points[0],s)
  walk=(walk+24*distance(q,pos)/.856)%24;pos=q
  if(f>=n){pos=points.shift();next()}
 }else if(mode==='do'&&f>=items[clip].end)relax()
}
function drawRoute(){
 if(!points.length)return
 ctx.save();ctx.beginPath();ctx.moveTo(...project(pos,.06))
 for(let p of points)ctx.lineTo(...project(p,.06))
 ctx.setLineDash([3,11]);ctx.lineWidth=4;ctx.lineCap='round';ctx.strokeStyle='#d1fff4c0';ctx.stroke();ctx.setLineDash([])
 ctx.beginPath();ctx.ellipse(...project(points.at(-1),.06),21,10,0,0,7);ctx.strokeStyle='#a0ffdf';ctx.stroke()
 ctx.restore()
}
function paint(){
 if(fitting){studio();return}
 let ratio=mode==='do'?f/items[clip].end:mode==='move'||mode==='turn'?f/seg.n:0
 $('progress').style.width=clamp(ratio)*100+'%'
 if(mode==='drive')render('walk',walk,pos,yaw,stride)
 else if(mode==='turn'&&turnGait>0)render('walk',walk,pos,yaw,turnGait*clamp(1-f/Math.min(4,seg.n)))
 else if(mode==='do')render(clip,f,pos,yaw)
 else if(mode==='move')render('walk',walk,pos,yaw,clamp(Math.min(f,seg.n-f)/3.6))
 else render('idle',mode==='idle'?f:0,pos,yaw)
 let p=pos
 if(mode==='do'){let [a,b,t]=frameAt(items[clip],f);p=feet(items[clip],a,b,t)}
 let [x,y]=project(p,1.12)
 $('stage').style.transform=zoom?'translate('+Math.max(-32,Math.min(32,(550-x)*.142))+'%,'+Math.max(-32,Math.min(32,(550-y)*.142))+'%) scale(1.82)':''
}
let last=0
function loop(now){
 let dt=Math.min(.069,(now-last)*.001)
 last=now
 lightValue+=(+(time===0)-lightValue)*Math.min(1,dt*6);nightValue+=(+(time===2)-nightValue)*Math.min(1,dt*6)
 tick(dt);paint();requestAnimationFrame(loop)
}
const hotspots={book:[-3.02,2.22,1.52],song:[-3.04,2.18,3.17],cold:[2.63,2.17,1.6],desk:[-.78,3.02,1.62],tv:[-3.07,-1.06,1.49],plant:[-2,-3,.67],tea:[-.45,-3.01,.63],bed:[2.44,-1.03,.91]}
function control(){
 const colors=['#94e1ce','#ffbd8e','#b6adff','#ff9cb5']
 const cats=['Thư giãn','Sinh hoạt','Vận động','Giải trí']
 let all=Object.keys(items).filter(k=>items[k].group!=='-')
 function list(cat){
  $('list').replaceChildren()
  for(let k of all){
   let it=items[k]
   if(cat&&it.group!==cat)continue
   let btn=document.createElement('button')
   btn.className='action';btn.dataset.key=k
   btn.innerHTML=icon(k)+it.name;btn.style.setProperty('--col',colors[cats.indexOf(it.group)])
   btn.onclick=()=>select(k)
   btn.classList.toggle('on',goal?.k===k)
   $('list').append(btn)
  }
  syncList();$('list').scrollTop=0
 }
 for(let t of ['Tất cả',...cats]){
  let btn=document.createElement('button')
  btn.textContent=t;btn.onclick=()=>{for(let p of $('tabs').children)p.classList.toggle('on',p===btn);list(t==='Tất cả'?null:t)}
  $('tabs').append(btn)
 }
 $('tabs').firstChild.click()
 for(let [k,xyz] of Object.entries(hotspots)){
  let p=document.createElement('button'),[x,y]=project(xyz,xyz[2])
  p.className='pin';p.style.left=x/11+'%';p.style.top=y/11+'%';p.setAttribute('aria-label',items[k].name)
  p.onclick=()=>select(k);$('pins').append(p)
 }
 screen.onclick=e=>{
  if(fitting||editing)return
  let r=screen.getBoundingClientRect(),x=(e.clientX-r.left)/r.width*W,y=(e.clientY-r.top)/r.height*W
  for(let [k,xyz] of Object.entries(hotspots)){
   if(!showpins)break;let [u,v]=project(xyz,xyz[2])
   if(((u-x)/(k==='bed'?96:51))**2+((v-y)/(k==='cold'?98:52))**2<=1){select(k);return}
  }
  let p=inverse(x,y)
  if(p[0]<-3.8||p[0]>3.8+dx||p[1]<-3.8-dy||p[1]>3.8)return
  p=nearest(p);if(!p)return
  send({p},true)
 }
 $('pause').onclick=()=>{paused=!paused;buttons();status()}
 $('speed').onclick=()=>{speed=speed===1?1.5:speed===1.5?2:1;buttons()}
 $('speed').title='Tốc độ';$('audio').onclick=()=>{muted=!muted;buttons();sound()}
 $('points').onclick=()=>{showpins=!showpins;buttons();status()}
 $('follow').onclick=()=>{zoom=!zoom;buttons()}
 $('auto').onclick=()=>{auto=!auto;queue=null;if(auto)paused=false;status();buttons()}
 window.addEventListener('keydown',e=>{if(!editing&&!fitting&&e.code==='Space'&&e.target.tagName!=='BUTTON'){e.preventDefault();$('pause').click()}})
 document.addEventListener('visibilitychange',()=>{if(document.hidden)radio.pause();else{last=performance.now();sound()}})
 for(let [i,k] of ['sun','lamp','moon'].entries()){
  let btn=document.createElement('button')
  label(btn,k,['Ban ngày','Buổi tối','Đèn ngủ'][i]);btn.onclick=()=>{
   time=i;if(custom)scene()
   for(let p of $('lights').children)p.classList.toggle('on',p===btn)
   $('day').style.opacity=+(i===0);$('sleep').style.opacity=+(i===2)
   $('world').style.background=['radial-gradient(ellipse,#a7aad0,#53618e)','radial-gradient(ellipse,#1f3f8d,#0e2454 70%,#0c1a3a)','radial-gradient(ellipse,#153573,#0b1941)'][i]
  }
  $('lights').append(btn)
 }
 $('lights').children[1].click()
 buttons();status()
}
Promise.all([load(),loadKit()]).then(()=>{originalDepth=roomDepth;ready=true;control();initKit();$('loading').remove();requestAnimationFrame(loop)}).catch(e=>{$('loading').textContent='Hãy mở bằng Chrome, Edge hoặc Safari mới nhất.';console.error(e)})
