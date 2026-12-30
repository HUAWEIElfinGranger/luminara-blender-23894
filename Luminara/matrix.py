"""Native recombination, first 36-frame phrase only. No rendering or external add-ons."""
from pathlib import Path
import sys,itertools
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rubric import *
args=sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else []
def parse(code):
    require(len(code)==4 and all(x in '0123'for x in code),'use a four-digit code from 0000 to 3333, digits 0 to 3')
    return tuple(map(int,code))
def select(code):
    for d,i in enumerate(code):
        st=r.animation_data.nla_tracks[decks[d]].strips[0]
        act=bpy.data.actions[name(d,i)]
        if st.action!=act:
            st.action=act
            st.action_slot=act.slots[0]
        st.name=act.name
        require((st.frame_start,st.frame_end)==(1.,37.),'unexpected duration')
    r.update_tag()
def curve_index():
    table={}
    for d in range(4):
        for i in range(4):
            table[d,i]=[(r.pose.bones['C.'+bn],p,k,curves(bpy.data.actions[name(d,i)]).find('pose.bones["C.'+bn+'"].'+p,index=k))for bn,p,k in channels(d)]
    return table
def test(code,table,ticks):
    group=[]
    high=0.
    for t in ticks:
        step(t)
        for d,i in enumerate(code):
            for ctrl,p,k,fc in table[d,i]:
                value=getattr(ctrl,p)[k]
                high=max(high,abs(value-fc.evaluate(t-1)))
                group.append(round(value,4))
        for n in r.pose.bones:
            if n.name.startswith('D.'):
                src=r.pose.bones['C.'+n.name[2:]]
                high=max(high,dist(local(r,n),src.matrix_basis))
    require(high<5e-5,'recombination error '+str((code,high)))
    return tuple(group),high
def perform():
    step(1)
    require(manifest()==json.loads((P/'channels.json').read_text(encoding='utf8')),'unexpected source curves')
    table=curve_index()
    if args==['matrix']:
        inventory(False)
        groups=set()
        ticks=(1,5.5,10,14.5,19,23.5,28,32.5,37)
        peak=0
        try:
            for code in itertools.product(range(4),repeat=4):
                select(code)
                sig,err=test(code,table,ticks)
                groups.add(sig)
                peak=max(peak,err)
            require(len(groups)==256,'duplicate signal')
        finally:
            select((0,0,0,2))
            step(1)
        inventory(False)
        print('PASS MATRIX',json.dumps(dict(distinct=len(groups),samples=256*len(ticks),control_checks=256*len(ticks)*45,output_matrices=256*len(ticks)*38,max_error=peak)))
    elif len(args)==3 and args[0]=='compose':
        inventory(False)
        path=Path(args[2]).resolve()
        require(path.suffix=='.blend'and not path.exists()and path.parent.exists(),'supply a new .blend file in an existing directory')
        code=parse(args[1])
        select(code)
        sig,error=test(code,table,range(1,38))
        step(1)
        next(m for m in s.timeline_markers if m.frame==1).name='01   Remix '+args[1]
        bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
        print('PASS COMPOSE',args[1],error)
    elif len(args)==2 and args[0]=='check':
        code=parse(args[1])
        for d,i in enumerate(code):
            st=r.animation_data.nla_tracks[decks[d]].strips[0]
            require(st.action.name==name(d,i),'recipe mismatch')
        sig,error=test(code,table,range(1,38))
        print('PASS REMIX',args[1],error)
    else:raise ValueError('Use -- matrix, -- compose 2031 New.blend or -- check 2031')
perform()

