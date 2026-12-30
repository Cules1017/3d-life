"""Bake open-licence vehicle and prop models into one mesh + one atlas each (run with Blender's bpy module).
usage: python vehicles.py <glbdir> <outdir> NAME..."""
import bpy,sys,json,math,os,re,numpy as np
from mathutils import Matrix,Vector,Euler
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import vn_vehicles as VN
SRC,OUT,*ARG=sys.argv[1:]
# name: file, heading of the model's front (degrees about up), length in metres along it, faces near, faces far, objects to skip, paint material, texture size
S={'scooter':('2205f4e6',90,1.72,20000,2600,None,'Main',1024),'moto':('c8c2a4c0',90,1.98,20000,2600,'^ground',None,1024),'vespa':('5e9b5072',90,1.8,3500,1500,'Socle','Vespa',1024),
'moped':('bb7549d8',-90,1.7,20000,2600,None,None,1024),'truck':('663a0953',0,5.6,15000,2400,None,'bodycolor',1024),'sedan':('87208c27',90,4.62,13000,2400,None,'Clearcoat',1024),
'suv':('7674a3bd',90,4.5,16000,2600,None,'varnish',1024),'van':('5c0007c0',135,3.5,16000,2600,None,None,1024),'longtail':('35038e5b',90,8.6,5600,1500,None,None,1024),'sampan':('77ac6ee9',0,4.6,1538,700,None,None,512),
'cow':('99d333e3',90,2.3,4800,900,None,None,512),'dog':('c421cc55',90,1.12,4200,700,None,None,512),'nmax':('1f4fbaac',90,1.95,20000,2600,None,'Color_A01',1024),'cub':('e7e30555',-90,1.86,22000,2800,None,None,1024),'dream':('e7e30555',-90,1.86,24000,2800,None,'^paint',1024),'bagac':('c8c2a4c0',90,1.98,24000,3200,'^ground','^paint',1024),'volai':('5e9b5072',0,8.4,9000,1400,None,'^paint',1024),'hat':('4eed68df',0,.44,1500,300,None,None,256),'jar':('08f6ae0f',0,.55,1400,300,None,None,256)}
over=json.load(open('veh.json')) if os.path.exists('veh.json') else {}
def emit(m,what):                                # rewrite a material as pure emission of one of its channels
    nt=m.node_tree;P=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None);O=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output) if any(n.type=='OUTPUT_MATERIAL' for n in nt.nodes) else nt.nodes.new('ShaderNodeOutputMaterial')
    E=nt.nodes.new('ShaderNodeEmission');
    def feed(inp,sock):
        if inp.is_linked:nt.links.new(inp.links[0].from_socket,sock)
        else:
            v=inp.default_value;f=isinstance(v,float);sock.default_value=((v,v,v,1) if f else v) if hasattr(sock.default_value,'__len__') else (v if f else v[0])
    if P:
        al=P.inputs['Alpha'];gl=(not al.is_linked and al.default_value<.75) or P.inputs['Transmission Weight'].default_value>.4 or re.search('glass|window',m.name,re.I) and not P.inputs['Base Color'].is_linked
        if what=='c':
            if gl:E.inputs[0].default_value=(.018,.024,.028,1)
            else:feed(P.inputs['Base Color'],E.inputs[0])
        else:
            c=nt.nodes.new('ShaderNodeCombineColor');nt.links.new(c.outputs[0],E.inputs[0])
            if gl:c.inputs[0].default_value=.06;c.inputs[1].default_value=0
            else:feed(P.inputs['Roughness'],c.inputs[0]);feed(P.inputs['Metallic'],c.inputs[1])
    else:
        B=next((x for x in nt.nodes if x.type in('EMISSION','BSDF_DIFFUSE') and x!=E),None)
        if what=='c' and B:feed(B.inputs[0],E.inputs[0])
        else:E.inputs[0].default_value=(.45,0,0,1) if what=='r' else (.5,.5,.5,1)
    nt.links.new(E.outputs[0],O.inputs[0])
