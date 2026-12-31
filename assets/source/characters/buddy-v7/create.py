exec(open('wardrobe.py').read())
exec(open('geometry.py').read())
for o,t in objects:
 bone=rig.data.bones[t[2]]
 o.parent=rig;o.parent_type='BONE';o.parent_bone=t[2]
 o.matrix_parent_inverse=(bone.matrix_local@Matrix.Translation((0,bone.length,0))).inverted()
 switch(o,t)
for o,k,i,off in clothes:switch(o,(k,i,'Skin',False))
for t in b.data.texts:
 if t.name.startswith('00'):t.write('\nBUDDY 7 • Mở BUDDY  |  Closet > Custom Properties hoặc bảng Buddy trong add-on bản 7.\n')
S['BuddyVersion']=7
exec(open('portrait.py').read())
for o in list(b.context.selected_objects):o.select_set(False)
ctl.select_set(True);b.context.view_layer.objects.active=ctl
b.context.view_layer.update();b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('out/Buddy7.blend'),compress=True)
