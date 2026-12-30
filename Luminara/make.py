"""Luminara, a native four-deck motion instrument. Run with Blender 5.0."""
import sys
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from atelier import *
import atelier as at
from math import tau
def V(x,y,z):return Vector((x,y,z))
X=V(1,0,0);Y=V(0,1,0);Z=V(0,0,1);O=Z*0
s.frame_start=1;s.frame_end=288;s.name='Luminara • 8 studies';s.sync_mode='FRAME_DROP'
s.world.node_tree.nodes['Background'].inputs[1].default_value=.24
s.cycles.use_animated_seed=False
gold=mat('01   •   Brushed electrum',(.83,.42,.10),.84,.245)
lightgold=mat('02   •   Champagne edge',(1,.68,.29),.8,.20)
bronze=mat('03   •   Aged brass',(.25,.083,.039),.77,.28)
navy=mat('04   •   Petrol blue',(.007,.036,.084),.54,.28)
aqua=mat('05   •   Lacquered lagoon',(.009,.285,.33),.49,.205,0,.54)
green=mat('06   •   Turquoise scales',(.012,.555,.50),.42,.21,0,.45)
milk=mat('07   •   Opal',(.96,.758,.485),.25,.23)
pink=mat('08   •   Rose coral',(.93,.099,.057),.34,.21,.08,.44)
dark=mat('09   •   Black glass',(.002,.006,.022),.35,.115,0,.72)
mint=mat('10   •   Plankton',(.048,1,.84),.17,.22,2.1)
warm=mat('11   •   Firefly',(1,.317,.046),.14,.225,2.4)
white=mat('12   •   Mother of pearl',(1,.936,.775),.12,.26,2.15)
indigo=mat('13   •   Indigo slate',(.012,.045,.088),.4,.365)
# All custom meshes and bevel curves remain editable.
def shape(n,verts,faces,m):
 mesh=b.data.meshes.new(n);mesh.from_pydata(verts,[],faces);mesh.update()
 o=b.data.objects.new(n,mesh);at.G.objects.link(o)
 return setup(o,n,m)
