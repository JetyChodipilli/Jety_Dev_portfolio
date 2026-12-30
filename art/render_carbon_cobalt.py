import bpy, math, os, sys
from mathutils import Vector
from math import radians
out=sys.argv[sys.argv.index('--')+1]
os.makedirs(out,exist_ok=True)
def material(name,color,metal=0,rough=.4):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;return m
porcelain=material('Porcelain',(.25,.30,.35),.68,.30)
chalk=material('Warm white',(.045,.065,.09),.42,.30)
steel=material('Brushed titanium',(.40,.48,.58),.74,.25)
graphite=material('Graphite',(.016,.023,.035),.45,.31)
smoke=material('Smoky blue satin',(.07,.20,.37),.46,.27)
deep=material('Shadow graphite',(.018,.024,.035),.28,.35)
floorwhite=material('Studio floor',(.94,.95,.96),0,.58)
floordark=material('Dark studio floor',(.015,.016,.019),.1,.4)
lightblue=material('Signal ice',(.24,.62,1.0),.13,.23)
dots=material('Signal muted green',(.03,.62,.45),.20,.26)
def clear():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def apply(o,m):o.data.materials.append(m);return o
def bevel(o,w=.04,s=4):
 b=o.modifiers.new('Precision edge','BEVEL');b.width=w;b.segments=s
 o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
def box(loc,dims,m=porcelain,w=.04):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.dimensions=dims
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);apply(o,m);return bevel(o,w)
def cylinder(loc,r,h,m,verts=48):
 bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=h,location=loc);o=bpy.context.object;apply(o,m);bevel(o,.018,3);bpy.ops.object.shade_smooth();return o
def beam(a,b,width,m):
 a=Vector(a);b=Vector(b);d=b-a;o=box(tuple((a+b)/2),(width,width,d.length),m,width*.24);o.rotation_euler=d.to_track_quat('Z','Y').to_euler();return o
def mesh(name,verts,faces,m,thick=0,bevel_size=.015):
 data=bpy.data.meshes.new(name);data.from_pydata(verts,[],faces);data.update();o=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(o);apply(o,m)
 if thick:
  so=o.modifiers.new('Physical sheet thickness','SOLIDIFY');so.thickness=thick
 if bevel_size:bevel(o,bevel_size,3)
 return o
def ribbed_module(x,y,z,w,l,h,core=porcelain):
 box((x,y,z),(w,l,h),core,.08)
 box((x,y,z+h/2+.025),(w*.76,l*.76,.045),steel,.022)
 for i in range(4):
  box((x-w*.32+i*w*.16,y-l/2-.006,z),(w*.08,.019,h*.52),graphite,.01)
 box((x+w*.33,y-l/2-.021,z+h*.18),(.06,.027,.06),dots,.009)
def aim(obj,point):obj.rotation_euler=(Vector(point)-obj.location).to_track_quat('-Z','Y').to_euler()
def studio(target,scale,dark=False,camera=(5,-7.4,5.4)):
 sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=64;sc.cycles.use_denoising=False
 sc.render.resolution_x=840;sc.render.resolution_y=595;sc.render.resolution_percentage=100
 sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
 sc.view_settings.view_transform='AgX';sc.view_settings.exposure=.02
 sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.50,.59,.72,1);bg.inputs['Strength'].default_value=.37
 # Transparent canvas: no plane, no baked rectangular background.
 bpy.ops.object.camera_add(location=camera);cam=bpy.context.object;aim(cam,target);cam.data.type='ORTHO';cam.data.ortho_scale=scale;sc.camera=cam
 for loc,power,size,color in [((-4,-5,7),1400,5,(.91,.96,1)),((5,-2,5),850,3,(1,.95,.85)),((0,5,6),1400,3.5,(.83,.91,1))]:
  bpy.ops.object.light_add(type='AREA',location=loc);ob=bpy.context.object;ob.data.energy=power;ob.data.shape='DISK';ob.data.size=size;ob.data.color=color;aim(ob,target)
