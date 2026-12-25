"""Optional rebuild of CC0 material library. The .blend includes embedded images."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,subprocess,sys,json
tmp=Path(sys.argv[1])
out=Path(__file__).resolve().parent.parent/'textures'
out.mkdir(exist_ok=True)
def get(url,p,expected=None):
    if p.exists() and (expected is None or hashlib.md5(p.read_bytes()).hexdigest()==expected):
        return
    assert url.startswith(('https://api.polyhaven.com/','https://dl.polyhaven.org/'))
    subprocess.run(['curl','--fail','--proto','=https','--silent','--show-error','--retry','2','--max-time','55','-A','HEZBinjiangSurveyModel/1.0',url,'-o',str(p)],check=True)
    if expected: assert hashlib.md5(p.read_bytes()).hexdigest()==expected,url
get('https://api.polyhaven.com/assets?t=textures',tmp/'textures.json')
catalog=json.loads((tmp/'textures.json').read_text())
textures={'brick_wall_001':2,'red_bricks_04':1,'granite_tile':1,'concrete_pavement':1,'clean_asphalt':1,'white_plaster_02':1,'concrete_floor_03':1,'grey_roof_tiles':2,'leafy_grass':2,'rubberized_track':1,'japanese_camphor_bark':1,'grass_ground':1,'concrete_wall_004':1}
def fetch(name):
    try:
        files=tmp/(name+'.json')
        get('https://api.polyhaven.com/files/'+name,files)
        info=json.loads(files.read_text())
        for k,s in [('Diffuse','color'),('nor_gl','nor'),('Rough','rough')]:
            res=str(textures[name] if s!='rough' else 1)+'k'
            a=info[k][res]['jpg']
            get(a['url'],out/(name+'_'+s+'.jpg'),a['md5'])
        print(name,'verified',flush=True)
    except Exception as e: print('Unavailable:',name,e,flush=True)
with ThreadPoolExecutor(4) as pool: list(pool.map(fetch,textures))
manifest={k:{'authors':catalog[k]['authors'],'size_mm':catalog[k]['dimensions'],'url':'https://polyhaven.com/a/'+k,'license':'CC0'} for k in textures if (out/(k+'_color.jpg')).exists()}
(out/'credits.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False))
