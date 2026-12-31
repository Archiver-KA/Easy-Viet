import bpy as b, os,sys,math,json,numpy as np
from math import *
from mathutils import Matrix,Vector,Euler
from functools import lru_cache
b.ops.wm.open_mainfile(filepath=os.path.abspath('base/Home_24x24.blend'),use_scripts=False)
O=b.data.objects;S=b.context.scene;rig=O['BUDDY  |  Controls'];body=O['Buddy • Body']
def group(n):
 global G
 G=b.data.collections.new(n);S.collection.children.link(G);return G
def obj(n,d=None):
 o=b.data.objects.new(n,d);G.objects.link(o);return o
def drive(data,path,expr,params,axis=-1):
 fc=data.driver_add(path,axis) if axis>=0 else data.driver_add(path)
 d=fc.driver;d.type='SCRIPTED'
 for v,(o,p) in params.items():
  a=d.variables.new();a.name=v;a.targets[0].id=o;a.targets[0].data_path='["'+p+'"]'
 d.expression=expr;return fc
def rgb(t):
 return tuple(((int(t[i:i+2],16)/255+.055)/1.055)**2.4 for i in [0,2,4])
@lru_cache(None)
def mat(name):
 if type(name)!=str:return name
 m=b.data.materials.new('Home • '+name);m.use_nodes=True;m.diffuse_color=(*rgb(name),1)
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=.58;p.inputs['Specular IOR Level'].default_value=.32
 return m
def luminous(n,col,expr):
 m=mat(col).copy();m.name=n
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(*rgb(col),1)
 D(p.inputs['Emission Strength'],'default_value',expr)
 return m
def mesh(n,loc,V,F,m):
 d=b.data.meshes.new(n);d.from_pydata(V,[],F);d.update();o=obj(n,d);o.location=loc;d.materials.append(mat(m));return o
def bevel(o,r):
 if r:
  a=o.modifiers.new('Soft edges','BEVEL');a.width=r;a.segments=3 if r>.018 else 2;a.harden_normals=True
  a=o.modifiers.new('Normals','WEIGHTED_NORMAL');a.keep_sharp=True
 return o
