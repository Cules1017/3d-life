"""Turn very detailed tree scans into game trees: light near mesh with leaf-cluster cards, plus two-view impostors for the distance.
usage: python trees.py <polyhaven dir> <objaverse glb dir> <outdir> NAME..."""
import bpy,sys,json,os,glob,re,math,random,numpy as np
from mathutils import Matrix,Vector
from PIL import Image
PH,OB,OUT,*ARG=sys.argv[1:]
# name: source, height in metres, leaf material, clump radius (fraction of height) or None to keep the mesh, clumps, wood faces, leaf faces kept
S={'gum':('tree_small_02',15,'_le',.085,95,1500),'mango':('island_tree_01',9.5,'_l(eaves|eaf)?$|leaves',.10,120,1500),'bamboo':('d0161434',9,'Leaf',.12,90,2600),
'coconut':('26e787f2',11,'Tree_[2]',None,0,3600),'palm':('2b959f88',12.5,'Leaf',None,0,5200),'banana':('85695b82',3.6,'Tree_[12]',None,0,2600),'fern':('fern_02',.75,'fern',None,0,1100)}
def img(nt,name):
    P=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None);
    if not P or not P.inputs[name].is_linked:return None
    q=[P.inputs[name].links[0].from_node];seen=set()
    while q:
        n=q.pop(0)
        if n in seen:continue
        seen.add(n)
        if n.type=='TEX_IMAGE' and n.image:return n.image
        q+=[l.from_node for i in n.inputs for l in i.links]
def pil(im,size):
    w,h=im.size;a=np.array(im.pixels[:],'f4').reshape(h,w,4)[::-1];return Image.fromarray((np.clip(a,0,1)*255).round().astype('u1'),'RGBA').resize(size,Image.LANCZOS)
def bleed(im):                                   # push colour under transparent texels so mip-maps have no dark fringe
    a=np.array(im).astype('f4');al=a[...,3:]/255;acc=a[...,:3]*al;w=al.copy();o=np.array(Image.fromarray(a.astype('u1')))
    base=(acc.sum((0,1))/max(w.sum(),1));c=a[...,:3].copy();r=1;cur=acc;cw=w
    small=[(acc,w)]
    for k in range(1,6):
        s=Image.fromarray((np.dstack([a[...,:3]*al,al*255])).clip(0,255).astype('u1'),'RGBA').resize((im.width>>k,im.height>>k),Image.BOX).resize(im.size,Image.BILINEAR);s=np.array(s).astype('f4');sw=s[...,3:]/255;f=np.where(sw>.01,s[...,:3]/np.maximum(sw,.01),base);m=(w<.02)&(sw>.01);c=np.where(m,f,c);w=np.maximum(w,sw*m)
    c=np.where(w<.02,base,c);return Image.fromarray(np.dstack([c.clip(0,255),a[...,3]]).astype('u1'),'RGBA')
def cam(sc,c,d,scale,res):
    k=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(k);sc.camera=k;k.data.type='ORTHO';k.data.ortho_scale=scale;k.location=c+d*50;k.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();k.data.clip_end=200;sc.render.resolution_x,sc.render.resolution_y=res