def render(name):
 bpy.context.scene.render.filepath=os.path.join(out,name+'.png');bpy.ops.render.render(write_still=True)
# Carbon, brushed gunmetal and controlled blue signal lighting, with no floor.
carbon=material('Carbon black',(.025,.034,.047),.48,.32)
blue=material('Anodized navy',(.025,.12,.27),.58,.29)
bright=material('Signal cobalt',(.018,.34,.94),.22,.25)
silver=material('Machined silver',(.52,.59,.68),.74,.24)
ceramic=material('Ceramic insulator',(.53,.61,.68),.04,.33)
def emissive(name,c,strength):
 m=material(name,c,.1,.25);p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=strength;return m
led=emissive('Cobalt signal light',(.018,.28,1),1.25)
aqua=emissive('Cyan signal light',(.02,.54,.95),.8)
green=emissive('Verified signal',(.01,.7,.28),.9)
def face(name,coords,y,m,thick=.04,w=.012):
 return mesh(name,[(x,y,z) for x,z in coords],[tuple(range(len(coords)))],m,thick,w)
def front_pin(x,y,z,r,m):
 o=cylinder((x,y,z),r,.04,m,32);o.rotation_euler=(radians(90),0,0);return o
def add_pins(x0,y0,z,dx,dy,n,step,m):
 for k in range(n): box((x0+k*dx,y0+k*dy,z),(.07,.13,.05),m,.012)
def core(x,y,z,w,d,h):
 box((x,y,z),(w,d,h),carbon,.05);box((x,y,z+h/2+.026),(w*.82,d*.82,.05),blue,.035)
 for i in range(4):
  box((x-w*.29+i*w*.19,y,z+h/2+.065),(w*.065,d*.55,.026),silver,.007)
# 01. Access control: protected circuit with inset shield suspended above a bus.
clear()
box((0,0,.13),(2.95,2.38,.23),carbon,.10)
box((0,0,.285),(2.77,2.19,.08),blue,.04)
for side in [-1,1]:
 for i in range(7):
  x=-.99+i*.33
  beam((x,side*.89,.344),(x,side*.67,.344),.033,aqua if i%3==0 else silver)
  box((x,side*.99,.343),(.12,.114,.036),silver,.009)
for side in [-1,1]:
 for i in range(4):
  y=-.60+i*.40
  box((side*1.23,y,.35),(.16,.12,.07),graphite,.015)
  beam((side*1.12,y,.35),(side*.86,y,.35),.036,bright)
# perpendicular nested gate above the motherboard
box((0,.10,1.12),(1.77,.80,1.56),carbon,.11)
box((0,-.33,1.12),(1.62,.12,1.40),silver,.078)
box((0,-.41,1.12),(1.43,.10,1.21),blue,.07)
for x in [-.61,.61]:
 for z in [.61,1.63]:front_pin(x,-.48,z,.036,silver)
pts=[(-.42,1.36),(0,1.60),(.42,1.36),(.42,1.00),(.27,.80),(0,.65),(-.27,.80),(-.42,1.00)]
face('Raised shield',pts,-.50,silver,.13,.028)
pts2=[(-.34,1.33),(0,1.49),(.34,1.33),(.34,1.01),(.21,.84),(0,.73),(-.21,.84),(-.34,1.01)]
face('Dark shield',pts2,-.584,carbon,.055,.021)
beam((-.18,-.635,1.08),(-.04,-.635,.93),.07,green);beam((-.04,-.635,.93),(.23,-.635,1.24),.07,green)
for k in range(5):box((.90,.16,.61+k*.22),(.031,.39,.09),silver,.016)
for x in [-.75,.75]:
 box((x,.1,.39),(.30,.40,.12),silver,.03)
