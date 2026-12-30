"""Luminara | reference geometry, channels and edit rubric for Blender 5.0."""
from pathlib import Path
import sys,hashlib,json,math
import bpy
from mathutils import Matrix
P=Path(__file__).resolve().parent
s=bpy.context.scene
r=s.objects['Luminara']
mix=s.objects['Mixer']
decks=('Lift','Fan','Trail','Optics')
ids=('01230321','01232031','02132103','21031032')
names=[['Ascend','Sound','Scout','Waltz'],['Flourish','Counterpoint','Chase','Salute'],['Jet','Spiral','Tuck','Twins'],['Survey','Return','Wonder','Tick']]
def require(cond,why):
    if not cond:
        raise ValueError('CHECK FAILED | '+why)
def name(d,i):
    return decks[d]+' • '+names[d][i]
def curves(a):
    return a.layers[0].strips[0].channelbag(a.slots[0]).fcurves
def fingerprint(a):
    rows=[]
    for c in curves(a):
        keys=[[key.interpolation,key.handle_left_type,key.handle_right_type,*[round(n,6)for n in (*key.co,*key.handle_left,*key.handle_right)]]for key in c.keyframe_points]
        rows.append([c.data_path,c.array_index,keys])
    return hashlib.sha256(json.dumps(sorted(rows),separators=(',',':')).encode()).hexdigest()
def manifest():
    return {a.name:fingerprint(a)for a in bpy.data.actions}
def route(d,j,edit=False):
    slot=ids[d][j]
    start=1+36*j
    end=start+36
    if edit and d==1 and j in (0,2):
        slot=ids[1][2-j]
    if edit and d==2:
        if j==0:end=55
        if j==1:start=55
    return name(d,int(slot)),start,end
def channels(d):
    if d==0:return [('Drift','location',k)for k in range(3)]+[('Drift','rotation_euler',k)for k in range(3)]
    if d==1:return [('Vane%d'%j,'rotation_euler',0)for j in range(8)]
    if d==2:return [('Ray%d_%d'%(i,j),'rotation_euler',0)for i in range(8)for j in range(3)]
    return [('Iris%d'%i,'rotation_euler',k)for i in range(2)for k in (0,2)]+[(a,'rotation_euler',1)for a in ['Crown','Meridian','Equator']]
def local(o,p):
    return o.convert_space(pose_bone=p,matrix=p.matrix,from_space='POSE',to_space='LOCAL')
def dist(x,y):
    return max(abs(a-b)for xr,yr in zip(x,y)for a,b in zip(xr,yr))
def delta(x,y):return max(abs(a-b)for a,b in zip(x,y))
def props(p):return tuple(p.location)+tuple(p.rotation_euler)+tuple(p.scale)
def step(t):
    s.frame_set(int(t),subframe=t-int(t))
