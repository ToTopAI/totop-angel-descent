"""Optional location foley and IR, see docs/sound-sources.json."""
from pathlib import Path
import requests,re,json,hashlib,concurrent.futures
files={'bell':('Mxsmanic',139110),'bell2':('NachtmahrTV',556702),'coo':('TRP',616623),'flaps':('zouzmusic',414671),'boots':('TRP',616615),'shoe':('diacrusan',883943),'abbey':('Nox_Sound',648945),'church':('jmuehlhans',220752),'vowels':('Breviceps',444491)}
def fetch(pair):
    alias,(a,i)=pair
    page=f'https://freesound.org/people/{a}/sounds/{i}/'
    try:
        r=requests.get(page,timeout=16)
        t=r.text
        preview=re.findall(r'https://cdn\.freesound\.org/previews/[^\'" <]+?/(?:'+str(i)+r')_[0-9]+-hq\.(?:mp3|ogg)',t)
        rights=re.findall(r'https?://creativecommons.org/(?:licenses|publicdomain)/[^\'" <]+',t)
        print(alias,r.status_code,len(t),preview[:2],list(set(rights))[:4],flush=True)
        if not any('zero/1.0' in q for q in rights) or not preview: return None
        uri=sorted(preview,key=lambda s:'mp3' not in s)[0]
        sound=requests.get(uri,timeout=40)
        sound.raise_for_status()
        assert len(sound.content)>2000 and not sound.content.startswith(b'<')
        out=Path('reference',alias+uri[-4:])
        out.write_bytes(sound.content)
        return dict(source=str(out),author=a,page=page,url=uri,terms='https://creativecommons.org/publicdomain/zero/1.0/',sha256=hashlib.sha256(sound.content).hexdigest())
    except Exception as e: print(alias,str(e)[:100])
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as p:
    entries=[x for x in p.map(fetch,files.items()) if x]
    Path('docs/sound-sources.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding='utf8')