studio((0,0,.99),4.65,camera=(4.7,-8,5.7));render('secure-kernel')
# 02. Distributed services, separated physical modules joined by cyan signal conduits.
clear()
# bridge hub on central square
core(0,0,.40,1.02,.88,.34)
box((0,0,.15),(1.21,1.05,.18),silver,.065)
box((0,0,.62),(.58,.51,.08),blue,.04)
for k in range(3):box((-.18+k*.18,-.17,.68),(.07,.19,.022),led,.008)
nodes=[(-1.40,.94),(1.40,.94),(-1.40,-.94),(1.40,-.94)]
for x,y in nodes:
 box((x,y,.13),(.98,.92,.20),carbon,.06)
 for offset in [-.065,.065]:
  beam((0,offset,.22),(x*.48,offset,.22),.053,silver)
  beam((x*.48,offset,.22),(x*.48,y+offset,.22),.053,bright)
  beam((x*.48,y+offset,.22),(x,y+offset,.22),.053,aqua)
 for yy in [0,y]:cylinder((x*.48,yy,.26),.075,.071,blue,32);cylinder((x*.48,yy,.305),.037,.027,led,24)
# Database cylinder
for j in range(3):
 cylinder((-1.4,.94,.33+j*.21),.39,.19,blue)
 cylinder((-1.4,.94,.44+j*.21),.392,.038,silver)
cylinder((-1.4,.94,.90),.31,.06,carbon)
# server racks
for j in range(3):
 box((1.4,.94,.35+j*.19),(.78,.73,.15),carbon,.035)
 box((1.4,.56,.35+j*.19),(.65,.035,.08),silver,.012)
 box((1.65,.532,.35+j*.19),(.067,.033,.042),green,.01)
 for q in range(3):box((1.18+q*.13,.53,.35+j*.19),(.065,.027,.042),graphite,.004)
# Kafka ring nodes
for j in range(3):
 x=-1.67+j*.27;cylinder((x,-.94,.45),.105,.43,silver,36);cylinder((x,-.94,.69),.105,.045,led,36)
 if j<2:beam((x,-.94,.53),(x+.27,-.94,.53),.065,blue)
# AI chip package
core(1.4,-.94,.43,.71,.65,.36)
for x in [-.27,.27]:
 for q in range(4):box((1.4+x,-1.15+.14*q,.55),(.12,.06,.075),silver,.009)
for j in range(3):
 for k in range(3):
  cylinder((1.4-.17+j*.17,-.94-.17+k*.17,.68),.032,.025,aqua if (j+k)%2==0 else silver,20)
studio((0,0,.51),5.65,camera=(5.6,-8,7.2));render('distributed-fabric')
# 03. Exploded compute engine: dark graphite, steel and visibly luminous traces.
clear()
box((0,0,.14),(2.95,2.43,.25),carbon,.14)
box((0,0,.295),(2.72,2.22,.075),blue,.035)
for q in range(8):
 x=-1.03+q*.29
 for y in [-1.14,1.14]:box((x,y,.36),(.12,.29,.074),silver,.016)
for q in range(6):
 y=-.92+q*.36
 for x in [-1.40,1.40]:box((x,y,.36),(.29,.11,.074),silver,.016)
for q in range(7):
 x=-.98+q*.33
 beam((x,-.75,.35),(x,-.38,.35),.038,aqua);beam((x,.75,.35),(x,.38,.35),.038,aqua)
# floating layers reminiscent of an actual substrate/compute die
box((0,0,.84),(2.29,1.75,.19),carbon,.074)
box((0,0,.957),(2.08,1.55,.045),blue,.028)
for j in range(5):
 for k in range(4):box((-.67+j*.335,-.47+k*.313,1.011),(.207,.18,.073),silver if (j+k)%3 else bright,.023)
