# -*- coding: utf-8 -*-
"""Source license-safe documentary craft photos from Wikimedia Commons.
Rejects archival book-scans / line-illustrations by measuring colour saturation,
crops to target aspect, resizes, optimizes, records attribution.
Run from project root: python fetch_images.py"""
import json, os, io, re, time
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from PIL import Image, ImageOps, ImageStat

OUT = os.path.join(os.path.dirname(__file__), 'assets', 'images')
os.makedirs(OUT, exist_ok=True)
API = 'https://commons.wikimedia.org/w/api.php'
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                    '(KHTML, like Gecko) Chrome/124.0 Safari/537.36',
      'Accept': 'image/*,*/*', 'Referer': 'https://commons.wikimedia.org/'}
s = requests.Session()
s.mount('https://', HTTPAdapter(max_retries=Retry(total=3, backoff_factor=0.8,
        status_forcelist=[429,500,502,503,504])))
TMO = 25  # per-request timeout

ASPECT = {'wide': 16/9, 'land': 4/3, 'tall': 4/5, 'square': 1/1}
BAD = ('engraving','drawing','illustration','map','plate ','sketch','painting','diagram',
       '-1900','1800s','manuscript','stamp','coin','logo','icon','book','archive','engr','lithograph')

JOBS = [
 ('hero-hands',   ['bamboo basket weaving india','cane weaving india','artisan weaving india'], 2000,'wide'),
 ('hands-band-1', ['potter wheel clay india','pottery making india','indian potter hands'], 1600,'land'),
 ('hands-band-2', ['hand embroidery india','embroidery needle india','indian woman embroidery'], 1600,'land'),
 ('craft-band',   ['handicraft india artisan','rural india craft','indian village craftsman'], 1800,'wide'),
 ('phoolwati-hero',   ['bamboo basket weaving india','bamboo craft india','cane basket india'], 2000,'wide'),
 ('phoolwati-process',['bamboo weaving india','cane weaving craft','basket weaving india'], 1200,'land'),
 ('phoolwati-g1', ['bamboo basket india','cane basket','wicker basket india'], 1000,'tall'),
 ('phoolwati-g2', ['bamboo handicraft india','bamboo products india','cane craft'], 1000,'tall'),
 ('phoolwati-piece',['cane basket india','bamboo basket','woven basket'], 900,'square'),
 ('ramlal-hero',  ['indian potter wheel','potter pottery india','village potter india'], 2000,'wide'),
 ('ramlal-process',['potter clay wheel india','pottery making india','potter working'], 1200,'land'),
 ('ramlal-g1',    ['terracotta pots india','earthen pots india','clay pots market india'], 1000,'tall'),
 ('ramlal-g2',    ['clay pots india','terracotta pottery india','earthenware india'], 1000,'tall'),
 ('ramlal-piece', ['terracotta pot india','clay pot water india','earthen pot'], 900,'square'),
 ('anjali-hero',  ['indian woman embroidery','embroidery textile india','indian woman sari weaving'], 2000,'wide'),
 ('anjali-process',['hand embroidery india','embroidery needle thread india','woman stitching india'], 1200,'land'),
 ('anjali-g1',    ['embroidered textile india','indian handloom textile','kantha embroidery'], 1000,'tall'),
 ('anjali-g2',    ['indian textile handmade','embroidered cloth india','indian quilt textile'], 1000,'tall'),
 ('anjali-piece', ['indian embroidered textile','kantha quilt','indian textile pattern'], 900,'square'),
 ('saraswati-hero',   ['indian sweets making','indian food preparation woman','indian snacks traditional'], 2000,'wide'),
 ('saraswati-process',['indian woman cooking village','indian kitchen cooking','spices grinding india'], 1200,'land'),
 ('saraswati-g1', ['indian sweets mithai','laddu indian sweets','indian sweets plate'], 1000,'tall'),
 ('saraswati-g2', ['indian snacks namkeen','indian spices','jaggery india'], 1000,'tall'),
 ('saraswati-piece',['indian sweets','laddu sweet','indian mithai'], 900,'square'),
]

def search(query, limit=30):
    r=s.get(API,params={'action':'query','format':'json','generator':'search',
        'gsrsearch':f'{query} filetype:bitmap','gsrnamespace':6,'gsrlimit':limit,
        'prop':'imageinfo','iiprop':'url|extmetadata|size|mime','iiurlwidth':2200},headers=UA,timeout=TMO)
    out=[]
    for p in r.json().get('query',{}).get('pages',{}).values():
        ii=(p.get('imageinfo') or [{}])[0]
        if ii.get('mime') not in ('image/jpeg','image/png'): continue
        if (ii.get('width') or 0)<900 or (ii.get('height') or 0)<650: continue
        title=(p.get('title') or '').lower()
        if any(b in title for b in BAD): continue
        em=ii.get('extmetadata',{})
        out.append({'title':p.get('title'),'thumburl':ii.get('thumburl') or ii.get('url'),
            'descurl':ii.get('descriptionurl'),
            'artist':re.sub('<[^>]+>','',(em.get('Artist',{}).get('value') or 'Unknown')).strip()[:60],
            'license':(em.get('LicenseShortName',{}).get('value') or '').strip()})
    return out

def is_photo(img):
    """Reject grayscale scans / line art by saturation + colour variance."""
    small=img.convert('RGB'); small.thumbnail((200,200))
    hsv=small.convert('HSV'); s=ImageStat.Stat(hsv)
    sat_mean=s.mean[1]
    # near-grayscale book scans have very low saturation
    if sat_mean < 22: return False
    # mostly-white plate backgrounds: high value + low saturation
    if s.mean[2] > 225 and sat_mean < 35: return False
    return True

def crop_to(img,ratio):
    w,h=img.size; cur=w/h
    if abs(cur-ratio)<0.02: return img
    if cur>ratio:
        nw=int(h*ratio); x=(w-nw)//2; return img.crop((x,0,x+nw,h))
    nh=int(w/ratio); y=int((h-nh)*0.38); return img.crop((0,y,w,y+nh))

credits={}; used=set()
for slug,queries,width,aspect in JOBS:
    saved=False
    for q in queries:
        if saved: break
        for c in search(q):
            if c['title'] in used: continue
            try:
                ir=s.get(c['thumburl'],headers=UA,timeout=TMO)
                img=ImageOps.exif_transpose(Image.open(io.BytesIO(ir.content))).convert('RGB')
            except Exception:
                continue
            if img.width<900 or not is_photo(img): continue
            used.add(c['title'])
            img=crop_to(img,ASPECT[aspect])
            if img.width>width:
                img=img.resize((width,int(img.height*width/img.width)),Image.LANCZOS)
            path=os.path.join(OUT,f'{slug}.jpg'); qy=82
            img.save(path,'JPEG',quality=qy,optimize=True,progressive=True)
            while os.path.getsize(path)>320*1024 and qy>58:
                qy-=6; img.save(path,'JPEG',quality=qy,optimize=True,progressive=True)
            credits[f'{slug}.jpg']={'source':'Wikimedia Commons','page':c['descurl'],
                'creator':c['artist'],'license':c['license'],'query':q}
            print(f"[OK]  {slug:18} {img.width}x{img.height} {os.path.getsize(path)//1024}KB <- {c['artist'][:26]} ({c['license']})")
            saved=True; break
    if not saved:
        print(f"[MISS] {slug}: {queries}")

json.dump(credits,open(os.path.join(OUT,'CREDITS.json'),'w',encoding='utf-8'),indent=2,ensure_ascii=False)
print(f"\nDownloaded {len(credits)} images.")