def cord(n,pts,r,m,closed=False):
 c=b.data.curves.new(n,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=3;c.use_fill_caps=True;c.resolution_u=6
 sp=c.splines.new('POLY');sp.points.add(len(pts)-1)
 for p,q in zip(sp.points,pts):p.co=(*q,1)
 sp.use_cyclic_u=closed
 o=b.data.objects.new(n,c);at.G.objects.link(o);return setup(o,n,m)
def spin(n,profile,m,N=96):
 pts=[V(r*cos(a*tau/N),r*sin(a*tau/N),z) for z,r in profile for a in range(N)]
 faces=[(i*N+k,i*N+(k+1)%N,(i+1)*N+(k+1)%N,(i+1)*N+k)for i in range(len(profile)-1)for k in range(N)]
 faces+=[tuple(reversed(range(N))),tuple(range(len(pts)-N,len(pts)))]
 obj=shape(n,pts,faces,m)
 mod=obj.modifiers.new('Porcelain • limit surface','SUBSURF');mod.levels=2;mod.render_levels=2
 return obj
def unit(a):return V(cos(a),sin(a),0)
def ro(v):return v.to_track_quat('Z','Y').to_euler()
def scale(p):return (p,p,p)
def bead(n,p,r,material):return ball(n,p,scale(r),material)
group('00    |    Instrument')
ad=b.data.armatures.new('Luminara • motion matrix')
rig=b.data.objects.new('Luminara',ad);at.G.objects.link(rig)
mix=b.data.objects.new('Mixer',None);at.G.objects.link(mix);mix.empty_display_type='CIRCLE';mix.empty_display_size=.34;mix.location=(-2.6,0,.3)
mix.hide_render=True
params={'Lift':'Hull translation and bank','Fan':'Eight articulated mantle vanes','Trail':'Eight three-link rays','Optics':'Eyes, crown and gyroscopic jewel'}
for k,v in params.items():
 mix[k]=1.;mix.id_properties_ui(k).update(min=0.,max=1.,default=1.,description=v)
b.context.view_layer.objects.active=rig;rig.select_set(True);rig.show_in_front=True
ad.display_type='STICK'
dirs=[unit(-pi/2+tau*(i+.5)/8) for i in range(8)]
faces=[(str(i),V(.475*side,-1.057,3.639),V(.34*side,-.924,.175).normalized())for i,side in enumerate((-1,1))]
spec={}
def joint(name,base,d,up,family,parent='Drift'):
 spec[name]=(base.copy(),base+d,up,family,parent)
joint('Drift',3.28*Z,Z*.43,-Y,'Lift',None)
for i,v in enumerate(dirs):
 joint('Vane%d'%i,v*1.247+3.061*Z,-Z*.53,v,'Fan')
 h=.675*v+Z*2.85
 for k,L in enumerate((.565,.575,.51)):
  joint('Ray%d_%d'%(i,k),h,-Z*L,v,'Trail','Ray%d_%d'%(i,k-1) if k else 'Drift')
  h=h-Z*L
for j,p,u in faces:joint('Iris'+j,p+u*.13,u*.21,Z,'Optics')
joint('Crown',4.485*Z,Z*.38,-Y,'Optics')
joint('Meridian',2.28*Z,.31*Z,-Y,'Optics')
joint('Equator',2.28*Z,.21*X,Z,'Optics')
families={k:ad.collections.new(k+' • source')for k in params}
binds=ad.collections.new('Mechanism • output')
b.ops.object.mode_set(mode='EDIT')
for j,(a,z,up,f,parent) in spec.items():
 for prefix in ('C.','D.'):
  eb=ad.edit_bones.new(prefix+j);eb.head=a;eb.tail=z;eb.align_roll(up);eb.use_deform=prefix=='D.'
  if parent:eb.parent=ad.edit_bones[prefix+parent]
  (binds if eb.use_deform else families[f]).assign(eb)
b.ops.object.mode_set(mode='OBJECT')
binds.is_visible=False
for j,(a,z,up,f,parent)in spec.items():
 for prefix in ('C.','D.'):
  pb=rig.pose.bones[prefix+j];pb.rotation_mode='XYZ'
  pb.bone.color.palette='THEME%02d'%(list(params).index(f)+1)
 pb=rig.pose.bones['D.'+j];con=pb.constraints.new('COPY_TRANSFORMS');con.name='Mix • '+f;con.target=rig;con.subtarget='C.'+j;con.owner_space=con.target_space='LOCAL'
 drv=con.driver_add('influence').driver;drv.type='AVERAGE';var=drv.variables.new();var.name='gain';var.type='SINGLE_PROP'
 var.targets[0].id=mix;var.targets[0].data_path='["'+f+'"]'
b.context.view_layer.update()
def fix(obj,name='Drift'):
 bn=ad.bones['D.'+name];obj.parent=rig;obj.parent_type='BONE';obj.parent_bone=bn.name
 obj.matrix_parent_inverse=(bn.matrix_local @ Matrix.Translation((0,bn.length,0))).inverted()
 return obj
def orb(n,z,r,w,m,j='Drift',rot=(0,0,0)):return fix(ring(n,z*Z,r,w,m,rot),j)
def dot(n,p,r,m,j='Drift'):return fix(bead(n,p,r,m),j)
group('10    |    Bell • champlevé')
profile=[(2.848,.48),(2.848,.705),(2.896,.948),(3.045,1.161),(3.126,1.203),(3.223,1.227),(3.268,1.22),(3.31,1.219)]
def bell(t):return 1.22*cos(t),3.30+1.13*sin(t)
profile+=[tuple(reversed(bell(t*pi/40)))for t in range(1,20)]
fix(spin('Vault • fluted ceramic',profile,aqua))
for name,h,r,w,m in [('Seat',2.888,.914,.042,gold),('Breakwater',3.115,1.199,.061,bronze),('Amber',3.172,1.214,.033,lightgold),('Waist',3.224,1.213,.045,navy),('Wake',3.258,1.223,.012,mint),('Rim',3.284,1.226,.022,gold)]:
 orb(name,h,r,w,m)
fix(cyl('Escapement • backing',Z*2.861,.74,.055,navy))
orb('Gasket',2.841,.594,.022,lightgold)
for k in range(16):
 a=-pi/2+(k+.5)*tau/16
 beg=.12 if cos(a+pi/2)>.60 else .018
 seq=[beg+(1.405-beg)*i/40 for i in range(41)]
 if cos(a+pi/2)>.60:seq=[t for t in seq if t>.8]
 def bp(t,off=0.,d=0.):
  r,z=bell(t);return (r+d)*unit(a+off)+(z+d)*Z
 fix(cord('Meridian filigree %02d'%k,[bp(t,d=.004)for t in seq],.014,gold))
 a+=tau/32
 if abs((a+pi/2)-tau)>.7 and a+pi/2>.7:
  ts=[pi*i/40 for i in range(41)]
  fix(cord('Scalloped tracery',[bp(.22+.69*(.5-.5*cos(t)),.135*sin(t)**1.35*v,.004)for v in (1,-1)for t in (ts if v==1 else ts[::-1])],.012,lightgold,True))
  dot('Cabochon',bp(.5,d=.016),.054,mint if k%2 else milk)
 for j in range(3):
  dot('Rim stud',1.244*unit(a+j*tau/48)+Z*3.226,.022,lightgold if j else pink)
# Stationary sockets and glass. The flat irises swivel inside their gimbals.
group('11    |    Twin portholes')
for j,p,u in faces:
 R=ro(u);tr=Z.cross(u).normalized();vert=u.cross(tr)
 for offset,r,w,m in [(-.029,.373,.065,bronze),(.017,.391,.026,lightgold),(.063,.353,.049,gold),(.087,.326,.018,mint),(.104,.313,.014,navy)]:
  fix(ring('Socket '+j,p+u*offset,r,w,m,R))
 fix(ball('Obsidian window '+j,p+.056*u,(.335,.335,.093),dark,R))
 bn='Iris'+j
 fix(ball('Clock face '+j,p+u*.167,(.21,.21,.066),navy,R),bn)
 for offset,r,w,m in [(.217,.204,.017,green),(.221,.174,.017,lightgold),(.224,.146,.007,mint)]:
  fix(ring('Dial '+j,p+u*offset,r,w,m,R),bn)
 fix(ball('Pupil '+j,p+u*.234,(.146,.146,.035),dark,R),bn)
 for x,y,r in [(-.09,.094,.052),(-.018,.138,.018),(.104,-.082,.024)]:dot('Spark '+j,p+.264*u+tr*x+vert*y,r,white,bn)
 for m in range(10):
  th=tau*m/10
  dot('Bezel stud',p+.088*u+.375*(tr*cos(th)+vert*sin(th)),.021,lightgold)
for side in (-1,1):
 for i in range(3):
  a=side*(.737+i*.048)
  fix(ball('Rouge',1.218*unit(-pi/2+a)+(3.385+.014*i)*Z,(.023,.025,.048),pink,(0,.32*side,a)))
fix(cord('Smile',[V(.123*cos(i*pi/18),-1.235+.006*cos(i*pi/18)**2,3.422-.068*sin(i*pi/18))for i in range(19)],.022,navy))
for side in (1,-1):dot('Dimple',V(.125*side,-1.228,3.421),.025,gold)
group('12    |    Orrery • crown')
for h,r,depth,m in [(4.398,.377,.066,bronze),(4.438,.347,.063,gold),(4.485,.24,.067,navy),(4.52,.192,.044,lightgold)]:
 fix(cyl('Crown collar',h*Z,r,depth,m))
orb('Collar light',4.487,.231,.017,mint)
dot('Sunstone',Z*4.869,.121,warm,'Crown')
for k,(r,axis,m)in enumerate([(.285,1.57,gold),(.22,.785,lightgold)]):
 orb('Crown arc',4.87,r,.017,m,'Crown',(axis,0,0))
for i in (-1,1):
 dot('Satellite',i*.286*X+Z*4.87,.053,milk if i>0 else pink,'Crown')
fix(rod('Pin',4.515*Z,4.72*Z,.026,gold),'Crown')
dot('North star',Z*5.156,.053,mint,'Crown')
group('20    |    Eight enamel vanes')
for i,v in enumerate(dirs):
 bn='Vane%d'%i;h=spec[bn][0];t=Z.cross(v).normalized()
 a=radians(28);d=v*sin(a)-Z*cos(a);n=v*cos(a)+Z*sin(a)
 def leaf(q,w=0,e=0):
  return h+.974*q*d+n*(.113*sin(q*pi)+e)+t*w
 def width(q):return .332*max(.002,sin(q*pi))**.63*(1.19-.47*q)
 def thick(q):return .072*max(.002,sin(q*pi))**.64
 def section(q,f):return leaf(q,width(q)*cos(f),thick(q)*sin(f))
 # Local tangent cross outward normal points along the blade.
 L=24;K=24
 pts=[section(l/L,k*tau/K)for l in range(L+1)for k in range(K)]
 fs=[(l*K+k,l*K+(k+1)%K,(l+1)*K+(k+1)%K,(l+1)*K+k)for l in range(L)for k in range(K)]
 fs+=[tuple(reversed(range(K))),tuple(range(L*K,(L+1)*K))]
 o=fix(shape('Blade %02d • enamel'%i,pts,fs,aqua if i%2 else green),bn)
 mod=o.modifiers.new('Petal • limit surface','SUBSURF');mod.render_levels=mod.levels=2
 for side in (1,-1):
  fix(cord('Ribbon %d'%i,[leaf(u/40,width(u/40)*side)for u in range(41)],.018,gold),bn)
  fix(cord('Chevron %d'%i,[section(q,pi/2+side*.78*sin(pi*(q-.15)/.668))+.003*n for q in [.15+.668*u/40 for u in range(41)]],.011,lightgold),bn)
 for q,r,material in [(.298,.043,milk),(.432,.077,pink),(.574,.039,milk),(.68,.023,mint),(.988,.053,lightgold)]:
  dot('Inlay',section(q,pi/2),r,material,bn)
 fix(rod('Gimbal shaft',h-.144*t,h+.144*t,.073,bronze),bn)
 for side in (1,-1):dot('Pivot',h+side*.127*t,.074,lightgold,bn)
 dot('Pivot pin',h+.055*v,.054,mint,bn)
group('21    |    Rays • eight articulated spindles')
for i,v in enumerate(dirs):
 for k,L in enumerate((.565,.575,.51)):
  bn='Ray%d_%d'%(i,k);h=spec[bn][0]
  dot('Joint %d.%d'%(i,k),h,.098 if k==0 else .079,bronze,bn)
  orb0=fix(ring('Hinge binding',h,.087 if k==0 else .07,.015,lightgold,ro(Z.cross(v))),bn)
  dot('Joint light',h+v*(.085 if k==0 else .066),.033,mint,bn)
  fix(rod('Axle',h-.039*Z,h-Z*(L-.039),.028,gold),bn)
  fix(ball('Taper',h-.47*L*Z,(.059,.059,.312*L),green if (i+k)%2 else aqua),bn)
  for t in (.223,.715):fix(ring('Chased rim',h-Z*L*t,.043,.012,lightgold),bn)
 h=h-Z*L
 fix(cyl('Lamp fitting',h+.053*Z,.083,.109,gold,bev=.014),bn)
 fix(ball('Pear drop',h-.081*Z,(.103,.103,.141),warm if i%2 else mint),bn)
 fix(ring('Lamp lace',h-.069*Z,.103,.014,lightgold),bn)
 dot('Terminal',h-.216*Z,.032,gold,bn)
group('22    |    Magnetic lantern')
fix(cyl('Flux disc',Z*2.825,.305,.102,gold))
orb('Flux light',2.768,.259,.022,mint)
orb('Outer wheel',2.28,.435,.022,gold,'Meridian',(pi/2,0,0))
orb('Inner wheel',2.28,.339,.015,lightgold,'Equator')
dot('Heart',2.28*Z,.222,warm)
orb('Halo',2.28,.247,.016,gold)
for i in range(8):
 a=i*tau/8
 dot('Comet',.435*(cos(a)*X+sin(a)*Z)+2.28*Z,.034,mint,'Meridian')
 dot('Ember',.339*unit(a)+2.28*Z,.032,pink,'Equator')
group('80    |    Instrument stand')
floor=mat('14   •   Deep sea',(.008,.025,.052),.21,.49)
back=mat('15   •   Midnight',(.0065,.017,.046),0.,.95,0.,0.)
back.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=0
glint=mat('16   •   Spindrift',(.029,.287,.374),.15,.29,.76)
box('Still water',(0,0,-.216),(80,80,.25),floor,0)
profile=[(-30,-.084),(2,-.084)]+[(4+3*sin(i*pi/64),2.916-3*cos(i*pi/64))for i in range(33)]+[(7,25)]
shape('Velvet sweep',[V(x,y,z) for y,z in profile for x in (-32,32)],[(i,i+1,i+3,i+2)for i in range(0,2*len(profile)-2,2)],back)
for z,r,h,m in [(-.049,2.65,.13,bronze),(.023,2.59,.095,navy),(.075,2.46,.058,indigo)]:
 cyl('Plinth',Z*z,r,h,m,bev=.023)
for r,w,m in [(2.598,.023,lightgold),(2.561,.012,mint),(2.492,.027,gold),(2.28,.012,gold),(2.01,.01,lightgold),(1.093,.012,gold),(1.024,.008,glint),(.43,.011,gold)]:
 ring('Compass',Z*(.109 if r<2.32 else .066),r,w,m)
for k in range(72):
 a=tau*k/72
 long=k%6==0
 box('Minute mark',unit(a)*2.144+.108*Z,(.215 if long else .088,.036 if long else .017,.012),milk if long else gold,.005,(0,0,a))
 if long:bead('Setting',unit(a)*1.942+.106*Z,.033,mint)
for i in range(8):
 a=i*tau/8
 box('Rose',unit(a)*.709+.112*Z,(.42,.025,.014),gold,.004,(0,0,a))
random.seed(471)
for i in range(99):
 x=random.uniform(-6,6);y=random.uniform(3,6.5);z=random.uniform(.2,7)
 if abs(x+y*.12)<1.83:continue
 r=random.uniform(.009,.028) if i%9 else .04
 bead('Deep star',V(x,y,z),r,glint if i%7 else gold)
group('90    |    Studio')
camera((1.23,-15.8,4.97),(0,0,2.742),8.44)
for label,loc,w,size,col,target in [
 ('Window',(-4,-4,8.8),950,4,(1,.863,.684),(0,0,3.18)),
 ('Pearl',(4.8,-3.6,5.8),535,3,(.68,.89,1),(0,0,3)),
 ('Edge',(-2.2,3,6.6),1200,3,(.19,.792,1),(0,0,2.9)),
 ('Apricot',(3.2,2.5,5.2),715,2.4,(1,.421,.217),(0,0,2.45)),
 ('Return',(-2.3,-3.9,1.8),205,2.1,(.86,.53,.316),(0,0,2.26)),
 ('Abyss',(-1,3.7,3.75),1210,3.3,(.14,.589,1),(-1,7,2.15))]:
 light(label,loc,w,size,col,target)
# Four addressable decks. Every deck only keys its own channels.
library={
 'Lift':[('Ascend','Long rise, gentle recovery'),('Sound','A small dive with a righting roll'),('Scout','Travel left then check the horizon'),('Waltz','S-turn with lateral follow through')],
 'Fan':[('Flourish','All vanes bloom outward'),('Counterpoint','Alternate sectors exchange height'),('Chase','A circular ripple'),('Salute','Double lift from bow to stern')],
 'Trail':[('Jet','Single impulse travels down each ray'),('Spiral','Spiral of bending spindles'),('Tuck','Curl the tips toward the bell'),('Twins','Two opposed waves, fins trail behind')],
 'Optics':[('Survey','Clockwise, gaze right'),('Return','Counter-rotation and a glance left'),('Wonder','Look up and recover'),('Tick','Quick scan in two directions')]}
def channels(family,m,t):
 env=sin(pi*t)**2;w=t*tau
 def bellcurve(t):return sin(pi*max(0,min(1,t)))**2
 if family=='Lift':
  x,z,bob,yaw,bank=[(.045,.334,3,-8,-4),(-.058,-.26,6,14,5),(-.479,.104,-5,-32,9),(.37*sin(w),.193,-4,45*sin(w),-9*sin(w))][m]
  for idx,value in enumerate((x,z,.042*sin(w))):yield 'Drift','location',idx,value*env
  for idx,value in enumerate((bob,yaw,bank)):yield 'Drift','rotation_euler',idx,radians(value)*env
 if family=='Fan':
  for i in range(8):
   a=tau*i/8;v=[50*env,(26+(-1)**i*22*cos(w))*env,(25+24*sin(w-a))*env,44*bellcurve((t-.124*(1-cos(a)))/.752)*(.72+.28*cos(2*w))][m]
   yield 'Vane%d'%i,'rotation_euler',0,radians(v)
 if family=='Trail':
  for i in range(8):
   a=tau*i/8
   for k in range(3):
    u=(t-.067*k)/.866;y=bellcurve(u);v=tau*u
    deg=[(17,22,18)[k]*y,(16,14,16)[k]*(.66+.33*sin(v-a))*y,(8,28,43)[k]*y,(11,21,28)[k]*(.64+.35*cos(v-2*a))*y][m]
    yield 'Ray%d_%d'%(i,k),'rotation_euler',0,radians(deg)
 if family=='Optics':
  for j in range(2):
   for idx,deg in [(0,(2,3,11,4*cos(w))[m]),(2,(-10,10,0,13*sin(w))[m])]:
    yield 'Iris%d'%j,'rotation_euler',idx,radians(deg)*env
  for bn,deg in [('Crown',(139,-118,61,111*sin(w))),('Meridian',(-76,95,-49,-84*sin(w))),('Equator',(115,-96,133,95*sin(w)))]:
   yield bn,'rotation_euler',1,radians(deg[m])*env
an=rig.animation_data_create();bank={}
for f,items in library.items():
 for m,(title,detail) in enumerate(items):
  a=b.data.actions.new(f+' • '+title);an.action=a;a.use_fake_user=True
  a.asset_mark();a.asset_data.description=detail+' | '+params[f]+' | 36 frames at 24 fps, neutral ends'
  for tag in (f,'Luminara','Cycle'):a.asset_data.tags.new(tag)
  for tick in range(0,37,2):
   for bn,prop,idx,val in channels(f,m,tick/36):
    pb=rig.pose.bones['C.'+bn];getattr(pb,prop)[idx]=val;pb.keyframe_insert(data_path=prop,index=idx,frame=tick,group='C.'+bn)
  bag=a.layers[0].strips[0].channelbag(a.slots[0])
  for fc in bag.fcurves:
   for kp in fc.keyframe_points:
    kp.interpolation='BEZIER';kp.handle_left_type=kp.handle_right_type='AUTO_CLAMPED'
   fc.update()
  an.action=None;bank[f,m]=a
studies=[('First light',0,0,0,2),('Undertow',1,1,2,1),('Sounding',2,2,1,0),('Figure eight',3,3,3,3),('Lantern rise',0,2,2,1),('Double tide',3,0,1,0),('Semaphore',2,3,0,3),('Homecoming',1,1,3,2)]
for c,f in enumerate(library):
 track=an.nla_tracks.new();track.name=f
 for j,row in enumerate(studies):
  a=bank[f,row[c+1]]
  st=track.strips.new(a.name,1+36*j,a);st.name=a.name;st.extrapolation='NOTHING';st.blend_type='REPLACE';st.select=False
for i,row in enumerate(studies):s.timeline_markers.new('%02d   %s'%(i+1,row[0]),frame=1+36*i)
s.timeline_markers.new('Loop join',frame=289)
note=b.data.texts.new('START HERE')
note.write('LUMINARA    /    Native motion library    •    Blender 5.0\n\nPlay 1–288 at 24 fps. Frame 289 is the loop seam.\nSelect Luminara and open the Nonlinear Animation editor.\nEach track addresses different controls. Mix four decks, four clips each.\nSelect Mixer > Object > Custom Properties for the four gains.\nPose inputs are C. bones. D. bones follow local inputs via constraints.\nSource Actions are assets for this rig. Each lasts 36 frames (0–36).\nSee TASKS.md for a measurable remix exercise. No scripts needed to play.\n')
for screen in b.data.screens:
 if screen.name.startswith('Animation'):
  for ar in screen.areas:
   if ar.type=='DOPESHEET_EDITOR' and ar.height>120:
    ar.type='NLA_EDITOR';ar.spaces.active.show_region_ui=False
for ar in b.context.screen.areas:
 if ar.type=='DOPESHEET_EDITOR':
  ar.type='NLA_EDITOR'
  ar.spaces.active.show_region_ui=False
finish(P/'Luminara.blend',rig)