def inventory(edit):
    require(not bpy.utils.blend_paths(absolute=True,packed=False)and not bpy.data.libraries,'external dependency')
    require((s.frame_start,s.frame_end,s.render.fps,s.render.fps_base)==(1,288,24,1.),'timeline')
    require(len(r.pose.bones)==76 and len(r.animation_data.drivers)==38,'mechanism')
    require(r.animation_data.action is None and r.animation_data.use_nla,'NLA not driving the rig')
    require(len(r.animation_data.nla_tracks)==4,'track count')
    require(len(bpy.data.actions)==16,'action count')
    require(manifest()==json.loads((P/'channels.json').read_text(encoding='utf8')),'source channel or handle changed')
    bindings=set()
    stats={'checks_on_controls':0,'max_channel_error':0.,'max_pose_error':0.}
    for d,deck in enumerate(decks):
        tr=r.animation_data.nla_tracks[deck]
        require(not tr.mute and not tr.is_solo and len(tr.strips)==8,'deck '+deck)
        gain=.65 if d==1 and edit else 1.
        require(abs(mix[deck]-gain)<1e-5,'gain '+deck)
        for bn,prop,i in channels(d):
            path='pose.bones["C.'+bn+'"].'+prop
            require((path,i)not in bindings,'channels overlap')
            bindings.add((path,i))
            src=r.pose.bones['C.'+bn]
            dst=r.pose.bones['D.'+bn]
            require(len(dst.constraints)==1 and not src.constraints,'constraint count')
            c=dst.constraints[0]
            require(c.type=='COPY_TRANSFORMS'and c.target==r and c.subtarget==src.name and not c.mute and c.is_valid and c.target_space==c.owner_space=='LOCAL','constraint '+bn)
            require(abs(c.influence-gain)<1e-5,'controller signal '+bn)
        for j,st in enumerate(tr.strips):
            title,a,z=route(d,j,edit)
            require(not st.mute and st.action.name==title and st.action_slot==st.action.slots[0],'clip '+deck+' / '+str(j+1))
            require(st.blend_type=='REPLACE' and st.extrapolation=='NOTHING' and not st.use_animated_time and not st.use_animated_influence,'blend mode')
            require(delta([st.frame_start,st.frame_end,st.action_frame_start,st.action_frame_end,st.scale,st.repeat,st.blend_in,st.blend_out],[a,z,0,36,(z-a)/36,1,0,0])<1e-4,'time map '+title)
    checks=0
    for d,deck in enumerate(decks):
        sigs=set()
        for j in range(4):
            a=bpy.data.actions[name(d,j)]
            require(a.asset_data and a.use_fake_user and a.asset_data.description and len(a.slots)==1,'asset '+a.name)
            curveset=curves(a)
            require(len(curveset)==len(channels(d)),'channel count')
            sigs.add(fingerprint(a))
            for fc in curveset:
                require(not fc.mute and fc.is_valid and not fc.modifiers and len(fc.keyframe_points)==19,'curve enabled')
                require(abs(fc.evaluate(0))<1e-6 and abs(fc.evaluate(36))<1e-6,'neutral keys')
                checks+=len(fc.keyframe_points)
        require(len(sigs)==4,'duplicate clip')
    parts=[o for o in s.objects if o.parent==r and o.type in ('MESH','CURVE')]
    meshes=[o for o in s.objects if o.type=='MESH']
    materials={m for o in s.objects if o.type in ['MESH','CURVE']for m in o.data.materials}
    require(len(parts)==502 and all(o.parent_type=='BONE'and o.parent_bone.startswith('D.')and not o.hide_render and o.visible_camera and o.visible_get()for o in parts),'geometry, visibility or bone mount')
    require(len(materials)==16 and all(m.use_nodes and m.node_tree.nodes['Principled BSDF'].outputs[0].is_linked for m in materials),'materials')
    require(s.camera and len([o for o in s.objects if o.type=='LIGHT' and o.data.type=='AREA'])==6,'studio')
    modifiers=[m for o in meshes for m in o.modifiers]
    require(sum(m.type=='SUBSURF'for m in modifiers)==9 and all(m.show_render and m.show_viewport for m in modifiers),'live modifiers')
    require(all(f.driver.type=='AVERAGE'and f.driver.is_valid and not f.mute and f.driver.variables[0].targets[0].id==mix for f in r.animation_data.drivers),'driver type')
    stats.update(keys=checks,channels=len(bindings)*4,meshes=len(meshes),curves=len([o for o in s.objects if o.type=='CURVE']),faces=sum(len(o.data.polygons)for o in meshes),materials=len(materials),editable_modifiers=len(modifiers),bones=len(r.pose.bones),actions=16,tracks=4,strips=32,mounted=len(parts))
    return stats
def play(edit=False):
    step(1)
    stats=inventory(edit)
    # Compare every channel with a separately time-mapped evaluation of the source.
    channels_by_name={}
    for d in range(4):
        for j in range(4):
            a=bpy.data.actions[name(d,j)]
            channels_by_name[a.name]=[(r.pose.bones['C.'+bn],p,i,curves(a).find('pose.bones["C.'+bn+'"].'+p,index=i))for bn,p,i in channels(d)]
    measured=[0.]*4
    ps=[sorted(set(bn for bn,_,_ in channels(d)))for d in range(4)]
    for t in range(1,290):
        step(t)
        for d,deck in enumerate(decks):
            j=min((t-1)//36,7)
            if edit and d==2 and t<73:j=0 if t<55 else 1
            title,a,z=route(d,j,edit)
            seconds=(t-a)*36/(z-a)
            for pb,p,i,fc in channels_by_name[title]:
                expected=fc.evaluate(seconds)
                err=abs(getattr(pb,p)[i]-expected)
                require(err<.00005,'channel error '+str((t,title,pb.name,p,i,err)))
                stats['checks_on_controls']+=1
                stats['max_channel_error']=max(err,stats['max_channel_error'])
            for bn in ps[d]:
                ctrl=r.pose.bones['C.'+bn];out=r.pose.bones['D.'+bn]
                M=local(r,out)
                target=ctrl.matrix_basis if not(edit and d==1)else Matrix.Rotation(ctrl.rotation_euler.x*.65,4,'X')
                error=dist(M,target)
                # Blender's constraint interpolation near identity has slight scale drift at partial gains.
                limit=5e-4 if edit and d==1 else 5e-5
                require(error<limit,'output transform '+str((t,bn,error)))
                stats['max_pose_error']=max(error,stats['max_pose_error'])
                measured[d]=max(measured[d],dist(M,Matrix.Identity(4)))
    require(min(measured)>.25,'static group')
    step(1)
    return stats

