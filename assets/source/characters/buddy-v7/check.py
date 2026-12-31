import bpy as b, os
b.ops.wm.open_mainfile(filepath=os.path.abspath('out/Buddy7.blend'),use_scripts=False)
O=b.data.objects;S=b.data.scenes['02 • Thử đồ'];b.context.window.scene=S
S.camera=O['Portrait • Outfit'];ctl=O['BUDDY  |  Closet'];S.frame_set(28)
print(S.camera,S.camera.data.ortho_scale, [c.name for c in S.collection.children],list(O['Buddy • Body'].modifiers.keys()),flush=True)
S.cycles.samples=10;S.render.resolution_x=S.render.resolution_y=720;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG'
for j,vals in enumerate([[1]*6,[2,0,2,2,2,2],[1,2,0,2,1,2]]):
 for k,v in zip('Hair Hat Glasses Top Pants Shoes'.split(),vals):ctl[k]=v
 ctl.update_tag();b.context.view_layer.update()
 S.render.filepath=os.path.abspath('look%d.png'%j);b.ops.render.render(write_still=True)
