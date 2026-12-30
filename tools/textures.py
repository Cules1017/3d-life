"""Pack Poly Haven photo materials for the shaders: colour, and normal.xy + roughness in one image. usage: textures.py <dir> <out>"""
import sys,json,numpy as np
from PIL import Image
D,O=sys.argv[1:]
L='corrugated_iron_02 worn_corrugated_iron clay_roof_tiles_02 painted_plaster_wall plastered_wall_04 peeling_painted_wall concrete_wall_008 asphalt_02 concrete_floor_worn_001 brown_mud_leaves_01 leafy_grass sparse_grass brown_mud_02 old_planks_02 painted_metal_shutter gravel_road'.split();avg=[]
for i,n in enumerate(L):
    d=Image.open(f'{D}/{n}_d.jpg').convert('RGB').resize((512,512),Image.LANCZOS);a=np.asarray(d)/255.;lin=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4);avg.append([round(float(x),4) for x in lin.mean((0,1))]);d.save(f'{O}/m{i}.webp',quality=84,method=6)
    q=np.asarray(Image.open(f'{D}/{n}_n.jpg').convert('RGB').resize((512,512),Image.LANCZOS)).copy();q[...,2]=np.asarray(Image.open(f'{D}/{n}_r.jpg').convert('L').resize((512,512),Image.LANCZOS));Image.fromarray(q).save(f'{O}/n{i}.webp',quality=82,method=6)
json.dump({'names':L,'avg':avg},open(f'{O}/tex.json','w'),separators=(',',':'))
