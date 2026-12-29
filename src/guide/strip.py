# 把一段動畫每隔固定時間抽一格，排成一張
import sys
from playwright.sync_api import sync_playwright
from PIL import Image
sys.path.insert(0,'/home/claude/guide'); from look import fonts
clip,lang=sys.argv[1],sys.argv[2]; every=int(sys.argv[3]) if len(sys.argv)>3 else 1500; a=int(sys.argv[4]) if len(sys.argv)>4 else 0; z=int(sys.argv[5]) if len(sys.argv)>5 else 10**9; cols=int(sys.argv[6]) if len(sys.argv)>6 else 8
with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(viewport={'width':360,'height':640},device_scale_factor=1); fonts(c); g=c.new_page(); g.on('pageerror',lambda e:print('ERR',e)); g.goto(f'http://localhost:8802/?lang={lang}&video={clip}'); g.wait_for_timeout(900)
    dur=g.evaluate('__clip.dur'); print('長度',dur/1000,'秒，每步',g.evaluate('__clip.st.map(x=>Math.round((x.t1-x.t0)/100)/10)')); ims=[]; t=a
    while t<min(dur,z): g.evaluate(f'__clip.seek({t})'); g.wait_for_timeout(25); g.screenshot(path='/tmp/_f.png'); ims.append(Image.open('/tmp/_f.png').convert('RGB').copy()); t+=every
    b.close()
R=-(-len(ims)//cols); o=Image.new('RGB',(cols*368,R*648),(90,90,90))
for i,m in enumerate(ims): o.paste(m,((i%cols)*368,(i//cols)*648))
o.save('/tmp/strip.png'); print(len(ims),o.size)
