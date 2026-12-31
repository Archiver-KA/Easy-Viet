let waitForEdit=false,planks,toastId,historyRoom=[],selected,drag
function notice(msg){
 clearTimeout(toastId);$('toast').textContent=msg;$('toast').hidden=false
 toastId=setTimeout(()=>$('toast').hidden=true,3200)
}
function store(){
 try{localStorage.setItem('buddy7',JSON.stringify({...room,wardrobe:style}))}catch{}
}
function outfit(v){
 change(v)
 for(let b of $('picks').querySelectorAll('button'))b.classList.toggle('on',+b.dataset.i===style[b.dataset.k])
 for(let [j,b] of [...$('sets').children].entries())b.classList.toggle('on',G.sets[j].every((n,i)=>Object.values(style)[i]===n))
 store()
}
function panel(id){
 if(id==='edit'&&mode==='do'){
  if(fitting)panel('live')
  auto=false;paused=false;queue=null;waitForEdit=true;buttons();status()
  notice('Sẽ mở phòng sau khi Buddy xong động tác.');return
 }
 waitForEdit=false
 fitting=id==='closet';editing=id==='edit'
 if(editing){queue=null;points=[];relax();zoom=false;buttons();highlight()}
 keys.clear()
 $('world').classList.toggle('fitting',fitting);$('world').classList.toggle('editing',editing)
 $('spin').hidden=!fitting;$('guide').hidden=!editing
 $('daily').hidden=fitting||editing;$('layout').hidden=!editing;$('fashion').hidden=!fitting
 for(let b of document.querySelectorAll('nav button'))b.classList.toggle('on',b.id===id)
 $('stage').style.transform='';sound()
 if(matchMedia('(max-width:820px),(orientation:portrait)').matches)window.scrollTo(0,0)
}
function importMeshes(d){
 let total=0,pending=[]
 for(let [code,obj] of Object.entries(d.static||{})){
  if(!code.startsWith('user_')||code.length>90||typeof obj.title!=='string'||!Array.isArray(obj.parts)||!obj.parts.length||obj.parts.length>250)throw Error('Sai định dạng mẫu mới.')
  let l=[Infinity,Infinity,Infinity],h=l.map(n=>-n)
  for(let [,color,v,T] of obj.parts){
   if(![color,v,T].every(Array.isArray)||color.length!==3||!color.every(n=>Number.isInteger(n)&&n>=0&&n<=255)||v.length%3||v.length>18000||T.length%3||!T.length||!T.every(n=>Number.isInteger(n)&&n>=0&&n<v.length/3))throw Error('Lưới mẫu mới không hợp lệ.')
   total+=T.length/3
   if(total>30000)throw Error('Hãy giảm lưới đồ tự tạo xuống tổng cộng 30.000 tam giác.')
   v.forEach((x,i)=>{
    if(!Number.isInteger(x)||Math.abs(x)>116000)throw Error('Kiểm tra kích thước mẫu mới.')
    let j=i%3;l[j]=Math.min(l[j],x/5800);h[j]=Math.max(h[j],x/5800)
   })
  }
  pending.push([code,{name:obj.title,placement:'floor',bounds:[l,h],size:h.map((n,i)=>n-l[i])},obj.parts])
 }
 return pending
}
function refreshLibrary(d){
 for(let code in catalog)if(code.startsWith('user_')){delete catalog[code];delete G.env[code]}
 for(let [code,asset,geometry] of importMeshes(d)){catalog[code]=asset;G.env[code]=geometry}
 let current=$('asset').value
 $('asset').replaceChildren()
 for(let [a,m] of Object.entries(catalog))$('asset').add(new Option(m.name,a))
 $('asset').value=Object.hasOwn(catalog,current)?current:'gym_ball'
}
function validate(d){
 if(d?.schema!=='Buddy.V6.room.1'||d.cell_m!==.3||!Array.isArray(d.size)||d.size.length!==2||!d.size.every(n=>Number.isInteger(n)&&n>=24&&n<=64)||!Array.isArray(d.items)||d.items.length>120)throw Error('Cần JSON Room Kit V6 hoặc V7, tối đa 120 món.')
 let extras=new Map(importMeshes(d))
 let ids=new Map()
 for(let o of d.items){
  if(typeof o.asset!=='string'||!(o.asset.startsWith('user_')?extras.has(o.asset):Object.hasOwn(catalog,o.asset)))throw Error('Thiếu dữ liệu mẫu. Xuất lại từ add-on V7.')
  if(typeof o.id!=='string'||!o.id||o.id.length>128||ids.has(o.id))throw Error('Kiểm tra tên món đồ.')
  ids.set(o.id,o)
  let m=o.matrix_world
  if(!Array.isArray(m)||m.length!==4||!m.every(r=>Array.isArray(r)&&r.length===4&&r.every(x=>Number.isFinite(x)&&Math.abs(x)<30)))throw Error('Sai tọa độ món đồ.')
  move(o,xy(o),yawOf(o),m[2][3])
  if(!m.every((r,i)=>r.every((v,j)=>Math.abs(v-o.matrix_world[i][j])<.001)))throw Error('Chỉ hỗ trợ xoay Z và đúng tỷ lệ.')
 }
 for(let o of d.items)for(let j=0,p=o.parent;p;j++){
  if(!ids.has(p)||j>=d.items.length)throw Error('Vật đỡ không hợp lệ.')
  p=ids.get(p).parent
 }
 return d
}
function highlight(){
 const canvas=$('guide'),ct=canvas.getContext('2d')
 ct.clearRect(0,0,W,W)
 function line(a,b){ct.beginPath();ct.moveTo(...project(a,.062));ct.lineTo(...project(b,.062));ct.stroke()}
 ct.strokeStyle='#99fff942';ct.lineWidth=1
 for(let i=0;i<=room.size[0];i++)line([-3.6+i*.3,3.6],[-3.6+i*.3,-3.6-dy])
 for(let j=0;j<=room.size[1];j++)line([-3.6,3.6-j*.3],[3.6+dx,3.6-j*.3])
 if(!selected){$('coord').textContent='Chưa chọn món';return}
 let o=selected,[l,r,d,u]=bounds(o),h=o.height
 $('coord').textContent='Ô '+o.pivot_cell.map(n=>+n.toFixed(2)).join(' × ')+'   ·   '+Math.round(o.yaw_deg)+'°'+(o.parent?'   ·   '+o.parent:'')
 ct.strokeStyle='#8dffdf';ct.lineWidth=3;ct.fillStyle='#88ffd932'
 ct.beginPath()
 for(let p of [[l,d],[l,u],[r,u],[r,d]])ct.lineTo(...project(p,h+.07))
 ct.closePath();ct.fill();ct.stroke()
 ct.beginPath();ct.arc(...project(xy(o),h+catalog[o.asset].size[2]+.04),9,0,7);ct.fillStyle='#97ffdc';ct.fill();ct.strokeStyle='#0c4542';ct.stroke()
}
function menu(name){
 $('dims').textContent=room.size.join(' × ')+' ô    /    30 cm mỗi ô'
 $('which').replaceChildren()
 for(let o of room.items)$('which').add(new Option((o.parent?'↳ ':'')+o.id,o.id))
 if(room.items.some(o=>o.id===name))$('which').value=name
 selected=room.items[$('which').selectedIndex];highlight();$('undo').disabled=!historyRoom.length
}
function commit(data,name,saveHistory=true){
 let old=room
 try{
  let d=validate(deep(data))
  placeRoom(d)
  if(!free(pos)){
   if(old&&saveHistory&&name)throw Error('Buddy đang đứng ở đây.')
   let q=nearest(pos);if(!q)throw Error('Hết chỗ đứng cho Buddy.')
   pos=q
  }
  if(old&&saveHistory){historyRoom.push({...old,wardrobe:{...style}});if(historyRoom.length>35)historyRoom.shift()}
  menu(name);outfit(d.wardrobe||style)
 }catch(e){
  if(old){placeRoom(old);menu(selected?.id);notice(e.message)}
  else throw e
 }
}
function modify(op){
 let d=deep(room),o=d.items.find(v=>v.id===selected?.id),id=o?.id
 if(op==='wide'||op==='deep'){
  let j=+(op==='deep')
  if(d.size[j]>60){notice('Tối đa 64 ô mỗi chiều.');return}
  d.size[j]+=4
 }else if(op==='insert'){
  let a=$('asset').value,m=catalog[a],p=m.name,n=1
  while(d.items.some(v=>v.id===p))p=m.name+' '+(++n)
  let q=null
  for(let y=3;y>=-3.3-dy&&!q;y-=.3)for(let x=3+dx;x>=-3.3;x-=.3){
   let test={asset:a};move(test,[x,y],0,0)
   let [l,r,b,t]=bounds(test)
   if(l< -3.6||r>3.6+dx||b< -3.6-dy||t>3.6||distance(pos,[x,y])<.6+Math.max(r-l,t-b)/2)continue
   if(d.items.some(v=>{
    if(catalog[v.asset].placement!=='floor'||a==='gym_mat'||a==='rug')return false
    let [a1,a2,b1,b2]=bounds(v);return l<a2&&r>a1&&b<b2&&t>b1
   }))continue
   q=[x,y];break
  }
  if(!q){notice('Mở rộng phòng để có thêm chỗ.');return}
  o={asset:a,id:p,parent:null};move(o,q,0,0);d.items.push(o);id=p
 }else{
  if(!o)return
  let group=new Set([id])
  if(o.asset==='desk'&&find('chair',d)&&distance(at(o,xy0('chair')),xy(find('chair',d)))<.12)group.add(find('chair',d).id)
  for(let j=0;j<d.items.length;j++)for(let v of d.items)if(group.has(v.parent))group.add(v.id)
  if(op==='remove'){
   d.items=d.items.filter(v=>!group.has(v.id));id=null
  }else{
   let step=({left:[-.3,0],right:[.3,0],up:[0,.3],down:[0,-.3],turn:[0,0]})[op],q=xy(o),a=op==='turn'?Math.PI/2:0
   for(let v of d.items)if(group.has(v.id)){
    let p=add(add(q,step),rot(sub(xy(v),q),a))
    if(p[0]<-3.65||p[0]>3.65+dx||p[1]<-3.65-dy||p[1]>3.65){notice('Vượt mép phòng.');return}
    move(v,p,yawOf(v)+a)
   }
  }
 }
 delete d.wardrobe;commit(d,id)
}
function initKit(){
 planks=G.env.architecture.filter(x=>x[0].startsWith('Oak plank')).map(x=>x[1])
 for(let k of ['live','closet','edit'])$(k).onclick=()=>panel(k)
 for(let b of document.querySelectorAll('.go'))b.onclick=()=>panel('live')
 for(let [i,title] of ['Dạo phố','Đi học','Mùa lạnh','Gốc'].entries()){
  let b=document.createElement('button');b.textContent=title;b.onclick=()=>outfit(G.sets[i]);$('sets').append(b)
 }
 for(let [k,[label,a,b]] of Object.entries(G.options)){
  let row=document.createElement('div'),title=document.createElement('strong')
  row.className='row';title.textContent=label
  for(let [i,v] of ['Tháo',a,b].entries()){
   let btn=document.createElement('button');btn.textContent=v;btn.dataset.k=k;btn.dataset.i=i;btn.setAttribute('aria-label',label+' · '+v)
   btn.onclick=()=>outfit({...style,[k]:i});row.append(btn)
  }
  $('picks').append(title,row)
 }
 $('random').onclick=()=>outfit(Array.from({length:6},()=>Math.floor(Math.random()*3)))
 $('ccw').onclick=()=>spin-=45;$('cw').onclick=()=>spin+=45;$('front').onclick=()=>spin=0
 screen.onpointerdown=e=>{if(fitting){drag=[e.clientX,spin];screen.setPointerCapture(e.pointerId)}}
 screen.onpointermove=e=>{if(fitting&&drag)spin=drag[1]+(e.clientX-drag[0])*320/screen.clientWidth}
 screen.onpointerup=screen.onpointercancel=()=>drag=null

 $('asset').value='gym_ball'
 $('which').onchange=()=>{selected=room.items[$('which').selectedIndex];highlight()}
 for(let k of ['wide','deep','insert','left','right','up','down','turn','remove'])$(k).onclick=()=>modify(k)
 $('home').onclick=()=>commit(home);$('gym').onclick=()=>commit(gym)
 $('undo').onclick=()=>{if(historyRoom.length)commit(historyRoom.pop(),null,false)}
 $('save').onclick=()=>{
  let a=document.createElement('a')
  a.download='Buddy7.json';a.href=URL.createObjectURL(new Blob([JSON.stringify({...room,wardrobe:style},null,2)],{type:'application/json'}));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
 }
 $('read').onclick=()=>$('file').click()
 $('file').onchange=async e=>{
  let f=e.target.files[0];if(!f)return
  try{if(f.size>8000000)throw Error();commit(JSON.parse(await f.text()))}catch{notice('Tệp JSON quá lớn hoặc không đọc được.')}
  e.target.value=''
 }
 change(G.sets[0])
 let last=null
 try{last=JSON.parse(localStorage.getItem('buddy7'))}catch{}
 try{commit(last||home)}catch{commit(home)}
}
