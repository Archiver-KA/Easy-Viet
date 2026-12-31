bl_info = {"name":"Buddy Room • V7", "author":"Buddy Studio", "version":(2,0,0), "blender":(4,4,0), "location":"View3D > Sidebar > Buddy", "category":"Object"}
import bpy as b, math, json
from mathutils import Vector
from bpy.props import IntProperty, StringProperty, EnumProperty
from bpy_extras.io_utils import ExportHelper
STEP = .30
GRID = 'Guide | 30 cm'
FLOOR = 'ROOM | Extensions'
PIECES = 'ROOM | Furniture'
def layout(s):
    return b.data.collections[PIECES]
def fit(s):
    w,h=s['CellsX'],s['CellsY']
    dx=(w-24)*STEP;dy=(h-24)*STEP
    cam=b.data.objects['Home • Isometric']
    s.camera=cam
    for path,values in [('location',(10+dx/2,-10-dy/2,10.5)),('rotation_euler',(1.0151944,0,math.pi/4))]:
        values=s['original_angle'] if path=='rotation_euler' else values
        for j,v in enumerate(values):
            drv=cam.driver_add(path,j).driver
            drv.type='SCRIPTED';drv.expression=str(float(v))
    cam.data.driver_add('ortho_scale').driver.expression=str(11.95+(dx+dy)*.81)
    cam.lock_location=cam.lock_rotation=cam.lock_scale=(True,True,True)
    cam.hide_select=True
    for area in b.context.screen.areas if b.context.screen else []:
        if area.type=='VIEW_3D':
            sp=area.spaces.active;sp.lock_camera=False
            sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=0
def grid(s):
    obj=b.data.objects[GRID];mesh=obj.data;mesh.clear_geometry()
    verts=[];edges=[]
    x0=-3.6;y0=3.6;x1=x0+STEP*s['CellsX'];y1=y0-STEP*s['CellsY']
    def line(x,y,u,v):
        i=len(verts);verts.extend([(x,y,.066),(u,v,.066)]);edges.append((i,i+1))
    for i in range(s['CellsX']+1):line(x0+i*STEP,y0,x0+i*STEP,y1)
    for i in range(s['CellsY']+1):line(x0,y0-i*STEP,x1,y0-i*STEP)
    mesh.from_pydata(verts,edges,[]);mesh.update()
def resize(s,w,h):
    if not (24<=w<=64 and 24<=h<=64):raise ValueError("Mỗi cạnh từ 24 tới 64 ô")
    ext=b.data.collections[FLOOR];O=b.data.objects
    for o in list(ext.objects):
        mesh=o.data;b.data.objects.remove(o,do_unlink=True)
        if mesh.users==0:b.data.meshes.remove(mesh)
    s['CellsX']=w;s['CellsY']=h
    dx=(w-24)*STEP;dy=(h-24)*STEP
    def panel(src,x,y,z,width,depth,height):
        o=O[src].copy();o.data=O[src].data.copy();ext.objects.link(o)
        o.name='Extension • '+src;o.location=(x,y,z);o.hide_select=True
        for v in o.data.vertices:
            for k,d in enumerate((width,depth,height)):v.co[k]=math.copysign(d/2,v.co[k])
        o.data.update()
    for nm in ('Foundation','Floor','Ceiling • shadow'):
        o=O[nm];o.location.xy=(dx/2,-dy/2)
        for v in o.data.vertices:
            v.co.x=math.copysign((o['width']+dx)/2,v.co.x)
            v.co.y=math.copysign((o['depth']+dy)/2,v.co.y)
        o.data.update()
    O['Wall • end'].location.y=-3.6-dy
    O['Wall • end.001'].location.x=3.61+dx
    if dx>0:panel('North • wall',3.745+dx/2,3.675,2.24,dx,.15,4.64)
    if dy>0:panel('West • wall',-3.675,-3.6-dy/2,2.24,.15,dy,4.64)
    for z,ht in [(.083,.165),(4.55,.07)]:
        if dx>0:panel('Trim',3.695+dx/2,3.61,z,dx,.18,ht)
        if dy>0:panel('Trim',-3.61,-3.665-dy/2,z,.18,dy,ht)
    for i in range(w):
        top=3.6 if i>=24 else -3.6;j=0
        while top>-3.6-dy+.0001:
            d=min(top+3.6+dy,1.2+.3*(i%4) if not j else 2.4)
            idx=(13*i+7*j)%90
            panel('Oak plank'+('.%03d'%idx if idx else ''),-3.45+i*STEP,top-d/2,-.034,.297,d-.004,.068)
            top-=d;j+=1
    grid(s);fit(s);b.context.view_layer.update()