def box(n,loc,size,m,r=.018,rz=0):
 x,y,z=[v/2 for v in size]
 V=[(i*x,j*y,k*z) for k in [-1,1] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 F=[[0,3,2,1],[4,5,6,7]]+[[i,(i+1)%4,(i+1)%4+4,i+4] for i in range(4)]
 o=mesh(n,loc,V,F,m);o.rotation_euler.z=rz
 return bevel(o,min(r,min(size)*.48))
def tube(n,loc,r,h,m,top=None,edge=.01,N=24):
 if top is None:top=r
 V=[(rad*cos(2*pi*i/N),rad*sin(2*pi*i/N),z) for rad,z in [(r,-h/2),(top,h/2)] for i in range(N)]
 F=[list(reversed(range(N))),list(range(N,2*N))]+[[i,(i+1)%N,(i+1)%N+N,i+N] for i in range(N)]
 o=mesh(n,loc,V,F,m)
 for p in o.data.polygons:
  if p.index>1:p.use_smooth=True
 return bevel(o,min(edge,h*.42))
def rod(n,a,z,r,m):
 a=Vector(a);z=Vector(z);v=z-a;o=tube(n,(a+z)/2,r,v.length,m,edge=min(.005,r*.4),N=12);o.rotation_euler=v.to_track_quat('Z','Y').to_euler();return o
def ball(n,loc,size,m,N=16):
 V=[(size[0]*sin(j*pi/10)*cos(2*pi*i/N),size[1]*sin(j*pi/10)*sin(2*pi*i/N),size[2]*cos(j*pi/10)) for j in range(11) for i in range(N)]
 F=[[j*N+i,(j+1)*N+i,(j+1)*N+(i+1)%N,j*N+(i+1)%N] for j in range(10) for i in range(N)]
 o=mesh(n,loc,V,F,m)
 for p in o.data.polygons:p.use_smooth=True
 return o
def point(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def light(n,t,loc,color,power,size,aim=None):
 d=b.data.lights.new(n,t);o=obj(n,d);o.location=loc;d.color=rgb(color)
 D(d,'energy',power)
 if t=='AREA':d.shape='DISK';d.size=size
 if t=='POINT':d.shadow_soft_size=size
 if aim:point(o,aim)
 return o
def camera(n,pos,aim,sz):
 o=obj(n,b.data.cameras.new(n));o.location=pos;point(o,aim);o.data.type='ORTHO';o.data.ortho_scale=sz;return o
G=group('15   |   Studio • Closet')
ctl=obj('BUDDY  |  Closet');ctl.empty_display_size=.12;ctl.location=(0,0,-.42)
options={'Hair':['Tóc','Hạt dẻ','Búi đôi'],'Hat':['Nón','Lưỡi trai','Len bông'],'Glasses':['Kính','Tròn nâu','Vuông xanh'],'Top':['Áo','Áo thể thao','Áo thủy thủ'],'Pants':['Quần','Shorts chàm','Dài caramel'],'Shoes':['Giày','Sneaker đỏ','Bốt xanh']}
sets=[[1,1,1,1,1,1],[2,0,2,2,2,2],[1,2,0,2,1,2],[0]*6]
for (k,labels),v in zip(options.items(),sets[0]):
 ctl[k]=v;ctl.id_properties_ui(k).update(min=0,max=2,default=v,description='0 Tắt • 1 '+labels[1]+' • 2 '+labels[2])
# Collect geometry by accessory and bind without changing the original pose actions.
parts=[];objects=[];clothes=[]
def mode(k,i,anchor='Head',cap=False):
 global tag
 tag=(k,i,anchor,cap)
def switch(o,t):
 k,i,anchor,cap=t
 o['garment']=k;o['style']=i;o['binding']=anchor;o['hat_off_only']=cap
 for path in ['hide_viewport','hide_render']:
  params={'v':(ctl,k)}
  expr=f'v!={i}'
  if cap:params['h']=(ctl,'Hat');expr+=' or h!=0'
  drive(o,path,expr,params)
def add(o,ang=(0,0,0)):
 if ang:o.rotation_euler=tuple(radians(v) for v in ang)
 objects.append((o,tag));return o
def E(n,p,r,m,ang=(0,0,0),N=20):return add(ball(n,p,r,m,N),ang)
def B(n,p,w,m,r=.018,ang=(0,0,0)):return add(box(n,p,w,m,r),ang)
def path(n,pts,r,m,cyclic=False,M=8):
 pts=[Vector(p) for p in pts];a=[];f=[];L=len(pts)
 for i,p in enumerate(pts):
  t=(pts[(i+1)%L if cyclic else min(i+1,L-1)]-pts[(i-1)%L if cyclic else max(0,i-1)]).normalized()
  u=t.cross(Vector((0,1,0))).normalized()
  if u.length<.1:u=t.cross(Vector((0,0,1))).normalized()
  v=t.cross(u).normalized()
  for j in range(M):a.append(tuple(p+r*(cos(tau*j/M)*u+sin(tau*j/M)*v)))
 for i in range(L if cyclic else L-1):
  for j in range(M):f.append([i*M+j,i*M+(j+1)%M,((i+1)%L)*M+(j+1)%M,((i+1)%L)*M+j])
 if not cyclic:f.extend([list(reversed(range(M))),list(range((L-1)*M,L*M))])
 o=add(mesh(n,(0,0,0),a,f,m))
 for q in o.data.polygons:q.use_smooth=True
 return o
def lathe(n,rings,m,N=40):
 v=[];f=[]
 for z,rx,ry,cy in rings:
  for i in range(N):v.append((rx*sin(i*tau/N),cy-ry*cos(i*tau/N),z))
 for i in range(len(rings)-1):
  for j in range(N):f.append([i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j])
 f.extend([list(reversed(range(N))),list(range((len(rings)-1)*N,len(rings)*N))])
 o=add(mesh(n,(0,0,0),v,f,m))
 for p in o.data.polygons:p.use_smooth=True
 return o
milk='fff1d8';ink='2e2135';mint='21ad99';teal='136271';red='ef5144';honey='ffbb47';jean='36486a'
for i,choc,hi in [(1,'693331','8b4633'),(2,'432442','642e52')]:
 mode('Hair',i,'Head',True)
 E('Hair • cap',(0,.071,1.697),(.556,.529,.324),choc,N=32)
 if i==1:
  E('Flyaway',(-.12,.014,1.99),(.173,.066,.056),hi,(0,30,-8))
  E('Flyaway',(.036,.012,1.994),(.159,.062,.049),choc,(0,-16,5))
 else:
  for s in [-1,1]:
   E('Band',(s*.427,.015,1.872),(.148,.155,.13),red)
   E('Bun',(s*.51,.063,1.954),(.183,.196,.179),choc)
   E('Bun • glint',(s*.507,-.093,2.017),(.072,.016,.022),hi,(0,-20*s,0))
 mode('Hair',i)
 for s in (-1,1):
  E('Tuft',(s*.477,-.173,1.594),(.077,.103,.19),choc,(0,-s*13,0))
  E('Curl',(s*.411,-.288,1.692),(.098,.09,.143),choc,(0,-s*31,0))
 if i==1:
  E('Sweep',(-.135,-.378,1.76),(.352,.139,.115),choc,(7,-14,7))
  E('Sweep',(.266,-.348,1.745),(.199,.109,.108),choc,(-6,21,22))
  E('Fringe',(-.005,-.45,1.731),(.197,.068,.066),hi,(4,-23,4))
 else:
  for s in (-1,1):
   E('Fringe',(s*.205,-.393,1.749),(.228,.117,.107),choc,(3,s*13,s*12))
   E('Fringe',(s*.08,-.46,1.745),(.104,.052,.083),hi,(0,s*11,0))
mode('Hat',1)
lathe('Five panel',[(1.765,.49,.465,.01),(1.808,.519,.496,.005),(1.927,.488,.47,.005),(2.03,.41,.394,.008),(2.104,.282,.279,.011),(2.144,.142,.143,.01),(2.154,.035,.035,.01)],mint)
E('Peak',(0,-.412,1.86),(.483,.321,.039),teal,(6,0,0),32)
E('Button',(0,.01,2.16),(.056,.056,.035),honey)
E('Badge',(0,-.457,1.955),(.098,.024,.093),milk,(-20,0,0))
for s in (-1,1):
 E('Dot',(s*.035,-.48,1.959),(.012,.009,.016),teal)
 t=[(rx*s*.58,-ry*.805+.006,z) for z,rx,ry in [(1.81,.52,.50),(1.928,.49,.47),(2.03,.41,.395),(2.105,.28,.279),(2.143,.141,.144),(2.155,.04,.04)]]
 path('Seam',t,.0065,teal)
mode('Hat',2)
lathe('Knit',[(1.791,.49,.49,.01),(1.839,.529,.51,.01),(1.982,.50,.479,.01),(2.106,.389,.377,.01),(2.197,.224,.222,.01),(2.219,.059,.059,.01)],'ec7039')
lathe('Turn up',[(1.785,.461,.456,0),(1.79,.535,.517,0),(1.828,.56,.536,0),(1.938,.555,.533,0),(1.969,.514,.50,0),(1.969,.472,.47,0)],'ffb442')
for i in range(42):
 a=tau*i/42;E('Rib',(.552*sin(a),-.531*cos(a),1.884),(.015,.015,.062),'ffca60',N=8)
E('Pom',(0,0,2.285),(.119,.116,.113),milk)
B('Label',(.129,-.522,1.877),(.112,.026,.096),milk,.012,(0,0,14))
for i,col in [(1,'372538'),(2,'0e526f')]:
 mode('Glasses',i)
 for s in (-1,1):
  pts=[]
  for j in range(48):
   def rd(v):return copysign(abs(v)**(1 if i==1 else .68),v)
   x=.247*s+(.164 if i==1 else .175)*rd(cos(tau*j/48));z=1.536+(.155 if i==1 else .128)*rd(sin(tau*j/48))
   pts.append((x,-.571+.71*x*x,z))
  path('Rim',pts,.016 if i==1 else .023,col,True,10)
  path('Temple',[(s*.409,-.445,1.568),(s*.50,-.33,1.56),(s*.547,-.065,1.541),(s*.545,.057,1.497)],.014,col)
  E('Rivet',(s*.423,-.445,1.568),(.022,.017,.02),honey)
 path('Bridge',[(x,-.566,1.553+.018*cos(x*16)) for x in np.linspace(-.092,.092,9)],.014,col)
for side,s in [('Foot.L',1),('Foot.R',-1)]:
 for i,c in [(1,red),(2,'176b79')]:
  mode('Shoes',i,side)
  x=s*.15
  B('Sole',(x,-.042,.021),(.252,.37,.057),milk if i==1 else 'd57a41',.027)
  B('Upper',(x,-.038,.082),(.263,.365,.126),c,.058)
  if i==1:
   E('Toe',(x,-.158,.071),(.122,.085,.058),milk)
   for yy in [-.137,-.098]:B('Lace',(x,yy,.142),(.148,.017,.019),milk,.008)
   B('Heel',(x,.118,.098),(.126,.036,.069),jean)
  else:
   B('Boot shaft',(x,.005,.15),(.268,.298,.165),c,.05)
   B('Rib cuff',(x,.005,.215),(.285,.321,.05),honey,.021)
   B('Tab',(x,.132,.219),(.081,.045,.096),milk,.017)
def cloth(k,i,off,mats,select):
 # Assign labels in the control cage. Clip after deformation and subdivision.
 o=body.copy();o.data=body.data.copy();o.shape_key_clear();o.name=k+' • '+options[k][i];G.objects.link(o)
 for m in mats:o.data.materials.append(mat(m))
 for p in o.data.polygons:
  x,y,z=p.center;p.material_index=select(abs(x),y,z)
 gn=b.data.node_groups.new(o.name,'GeometryNodeTree')
 gn.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 gn.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 nd=gn.nodes.new;connect=gn.links.new
 a=nd('NodeGroupInput');z=nd('NodeGroupOutput')
 normal=nd('GeometryNodeInputNormal');mul=nd('ShaderNodeVectorMath');mul.operation='SCALE';mul.inputs['Scale'].default_value=off
 connect(normal.outputs[0],mul.inputs[0])
 move=nd('GeometryNodeSetPosition');connect(mul.outputs[0],move.inputs['Offset']);connect(a.outputs[0],move.inputs['Geometry'])
 index=nd('GeometryNodeInputMaterialIndex');compare=nd('ShaderNodeMath');compare.operation='LESS_THAN';compare.inputs[1].default_value=.5;connect(index.outputs[0],compare.inputs[0])
 delete=nd('GeometryNodeDeleteGeometry');delete.domain='FACE';delete.mode='ALL'
 connect(move.outputs[0],delete.inputs[0]);connect(compare.outputs[0],delete.inputs['Selection']);connect(delete.outputs[0],z.inputs[0])
 for j,n in enumerate((normal,mul,a,move,index,compare,delete,z)):n.location=((j%4)*205,-245*(j//4))
 mod=o.modifiers.new('Tailor','NODES');mod.node_group=gn
 sol=o.modifiers.new('Hem','SOLIDIFY');sol.offset=-1;sol.thickness=.012
 bevel(o,.004)
 clothes.append((o,k,i,off))
def top(i,x,y,z):
 if z<.46 or z>.973 or x>(.48 if i==1 else .389):return 0
 if x>.28:
  return 2 if x>(.437 if i==1 else .326) else 1
 if z>.939 or z<.545:return 2
 if i==2 and .7<z<.805:return 3
 if i==1 and y<-.12 and .69<z<.81 and x<.131:return 3
 return 1
cloth('Top',1,.033,['f68c39','ffcf6d',milk],lambda x,y,z:top(1,x,y,z))
cloth('Top',2,.033,['237b99',ink,milk],lambda x,y,z:top(2,x,y,z))
for i in [1,2]:
 def pants(x,y,z):
  if z>.56 or z<(.24 if i==1 else .088):return 0
  return 2 if z<(.288 if i==1 else .136) or z>.451 else 1
 cloth('Pants',i,.018,[jean,'233451'] if i==1 else ['ac5b3e','783744'],pants)
S.frame_set(28);b.context.view_layer.update()
print('wardrobe',len(objects),len(clothes),flush=True)
