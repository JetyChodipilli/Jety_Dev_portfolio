import bpy, math, os, sys
from mathutils import Vector
from math import radians
out=sys.argv[sys.argv.index('--')+1]
os.makedirs(out,exist_ok=True)
def material(name,color,metal=0,rough=.4):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;return m
porcelain=material('Porcelain',(.88,.9,.92),.02,.32)
chalk=material('Warm white',(.96,.96,.95),.01,.42)
steel=material('Brushed titanium',(.46,.51,.56),.82,.28)
graphite=material('Graphite',(.035,.045,.055),.3,.29)
smoke=material('Smoky blue satin',(.36,.47,.55),.55,.24)
deep=material('Shadow graphite',(.018,.024,.035),.28,.35)
floorwhite=material('Studio floor',(.94,.95,.96),0,.58)
floordark=material('Dark studio floor',(.015,.016,.019),.1,.4)
lightblue=material('Signal ice',(.65,.78,.84),.25,.3)
dots=material('Signal muted green',(.26,.52,.47),.3,.31)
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
 sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=72;sc.cycles.use_denoising=False
 sc.render.resolution_x=840;sc.render.resolution_y=595;sc.render.resolution_percentage=100
 sc.render.film_transparent=False;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
 sc.view_settings.view_transform='AgX';sc.view_settings.exposure=.18 if dark else .43
 sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.15,.17,.2,1) if dark else (.8,.82,.85,1);bg.inputs['Strength'].default_value=.27 if dark else .56
 box((0,0,-.13),(200,200,.2),floordark if dark else floorwhite,.0)
 bpy.ops.object.camera_add(location=camera);cam=bpy.context.object;aim(cam,target);cam.data.type='ORTHO';cam.data.ortho_scale=scale;sc.camera=cam
 for loc,power,size,color in [((-4,-5,7),1100 if dark else 800,5,(.91,.96,1)),((5,-2,5),650,3,(1,.96,.9)),((0,5,6),1100 if dark else 800,3.5,(.83,.91,1))]:
  bpy.ops.object.light_add(type='AREA',location=loc);ob=bpy.context.object;ob.data.energy=power;ob.data.shape='DISK';ob.data.size=size;ob.data.color=color;aim(ob,target)
def render(name):
 bpy.context.scene.render.filepath=os.path.join(out,name+'.png');bpy.ops.render.render(write_still=True)
# A distinct signature: small sculpted objects, richer material and purposeful details.
cobalt=material('Muted steel blue',(.12,.25,.38),.37,.28)
frost=material('Frosted ceramic blue',(.55,.68,.76),.10,.35)
signal=material('Ice signal',(.28,.66,.83),.12,.27)
def front_cyl(x,y,z,r,m):
 o=cylinder((x,y,z),r,.05,m);o.rotation_euler=(radians(90),0,0);return o
def plate_y(name,coords,y,m,thickness=.055,b=.018):
 return mesh(name,[(x,y,z) for x,z in coords],[tuple(range(len(coords)))],m,thickness,b)
# 01: a sculptural vertical security vault, unmistakably different from the processor.
clear()
box((0,0,.12),(2.88,1.92,.22),chalk,.14)
box((0,0,.26),(2.30,1.42,.10),steel,.065)
# A vertical enclosure, exposed split front shells, central dark vault face.
box((0,.09,1.22),(1.91,.83,1.82),porcelain,.20)
box((0,-.36,1.24),(1.55,.13,1.53),graphite,.135)
box((0,-.45,1.24),(1.37,.08,1.37),steel,.10)
box((0,-.51,1.24),(1.22,.055,1.21),deep,.075)
# A polished raised shield, front-facing and unmistakable.
coords=[(-.42,1.60),(0,1.76),(.42,1.60),(.42,1.19),(.25,1.00),(0,.87),(-.25,1.00),(-.42,1.19)]
plate_y('Brushed security shield',coords,-.57,steel,.09,.025)
coords2=[(-.34,1.56),(0,1.68),(.34,1.56),(.34,1.22),(.20,1.06),(0,.95),(-.20,1.06),(-.34,1.22)]
plate_y('Shield face',coords2,-.635,cobalt,.045,.019)
# Light-blue embossed checkmark placed in front of the shield, no text.
beam((-.17,-.679,1.30),(-.045,-.679,1.16),.067,lightblue)
beam((-.045,-.679,1.16),(.20,-.679,1.45),.067,lightblue)
# Mechanical side fasteners, frame and validation/status cues.
for x in [-.57,.57]:
 for z in [.68,1.79]:
  front_cyl(x,-.57,z,.038,steel)
for k in range(5):
 box((.962,-.12,.70+k*.19),(.024,.34,.085),steel,.012)
box((0,-.594,.57),(.40,.035,.038),signal,.012)
for x in [-.85,.85]:box((x,-.28,.37),(.22,.16,.09),smoke,.025)
studio((0,0,1.13),4.15,camera=(4.4,-7.7,4.0));render('secure-vault')
# 02: four distinct services around a matchingly detailed gateway.
clear()
box((0,0,.13),(3.72,2.95,.22),porcelain,.13)
box((0,0,.255),(3.50,2.72,.045),chalk,.065)
# central gateway bridge on dark base
box((0,0,.39),(.92,.82,.22),graphite,.08)
box((0,0,.55),(.76,.66,.14),steel,.05)
box((0,0,.70),(.65,.57,.22),cobalt,.085)
# exposed top channels and status signal
for q in [-.18,0,.18]:
 box((q,0,.826),(.075,.32,.025),lightblue,.008)
