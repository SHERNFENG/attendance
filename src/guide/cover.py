# LINE 分享連結時顯示的封面圖 1200x630
import re,sys
from playwright.sync_api import sync_playwright
sys.path.insert(0,'/home/claude/guide'); from story import CLIPS,ORDER; from look import fonts
h=open('/home/claude/guide/page.html',encoding='utf-8').read(); blk=h[h.index('const IC={'):]; blk=blk[:blk.index('};')]; IC=dict(re.findall(r"^\s*(\w+):'(.*?)'",blk,re.M)); assert set(ORDER)<=set(IC),IC.keys()
sv=lambda p:f'<svg viewBox="0 0 24 24">{p}</svg>'
short={'mine':'查紀錄'}
it=''.join(f'<div class="i" style="--c:{CLIPS[k]["color"]};--t:{CLIPS[k]["tint"]}"><span>{sv(IC[k])}</span><b>{short.get(k,CLIPS[k]["zh"][0])}</b></div>' for k in ORDER)
html=f"""<!DOCTYPE html><meta charset=utf-8><link href="https://fonts.googleapis.com/css2?family=x" rel="stylesheet"><style>*{{box-sizing:border-box;margin:0}}body{{width:1200px;height:630px;background:#fff;color:#111418;font-family:Figtree,"Noto Sans TC","Be Vietnam Pro",sans-serif;display:flex;flex-direction:column}}
.s{{display:flex;height:18px}}.s i{{flex:1}}main{{flex:1;padding:80px 64px 0}}h1{{font-size:104px;font-weight:900;line-height:1.1;letter-spacing:-.01em}}p{{font-size:38px;color:#5b6270;margin-top:18px}}p span{{font-family:"Be Vietnam Pro"}}
.g{{display:flex;justify-content:space-between;margin-top:76px}}.i{{width:140px;text-align:center}}.i span{{display:flex;width:112px;height:112px;margin:0 auto 14px;border-radius:50%;background:var(--t);color:var(--c);align-items:center;justify-content:center}}.i svg{{width:58px;height:58px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}}.i b{{font-size:27px;font-weight:800;white-space:nowrap}}</style>
<div class=s><i style="background:#e6261f"></i><i style="background:#d99600"></i><i style="background:#0a5cff"></i><i style="background:#00a05a"></i></div><main><h1>出勤系統 使用說明</h1><p>點一個功能，看動畫學怎麼用　<span>Có tiếng Việt</span></p><div class=g>{it}</div></main>"""
with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(viewport={'width':1200,'height':630}); fonts(c); g=c.new_page(); g.set_content(html); g.wait_for_timeout(700); g.screenshot(path='/home/claude/guide/site/cover.png'); b.close()
