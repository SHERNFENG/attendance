# 把一句一句的旁白，照動畫的時間排成一段：
#   網頁用 site/voice/段落-語言.mp3（步驟＋最後的重點），影片用 out/voice/段落-語言.wav（開頭＋步驟＋重點）
import sys,os,json,subprocess,numpy as np,soundfile as sf
from playwright.sync_api import sync_playwright
sys.path.insert(0,'/home/claude/guide'); from look import fonts; from story import ORDER
SR=44100; V=json.load(open('/home/claude/guide/voice.json')); W='/home/claude/guide/out/voice'; S='/home/claude/guide/site/voice'; os.makedirs(S,exist_ok=True)
langs=[x for x in sys.argv[1:] if x in('zh','vi')] or ['zh','vi']; tot=0
def put(buf,ms,f):
    a,sr=sf.read(f); assert sr==SR; i=round(ms/1000*SR); assert i>=0 and i+len(a)<=len(buf),(f,ms,len(a)/SR,len(buf)/SR); buf[i:i+len(a)]+=a; return ms,ms+len(a)/SR*1000
with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(viewport={'width':360,'height':640}); fonts(c); g=c.new_page()
    for l in langs:
        for k in ORDER:
            v=V[l][k]; g.goto('about:blank'); g.goto(f'http://localhost:8802/?lang={l}&video={k}'); g.wait_for_timeout(350); q=g.evaluate('({st:__clip.st,end:__clip.end,dur:__clip.dur,title:__clip.title,vs:__clip.vs})')
            ids=[x for x in v if x not in('title','keys')]; import voice; ids=[x for x in {'zh':voice.ZH,'vi':voice.VI}[l][k] if x not in('title','keys')]; assert len(ids)==len(q['st'])
            buf=np.zeros(round(q['dur']/1000*SR)+SR//10); put(buf,q['vs'],f'{W}/{l}/{k}.title.wav'); last=0
            for x,s in zip(ids,q['st']):
                t0,t1=put(buf,s['t0']+q['vs'],f'{W}/{l}/{k}.{x}.wav'); assert t1<=s['t1'],(l,k,x,'唸不完'); assert t0>=last; last=t1
            put(buf,q['end']+q['vs'],f'{W}/{l}/{k}.keys.wav'); sf.write(f'{W}/{k}-{l}.wav',buf.astype(np.float32),SR,subtype='PCM_16')
            i=round(q['title']/1000*SR); web=buf[i:]; sf.write('/tmp/_web.wav',web.astype(np.float32),SR,subtype='PCM_16'); f=f'{S}/{k}-{l}.mp3'
            subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/_web.wav','-ac','1','-c:a','libmp3lame','-b:a','64k','-ar','44100',f],check=True); tot+=os.path.getsize(f)
            print(l,k,f"網頁 {(q['end']-q['title'])/1000:.1f} 秒＋重點，影片 {q['dur']/1000:.1f} 秒，{os.path.getsize(f)//1024} KB",flush=True)
    b.close()
print('聲音共',round(tot/1e6,2),'MB')
