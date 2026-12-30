"""Run in Blender with Luminara.blend loaded. Checks do not save the scene."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rubric import *
def gains():
    step(19)
    def snap():
        return {n:local(r,r.pose.bones['D.'+n]).copy()for d in range(4)for n,p,i in channels(d)}
    orig=snap();result={}
    for d,k in enumerate(decks):
        affected={bn for bn,_,_ in channels(d)}
        mix[k]=0.;mix.update_tag();step(19)
        muted=snap()
        affected_peak=max(dist(orig[n],muted[n])for n in affected)
        other_error=max(dist(orig[n],muted[n])for n in orig if n not in affected)
        rest_error=max(dist(muted[n],Matrix.Identity(4))for n in affected)
        require(affected_peak>.09 and max(other_error,rest_error)<.00005,'cross-talk '+str((k,affected_peak,other_error,rest_error)))
        mix[k]=1.;mix.update_tag();step(19)
        restored=snap()
        require(max(dist(orig[n],restored[n])for n in orig)<.00005,'gain restore '+k)
        result[k]=round(affected_peak,5)
    return result
def reuse():
    # No shared pose state or NLA data. Assign one source Action at a time.
    target=r.copy();target.data=r.data.copy()
    target.animation_data_clear();s.collection.objects.link(target)
    target.name='Reuse probe'
    for pb in target.pose.bones:
        for c in list(pb.constraints):pb.constraints.remove(c)
        pb.matrix_basis.identity()
    an=target.animation_data_create()
    count=0;worst=0
    for d in range(4):
        for i in range(4):
            a=bpy.data.actions[name(d,i)]
            an.action=a;an.action_slot=a.slots[0]
            for t in [0,3.125,7.5,13.25,18,24.5,31.375,36]:
                step(t)
                for bn,p,k in channels(d):
                    val=getattr(target.pose.bones['C.'+bn],p)[k]
                    expected=curves(a).find('pose.bones["C.'+bn+'"].'+p,index=k).evaluate(t)
                    worst=max(worst,abs(val-expected))
                    count+=1
            an.action=None
    data=target.data
    bpy.data.objects.remove(target,do_unlink=True);bpy.data.armatures.remove(data)
    require(worst<.00005,'independent rig playback')
    step(1)
    return dict(clips=16,values=count,max_error=worst)
stats=play(False)
stats['gain_test']=gains()
stats['reuse']=reuse()
print('PASS REFERENCE',json.dumps(stats,sort_keys=True))

