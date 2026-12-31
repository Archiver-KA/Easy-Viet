import sys,os,bpy as b,numpy as np,json
sys.path.insert(0,'out')
import buddy_room as br
b.ops.wm.open_mainfile(filepath=os.path.abspath('out/Buddy7.blend'),use_scripts=False)
br.register();s=b.context.scene;O=b.data.objects;ctl=O[br.CLOSET];rig=O['BUDDY  |  Controls']
print(s.name,s.frame_end,len(b.data.actions),s.camera.name,rig.animation_data.action.name,flush=True)
grp=[o for o in O if 'garment' in o]
for i in range(4):
 b.ops.buddy.wear(option=i)
 for o in grp:
  visible=ctl[o['garment']]==o['style'] and not (o['hat_off_only'] and ctl['Hat'])
  assert o.hide_render!=visible and o.hide_viewport!=visible,(i,o.name,o.hide_render,visible)
print('Visibility validated',len(grp),flush=True)
for n in [63,64,65,66,67,74,75,80,91,95]:
 a=next(a for a in b.data.actions if a.name.startswith(str(n)+' '));rig.animation_data.action=a
 s.frame_set(int(a.frame_range[1]/2));b.ops.buddy.wear(option=n%3)
 print(n,a.name,a.frame_range[:],flush=True)
 for o in grp:
  if o.hide_render:continue
  assert all(f.is_valid and f.driver.is_valid for f in o.animation_data.drivers)
  assert np.isfinite(np.array(o.matrix_world)).all()
for name in ['Gym_36x24','Home_24x24']+(['trial'] if os.path.exists('out/trial.json') else []):
 d=json.load(open('out/'+name+'.json'));d['wardrobe']=dict(zip(br.KEYS,br.SETS[1]))
 br.load_room(s,d);v=br.dump(s);assert v['wardrobe']==d['wardrobe']
 for o in v['items']:
  m=next(a for a in d['items'] if a['id']==o['id'])
  assert np.max(abs(np.array(m['matrix_world'])-o['matrix_world']))<.0001,(m,o)
 assert len(v['items'])==len(d['items'])
 print('OK',name,v['size'],len(v['items']),flush=True)
br.unregister()
