exec(open('test.py').read().split("snap('home')")[0])
import json
print(ev('''[custom,M.order.length,M.walls.length,Object.keys(items).filter(k=>items[k].block||!route(pos,[items[k].x,items[k].y]).length)]'''),flush=True)
def test():
 print(ev("""()=>{
 paused=true
 let errs=[],maxstep=0
 for(let k of M.order){
   select(k);paused=false
   for(let i=0;i<1400&&mode!=='idle';i++){
     let old=pos
     tick(1/24)
     maxstep=Math.max(maxstep,distance(pos,old))
     if(mode==='do'&&Math.abs(f-items[k].focus)<.1){
       change(G.sets[Math.floor(Math.random()*3)]);paint()
       let a=items[k].samples.find(a=>a[0]===items[k].focus)
       if(!a.mesh.has(5))errs.push(k)
     }
   }
   if(mode!=='idle'||distance(pos,[items[k].x,items[k].y])>.001)errs.push(k)
 }
 paused=true
 return [errs,maxstep,pos]
}"""),flush=True)
test()
ev('panel("edit");commit(gym);panel("live")')
test()
ev('panel("edit");menu(find("fridge").id);modify("right");modify("right");modify("wide");modify("insert");panel("live")')
print(ev('[room.size,find("fridge").pivot_cell,items.cold.x,items.cold.block,room.items.length]'),flush=True)
test()
ev('panel("edit");outfit(G.sets[1])')
with t.expect_download() as dl:t.click('#save')
dl.value.save_as('out/trial.json')
ev('commit(home)')
t.set_input_files('#file','out/trial.json');t.wait_for_timeout(300)
print(ev('[room.size,style,room.items.length]'),flush=True)
t.reload();t.wait_for_selector('#loading',state='detached')
print(ev('[room.size,style,room.items.length]'),flush=True)
ev('auto=false;status();panel("closet")')
t.set_viewport_size({'width':390,'height':844});snap('mobile')
ev('panel("live");paused=true;zoom=true;showpins=false;status()')
t.set_viewport_size({'width':1150,'height':800})
for i,k in enumerate(['cold','desk','book','bed','faint','song']):
 ev(f"change(G.sets[{i%3}]);mode='do';clip='{k}';f=items[clip].focus")
 snap('shot'+str(i))
b.close()
