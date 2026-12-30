"""Create a non-destructive example solution or verify one in memory."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rubric import *
args=sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else []
def demo(out):
    require(out.suffix=='.blend'and not out.exists()and out.resolve()!=Path(bpy.data.filepath).resolve(),'use a new .blend path')
    play(False)
    nla=r.animation_data.nla_tracks
    for d in (1,2):
        tr=nla[decks[d]]
        for st in list(tr.strips):tr.strips.remove(st)
        for j in range(8):
            title,a,z=route(d,j,True)
            src=bpy.data.actions[title]
            st=tr.strips.new(title,a,src)
            st.action_slot=src.slots[0]
            st.name=title;st.extrapolation='NOTHING';st.blend_type='REPLACE';st.select=False
            st.scale=(z-a)/36.
    mix['Fan']=.65;mix.update_tag()
    stats=play(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True)
    print('PASS EXAMPLE',json.dumps(stats,sort_keys=True))
if args==['grade']:
    print('PASS GRADE',json.dumps(play(True),sort_keys=True))
elif len(args)==2 and args[0]=='demo':
    demo(Path(args[1]))
else:
    raise ValueError('Use -- grade or -- demo NEW.blend')

