import bpy as b,math,sys,json,hashlib,collections
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:]if '--' in sys.argv else []
step=int(args[0])if args else 4
if step not in (1,2,4):raise ValueError('Use substeps 1, 2 or 4')
s=b.context.scene;rig=s.objects['Luminara'];s.frame_set(1)
deps=b.context.evaluated_depsgraph_get()
objs=sorted([o for o in s.objects if o.type in ['MESH','CURVE'] and o.parent==rig],key=lambda o:o.name)
assert len(objs)>395
bones=sorted(set(o.parent_bone for o in objs))
assert len(bones)==38
ix=np.array([bones.index(o.parent_bone)for o in objs])
def poses():
 return np.array([list(map(tuple,rig.pose.bones[n].matrix))for n in bones])
def wm():return np.array([list(map(tuple,o.matrix_world)) for o in objs])
def geo(o):
 x=o.evaluated_get(deps);me=x.to_mesh()
 a=np.empty(len(me.vertices)*3,dtype='f');me.vertices.foreach_get('co',a)
 fs=[tuple(p.vertices)for p in me.polygons]
 x.to_mesh_clear();return a.reshape(-1,3),fs
geos=[geo(o)for o in objs];numverts=sum(len(v)for v,p in geos)
geohash=hashlib.sha256()
for v,p in geos:
 geohash.update(v.tobytes());geohash.update(str(p).encode())
surface=geohash.hexdigest()
def signature():
 data=[]
 for o in objs:
  ev=o.evaluated_get(deps)
  assert not(o.hide_render or o.hide_viewport or o.hide_get())and o.visible_get()and ev.visible_camera and not ev.hide_render
  assert o.parent==rig and o.parent_type=='BONE'and o.parent_bone.startswith('D.')
  mesh=ev.data
  ident=(len(mesh.vertices),len(mesh.edges),len(mesh.polygons)) if ev.type=='MESH'else (len(mesh.splines),sum(len(q.points)for q in mesh.splines),mesh.bevel_depth)
  data.append((ev.name,ev.type,ev.parent_bone,ident,[m.name for m in mesh.materials],[[m.type,m.show_viewport,m.show_render]for m in ev.modifiers]))
 assert not any(m.animation_data or m.node_tree.animation_data for m in b.data.materials)
 data+=[(m.name,tuple(m.diffuse_color))for m in b.data.materials]
 return hashlib.sha256((surface+str(data)).encode()).hexdigest()
sig=signature()
def connects(o,u):
 a=o.parent_bone;b=u.parent_bone
 if a.startswith('D.Ray') and b.startswith('D.Ray')and a[:-1]==b[:-1]and int(a[-1])+1==int(b[-1]):
  return o.name.startswith('Axle')and u.name.startswith(('Joint ','Hinge binding'))
 if a=='D.Drift':
  if b.startswith('D.Vane'):return u.name.startswith(('Pivot','Gimbal shaft','Blade','Ribbon')) and o.name.startswith(('Breakwater','Vault','Amber','Waist'))
  if b.startswith('D.Ray')and b.endswith('_0'):return u.name.startswith(('Axle','Joint','Hinge binding'))and o.name.startswith(('Vault','Escapement','Gasket'))
  if b=='D.Crown':return u.name.startswith('Pin') and o.name.startswith('Crown collar')
  if b.startswith('D.Iris'):return u.name.startswith('Clock face')and o.name.startswith('Obsidian window')
 return False
pairs=np.array([(i,j)for i,o in enumerate(objs)for j,u in enumerate(objs)if i<j and o.parent_bone!=u.parent_bone and not(connects(o,u)or connects(u,o))])
corners=np.array([list(map(tuple,o.bound_box))for o in objs])
M0=wm();B0=poses();local=np.linalg.inv(B0)[ix]@M0
view=np.asarray(s.camera.calc_matrix_camera(deps,x=1600,y=1200)@s.camera.matrix_world.inverted())
maxerr=0.;margin=100.;minimum=np.ones(2);maximum=np.zeros(2);hits={};tested=0;actual=0
def bvh(k,M):
 v,p=geos[k];pts=(v@M[k,:3,:3].T+M[k,:3,3]).tolist()
 return BVHTree.FromPolygons(pts,p)
print('READY',len(objs),len(pairs),numverts,step,flush=True)
cached={};cachedres={};verified=0
i0,j0=pairs.T
inc=1
for ti in range(0,288*max(1,step)+1,inc):
 t=ti/max(1,step)
 s.frame_set(1+int(t),subframe=t%1)
 M=wm();B=poses()
 err=float(np.abs(M-(B[ix]@local)).max());maxerr=max(maxerr,err)
 if ti%max(1,step)==0 and ti<288*max(1,step):
  assert signature()==sig,t
  verified+=1
 boxes=corners@M[:,:3,:3].transpose(0,2,1)+M[:,:3,3][:,None,:]
 margin=min(margin,float(boxes[:,:,2].min()-.14))
 screen=boxes.reshape(-1,3)@view[:,:3].T+view[:,3]
 uv=screen[:,:2]/screen[:,3:]*.5+.5
 minimum=np.minimum(uv.min(axis=0),minimum);maximum=np.maximum(uv.max(axis=0),maximum)
 # Work in the hull's moving frame so static joints can share a BVH.
 H=B[bones.index('D.Drift')]
 mats=(B0[bones.index('D.Drift')]@np.linalg.inv(H)@B)[ix]@local
 boxes=corners@mats[:,:3,:3].transpose(0,2,1)+mats[:,:3,3][:,None,:]
 lo=boxes.min(axis=1);hi=boxes.max(axis=1)
 
 i,j=i0,j0
 for axis in [2,0,1]:
  ok=(lo[i,axis]<=hi[j,axis])&(lo[j,axis]<=hi[i,axis])
  i,j=i[ok],j[ok]
 tree={}
 def get(k):
  if k not in tree:
   if objs[k].parent_bone=='D.Drift':
    if k not in cached:cached[k]=bvh(k,mats)
    tree[k]=cached[k]
   else:tree[k]=bvh(k,mats)
  return tree[k]
 for a,c in zip(i,j):
  tested+=1
  key=(int(a),int(c),(mats[a].round(6).tobytes(),mats[c].round(6).tobytes()))
  if key not in cachedres:
   cachedres[key]=bool(get(a).overlap(get(c)));actual+=1
  if cachedres[key]:
   label=objs[a].name+'/'+objs[c].name
   hits.setdefault(label,[]).append(1+t)
 if ti%max(36,36*step)==0:print('CHECK',ti,actual,len(hits),list(hits)[:4],flush=True)
seam=float(np.abs(M-M0).max())
r=dict(frames=288,identical_signatures=verified,geometry_signature=sig,base_surface=surface,visible_and_camera_enabled=True,pieces=len(objs),vertices=numverts,bones=len(bones),poses=ti//inc+1,rate=step,pairs_per_pose=len(pairs),aabb_candidates=tested,unique_bvh=actual,minimum_plinth_gap=margin,screen_min=minimum.tolist(),screen_max=maximum.tolist(),max_mount_error=maxerr,loop_error=seam,unintended={k:[min(v),max(v)]for k,v in hits.items()})
print('REPORT',json.dumps(r,sort_keys=True),flush=True)
assert not hits and maxerr<.00005 and seam<.0001 and margin>.03 and (minimum>.005).all()and(maximum<.995).all()