_labels={}
def stable(value):
    return _labels.setdefault(value,value)
def assets(self,context):
    return [(stable(c.name),stable(c['title']),stable(c['code'])) for c in sorted(b.data.collections,key=lambda c:c.name) if 'code' in c and 'title' in c]
def place(s,c,pt):
    o=b.data.objects.new(c['title'],None);layout(s).objects.link(o)
    o.instance_type='COLLECTION';o.instance_collection=c
    o.empty_display_type='PLAIN_AXES';o.empty_display_size=.105;o.location=pt
    o.lock_scale=(True,)*3;o.lock_rotation=(True,True,False)
    o['item']=c['code']
    return o
def ispiece(o):
    return o and o.instance_collection and 'item' in o
def activate(context,o):
    for v in context.selected_objects:v.select_set(False)
    o.select_set(True);context.view_layer.objects.active=o
def dump(s):
    result={'schema':'Buddy.V6.room.1','cell_m':STEP,'size':[s['CellsX'],s['CellsY']],'origin':[-3.6,3.6,0],'items':[]}
    for o in layout(s).objects:
        if not ispiece(o):continue
        m=o.matrix_world
        result['items'].append({'asset':o['item'],'id':o.name,'parent':o.parent.name if o.parent else None,'matrix_world':[list(row) for row in m],'pivot_cell':[round((m.translation.x+3.6)/STEP,4),round((3.6-m.translation.y)/STEP,4)],'yaw_deg':round(math.degrees(m.to_euler().z),4),'height':round(m.translation.z,5)})
    if CLOSET in b.data.objects:result['wardrobe']={k:b.data.objects[CLOSET][k] for k in KEYS}
    static={}
    for o in layout(s).objects:
        if not ispiece(o) or not o['item'].startswith('user_') or o['item'] in static:continue
        c=o.instance_collection;parts=[]
        for q in c.objects:
            if q.type!='MESH':continue
            mesh=q.data;mesh.calc_loop_triangles()
            bymaterial={}
            for t in mesh.loop_triangles:bymaterial.setdefault(t.material_index,[]).extend(t.vertices)
            for index,indices in bymaterial.items():
                mat=mesh.materials[index] if index<len(mesh.materials) else None
                color=[round(255*min(1,max(0,x))**.45455) for x in mat.diffuse_color[:3]] if mat else [184,188,198]
                if mat and mat.use_nodes:
                    shader=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
                    if shader:color=[round(255*min(1,max(0,x))**.45455) for x in shader.inputs['Base Color'].default_value[:3]]
                for i in range(0,len(indices),16000//3*3):
                    chunk=indices[i:i+16000//3*3];lut={v:j for j,v in enumerate(dict.fromkeys(chunk))}
                    points=[round(x*5800) for v in lut for x in (q.matrix_local @ mesh.vertices[v].co)]
                    parts.append(['custom',color,points,[lut[j] for j in chunk]])
        if parts:static[o['item']]={'title':c['title'],'parts':parts}
    if static:result['static']=static
    return result
class BuddyCapture(b.types.Operator):
    bl_idname='buddy.capture';bl_label='Lưu mẫu từ mesh đã chọn';bl_options={'REGISTER','UNDO'}
    name:StringProperty(name='Tên món',default='Vật dụng mới')
    def invoke(self,context,event):
        return context.window_manager.invoke_props_dialog(self)
    def execute(self,context):
        selected=list(context.selected_objects)
        if not selected or any(o.type!='MESH' or not len(o.data.vertices) for o in selected):
            self.report({'WARNING'},'Chỉ chọn các mesh tĩnh của món mới');return {'CANCELLED'}
        dg=context.evaluated_depsgraph_get()
        models=[(o,o.evaluated_get(dg)) for o in selected]
        corners=[ev.matrix_world @ Vector(v) for o,ev in models for v in ev.bound_box]
        lo=Vector([min(v[i] for v in corners) for i in range(3)])
        hi=Vector([max(v[i] for v in corners) for i in range(3)])
        pivot=lo.lerp(hi,.5);pivot.z=lo.z
        c=b.data.collections.new('V6.user_'+(self.name.strip() or 'item'))
        c.use_fake_user=True;c['code']=c.name[3:];c['title']=c.name[8:];c['placement']='floor'
        c['cells']=[max(1,math.ceil((hi[i]-lo[i])/STEP-.0001)) for i in (0,1)]
        c['bounds_min']=list(lo-pivot);c['bounds_max']=list(hi-pivot)
        for ob,ev in models:
            mesh=b.data.meshes.new_from_object(ev,depsgraph=dg)
            mat=ev.matrix_world.copy();mat.translation-=pivot
            mesh.transform(mat)
            if mat.to_3x3().determinant()<0:mesh.flip_normals()
            copy=b.data.objects.new(ob.name+' • Asset',mesh);c.objects.link(copy)
        c.asset_mark();c.asset_data.tags.new('Buddy')
        context.scene.buddy_choice=c.name
        self.report({'INFO'},'Đã lưu mẫu. Bản gốc vẫn ở vị trí cũ.')
        return {'FINISHED'}
class BuddyExport(b.types.Operator,ExportHelper):
    bl_idname='buddy.layout_json';bl_label='Xuất bố trí JSON';filename_ext='.json'
    def execute(self,context):
        with open(self.filepath,'w',encoding='utf-8') as f:json.dump(dump(context.scene),f,ensure_ascii=False,indent=2)
        return {'FINISHED'}
class BuddyEdit(b.types.Operator):
    bl_idname='buddy.edit_room';bl_label='Chỉnh phòng Buddy';bl_options={'REGISTER','UNDO'}
    op:StringProperty()
    x:IntProperty();y:IntProperty()
    def execute(self,context):
        s=context.scene;o=context.active_object
        if 'CellsX' not in s:return {'CANCELLED'}
        if self.op in ('day','idle'):
            rig=b.data.objects['BUDDY  |  Controls']
            act=next(a for a in b.data.actions if a.name.startswith('63 ' if self.op=='day' else '95 '))
            rig.animation_data_create().action=act
            s.frame_start=1;s.frame_end=int(act.frame_range[1])
            lights=b.data.objects['HOME  |  Time & lights'];lights['Auto']=self.op=='day';lights.update_tag()
            s.frame_set(1);activate(context,rig)
        elif self.op=='grid':
            guide=b.data.objects[GRID];guide.hide_viewport=not guide.hide_viewport
            if not guide.hide_viewport and context.area and context.area.type=='VIEW_3D':context.space_data.overlay.show_overlays=True
        elif self.op=='cam':fit(s)
        elif self.op=='resize':
            try:resize(s,s['CellsX']+self.x,s['CellsY']+self.y)
            except ValueError as err:self.report({'WARNING'},str(err));return {'CANCELLED'}
        elif self.op=='add':
            c=b.data.collections.get(s.buddy_choice)
            if not c:return {'CANCELLED'}
            v=s.cursor.location.copy()
            v.x=round(v.x/STEP)*STEP;v.y=round(v.y/STEP)*STEP
            activate(context,place(s,c,v))
        elif not ispiece(o):
            self.report({'WARNING'},'Hãy chọn một món trong ROOM | Furniture');return {'CANCELLED'}
        elif self.op=='nudge':
            m=o.matrix_world.copy();m.translation+=Vector((STEP*self.x,STEP*self.y,0));o.matrix_world=m
        elif self.op=='quarter':o.rotation_euler.z+=math.pi/2
        elif self.op=='snap':
            m=o.matrix_world.copy()
            for i in (0,1):m[i][3]=round(m[i][3]/STEP)*STEP
            o.matrix_world=m
        elif self.op=='copy':
            def duplicate(root,parent):
                cp=root.copy();layout(s).objects.link(cp);cp.parent=parent
                for child in list(root.children):
                    if ispiece(child):duplicate(child,cp)
                return cp
            copy=duplicate(o,o.parent);copy.location.x+=STEP;activate(context,copy)
        elif self.op=='detach':
            m=o.matrix_world.copy();o.parent=None;o.matrix_world=m
        elif self.op=='clear':
            for q in [*o.children_recursive,o]:
                if ispiece(q):b.data.objects.remove(q,do_unlink=True)
        return {'FINISHED'}
class BuddyPanel(b.types.Panel):
    bl_label='Buddy  /  Room V7';bl_idname='VIEW3D_PT_buddy_room';bl_category='Buddy';bl_space_type='VIEW_3D';bl_region_type='UI'
    @classmethod
    def poll(cls,ctx):return 'CellsX' in ctx.scene and ctx.mode=='OBJECT'
    def draw(self,ctx):
        s=ctx.scene;ui=self.layout
        def btn(row,label,action,x=0,y=0):
            op=row.operator('buddy.edit_room',text=label);op.op=action;op.x=x;op.y=y
        ui.label(text=f"{s['CellsX']} × {s['CellsY']} ô   /   30 cm")
        row=ui.row(align=True);btn(row,'Lưới','grid');btn(row,'Góc V6','cam')
        row=ui.row(align=True);btn(row,'Một ngày • 63','day');btn(row,'Đứng chờ • 95','idle')
        for axis in [0,1]:
            row=ui.row(align=True)
            for sign in [-4,4]:btn(row,('Rộng ' if not axis else 'Sâu ')+f'{sign:+d}','resize',0 if axis else sign,sign if axis else 0)
        ui.separator();ui.prop(s,'buddy_choice',text='');btn(ui,'Thêm tại con trỏ 3D','add')
        o=ctx.active_object
        if ispiece(o):
            ui.label(text=o.name,icon='OBJECT_DATA')
            row=ui.row(align=True)
            for l,x,y in [('−X',-1,0),('+X',1,0),('−Y',0,-1),('+Y',0,1)]:btn(row,l,'nudge',x,y)
            row=ui.row(align=True);btn(row,'Bám ô','snap');btn(row,'Xoay 90°','quarter')
            row=ui.row(align=True);btn(row,'Nhân bản','copy');btn(row,'Xóa nhóm','clear')
            if o.parent:btn(ui,'Tách khỏi vật đỡ','detach')
        ui.separator();ui.operator('buddy.capture',icon='ASSET_MANAGER');ui.operator('buddy.layout_json',icon='EXPORT')
        ui.operator('buddy.import_layout',icon='IMPORT')
from bpy_extras.io_utils import ImportHelper
from mathutils import Matrix
CLOSET='BUDDY  |  Closet'
KEYS=['Hair','Hat','Glasses','Top','Pants','Shoes']
LABELS=[['Tóc','Hạt dẻ','Búi đôi'],['Nón','Lưỡi trai','Len bông'],['Kính','Tròn nâu','Vuông xanh'],['Áo','Thể thao','Thủy thủ'],['Quần','Shorts','Dài'],['Giày','Sneaker','Bốt']]
SETS=[[1]*6,[2,0,2,2,2,2],[1,2,0,2,1,2],[0]*6]
def apply(vals):
    ctl=b.data.objects.get(CLOSET)
    if ctl:
        for k,v in vals.items():
            if k in KEYS and type(v)==int and 0<=v<=2:ctl[k]=v
        ctl.update_tag()
        b.context.view_layer.update()
class BuddyWear(b.types.Operator):
    bl_idname='buddy.wear';bl_label='Đổi trang phục';bl_options={'REGISTER','UNDO'}
    slot:IntProperty(default=-1)
    option:IntProperty(default=0)
    def execute(self,ctx):
        apply(dict(zip(KEYS,SETS[self.option])) if self.slot==-1 else {KEYS[self.slot]:self.option})
        return {'FINISHED'}
class WardrobePanel(b.types.Panel):
    bl_label='Buddy  /  Tủ đồ';bl_idname='VIEW3D_PT_buddy_wardrobe';bl_category='Buddy';bl_space_type='VIEW_3D';bl_region_type='UI'
    @classmethod
    def poll(cls,ctx):return CLOSET in ctx.scene.objects
    def draw(self,ctx):
        ui=self.layout;ctl=b.data.objects[CLOSET]
        row=ui.row(align=True)
        for i,t in enumerate(['Dạo phố','Đi học','Mùa lạnh','Gốc']):
            row.operator('buddy.wear',text=t).option=i
        for j,(k,(name,a,z)) in enumerate(zip(KEYS,LABELS)):
            ui.label(text=name)
            row=ui.row(align=True)
            for i,text in enumerate(['Tháo',a,z]):
                op=row.operator('buddy.wear',text=text,depress=ctl[k]==i);op.slot=j;op.option=i
        ui.label(text='Chụp chân dung ở scene 02 • Thử đồ')
def load_room(s,d):
    if d.get('schema')!='Buddy.V6.room.1' or d.get('cell_m')!=STEP:raise ValueError('Sai định dạng Room Kit')
    w,h=d['size']
    if any(type(v)!=int or not 24<=v<=64 for v in (w,h)):raise ValueError('Sai kích thước')
    pieces=d['items'];ward=d.get('wardrobe',{})
    if not isinstance(pieces,list) or len(pieces)>120 or not isinstance(ward,dict):raise ValueError('Kiểm tra số món hoặc trang phục')
    catalog={c['code']:c for c in b.data.collections if 'code' in c and 'title' in c}
    ready={};order=[]
    for item in pieces:
        k=item['id'];c=catalog[item['asset']]
        if not isinstance(k,str) or not k or k in ready:raise ValueError('Sai tên món')
        mat=Matrix(item['matrix_world'])
        if len(mat)!=4 or len(mat[0])!=4 or any(not math.isfinite(x) or abs(x)>=30 for r in mat for x in r):raise ValueError('Ma trận không hợp lệ')
        expected=Matrix.Translation(mat.translation)@Matrix.Rotation(mat.to_euler().z,4,'Z')
        if any(abs(mat[i][j]-expected[i][j])>.001 for i in range(4) for j in range(4)):raise ValueError('Chỉ xoay Z, giữ nguyên tỷ lệ')
        ready[k]=(c,item.get('parent'),mat)
    while len(order)<len(ready):
        layer=[k for k,(_,p,_) in ready.items() if k not in order and (not p or p in order)]
        if not layer:raise ValueError('Sai cấu trúc nhóm')
        order.extend(layer)
    resize(s,w,h)
    for o in list(layout(s).objects):
        if ispiece(o):b.data.objects.remove(o,do_unlink=True)
    placed={}
    for k in order:
        c,p,m=ready[k];o=place(s,c,m.translation);o.name=k
        if p:
            o.parent=placed[p]
            o.matrix_basis=ready[p][2].inverted()@m
        else:o.matrix_world=m
        placed[k]=o
    apply(ward);b.context.view_layer.update()
class BuddyImport(b.types.Operator,ImportHelper):
    bl_idname='buddy.import_layout';bl_label='Thay bố trí từ JSON';filename_ext='.json';bl_options={'REGISTER','UNDO'}
    filter_glob:StringProperty(default='*.json',options={'HIDDEN'})
    def execute(self,ctx):
        try:
            with open(self.filepath,encoding='utf-8') as f:load_room(ctx.scene,json.load(f))
        except (OSError,ValueError,KeyError,TypeError,AttributeError,IndexError) as e:
            self.report({'ERROR'},'Không đọc được bố trí. '+str(e));return {'CANCELLED'}
        return {'FINISHED'}

classes=(BuddyWear,WardrobePanel,BuddyImport,BuddyEdit,BuddyCapture,BuddyExport,BuddyPanel)
def register():
    for cls in classes:b.utils.register_class(cls)
    b.types.Scene.buddy_choice=EnumProperty(items=assets,name='Đồ vật')
def unregister():
    del b.types.Scene.buddy_choice
    for cls in reversed(classes):b.utils.unregister_class(cls)
if __name__=='__main__':register()