# four independent and visually distinct service modules
# Database (stacked cylinder)
for j in range(3):
 cylinder((-1.13,.80,.40+j*.16),.365,.13,porcelain)
 cylinder((-1.13,.80,.475+j*.16),.37,.035,steel)
cylinder((-1.13,.80,.805),.28,.05,cobalt)
# Compute/API: slim racks stacked with front edge, white ceramic
for j in range(3):
 box((1.11,.79,.40+j*.145),(.71,.57,.115),porcelain,.044)
 box((1.11,.49,.4+j*.145),(.50,.025,.045),graphite,.01)
 box((1.32,.472,.4+j*.145),(.058,.025,.027),signal,.006)
# Messaging: ribbed module with steel panel
ribbed_module(-1.09,-.78,.54,.74,.64,.47,cobalt)
# AI workflow: rounded hex compute node with tiny connector pads
cylinder((1.13,-.78,.43),.42,.29,porcelain,6)
cylinder((1.13,-.78,.61),.37,.08,steel,6)
cylinder((1.13,-.78,.69),.25,.095,cobalt,6)
for i in range(3):
 x=1.13-.13+i*.13
 box((x,-.78,.745),(.05,.04,.045),lightblue,.012)
for x,y in [(-1.13,.80),(1.11,.79),(-1.09,-.78),(1.13,-.78)]:
 for offset in [-.047,.047]:
  beam((x*.66,y+offset,.32),(x*.45,y+offset,.32),.048,smoke)
  beam((x*.45,y+offset,.32),(x*.45,offset,.32),.048,smoke)
  beam((x*.45,offset,.32),(0,offset,.32),.048,smoke)
 for x2,y2 in [(x*.45,y),(x*.45,0)]:cylinder((x2,y2,.35),.05,.05,signal,32)
studio((0,0,.48),4.9,camera=(5.1,-7.1,6.5));render('system-orbit')
# 03: dark precision circuitry: detailed lifted layers and strong graphic silhouette.
clear()
box((0,0,.16),(2.83,2.20,.28),deep,.13)
box((0,0,.34),(2.63,2.01,.10),steel,.065)
for k in range(11):
 x=-1.08+k*.216
 box((x,0,.49),(.11,1.63,.19),steel,.024)
for k in range(8):
 y=-.83+k*.237
 for sign in [-1,1]:
  beam((sign*1.35,y,.37),(sign*1.52,y,.37),.052,steel)
  cylinder((sign*1.53,y,.40),.033,.047,steel,28)
# Angled planes of floating processor package
box((0,0,.93),(2.30,1.76,.18),graphite,.085)
box((0,0,1.06),(2.13,1.59,.075),steel,.043)
box((0,0,1.18),(1.56,1.11,.15),deep,.065)
for j in range(6):
 for k in range(4):
  x=-.54+j*.216;y=-.38+k*.253
  box((x,y,1.275),(.137,.14,.04),cobalt if (j+k)%3==0 else steel,.019)
# delicate traces joining every microcore; surface dimly catches light
for y in [-.56,.56]:
 beam((-.95,y,1.114),(.95,y,1.114),.026,signal)
for x in [-.99,.99]:
 for z in [.98,1.117]:
  front_cyl(x,-.78,z,.035,steel)
# brushed lid separated by vertical clearance, fine heat exchanger fins
box((0,0,1.66),(1.80,1.36,.17),steel,.07)
box((0,0,1.77),(1.48,1.05,.05),graphite,.045)
for k in range(8):
 box((-.55+k*.157,0,1.813),(.073,.81,.045),steel,.018)
box((0,-.69,1.69),(1.06,.021,.036),signal,.012)
studio((0,0,.95),4.54,True,camera=(5.7,-7.8,5.7));render('precision-engine')
# 04: a crisp correspondence object with contrasting folded wings.
clear()
box((0,0,.13),(2.69,1.75,.23),chalk,.10)
box((0,0,.28),(2.46,1.53,.11),cobalt,.055)
# envelope insert, a white letter on a blue-gray edge.
box((0,.18,.37),(2.21,1.19,.06),porcelain,.03)
for i in range(3):
 box((-.34,.27+i*.11,.411),(.53+i*.18,.026,.012),steel,.006)
# Offset front and side folds give real depth, with contrasting slate seam.
mesh('Envelope left',[(-1.21,-.74,.37),(-1.21,.74,.37),(0,-.04,.56)],[(0,1,2)],chalk,.08,.025)
mesh('Envelope right',[(1.21,.74,.37),(1.21,-.74,.37),(0,-.04,.56)],[(0,1,2)],porcelain,.08,.025)
mesh('Envelope front',[(-1.21,-.74,.43),(1.21,-.74,.43),(0,.16,.61)],[(0,1,2)],frost,.07,.025)
# origami aircraft: each wing separate material so the fold reads on white.
v=[(0,1.38,.03),(-1.05,-.48,-.015),(0,-.27,-.23),(1.05,-.48,-.015),(-.24,-.34,.14),(.24,-.34,.14)]
plane=mesh('Folded arrow wings',v,[(0,1,2),(0,2,3),(0,4,2),(0,2,5)],steel,.048,.014)
plane.data.materials.append(chalk);plane.data.materials.append(cobalt)
for poly in plane.data.polygons:
 poly.material_index=1 if poly.index==0 else (2 if poly.index in [2,3] else 0)
plane.location=(-.02,.08,1.43);plane.rotation_euler=(radians(11),radians(-9),radians(-31))
studio((0,0,.87),4.28,camera=(4.6,-7.5,5.0));render('contact-arrow')
