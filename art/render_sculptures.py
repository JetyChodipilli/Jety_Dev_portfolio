import bpy, math, os, sys
from mathutils import Vector
from math import sin,cos,pi
dest=sys.argv[sys.argv.index('--')+1]
os.makedirs(dest,exist_ok=True)
def clear():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mat(name,color,metal=0,rough=.45):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;return m
white=mat('Alabaster',(.8,.8,.8),.04,.38);shade=mat('Ivory white',(.94,.94,.94),.01,.47);silver=mat('Brushed silver',(.41,.43,.46),.82,.26)
def material(o,m):
 o.data.materials.append(m);return o
def cube(loc,scale,m,bevel=.05):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.dimensions=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);material(o,m)
 b=o.modifiers.new('soft edges','BEVEL');b.width=bevel;b.segments=3;o.modifiers.new('normals','WEIGHTED_NORMAL');return o
def sphere(loc,scale,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=loc);o=bpy.context.object;o.scale=scale;material(o,m);bpy.ops.object.shade_smooth();return o
def cylinder(loc,r,h,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=72,radius=r,depth=h,location=loc);o=bpy.context.object;material(o,m);b=o.modifiers.new('edge','BEVEL');b.width=.025;b.segments=3;o.modifiers.new('norm','WEIGHTED_NORMAL');return o
def torus(loc,major,minor,rot,m):
 bpy.ops.mesh.primitive_torus_add(major_segments=72,minor_segments=16,location=loc,major_radius=major,minor_radius=minor,rotation=rot);o=bpy.context.object;material(o,m);bpy.ops.object.shade_smooth();return o
def mesh(name,verts,faces,m):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);material(o,m);return o
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def studio(target,scale,black=False):
 scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=40;scene.cycles.use_denoising=False
 scene.render.resolution_x=650;scene.render.resolution_y=570;scene.render.resolution_percentage=100;scene.render.film_transparent=True;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.world.color=(.8,.8,.8)
 scene.view_settings.view_transform='AgX'
 bpy.ops.object.camera_add(location=(5,-8,4.8));cam=bpy.context.object;aim(cam,target);cam.data.type='ORTHO';cam.data.ortho_scale=scale;scene.camera=cam
 for loc,pow,size in [((-4,-5,6),600,5),((4,-1,4),350,4),((0,4,6),450,4)]:
  bpy.ops.object.light_add(type='AREA',location=loc);light=bpy.context.object;light.data.energy=pow;light.data.shape='DISK';light.data.size=size;aim(light,target)
def render(name):bpy.context.scene.render.filepath=os.path.join(dest,name+'.png');bpy.ops.render.render(write_still=True)
# Crystal: original mixed-cut geometry over a plinth.
clear();cube((0,0,.28),(1.48,1.48,.56),shade,.04)
verts=[(0,0,.79)]
for j,(r,z,rot) in enumerate([(1.04,1.69,0),(.77,2.02,pi/8),(.55,2.16,0)]):
 for k in range(8):a=k*pi/4+rot;verts.append((r*cos(a),r*sin(a),z))
faces=[]
for k in range(8):faces.append((0,1+k,1+(k+1)%8))
for base,nextbase in [(1,9),(9,17)]:
 for k in range(8):
  a=base+k;b=base+(k+1)%8;c=nextbase+k;d=nextbase+(k+1)%8
  faces.extend([(a,b,c),(b,d,c)])
faces.append(tuple(range(17,25)));mesh('Crystal',verts,faces,white);studio((0,0,1.1),3.4);render('crystal')
# A circular open arcade sculpture: ring floors and radial rounded arches.
clear();cylinder((0,0,.11),1.45,.22,shade)
for i in range(3):
 z=.25+i*.53
 torus((0,0,z),1.3,.06,(0,0,0),white)
 torus((0,0,z+.46),1.3,.055,(0,0,0),shade)
 for k in range(16):
  a=k*2*pi/16;x=1.28*cos(a);y=1.28*sin(a)
  o=cube((x,y,z+.20),(.145,.145,.40),white,.013);o.rotation_euler[2]=a
  # top curved bridge made of curved ring segment with careful tangent projection
  b=a+pi/16
  o=cube((1.30*cos(b),1.30*sin(b),z+.44),(.29,.115,.095),white,.02);o.rotation_euler[2]=b+pi/2
cylinder((0,0,.16),1.23,.12,shade);studio((0,0,.88),4);render('arcade')
# Technical gateway: three simple sculptural device slabs and spherical nodes.
clear();cube((0,0,.11),(2.55,1.25,.22),shade,.08)
for i,(x,h,ang) in enumerate([(-.78,1.09,-.14),(0,1.48,0),(.78,1.02,.14)]):
 o=cube((x,0,h/2+.18),(.64,.20,h),white,.08);o.rotation_euler[2]=ang
 sphere((x,-.14,h*.68+.25),(.12,.045,.12),shade)
 for k in range(3):
  cube((x,-.116,.36+k*.15),(.34,.025,.036),shade,.012)
studio((0,0,.9),3.6);render('gateway')
# Metallic interlocking torus for the dark results panel.
clear();torus((-.44,0,.90),.76,.16,(pi/2,.08,.65),silver);torus((.37,0,.9),.76,.16,(pi/2,.3,-.65),silver);sphere((.0,0,.9),(.19,.19,.19),white);studio((0,0,.9),3.6,True);render('links')
