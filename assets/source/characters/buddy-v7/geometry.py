import gzip
def color(m):return [round(c**.45455*255) for c in m.diffuse_color[:3]] if m else [190]*3
rig.data.pose_position='REST'
for o,k,i,off in clothes:
 for md in list(o.modifiers)[3:]:md.show_viewport=False
cats={c['code']:c for c in b.data.collections if 'code' in c}
for cl in cats.values():S.collection.children.link(cl)
b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get()
def coords(o):
 e=o.evaluated_get(dg);d=e.data
 M=np.array(e.matrix_world);v=np.empty((len(d.vertices),3),'f');d.vertices.foreach_get('co',v.ravel())
 T=np.empty((len(d.loop_triangles),3),'i');d.loop_triangles.foreach_get('vertices',T.ravel())
 return v@M[:3,:3].T+M[:3,3],T,d
def pack(v):return np.rint(v.ravel()*5800).astype(int).tolist()
ref,T,d=coords(body)
M0=np.array(rig.matrix_world.inverted());ref=ref@M0[:3,:3].T+M0[:3,3]
anchors={};basis={}
for name,a,h,w in [('Head',0,1.405,.54),('Foot.L',.15,.028,.095),('Foot.R',-.15,.028,.095)]:
 ids=[int(np.argmin(np.linalg.norm(ref-[a+x*w,y*w,h],axis=1))) for x,y in [(1,0),(-1,0),(0,1),(0,-1)]]
 R=ref[ids];x=R[0]-R[1];x/=np.linalg.norm(x);z=np.cross(x,R[2]-R[3]);z/=np.linalg.norm(z)
 basis[name]=(R.mean(axis=0),np.array([x,np.cross(z,x),z]).T);anchors[name]=ids
 print(name,ids,R.round(3))
for o,t in objects:
 v,tr,d=coords(o);cen,A=basis[t[2]];parts.append([t,color(d.materials[0]),pack((v-cen)@A),tr.ravel().tolist()])
skin=[]
for o,k,i,off in clothes:
 v,tr,d=coords(o)
 assert len(v)==3818 and np.array_equal(tr,T)
 skin.append([k,i,[color(m) for m in d.materials],[p.material_index for p in d.loop_triangles],off])
 for md in list(o.modifiers)[3:]:md.show_viewport=True
env={}
cats['architecture']=next(c for c in S.collection.children if c.name.startswith('06 '))
for code,c in cats.items():
 arr=env[code]=[]
 for o in c.objects:
  if o.type!='MESH' or not o.visible_camera or o.hide_render or o.name in ('Ceiling • shadow','Surround'):continue
  v,tr,d=coords(o)
  if not len(tr):continue
  name=o.name
  if o.parent and o.parent.name=='Hinge':name='door'
  m=d.materials[0] if d.materials else None
  arr.append([name,color(m),pack(v),tr.ravel().tolist()])
 if code=='architecture':print('Arch',[(n,r) for n,r,*_ in arr if not n.startswith(('Oak','Blind','West','Window','Cord'))][:40])
 else:S.collection.children.unlink(c)
print(len(cats),max((len(a[2]),a[0]) for ar in env.values() for a in ar))
rig.data.pose_position='POSE';b.context.view_layer.update()
with gzip.open('models.gz','wt',compresslevel=4) as f:json.dump(dict(options=options,sets=sets,parts=parts,skin=skin,anchors=anchors,env=env),f,separators=(',',':'))
