studio=b.data.scenes.new('02 • Thử đồ')
studio.render.engine='CYCLES';studio.cycles.samples=32;studio.cycles.use_denoising=True
studio.render.resolution_x=studio.render.resolution_y=1200
studio.view_settings.look='AgX - Medium High Contrast'
studio.world=b.data.worlds.new('Softbox');studio.world.color=(.28,.33,.46)
studio.render.fps=24;studio.frame_start=1;studio.frame_end=120
for c in S.collection.children:
 if c.name.startswith(('01 ','02 ','15 ')):studio.collection.children.link(c)
G=group('16   |   Photo • Studio')
S.collection.children.unlink(G);studio.collection.children.link(G)
studio.camera=camera('Portrait • Outfit',(3.2,-4.35,1.94),(-.52,-.58,1.17),2.85)
box('Seamless',(0,0,-.05),(200,200,.201),'62899a',0)
for i,(loc,c,p,r) in enumerate([((-1,-4,5),'ffe2c4',440,4),((3,1,3),'c3e5ff',245,4),((-3,1,4),'fff3cb',510,2)]):
 d=b.data.lights.new('Studio • '+str(i),'AREA');d.energy=p;d.color=rgb(c)[:3];d.shape='DISK';d.size=r
 o=obj('Softbox '+str(i),d);o.location=loc;point(o,(-.52,-.58,1))
studio.frame_set(28)
