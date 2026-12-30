"""Turn Microsoft Rocketbox avatars and motions into the game's compact format (run with Blender's bpy module).
usage: python people.py <rocketbox/Assets> <outdir> avatar NAME...   |   python people.py <Assets> <outdir> clips"""
import bpy,sys,glob,json,os,math,numpy as np
from mathutils import Matrix,Vector
from PIL import Image
A,OUT,MODE,*ARG=sys.argv[1:]
J=['Pelvis','Spine','Spine1','Spine2','Neck','Head','MJaw','L Clavicle','L UpperArm','L Forearm','L Hand','R Clavicle','R UpperArm','R Forearm','R Hand','L Thigh','L Calf','L Foot','R Thigh','R Calf','R Foot']
PA=[-1,0,1,2,3,4,5,3,7,8,9,3,11,12,13,0,15,16,0,18,19]
JAW={'MJaw','MBottomLip','MTongue','LMouthBottom','RMouthBottom'}
C=Matrix(((0,-1,0,0),(0,0,1,0),(-1,0,0,0),(0,0,0,1)))   # blender z-up, facing -y  ->  y-up, facing +x
def load(p):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=p)
    return [o for o in bpy.data.objects if o.type=='ARMATURE'][0]
def norm(m):l,q,s=m.decompose();return Matrix.LocRotScale(l,q,Vector((1,1,1)))
def owner(b):                                   # map every source bone to one of the kept joints
    while b:
        n=b.name.split(' ',1)[-1]
        if n in JAW:return 6
        if n in J:return J.index(n)
        b=b.parent
    return 0