def run(n):
    f,h,LEN,F0,F1,skip,paint,TS=S[n];h,LEN=over.get(n,[h,LEN])[:2];flip=over.get(n,[0,0,None])[2] if len(over.get(n,[]))>2 else None
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f'{SRC}/{f}.glb');sc=bpy.context.scene;bpy.context.view_layer.update()
    O=[o for o in sc.objects if o.type=='MESH' and not o.name.startswith('Icosphere') and not(skip and (re.search(skip,o.name) or any(m and re.search(skip,m.name) for m in o.data.materials)))]
    for o in O:
        M=o.matrix_world.copy();o.data=o.data.copy();o.parent=None;o.matrix_world=Matrix();o.data.transform(M);
        if M.determinant()<0:o.data.flip_normals()
        for md in list(o.modifiers):o.modifiers.remove(md)
        o.vertex_groups.clear()
    bpy.ops.object.select_all(action='DESELECT')
    for o in O:o.select_set(True)
    bpy.context.view_layer.objects.active=O[0];bpy.ops.object.join();o=O[0]
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.delete_loose();bpy.ops.object.mode_set(mode='OBJECT');me=o.data
    for u in list(me.uv_layers)[1:]:me.uv_layers.remove(u)
    if len(me.uv_layers)==0:me.uv_layers.new()
    R=Matrix.Rotation(math.radians(h),4,'Z')
    if flip:R=R@Euler([math.radians(x) for x in flip]).to_matrix().to_4x4()
    me.transform(R);P=np.array([v.co[:] for v in me.vertices]);lo,hi=P.min(0),P.max(0);s=LEN/(hi[0]-lo[0]);me.transform(Matrix.Scale(s,4)@Matrix.Translation((-(lo[0]+hi[0])/2,-(lo[1]+hi[1])/2,-lo[2])))
    if n in VN.MOD:
        VN.NEW.clear();o=VN.MOD[n](o);me=o.data;P=np.array([v.co[:] for v in me.vertices]);me.transform(Matrix.Translation((0,0,-P[:,2].min())) if n!='volai' else Matrix())
    def dec(k):
        if len(me.polygons)>k*1.05:q=o.modifiers.new('d','DECIMATE');q.ratio=k/len(me.polygons);bpy.ops.object.modifier_apply(modifier='d')
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=.0004);bpy.ops.object.mode_set(mode='OBJECT');dec(F0);me=o.data
    bpy.ops.object.shade_smooth_by_angle(angle=.7)
    nu=me.uv_layers.new(name='bake');me.uv_layers.active=nu;nu.active_render=False;me.uv_layers[0].active_render=True
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.0015,area_weight=.3);bpy.ops.object.mode_set(mode='OBJECT')
    sc.render.engine='CYCLES';sc.cycles.samples=1;sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.bake.margin=4;mats=[m for m in me.materials if m]
    def bake(kind,size,smp=1):
        im=bpy.data.images.new('b'+kind,size,size,float_buffer=False);im.colorspace_settings.name='sRGB' if kind=='c' else 'Non-Color'
        for m in mats:
            m.use_nodes=True
            if kind!='a':emit(m,kind)
            t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;[setattr(x,'select',False) for x in m.node_tree.nodes];t.select=True;m.node_tree.nodes.active=t
        sc.cycles.samples=smp;bpy.ops.object.bake(type='AO' if kind=='a' else 'EMIT');a=np.array(im.pixels[:],'f4').reshape(size,size,4)[::-1,:,:3];return (np.clip(a,0,1)*255).round().astype('u1')
    orig=[m.copy() for m in mats];
    r=bake('r',TS//2);
    for i,m in enumerate(orig):me.materials[i]=m
    mats=orig;c=bake('c',TS);a=bake('a',TS//2,24);r[...,2]=a[...,0]
    Image.fromarray(c).save(f'{OUT}/{n}.webp',quality=84,method=6);Image.fromarray(r).save(f'{OUT}/{n}_m.webp',quality=80,method=6)
    # islands -> wheels
    N=len(me.vertices);par=list(range(N))
    def fd(x):
        while par[x]!=x:par[x]=par[par[x]];x=par[x]
        return x
    for e in me.edges:
        x,y=fd(e.vertices[0]),fd(e.vertices[1])
        if x!=y:par[x]=y
    P=np.array([v.co[:] for v in me.vertices]);root=np.array([fd(i) for i in range(N)]);isl={}
    for i,k in enumerate(root):isl.setdefault(k,[]).append(i)
    W=[]
    for k,L in isl.items():
        q=P[L];a_,b_=q.min(0),q.max(0);d=b_-a_
        if .24<d[2]<1.0 and abs(d[0]-d[2])<.09*d[2] and a_[2]<.22 and d[1]<.6*d[2]:
            cx=((a_+b_)/2)
            if not any(abs(w[0]-cx[0])<.15 for w in W):W.append([cx[0],cx[2],d[2]/2])
    W.sort();W=W[:3];wh=np.zeros(N,'u1')
    for k,L in isl.items():
        q=P[L];cc=(q.min(0)+q.max(0))/2;d=q.max(0)-q.min(0)
        for i,w in enumerate(W):
            if abs(cc[0]-w[0])<.03 and abs(cc[2]-w[1])<.03 and max(d[0],d[2])/2<=w[2]*1.03:wh[L]=i+1
    if n in VN.WHEELS:
        W=[[w[0],w[1],w[2]] for w in VN.WHEELS[n]];wh[:]=0
        for i,(x,z,r,y,hw) in enumerate(VN.WHEELS[n]):wh[((P[:,0]-x)**2+(P[:,2]-z)**2<(r*1.03)**2)&((np.abs(np.abs(P[:,1])-float(y[1:]))<hw) if isinstance(y,str) else np.abs(P[:,1]-y)<hw)]=i+1
    at=me.attributes.new('wh','INT','POINT');at.data.foreach_set('value',wh.astype('i4'))
    pm=np.array([1 if paint and m and re.search(paint,m.name) else 0 for m in me.materials]);meta={'w':[[round(float(x),4) for x in w] for w in W],'lod':[],'size':[round(float(x),3) for x in (P.max(0)-P.min(0))]};blob=b''
    for F in (None,F1):
        if F:
            if len(me.polygons)>F*1.3:bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=.009);bpy.ops.object.mode_set(mode='OBJECT')
            dec(F);me=o.data
        me.calc_loop_triangles();uv=me.uv_layers['bake'].data;wv=[x.value for x in me.attributes['wh'].data];V={};A=[[],[],[],[]];ix=[]
        for t in me.loop_triangles:
            for k,li in enumerate(t.loops):
                vi=me.loops[li].vertex_index;u=uv[li].uv;nn=Vector(t.split_normals[k]);kk=(vi,round(u[0],4),round(u[1],4),round(nn.x,1),round(nn.y,1),round(nn.z,1));r=V.get(kk)
                if r is None:r=V[kk]=len(A[0]);p=me.vertices[vi].co;A[0].append((p.x,p.z,-p.y));A[1].append((nn.x,nn.z,-nn.y));A[2].append((u[0],1-u[1]));A[3].append((int(round(wv[vi])),255*int(pm[t.material_index]) if len(pm) else 0,0,0))
                ix.append(r)
        p=np.array(A[0],'f4');sc_=float(np.abs(p).max());off=[]
        for q in ((p/sc_*32767).round().astype('<i2'),(np.array(A[1])*127).round().astype('i1'),(np.clip(np.array(A[2]),0,1)*65535).round().astype('<u2'),np.array(A[3],'u1'),np.array(ix,'<u4' if len(p)>65535 else '<u2')):
            while len(blob)%4:blob+=b'\0'
            off.append(len(blob));blob+=q.tobytes()
        meta['lod'].append({'v':len(p),'i':len(ix),'o':off,'s':round(sc_,5)})
    open(f'{OUT}/{n}.bin','wb').write(blob);json.dump(meta,open(f'{OUT}/{n}.json','w'),separators=(',',':'));print('OK',n,meta['size'],'wheels',meta['w'],[l['i']//3 for l in meta['lod']],len(blob)//1000,os.path.getsize(f'{OUT}/{n}.webp')//1000,flush=True)
for n in ARG:
    try:run(n)
    except Exception as e:import traceback;traceback.print_exc();print('ERR',n,e,flush=True)
