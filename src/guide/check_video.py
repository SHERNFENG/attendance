# 影片檔和網頁動畫逐點比對：長度、大小、畫面有沒有錯格或空白
import sys,os,io,subprocess,json,glob
from PIL import Image,ImageChops,ImageStat
from playwright.sync_api import sync_playwright
sys.path.insert(0,'/home/claude/guide'); from look import fonts; from story import ORDER
D='/home/claude/guide/out/video'; bad=[]
with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(viewport={'width':360,'height':640},device_scale_factor=1); fonts(c); g=c.new_page()
    for lang,ln in (('zh','中文'),('vi','越南文')):
        for i,k in enumerate(ORDER):
            f=glob.glob(f'{D}/{i+1} * {ln}.mp4'); 
            if len(f)!=1: bad.append(f'{k} {lang} 檔案數 {len(f)}'); continue
            f=f[0]; m=json.loads(subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,nb_frames,pix_fmt:format=duration,size','-of','json',f],capture_output=True,text=True).stdout); s=m['streams'][0]; dur=float(m['format']['duration'])
            g.goto('about:blank'); g.goto(f'http://localhost:8799/?lang={lang}&video={k}'); g.wait_for_timeout(700); pd=g.evaluate('__clip.dur')/1000; mx=0; at=0
            N=18
            for j in range(N):
                t=round((j+.5)*dur/N*30)/30; o=subprocess.run(['ffmpeg','-loglevel','error','-ss',f'{max(0,t-0.016):.3f}','-i',f,'-frames:v','1','-vf','scale=360:640','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout
                a=Image.open(io.BytesIO(o)).convert('RGB'); g.evaluate(f'__clip.seek({t*1000})'); g.wait_for_timeout(20); w=Image.open(io.BytesIO(g.screenshot())).convert('RGB'); d=sum(ImageStat.Stat(ImageChops.difference(a,w)).mean)/3; d=max(0,d-3) # 影片的白色比網頁暗約 3 階（看不出來），扣掉再比
                if d>mx: mx,at=d,t
            ok=len(m['streams'])==1 and s['width']==1080 and s['height']==1920 and s['pix_fmt']=='yuv420p' and abs(dur-pd)<.05 and mx<3
            print('PASS' if ok else 'FAIL',os.path.basename(f),f"{s['width']}x{s['height']} {dur:.1f} 秒 {int(m['format']['size'])/1e6:.1f} MB 最大差 {mx:.2f}（{at:.1f} 秒）"); bad.append(f) if not ok else None
    b.close()
print('有問題',bad)
