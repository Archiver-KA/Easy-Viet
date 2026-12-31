exec(open('verify.py').read().split("grp=")[0])
for name in ['day','idle']:
 b.ops.buddy.edit_room(op=name);print(name,s.frame_end,rig.animation_data.action.name)
b.ops.mesh.primitive_cube_add(size=.47,location=(1,1,.235))
b.ops.buddy.capture(name='CubeTest')
c=b.data.collections['V6.user_CubeTest']
br.place(s,c,(.91,1.23,0));b.context.view_layer.update()
d=br.dump(s);print(d['static'])
json.dump(d,open('out/custom.json','w'))
br.load_room(s,d);assert br.dump(s)['static']==d['static']
br.unregister()
