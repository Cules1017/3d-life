# Downloads every open dataset the world is built from into data/raw (about 70 MB, about a minute).
import os,sys,json,subprocess,urllib.request,numpy as np,rasterio
from concurrent.futures import ThreadPoolExecutor
from rasterio.warp import transform_bounds
from rasterio.windows import from_bounds
from rasterio.enums import Resampling
here=os.path.dirname(os.path.abspath(__file__));os.makedirs('data/raw',exist_ok=True);os.chdir('data/raw')
os.environ['GDAL_DISABLE_READDIR_ON_OPEN']='EMPTY_DIR'
if os.environ.get('CA_BUNDLE'):os.environ['CURL_CA_BUNDLE']=os.environ['CA_BUNDLE']
BB=(105.0428,10.7536,105.1444,10.8535)
def overture(x):
    t,k=x;subprocess.run([sys.executable,os.path.join(here,'fetch_overture.py'),t,k,f'ov_{k}.geojson'],check=True)
def sentinel(s): # dry season (rice) and flood season scenes, both cloud free here
    d=s.split('_')[2];b=f'/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/48/P/WS/{d[:4]}/{int(d[4:6])}/{s}/';o=[]
    for n in('TCI','B08'):
        with rasterio.open(b+n+'.tif') as r:o.append(r.read(window=from_bounds(*transform_bounds('EPSG:4326',r.crs,*BB),r.transform)))
    np.savez_compressed('s2_'+d,tci=o[0],nir=o[1][0]);print('sentinel',d)
def heights(): # Google Open Buildings 2.5D Temporal, 2023
    G='https://storage.googleapis.com/open-buildings-temporal-data/v1/'
    m=json.load(urllib.request.urlopen(G+'manifests/31_EPSG_32648_2023_06_30.json'));X0,Y0,X1,Y1=504677,1188735,515788,1199785;R=2.0
    W,H=int((X1-X0)/R),int((Y1-Y0)/R);out=np.zeros((2,H,W),'float32');jobs=[]
    for s in m['tilesets'][0]['sources']:
        a,d=s['affineTransform'],s['dimensions'];x0,y1=a['translateX'],a['translateY'];x1,y0=x0+d['width']*.5,y1-d['height']*.5
        if x0<X1 and x1>X0 and y0<Y1 and y1>Y0:
            ax,bx,ay,by=max(x0,X0),min(x1,X1),max(y0,Y0),min(y1,Y1)
            jobs+=[(s['uris'][0],ax+(bx-ax)*i/6,ax+(bx-ax)*(i+1)/6,ay+(by-ay)*j/6,ay+(by-ay)*(j+1)/6) for i in range(6) for j in range(6)]
    def f(j):
        u,ax,bx,ay,by=j;c0,c1,r0,r1=round((ax-X0)/R),min(W,round((bx-X0)/R)),round((Y1-by)/R),min(H,round((Y1-ay)/R))
        with rasterio.open('/vsicurl/'+G+'geotiffs/31'+u) as r:out[:,r0:r1,c0:c1]=np.nan_to_num(r.read([2,3],window=from_bounds(ax,ay,bx,by,r.transform),out_shape=(2,r1-r0,c1-c0),resampling=Resampling.average))
    with ThreadPoolExecutor(16) as ex:list(ex.map(f,jobs))
    np.savez_compressed('heights',h=out[0],p=out[1],o=[X0,Y1,R]);print('heights ok')
with ThreadPoolExecutor(5) as ex:
    F=[ex.submit(overture,x) for x in(('buildings','building'),('transportation','segment'),('base','water'),('base','land_use'),('base','infrastructure'),('places','place'))]
    F+=[ex.submit(sentinel,s) for s in('S2C_48PWS_20260315_0_L2A','S2C_48PWS_20261110_0_L2A')]+[ex.submit(heights)]
    for f in F:f.result()