def avatar(n):
    d=glob.glob(f'{A}/Avatars/*/{n}')[0];a=load(f'{d}/Export/{n}.fbx');bpy.context.view_layer.update()
    pre=next(b.name for b in a.data.bones if b.name.endswith(' Pelvis'))[:-6]
    W=a.matrix_world;rest=[norm(C@W@a.data.bones[pre+j].matrix_local) for j in J];own={b.name:owner(b) for b in a.data.bones}
    me=max((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:len(o.data.polygons))
    # one atlas: body left, head top right, hair and lashes bottom right
    AT=Image.new('RGBA',(2048,1024));box={'body':(0,0,1024,1024),'head':(1024,0,2048,704),'opacity':(1024,704,2048,1024)};slot=[]
    for m in me.data.materials:
        k=next(k for k in box if k in m.name.lower());slot.append(box[k]);f=glob.glob(f'{d}/Textures/*_{k}_color.tga')
        x0,y0,x1,y1=box[k];im=Image.open(f[0]).convert('RGBA');
        if k!='opacity':im.putalpha(255)
        AT.paste(im.resize((x1-x0,y1-y0),Image.LANCZOS),(x0,y0))
    AT.save(f'{OUT}/{n}.webp',quality=80,method=6,alpha_quality=80)
    meta={'pelvis':rest[0].translation.y,'rest':[],'lod':[]};blob=b''
    for i,m in enumerate(rest):
        l=(rest[PA[i]].inverted()@m) if PA[i]>=0 else m;t,q,_=l.decompose();meta['rest'].append([round(v,5) for v in (*t,q.x,q.y,q.z,q.w)])
    for lod,ratio in((0,1),(1,.17)):
        bpy.ops.object.select_all(action='DESELECT');o=me.copy();o.data=me.data.copy();bpy.context.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
        for m in list(o.modifiers):o.modifiers.remove(m)
        if ratio<1:
            q=o.modifiers.new('d','DECIMATE');q.ratio=ratio;q.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
        M=o.data;M.calc_loop_triangles();uv=M.uv_layers[0].data;Mw=C@o.matrix_world;Nm=Mw.to_3x3().inverted().transposed();vg=[own.get(g.name,0) for g in o.vertex_groups];V={};P=[];Nn=[];U=[];I=[];w=[];ix=[]
        for t in M.loop_triangles:
            for k,li in enumerate(t.loops):
                vi=M.loops[li].vertex_index;u=uv[li].uv;x0,y0,x1,y1=slot[t.material_index];nn=(Nm@Vector(t.split_normals[k])).normalized();uu=min(max(u[0]-math.floor(u[0]) if not 0<=u[0]<=1 else u[0],.002),.998);vv=min(max(u[1]-math.floor(u[1]) if not 0<=u[1]<=1 else u[1],.002),.998)
                kk=(vi,round(uu,4),round(vv,4),t.material_index,round(nn.x,1),round(nn.y,1),round(nn.z,1));r=V.get(kk)
                if r is None:
                    r=V[kk]=len(P);P.append((Mw@M.vertices[vi].co)[:]);Nn.append(nn[:]);U.append(((x0+uu*(x1-x0))/2048,(y0+(1-vv)*(y1-y0))/1024));c={}
                    for g in M.vertices[vi].groups:c[vg[g.group]]=c.get(vg[g.group],0)+g.weight
                    s=sorted(c.items(),key=lambda x:-x[1])[:4] or [(0,1)];s+=[(0,0)]*(4-len(s));T=sum(x[1] for x in s) or 1;I.append([x[0] for x in s]);w.append([round(x[1]/T*255) for x in s])
                ix.append(r)
        P=np.array(P,'f4');parts=[(P/2.2*32767).round().astype('<i2'),(np.array(Nn)*127).round().astype('i1'),(np.array(U)*65535).round().astype('<u2'),np.array(I,'u1'),np.array(w,'u1'),np.array(ix,'<u2')];off=[]
        for p in parts:
            while len(blob)%4:blob+=b'\0'
            off.append(len(blob));blob+=p.tobytes()
        meta['lod'].append({'v':len(P),'i':len(ix),'o':off});meta['h']=max(meta.get('h',0),round(float(P[:,1].max()),3))
    open(f'{OUT}/{n}.bin','wb').write(blob);json.dump(meta,open(f'{OUT}/{n}.json','w'),separators=(',',':'));print('OK',n,meta['lod'][0]['v'],meta['lod'][0]['i']//3,meta['lod'][1]['i']//3,meta['h'],len(blob)//1000,os.path.getsize(f'{OUT}/{n}.webp')//1000)
CL={'idle':('static','idle_neutral_01',150,1),'look':('static','idle_look_around_01',150,1),'talk':('static','gestic_talk_neutral_02',150,1),'talk2':('static','gestic_talk_relaxed_01',150,1),'listen':('static','gestic_listen_accept_01',75,1),'wave':('static','wave_01',60,0),'laugh':('static','gestic_laugh_low',75,0),'phone':('static','cell_phone_talk_01',120,1),'sit':('static','sit_chair_idle_neutral_01',120,1),'sit2':('static','sit_chair_idle_look_around',120,1),'walk':('xy','walk_neutral',60,2),'stroll':('xy','walk_slow_01',60,2),'run':('xy','run_slow_01',40,2),'flee':('xy','run_fast_01',30,2),'crouch':('static','crouch_idle',75,1),'angry':('static','gestic_talk_angry_01',75,1)}
def clips():
    out={};blob=b'';FPS=15
    for s in 'mf':
        for c,(kind,name,mx,loop) in CL.items():
            f=(glob.glob(f'{A}/Animations/*_{kind}/{s}_{name}.max.fbx')+glob.glob(f'{A}/Animations/*/{s}_{name}.max.fbx'))[0];a=load(f);sc=bpy.context.scene;act=a.animation_data.action;f0,f1=act.frame_range;fps=sc.render.fps;W=a.matrix_world.copy()
            ph={'m':.895,'f':.919}[s];n=min(mx,int((f1-f0)/fps*FPS)+1);Q=np.zeros((n,len(J),4));T=np.zeros((n,3))
            for k in range(n):
                t=f0+k*fps/FPS;sc.frame_set(int(t),subframe=t-int(t));W=a.matrix_world;m=[norm(C@W@a.pose.bones['Bip01 '+j].matrix) for j in J]
                for i in range(len(J)):
                    l=(m[PA[i]].inverted()@m[i]) if PA[i]>=0 else m[i];q=l.to_quaternion();q=np.array((q.x,q.y,q.z,q.w));
                    if k and np.dot(q,Q[k-1,i])<0:q=-q
                    Q[k,i]=q
                T[k]=m[0].translation
            sp=0;turn=0
            if loop==2:
                v=T[-1]-T[0];turn=math.atan2(-v[2],v[0]);sp=math.hypot(v[0],v[2])/((n-1)/FPS);best=(9,n-1)   # find the frame where the gait repeats
                for k in range(10,n):
                    e=float(np.mean(1-np.abs((Q[k]*Q[0]).sum(-1)))+np.mean(1-np.abs((Q[k-1]*Q[-0]).sum(-1)))*.0)
                    if e<best[0]*.7:best=(e,k)
                n=best[1];lin=np.outer(np.arange(len(T)),v/(len(T)-1));T=T-lin;Q=Q[:n];T=T[:n]
            if loop:                              # ease the end back into the first frame
                m=min(8 if loop==1 else 3,n//3)
                for k in range(m):
                    w=(k+1)/(m+1);w=w*w*(3-2*w);i=n-m+k;q0=Q[0]*np.where((Q[0]*Q[i]).sum(-1,keepdims=True)<0,-1,1);q=Q[i]*(1-w)+q0*w;Q[i]=q/np.linalg.norm(q,axis=-1,keepdims=True);T[i]=T[i]*(1-w)+T[0]*w
            T[:,0]-=T[:,0].mean();T[:,2]-=T[:,2].mean();T/=ph
            out[f'{s}_{c}']={'o':len(blob),'n':n,'sp':round(sp,3),'turn':round(turn,3),'loop':int(loop>0)};blob+=(Q*32767).round().astype('<i2').tobytes()+(T*8000).round().astype('<i2').tobytes()
            while len(blob)%4:blob+=b'\0'
            print(s,c,n,round(sp,2),round(turn,2),round(ph,3),flush=True)
    open(f'{OUT}/clips.bin','wb').write(blob);json.dump({'joints':J,'parent':PA,'clips':out},open(f'{OUT}/clips.json','w'),separators=(',',':'));print(len(blob))
if MODE=='clips':clips()
else:
    for n in ARG:avatar(n)
