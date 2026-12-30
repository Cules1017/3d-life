"""Vietnamese vehicles assembled in Blender on top of open models: Dream-style underbone, motor tricycle (xe ba gac), composite longboat (vo lai)."""
import bpy,math,re,numpy as np
from mathutils import Matrix,Vector
MAT={}
def mat(n,c,r=.45,m=0):
    k=bpy.data.materials.get(n)
    if not k:
        k=bpy.data.materials.new(n);k.use_nodes=True;p=k.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=m
    return k
def fin(o,m,bev=0,sub=0,taper=None):
    o.data.materials.clear();o.data.materials.append(m);bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    if bev:q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=2;bpy.ops.object.modifier_apply(modifier='b')
    if sub:q=o.modifiers.new('s','SUBSURF');q.levels=sub;bpy.ops.object.modifier_apply(modifier='s')
    if not o.data.uv_layers:o.data.uv_layers.new()
    NEW.append(o);return o
NEW=[]
def box(c,s,m,bev=.008,sub=0,rot=(0,0,0)):bpy.ops.mesh.primitive_cube_add(size=1,location=c,rotation=rot);bpy.context.object.scale=s;return fin(bpy.context.object,m,bev,sub)
def cyl(a,b,r,m,n=12,r2=None):
    a,b=Vector(a),Vector(b);d=b-a;bpy.ops.mesh.primitive_cone_add(vertices=n,radius1=r,radius2=r if r2 is None else r2,depth=d.length,location=(a+b)/2,rotation=d.to_track_quat('Z','Y').to_euler());return fin(bpy.context.object,m)
def torus(c,R,r,m,rot=(math.pi/2,0,0),a=36,b=12):bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=a,minor_segments=b,location=c,rotation=rot);return fin(bpy.context.object,m)
def grid(V,nu,nv,m,flip=False):                   # lofted surface from a nu x nv point grid
    F=[(i*nv+j,(i+1)*nv+j,(i+1)*nv+j+1,i*nv+j+1) for i in range(nu-1) for j in range(nv-1)];F=[f[::-1] for f in F] if flip else F
    me=bpy.data.meshes.new('g');me.from_pydata(V,[],F);o=bpy.data.objects.new('g',me);bpy.context.collection.objects.link(o);return fin(o,m)
def drop(o,test,xmin=-1e9):                                # delete faces of o whose material name / centre match
    import bmesh;bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[f for f in bm.faces if test(o.data.materials[f.material_index].name,f.calc_center_median()) or min(v.co.x for v in f.verts)<xmin],context='FACES');bm.to_mesh(o.data);bm.free()
def join(o):
    bpy.ops.object.select_all(action='DESELECT')
    for q in NEW:
        q.data.uv_layers[0].name=o.data.uv_layers[0].name if o.data.uv_layers else 'UVMap';q.select_set(True)
    o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.join();NEW.clear();return o
def wheel(x,y,R,w):
    ty=mat('tyre',(.012,.012,.013),.85);rim=mat('rimv',(.55,.56,.58),.35,.8);torus((x,y,R),R-w*.55,w*.56,ty);s=1 if y>0 else -1
    cyl((x,y-w*.42,R),(x,y+w*.42,R),R*.68,rim,24);cyl((x,y-w*.55,R),(x,y+w*.55,R),R*.24,mat('hub',(.08,.08,.09),.5,.5),16)
