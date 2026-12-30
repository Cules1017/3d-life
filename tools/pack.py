"""Collect converted people, vehicles, trees and materials into web/a with one manifest and the credits list.
usage: pack.py <people> <vehicles> <trees> <textures> <objaverse meta.json> <web/a>"""
import sys,json,glob,os,shutil,re
import numpy as np
from PIL import Image
P,V,T,X,M,O=sys.argv[1:];sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.makedirs(O,exist_ok=True);[os.remove(f) for f in glob.glob(O+'/*')];m={'people':{},'veh':{},'tree':{}}
def lum(n):                                        # median brightness of the paint, so a new colour keeps the baked shading
    L=json.load(open(f'{V}/{n}.json'))['lod'][0];b=open(f'{V}/{n}.bin','rb').read();U=np.frombuffer(b,'<u2',L['v']*2,L['o'][2]).reshape(-1,2)/65535;k=np.frombuffer(b,'u1',L['v']*4,L['o'][3]).reshape(-1,4)[:,1]>127
    if not k.any() or k.all():return 0
    im=np.asarray(Image.open(f'{V}/{n}.webp').convert('RGB'))/255.;q=im[(U[k,1]*(im.shape[0]-1)).astype(int),(U[k,0]*(im.shape[1]-1)).astype(int)]**2.2;return round(float(np.median(q@[.2126,.7152,.0722])),4)
for D,k in((P,'people'),(V,'veh'),(T,'tree')):
    for f in sorted(glob.glob(D+'/*.json')):
        n=os.path.basename(f)[:-5]
        if n=='clips':m['clips']=json.load(open(f));shutil.copy(D+'/clips.bin',O+'/clips.bin');continue
        m[k][n]=json.load(open(f))
        if k=='veh':m[k][n]['pl']=lum(n)
        q={'people':'p_','veh':'v_','tree':'t_'}[k]
        for g in glob.glob(f'{D}/{n}*.webp')+[f'{D}/{n}.bin']:
            b=os.path.basename(g)
            if b[len(n)] in '._':shutil.copy(g,f'{O}/{q}{b}')
m['tex']=json.load(open(X+'/tex.json'));[shutil.copy(f,O) for f in glob.glob(X+'/*.webp')]
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'vehicles.py')).read()+open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'trees.py')).read()
ids=set(re.findall(r"\('([0-9a-f]{8})'",src));C=[]
for x in json.load(open(M)):
    if x['uid'][:8] in ids:C.append({'n':x['name'].strip(),'a':x['user'],'l':{'by':'CC BY 4.0','cc0':'CC0','by-sa':'CC BY-SA 4.0'}[x['lic']],'u':x['url']})
m['credits']=C;json.dump(m,open(O+'/m.json','w'),ensure_ascii=False,separators=(',',':'));print(len(os.listdir(O)),sum(os.path.getsize(f) for f in glob.glob(O+'/*'))//1000,'kB',len(C));print([(c['n'],c['a'],c['l']) for c in C])
# one container file: the browser makes a single request and cuts it up using the table in m.json
T={};off=0
with open(O+'/all.bin','wb') as w:
    for f in sorted(os.listdir(O)):
        if f in('m.json','all.bin'):continue
        d=open(f'{O}/{f}','rb').read();T[f]=[off,len(d)];d+=b'\0'*(-len(d)%8);w.write(d);off+=len(d);os.remove(f'{O}/{f}')
m['files']=T;json.dump(m,open(O+'/m.json','w'),ensure_ascii=False,separators=(',',':'));print(len(T),'files in',off//1000,'kB')
