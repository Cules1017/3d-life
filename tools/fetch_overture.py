# Reads one Overture type straight from the official public S3 bucket.
import sys,os,json,re,time,urllib.request
from concurrent.futures import ThreadPoolExecutor
import pyarrow.fs as pf, pyarrow.parquet as pq, pyarrow.compute as pc, pyarrow as pa
from shapely import wkb
theme,typ,out=sys.argv[1:4]; REL='2026-12-16.0'
W,S,E,N=105.0428,10.7536,105.1444,10.8535
fs=pf.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy'),**({'tls_ca_file_path':os.environ['CA_BUNDLE']} if os.environ.get('CA_BUNDLE') else {}))
files=[f.path for f in fs.get_file_info(pf.FileSelector(f'overturemaps-us-west-2/release/{REL}/theme={theme}/type={typ}')) if f.path.endswith('.parquet')]
t0=time.time()
def scan(p):
    f=pq.ParquetFile(fs.open_input_file(p)); md=f.metadata; idx={}
    for i in range(md.num_columns): idx[md.schema.column(i).path]=i
    hit=[]
    for g in range(md.num_row_groups):
        r=md.row_group(g); s=lambda c:r.column(idx['bbox.'+c]).statistics
        a=[s(c) for c in('xmin','xmax','ymin','ymax')]
        if any(x is None or not x.has_min_max for x in a) or (a[0].min<=E and a[1].max>=W and a[2].min<=N and a[3].max>=S): hit.append(g)
    if not hit: return []
    rows=[]
    for g in hit:
        bb=f.read_row_group(g,columns=['bbox'])['bbox'].combine_chunks()
        m=pc.and_(pc.and_(pc.less_equal(bb.field('xmin'),E),pc.greater_equal(bb.field('xmax'),W)),pc.and_(pc.less_equal(bb.field('ymin'),N),pc.greater_equal(bb.field('ymax'),S)))
        if pc.sum(m).as_py(): rows+=f.read_row_group(g).filter(m).to_pylist()
    return rows
with ThreadPoolExecutor(24) as ex: rows=[r for x in ex.map(scan,files) for r in x]
fe=[]
for r in rows:
    g=wkb.loads(r.pop('geometry')); r.pop('bbox',None)
    fe.append({'type':'Feature','geometry':g.__geo_interface__,'properties':{k:v for k,v in r.items() if v is not None}})
json.dump({'type':'FeatureCollection','features':fe},open(out,'w'),default=str,ensure_ascii=False)
print(typ,'files',len(files),'features',len(fe),f'{time.time()-t0:.0f}s')