def shot(sc,n):sc.render.filepath=f'/tmp/_{n}.png';bpy.ops.render.render(write_still=True);return Image.open(f'/tmp/_{n}.png').convert('RGBA')
def run(n):
    src,H,leaf,cr,cn,wf=S[n];bpy.ops.wm.read_factory_settings(use_empty=True);f=glob.glob(f'{PH}/{src}/*.gltf');bpy.ops.import_scene.gltf(filepath=f[0] if f else f'{OB}/{src}.glb');sc=bpy.context.scene;bpy.context.view_layer.update()
    O=[o for o in sc.objects if o.type=='MESH' and not re.search('Grass|Icosphere',o.name) and (n!='fern' or o.name=='fern_02_b')]
    for o in list(sc.objects):
        if o not in O and o.type=='MESH':bpy.data.objects.remove(o)
    for o in O:M=o.matrix_world.copy();o.data=o.data.copy();o.parent=None;o.matrix_world=Matrix();o.data.transform(M)
    bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in O];bpy.context.view_layer.objects.active=O[0]
    if len(O)>1:bpy.ops.object.join()
    o=O[0];me=o.data;P=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',P);P=P.reshape(-1,3);lo,hi=P.min(0),P.max(0);low=P[P[:,2]<lo[2]+.03*(hi[2]-lo[2])].mean(0);s=H/(hi[2]-lo[2]);me.transform(Matrix.Scale(s,4)@Matrix.Translation((-low[0],-low[1],-lo[2])));P=(P-[low[0],low[1],lo[2]])*s;lo,hi=P.min(0),P.max(0)
    isl=np.array([bool(m and re.search(leaf,m.name)) for m in me.materials]);mi=np.empty(len(me.polygons),'i4');me.polygons.foreach_get('material_index',mi);
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=1.25
    sc.render.engine='CYCLES';sc.render.film_transparent=True;sc.cycles.samples=24;sc.cycles.max_bounces=3;sc.cycles.transparent_max_bounces=16;sc.view_settings.view_transform='Standard';sc.render.threads_mode='FIXED';sc.render.threads=2;sc.cycles.use_denoising=False
    # impostor: two side views and one from above
    R=max(abs(lo[0]),abs(hi[0]),abs(lo[1]),abs(hi[1]))*1.02;W=max(2*R,H*1.02);AT=Image.new('RGBA',(1024,512))
    for k,d in enumerate((Vector((0,-1,0)),Vector((1,0,0)))):cam(sc,Vector((0,0,W/2-.005*H)),d,W,(512,512));AT.paste(shot(sc,n+str(k)),(k*512,0))
    bleed(AT).save(f'{OUT}/{n}_far.webp',quality=82,alpha_quality=85,method=6);meta={'far':round(W,3),'h':H,'parts':[]};blob=b''
    clumps=[]
    if cr:                                       # leaf cluster card from a dense piece of the canopy
        lf=np.nonzero(isl[mi])[0];random.seed(4);cen=np.empty(len(me.polygons)*3,'f4');me.polygons.foreach_get('center',cen);cen=cen.reshape(-1,3);L=cen[lf];r=cr*H;pick=L[np.random.RandomState(2).choice(len(L),4000,False)];cnt=[(np.abs(L[::max(1,len(L)//20000)]-p).max(1)<r*.7).sum() for p in pick[:400]];cards=Image.new('RGBA',(1024,512));order=np.argsort(cnt)[::-1]
        keep=pick[order[2]],pick[order[60]];hidden=o
        for k,q in enumerate(keep):
            d2=np.linalg.norm(cen-q,axis=1);sel=np.nonzero(d2<r*.98)[0];nm=me.copy();import bmesh;bm=bmesh.new();bm.from_mesh(nm);bm.faces.ensure_lookup_table();ks=np.zeros(len(bm.faces),bool);ks[sel]=1
            bmesh.ops.delete(bm,geom=[x for x,y in zip(bm.faces,ks) if not y],context='FACES');bm.to_mesh(nm);bm.free();ob=bpy.data.objects.new('cl',nm);sc.collection.objects.link(ob);o.hide_render=True;cam(sc,Vector(q),Vector((.2,-1,.15)).normalized(),r*2,(512,512));cards.paste(shot(sc,n+'c'+str(k)),(k*512,0));ob.hide_render=True
        bleed(cards).save(f'{OUT}/{n}_leaf.webp',quality=84,alpha_quality=88,method=6);o.hide_render=False
        rs=np.random.RandomState(7);pool=L[rs.choice(len(L),min(len(L),9000),False)];dist=np.full(len(pool),1e9);i=int(np.argmax(pool[:,2]))
        for _ in range(cn):clumps.append(pool[i]);dist=np.minimum(dist,np.linalg.norm(pool-pool[i],axis=1));i=int(np.argmax(dist*(1+.25*rs.rand(len(pool)))))
    def put(P_,N_,U_,I_,tex,al):
        nonlocal blob;P_=np.array(P_,'f4');sc_=float(np.abs(P_).max());off=[]
        for q in ((P_/sc_*32767).round().astype('<i2'),(np.array(N_)*127).round().astype('i1'),np.array(U_,'<f4'),np.array(I_,'<u2')):
            while len(blob)%4:blob+=b'\0'
            off.append(len(blob));blob+=q.tobytes()
        meta['parts'].append({'v':len(P_),'i':len(I_),'o':off,'s':round(sc_,5),'t':tex,'a':al})
    # solid parts
    for gi,g in enumerate(me.materials):
        if g is None or (cr and isl[gi]) or not (mi==gi).any():continue
        import bmesh;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.delete(bm,geom=[x for x in bm.faces if x.material_index!=gi],context='FACES');nm=bpy.data.meshes.new('p');bm.to_mesh(nm);bm.free();ob=bpy.data.objects.new('p',nm);sc.collection.objects.link(ob);bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
        tot=len(nm.polygons);want=wf*(tot/max(1,(~isl[mi]).sum() if cr else len(mi)))
        if tot>want:
            if cr:bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=(.004 if n=='gum' else .0005)*H);bpy.ops.object.mode_set(mode='OBJECT')
            tot=len(ob.data.polygons);q=ob.modifiers.new('d','DECIMATE');q.ratio=min(1,want/tot);bpy.ops.object.modifier_apply(modifier='d')
        nm=ob.data;nm.calc_loop_triangles();uv=nm.uv_layers[0].data;V={};P_=[];N_=[];U_=[];I_=[]
        for t in nm.loop_triangles:
            for k,li in enumerate(t.loops):
                vi=nm.loops[li].vertex_index;u=uv[li].uv;kk=(vi,round(u[0],3),round(u[1],3));r_=V.get(kk)
                if r_ is None:r_=V[kk]=len(P_);p=nm.vertices[vi].co;q=nm.vertices[vi].normal;P_.append((p.x,p.z,-p.y));N_.append((q.x,q.z,-q.y));U_.append((u[0],1-u[1]))
                I_.append(r_)
        if len(P_)>65000:print('BIG',len(P_));continue
        nt=g.node_tree;c=img(nt,'Base Color');al=img(nt,'Alpha');tn=f'{n}_{gi}.webp';sz=(512,512)
        im=pil(c,sz) if c else Image.new('RGBA',(8,8),(90,80,60,255));
        if al:
            q=np.array(pil(al,sz));im=Image.fromarray(np.dstack([np.array(im)[...,:3],q[...,3] if al==c else q[...,0]]),'RGBA');im=bleed(im)
        else:im=im.convert('RGB')
        im.save(f'{OUT}/{tn}',quality=82,alpha_quality=88,method=6);put(P_,N_,U_,I_,tn,int(bool(al)))
    if cr:
        P_=[];N_=[];U_=[];I_=[];rs=np.random.RandomState(5);C=np.array(clumps);cc=C.mean(0);r=cr*H*1.15
        for j,c in enumerate(C):
            out=c-cc;out[2]*=1.2;nn=out/ (np.linalg.norm(out)+1e-6);nn=nn*.8+np.array([0,0,.45]);nn/=np.linalg.norm(nn);yaw=rs.rand()*3.14;tilt=(rs.rand()-.5)*.9;sz=r*(.85+.4*rs.rand());uo=.5*(j%2)
            for a in (yaw,yaw+1.571):
                x=np.array([math.cos(a),math.sin(a),0])*sz;y=np.array([-math.sin(a)*math.sin(tilt),math.cos(a)*math.sin(tilt),math.cos(tilt)])*sz;b=len(P_)
                for su,sv,u,v in((-1,-1,0,1),(1,-1,1,1),(1,1,1,0),(-1,1,0,0)):p=c+x*su+y*sv;P_.append((p[0],p[2],-p[1]));N_.append((nn[0],nn[2],-nn[1]));U_.append((uo+u*.5,v))
                I_+=[b,b+1,b+2,b,b+2,b+3]
        put(P_,N_,U_,I_,f'{n}_leaf.webp',1)
    open(f'{OUT}/{n}.bin','wb').write(blob);json.dump(meta,open(f'{OUT}/{n}.json','w'),separators=(',',':'));print('OK',n,[(p['i']//3,p['t']) for p in meta['parts']],len(blob)//1000,round(W,1),flush=True)
for n in ARG:
    try:run(n)
    except Exception as e:import traceback;traceback.print_exc();print('ERR',n,e,flush=True)