for side in [-1,1]:beam((-.88,side*.65,1.014),(.88,side*.65,1.014),.041,led)
# top heat sink and central processor
box((0,0,1.57),(1.89,1.42,.20),silver,.065)
box((0,0,1.70),(1.62,1.18,.075),carbon,.045)
for q in range(8):box((-.66+q*.188,0,1.79),(.086,.96,.16),silver,.023)
for x in [-.71,.71]:box((x,-.58,1.70),(.10,.09,.05),led,.01)
studio((0,0,.93),5.15,True,camera=(5.6,-8,6.5));render('precision-compute')
# 04. Technical toolkit: terminal monitor with code lines, paired with server block,
# database cylinder and a compact code symbol, no people/profile card visual.
clear()
box((0,0,.13),(3.45,2.46,.22),carbon,.10)
box((0,0,.27),(3.24,2.24,.075),blue,.04)
for i in range(6):
 beam((-1.34+i*.53,-.93,.32),(-1.34+i*.53,-.63,.32),.034,aqua)
# screen upright centred with code/terminal detail
box((-.36,.39,1.18),(2.13,.38,1.48),silver,.12)
box((-.36,.17,1.18),(1.98,.12,1.34),carbon,.079)
box((-.36,.087,1.18),(1.76,.045,1.12),blue,.05)
# header, window controls, code lines
for i,col in enumerate([bright,green,silver]):front_pin(-1.09+i*.13,.044,1.61,.035,col)
beam((-1.11,.043,1.51),(.42,.043,1.51),.023,silver)
for i,(x,z,l,m) in enumerate([(-1.04,1.37,.56,aqua),(-.94,1.23,.95,silver),(-.75,1.09,.63,aqua),(-.75,.95,.84,silver),(-1.04,.81,.35,green)]):
 box((x+l/2,.036,z),(l,.035,.048),m,.012)
# physical mounts
for x in [-1.05,.31]:box((x,.34,.42),(.22,.50,.25),silver,.04)
# DB alongside monitor
for i in range(3):
 cylinder((1.17,.49,.40+i*.19),.35,.16,blue)
 cylinder((1.17,.49,.49+i*.19),.36,.035,silver)
cylinder((1.17,.49,1.00),.28,.04,carbon)
# front compute module and mini keyboard of etched keys
core(.84,-.63,.46,.76,.64,.28)
box((-.40,-.62,.37),(1.63,.56,.09),carbon,.045)
for i in range(7):
 for j in range(2):box((-1.04+i*.20,-.74+j*.22,.432),(.145,.14,.047),silver if j==0 else blue,.012)
studio((0,0,.91),5.0,camera=(5.2,-8,5.9));render('developer-workbench')
# 05. Contact: physical terminal/message module with angular marked transmission arrow.
clear()
box((0,0,.14),(2.78,1.94,.24),carbon,.12)
box((0,0,.29),(2.55,1.74,.09),blue,.06)
box((0,-.06,.40),(2.22,1.36,.13),silver,.07)
box((0,-.06,.486),(2.04,1.20,.042),carbon,.044)
# raised chat envelope, dark surface and vivid seam
verts=[(-1,-.65,.52),(1,-.65,.52),(1,.53,.52),(-1,.53,.52)]
mesh('Message housing',verts,[(0,1,2,3)],blue,.06,.024)
for a,b in [((-1,-.65,.565),(0,.02,.565)),((1,-.65,.565),(0,.02,.565)),((-1,.53,.565),(0,.02,.565)),((1,.53,.565),(0,.02,.565))]:beam(a,b,.035,silver)
for x in [-1.12,1.12]:cylinder((x,-.77,.39),.06,.045,led,32)
# sharply folded origami plane above it, blue/silver contrast.
v=[(0,1.38,.03),(-1.05,-.48,-.015),(0,-.27,-.23),(1.05,-.48,-.015),(-.24,-.34,.14),(.24,-.34,.14)]
plane=mesh('Transmission arrow',v,[(0,1,2),(0,2,3),(0,4,2),(0,2,5)],silver,.065,.017)
plane.data.materials.append(bright);plane.data.materials.append(blue)
for p in plane.data.polygons:p.material_index=1 if p.index==0 else (2 if p.index in [2,3] else 0)
plane.location=(-.02,.08,1.28);plane.rotation_euler=(radians(11),radians(-9),radians(-31))
studio((0,0,.90),4.6,camera=(4.6,-8.2,5.8));render('signal-contact')
