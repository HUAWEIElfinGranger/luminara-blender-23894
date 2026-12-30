import bpy as b,sys,os,math,random,json,time
from pathlib import Path
from mathutils import Vector,Matrix
from math import sin,cos,pi,radians
b.ops.wm.read_factory_settings(use_empty=True)
D=Path(__file__).resolve().parent
s=b.context.scene
b.context.preferences.filepaths.save_version=0
s.render.engine='CYCLES';s.cycles.samples=48;s.cycles.max_bounces=5;s.cycles.use_denoising=True
s.render.resolution_x=1600;s.render.resolution_y=1200;s.render.resolution_percentage=100;s.render.fps=24
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.filepath='//frames/'
s.render.use_stamp=False
for prop in s.render.bl_rna.properties:
 if prop.identifier.startswith('use_stamp_') and prop.type=='BOOLEAN':setattr(s.render,prop.identifier,False)
s.world=b.data.worlds.new('Soft box');s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.26,.37,.5,1)
s.world.node_tree.nodes.get('Background').inputs[1].default_value=.4
s.view_settings.look='AgX - Medium High Contrast'
def mat(name,col,metal=0,rough=.38,glow=0,coat=.15):
 m=b.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF')
 for a,v in [('Base Color',(*col,1)),('Metallic',metal),('Roughness',rough),('Coat Weight',coat),('Emission Color',(*col,1)),('Emission Strength',glow)]:p.inputs[a].default_value=v
 return m
def group(n):
 global G
 G=b.data.collections.new(n);s.collection.children.link(G)
def setup(o,name,m,smooth=True):
 if o.name not in G.objects:
  for c in list(o.users_collection):c.objects.unlink(o)
  G.objects.link(o)
 o.name=name;o.data.name=o.name
 if m:o.data.materials.append(m)
 if smooth and o.type=='MESH':
  for p in o.data.polygons:p.use_smooth=True
 return o
def bevel(o,r=.02):
 if r:
  m=o.modifiers.new('Edge • round','BEVEL');m.width=r;m.segments=4;m.harden_normals=True
  o.modifiers.new('Edge • shade','WEIGHTED_NORMAL')
 return o
def box(n,p,sz,m,bev=.02,rot=(0,0,0)):
 b.ops.mesh.primitive_cube_add(size=1,location=p)
 o=b.context.object;o.data.transform(Matrix.Diagonal((*sz,1)));o.rotation_euler=rot
 return bevel(setup(o,n,m,False),bev)
def ball(n,p,sz,m,rot=(0,0,0)):
 b.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=28,location=p)
 o=b.context.object;o.scale=sz;o.rotation_euler=rot
 return setup(o,n,m)
def cyl(n,p,r,h,m,rot=(0,0,0),bev=.018):
 b.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=h,location=p,rotation=rot)
 return bevel(setup(b.context.object,n,m),bev)
def ring(n,p,r,w,m,rot=(0,0,0)):
 b.ops.mesh.primitive_torus_add(major_segments=72,minor_segments=16,major_radius=r,minor_radius=w,location=p,rotation=rot)
 return setup(b.context.object,n,m)
def rod(n,a,z,r,m):
 a=Vector(a);z=Vector(z)
 return cyl(n,(a+z)/2,r,(z-a).length,m,(z-a).to_track_quat('Z','Y').to_euler(),r*.15)
def light(n,p,watts,size,col,aim):
 data=b.data.lights.new(n,'AREA');data.energy=watts;data.size=size;data.color=col;data.shape='DISK'
 o=b.data.objects.new(n,data);G.objects.link(o);o.location=p;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler()
def camera(p,point,wide):
 data=b.data.cameras.new('Portrait');o=b.data.objects.new('Portrait',data);G.objects.link(o);o.location=p
 data.lens=36*(Vector(point)-o.location).length/wide
 data.clip_end=400
 o.rotation_euler=(Vector(point)-o.location).to_track_quat('-Z','Y').to_euler();s.camera=o
def finish(path,select):
 s.frame_set(1);b.ops.object.select_all(action='DESELECT');select.select_set(True);b.context.view_layer.objects.active=select
 for screen in b.data.screens:
  for a in screen.areas:
   for sp in a.spaces:
    if sp.type=='FILE_BROWSER' and sp.params:sp.params.directory=b'//'
    if sp.type=='VIEW_3D':
     sp.overlay.show_overlays=False;sp.region_3d.view_perspective='CAMERA';sp.shading.color_type='MATERIAL';sp.region_3d.view_camera_zoom=10
     sp.shading.light='STUDIO';sp.shading.show_cavity=True
 assert not b.utils.blend_paths(absolute=True,packed=False), b.utils.blend_paths(absolute=True,packed=False)
 b.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
 print('SAVED',len(b.data.objects),len(b.data.materials),len(b.data.actions))