def dream(o):
    drop(o,lambda m,c:m in('phongE1','phongE22','phongE12','phongE13'))
    blk=mat('seatv',(.012,.012,.014),.55);chrome=mat('chromev',(.75,.76,.78),.18,1)
    prof=[(-.70,.655,.095),(-.62,.665,.115),(-.45,.668,.125),(-.25,.655,.125),(-.08,.632,.115),(.03,.612,.085),(.07,.60,.045)];n=13;V=[]
    for x,z,w in prof:
        for j in range(n):t=j/(n-1)*2-1;V.append((x,w*t,z-.085*abs(t)**4-(.0 if 0<abs(t)<1 else 0)))
    for x in (prof[0],prof[-1]):pass
    V2=[(prof[0][0]-.012,prof[0][2]*(j/(n-1)*2-1),.575) for j in range(n)]+V+[(prof[-1][0]+.012,prof[-1][2]*(j/(n-1)*2-1),.555) for j in range(n)];grid(V2,len(prof)+2,n,blk,True);box((-.32,0,.578),(.74,.2,.03),blk,.01)
    for s in(-1,1):cyl((-.50,s*.125,.60),(-.82,s*.105,.625),.0085,chrome,8);cyl((-.50,s*.125,.60),(-.52,s*.115,.53),.0085,chrome,8)
    cyl((-.82,-.105,.625),(-.82,.105,.625),.0085,chrome,8)
    box((.455,0,.742),(.10,.15,.095),mat('lampcase',(.10,.012,.018),.3),.018);box((.508,0,.742),(.012,.128,.074),mat('lens',(.85,.87,.88),.08),.012)
    for s in(-1,1):box((.44,s*.105,.735),(.075,.05,.045),mat('indic',(.75,.24,.02),.2),.012)
    for m in o.data.materials:
        if m and m.name in('phongE2','phongE5','phongE6','phongE4','phongE8'):m.node_tree.nodes[next(n.name for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')].inputs['Base Color'].default_value=(.16,.012,.02,1);m.name='paint'+m.name
    return join(o)
def bagac(o):
    drop(o,lambda m,c:False,-.42);o.data.transform(Matrix.Translation((.98,0,0)))
    blue=mat('paintbed',(.02,.13,.36),.5);fl=mat('floorv',(.20,.17,.13),.8);fr=mat('framev',(.03,.03,.035),.6);z=.56
    box((-.62,0,z),(2.0,1.24,.035),fl,.004)
    for y in(-.4,0,.4):box((-.45,y,z-.06),(2.5 if y==0 else 1.98,.05,.07),fr,.004)
    for x in(-1.5,-.95,-.4,.25):box((x,0,z-.035),(.05,1.2,.05),fr,.004)
    for s in(-1,1):
        box((-.62,s*.62,z+.17),(2.0,.022,.30),blue,.004)
        for x in np.linspace(-1.58,.34,6):box((x,s*.637,z+.17),(.045,.022,.34),blue,.004)
        cyl((-1.62,s*.63,z+.335),(.38,s*.63,z+.335),.017,blue,8)
    box((-1.62,0,z+.17),(.022,1.26,.30),blue,.004);[box((-1.64,y,z+.17),(.022,.045,.34),blue,.004) for y in(-.45,0,.45)]
    box((.37,0,z+.17),(.022,1.26,.30),blue,.004);[cyl((.37,y,z),(.37,y,z+.72),.017,fr,8) for y in(-.62,-.21,.21,.62)];cyl((.37,-.62,z+.72),(.37,.62,z+.72),.017,fr,8);cyl((.37,-.62,z+.52),(.37,.62,z+.52),.014,fr,8)
    cyl((-.95,-.56,.29),(-.95,.56,.29),.035,fr,12);box((-.95,0,.29),(.2,.2,.19),fr,.03)
    for s in(-1,1):
        wheel(-.95,s*.50,.29,.13);box((-.95,s*.33,.40),(.9,.05,.03),fr,.004);box((-1.66,s*.5,z+.02),(.02,.13,.07),mat('tail',(.45,.01,.01),.25),.006)
    return join(o)
def volai(o):
    drop(o,lambda m,c:True);N=26;M=15;L0,L1=-3.55,4.45;X=np.linspace(0,1,N);out=[];inn=[]
    hull=mat('painthull',(.62,.66,.62),.32);ins=mat('inner',(.30,.42,.36),.6);rub=mat('rub',(.03,.14,.34),.4);wd=mat('woodv',(.28,.17,.09),.75)
    def sec(t,k,d):                               # half width, keel height, sheer height along the boat
        w=.52*(1-max(0,(t-.42)/.58)**2.3)*(.80+.20*min(1,t/.25))+.012;kz=-.16+.62*max(0,(t-.72)/.28)**2.2+.04*max(0,(.1-t)/.1);sh=.36+.40*max(0,(t-.45)/.55)**2;w=max(.012,w-d);kz+=d;a=(k/(M-1)*2-1)*math.pi/2;s=math.sin(a);c=math.cos(a);e=abs(s)**.62*(1 if s>0 else -1);return (L0+(L1-L0)*t,w*e,sh-(sh-kz)*abs(c)**.62)
    for D,m,f in((0,hull,False),(.028,ins,True)):grid([sec(t,k,D) for t in X for k in range(M)],N,M,m,f)
    grid([sec(0,k,0) for k in range(M)]+[(L0,0,.36)]*M,2,M,hull,True)
    for s in(0,M-1):
        for i in range(N-1):a,b=sec(X[i],s,.010),sec(X[i+1],s,.010);cyl(a,b,.026,rub,8)
    for x in(-2.35,-1.1,.35,1.7):
        t=(x-L0)/(L1-L0);w=sec(t,M-1,0)[1];box((x,0,.24),(.30,2*w-.05,.028),wd,.004)
    for x in np.arange(-3.2,2.3,.42):box((x,0,-.085),(.36,.52,.018),wd,.003)
    dk=mat('dark',(.02,.02,.022),.5,.3);red=mat('engred',(.42,.02,.015),.35);wh=mat('engwh',(.75,.75,.72),.35);st=mat('steel',(.42,.43,.45),.3,.9);x0=-3.5;z0=.62
    cyl((x0,0,.34),(x0,0,.58),.03,st,10);box((x0+.05,0,z0),(.34,.26,.05),dk,.01);box((x0+.10,.02,z0+.13),(.26,.25,.22),dk,.03);cyl((x0+.10,-.10,z0+.15),(x0+.10,-.19,z0+.15),.115,red,20);box((x0+.05,.03,z0+.31),(.27,.24,.12),wh,.035);cyl((x0+.05,.03,z0+.37),(x0+.05,.03,z0+.395),.028,dk,12);box((x0+.2,.17,z0+.17),(.16,.09,.13),st,.025)
    cyl((x0-.1,0,z0+.06),(x0-2.35,0,-.34),.024,st,10);cyl((x0-.05,0,z0),(x0-2.2,0,-.33),.014,dk,8);cyl((x0+.2,0,z0+.10),(x0+1.05,.05,z0+.30),.016,st,8);cyl((x0+.95,.045,z0+.277),(x0+1.12,.055,z0+.317),.022,dk,10)
    for a in(0,2.094,4.189):box((x0-2.38,math.cos(a)*.075,-.345+math.sin(a)*.075),(.016,.075,.13),mat('brass',(.55,.36,.10),.3,.9),.004,0,(a+math.pi/2,0,.5))
    return join(o)
MOD={'dream':dream,'bagac':bagac,'volai':volai}
WHEELS={'cub':[(-.575,.2455,.2455,0,.05),(.685,.2455,.2455,0,.05)],'dream':[(-.575,.2455,.2455,0,.05),(.685,.2455,.2455,0,.05)],
'moto':[(-.5364,.2904,.29,0,.05),(.6965,.2904,.29,0,.05)],'bagac':[(-.95,.2913,.2913,'s.5',.09),(1.6765,.2904,.29,0,.05)],'truck':[(-1.425,.358,.347,'s.83',.25),(1.664,.358,.347,'s.83',.25)]}
