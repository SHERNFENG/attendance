# 在手機尺寸看網頁：選單和某一段的幾個時間點
import sys
from playwright.sync_api import sync_playwright
FONT="""@font-face{font-family:"Noto Sans TC";src:local("Noto Sans CJK TC");font-weight:400 500}@font-face{font-family:"Noto Sans TC";src:local("Noto Sans CJK TC Bold");font-weight:600 800}@font-face{font-family:"Noto Sans TC";src:local("Noto Sans CJK TC Black");font-weight:900}"""
NM='/home/claude/guide/node_modules/@fontsource/'
CSS=FONT+''.join(f'@font-face{{font-family:Figtree;src:url(http://fonts.local/figtree/files/figtree-latin-{w}-normal.woff2);font-weight:{w}}}' for w in (400,600,700,800,900))+''.join(f'@font-face{{font-family:"Be Vietnam Pro";src:url(http://fonts.local/be-vietnam-pro/files/be-vietnam-pro-{s}-{w}-normal.woff2);font-weight:{w};unicode-range:{r}}}' for w in (400,600,700,800) for s,r in (('latin','U+0-FF,U+131,U+152-153,U+2C6,U+2DA,U+2DC,U+2000-206F,U+20AC,U+2212'),('vietnamese','U+102-103,U+110-111,U+128-129,U+168-169,U+1A0-1A1,U+1AF-1B0,U+300-301,U+303-304,U+308-309,U+323,U+329,U+1EA0-1EF9,U+20AB')))
def fonts(ctx):
    ctx.route('**://fonts.googleapis.com/**',lambda r:r.fulfill(body=CSS,content_type='text/css')); ctx.route('**://fonts.local/**',lambda r:r.fulfill(path=NM+r.request.url.split('fonts.local/')[1],headers={'Access-Control-Allow-Origin':'*'},content_type='font/woff2'))
if __name__=='__main__':
    clip,lang,w,h=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); ts=[int(x) for x in sys.argv[5].split(',')]
    with sync_playwright() as p:
        b=p.chromium.launch(); c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=2); fonts(c); g=c.new_page(); g.on('pageerror',lambda e:print('ERR',e)); g.on('console',lambda m:print('LOG',m.text) if m.type=='error' else None)
        if clip=='home': g.goto(f'http://localhost:8799/?lang={lang}'); g.wait_for_timeout(700); g.screenshot(path='/tmp/g0.png',full_page=True)
        else:
            g.goto(f'http://localhost:8799/?lang={lang}&video={clip}'); g.wait_for_timeout(900); print(g.evaluate('JSON.stringify([__clip.dur,__clip.st.map(x=>Math.round(x.t1-x.t0))])'))
            for i,t in enumerate(ts): g.evaluate(f'__clip.seek({t})'); g.wait_for_timeout(60); g.screenshot(path=f'/tmp/g{i}.png')
        b.close()
