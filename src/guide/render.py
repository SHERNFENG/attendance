# 把說明動畫轉成影片檔：1080x1920、30 fps、有旁白（先跑 voice_make.py、build.py、voice_mix.py）。用法：render.py 語言 功能 [功能…]
import sys,os,base64,subprocess,time
from playwright.sync_api import sync_playwright
sys.path.insert(0,'/home/claude/guide'); from look import fonts; from story import CLIPS,ORDER
NAME={'start':'第一次使用','leave':'請假','trip':'出差','ot':'加班','meal':'誤餐費','vend':'外包','mine':'查紀錄和修改'}; LN={'zh':'中文','vi':'越南文'}
OUT='/home/claude/guide/out/video'; os.makedirs(OUT,exist_ok=True); FPS=30
lang=sys.argv[1]; clips=[c for c in sys.argv[2:] if c in ORDER] or ORDER
with sync_playwright() as p:
    b=p.chromium.launch()
    for k in clips:
        t0=time.time(); c=b.new_context(viewport={'width':360,'height':640},device_scale_factor=3); fonts(c); g=c.new_page(); errs=[]; g.on('pageerror',lambda e:errs.append(str(e))); g.goto(f'http://localhost:8802/?lang={lang}&video={k}')
        g.evaluate("Promise.all([document.fonts.ready,...[...document.images].map(x=>x.decode().catch(()=>{}))])"); g.wait_for_timeout(500)
        dur=g.evaluate('__clip.dur'); n=round(dur/1000*FPS); f=f'{OUT}/{ORDER.index(k)+1} {NAME[k]} {LN[lang]}.mp4'; tmp=f'{OUT}/_{lang}_{k}.part.mp4'
        # 先把每一種畫面都走過一次，讓圖片解碼好
        for s in g.evaluate('__clip.st.map(x=>[x.t0,x.t1])'):
            for t in (s[0]+400,(s[0]+s[1])/2,s[1]-200): g.evaluate(f'__clip.seek({t})'); g.wait_for_timeout(15)
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-','-i',f'/home/claude/guide/out/voice/{k}-{lang}.wav','-map','0:v','-map','1:a','-t',f'{n/FPS:.3f}','-vf','scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','19','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:a','aac','-b:a','96k','-ar','44100','-ac','1','-movflags','+faststart','-metadata',f'title=出勤系統使用說明：{CLIPS[k][lang][0]}',tmp],stdin=subprocess.PIPE)
        last=None; jpg=None; shots=0
        for i in range(n):
            sig=g.evaluate("t=>{__clip.seek(t);return document.querySelector('#play').outerHTML}",i*1000/FPS)
            if sig!=last: jpg=g.screenshot(type='jpeg',quality=92,caret='initial'); last=sig; shots+=1
            ff.stdin.write(jpg)
        ff.stdin.close(); r=ff.wait(); c.close()
        if r==0 and not errs: os.replace(tmp,f)
        print(('完成' if r==0 and not errs else '失敗'),os.path.basename(f),f'{n/FPS:.1f} 秒，{shots}/{n} 格不同，{os.path.getsize(f)/1e6:.2f} MB，花 {time.time()-t0:.0f} 秒',errs[:2],flush=True)
    b.close()
