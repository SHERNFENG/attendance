# 真正在手機上操作：選單 → 播放 → 暫停、上一步、下一步 → 看完 → 文字步驟
import sys
from playwright.sync_api import sync_playwright
sys.path.insert(0,'/home/claude/guide'); from look import fonts
from PIL import Image
fails=[];errs=[]
def ok(c,m):
    print(('PASS ' if c else 'FAIL ')+m); fails.append(m) if not c else None
with sync_playwright() as p:
    b=p.chromium.launch(); shots=[]
    def page(w,h,url=''):
        c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=2,has_touch=True,is_mobile=True); fonts(c); g=c.new_page(); g.on('pageerror',lambda e:errs.append(str(e))); g.on('requestfailed',lambda r:errs.append(r.url)); g.on('response',lambda r:errs.append(f'{r.status} {r.url}') if r.status>=400 and 'favicon' not in r.url else None); g.goto('http://localhost:8799/'+url); g.wait_for_timeout(600); return g
    def shot(g,n): g.screenshot(path=f'/tmp/u_{n}.png'); shots.append(n)
    T=lambda g,s:g.inner_text(s)
    g=page(390,664); shot(g,'home'); ok(g.locator('.item').count()==7,'選單 7 個功能'); g.tap('.item >> nth=1'); g.wait_for_timeout(1500); ok(g.url.endswith('#leave') and T(g,'.cap p')=='點選單的「請假」','點請假就開始播放'); ok('暫停' in T(g,'.ctl .main'),'正在播放'); shot(g,'play')
    g.tap('.ctl [data-a=next]'); g.wait_for_timeout(1900); ok(T(g,'.no')=='2','下一步'); shot(g,'step2'); g.tap('.win'); g.wait_for_timeout(200); a=g.evaluate("getComputedStyle(document.querySelectorAll('.seg b')[1]).transform"); g.wait_for_timeout(500); ok(a==g.evaluate("getComputedStyle(document.querySelectorAll('.seg b')[1]).transform") and g.is_visible('.pau'),'點畫面會暫停'); shot(g,'pause')
    g.tap('.ctl [data-a=prev]'); g.wait_for_timeout(300); g.tap('.ctl [data-a=prev]'); g.wait_for_timeout(200); ok(T(g,'.no')=='1' and g.is_disabled('.ctl [data-a=prev]'),'上一步，第一步時不能再按'); 
    g.tap('[data-a=txt]'); g.wait_for_timeout(200); ok(g.locator('.txt li').count()==8 and '選代理人' in T(g,'.txt'),'文字步驟 8 條'); shot(g,'text'); g.tap('.txt li button >> nth=5'); g.wait_for_timeout(300); ok(T(g,'.no')=='6' and g.query_selector('.txt') is None,'點文字步驟會跳到那一步')
    for _ in range(3): g.tap('.ctl [data-a=next]'); g.wait_for_timeout(120)
    ok(g.is_visible('.fin') and '代理人一定要選' in T(g,'.fin') and '下一個：出差' in T(g,'.fin'),'看完：重點和下一個功能'); shot(g,'fin'); g.tap('.fin [data-a=clip]'); g.wait_for_timeout(700); ok(g.url.endswith('#trip') and '出差' in T(g,'.cap p'),'直接看下一個'); g.go_back(); g.wait_for_timeout(300); ok(g.url.endswith('#leave'),'手機返回鍵回到上一段'); g.go_back(); g.wait_for_timeout(300); ok(g.is_visible('#home'),'再返回是選單')
    g.tap('[data-a=lang]'); g.wait_for_timeout(200); ok('Hướng dẫn' in T(g,'h1') and g.evaluate("localStorage.getItem('guide-lang')")=='vi' and g.evaluate("localStorage.getItem('att-lang')") is None,'換越南文，不會動到出勤系統的設定'); shot(g,'home_vi'); g.reload(); g.wait_for_timeout(500); ok('Hướng dẫn' in T(g,'h1'),'重新打開還是越南文'); g.tap('.item >> nth=5'); g.wait_for_timeout(1500); shot(g,'play_vi')
    # 自動播到最後
    c=page(360,560,'#mine'); c.wait_for_timeout(500); shot(c,'small'); 
    d=page(320,520,'?lang=vi#vend'); d.wait_for_timeout(1200); shot(d,'tiny')
    k=page(390,664,'?in=app#ot'); k.evaluate("window.addEventListener('message',e=>window.__m=e.data)"); ok('選單' in T(k,'.bar'),'播放中左上角可以回選單'); [ (k.tap('.ctl [data-a=next]'),k.wait_for_timeout(80)) for _ in range(8)]; ok('關閉，回去登記' in T(k,'.fin'),'看完可以直接回去登記'); shot(k,'app'); k.tap('.fin [data-a=home]'); k.wait_for_timeout(200); ok(k.is_visible('#home') and k.query_selector('.open') is None,'看其他功能'); k.tap('.item >> nth=1'); k.wait_for_timeout(300); k.tap('.bar [data-a=home]'); k.wait_for_timeout(200); ok(k.is_visible('#home'),'播放中直接回選單'); k.tap('#home [data-a=close]'); k.wait_for_timeout(200); ok(k.evaluate('window.__m')=='guide-close','通知出勤系統關閉')
    # 每一段、每一步的字幕都要放得下
    for lang in('zh','vi'):
        for (w,h) in((390,664),(360,640),(360,560),(320,520),(430,800)):
            z=page(w,h,f'?lang={lang}'); 
            for id_ in ['start','leave','trip','ot','meal','vend','mine']:
                bad=z.evaluate("""id=>new Promise(res=>{location.hash=id;setTimeout(()=>{const out=[];const n=document.querySelectorAll('.seg i').length;for(let i=0;i<n;i++){const c=document.querySelector('.cap'),d=c.querySelector('div');if(d.getBoundingClientRect().bottom>c.getBoundingClientRect().bottom+1)out.push(id+(i+1)+' 超出'+Math.round(d.getBoundingClientRect().bottom-c.getBoundingClientRect().bottom));if(i<n-1)document.querySelector('.ctl [data-a=next]').click()}const nm=document.querySelector('.bar .name');if(nm.scrollWidth>nm.clientWidth+1)out.push(id+' 標題太長');res(out)},120)})""",id_)
                if bad: ok(False,f'{lang} {w}x{h} '+'、'.join(bad))
            z.context.close()
    b.close()
print('錯誤',errs[:5],'失敗',fails)
ims=[Image.open(f'/tmp/u_{n}.png').convert('RGB') for n in shots]; H=900; ims=[i.resize((round(i.width*H/i.height),H)) for i in ims]; half=(len(ims)+1)//2
rows=[ims[:half],ims[half:]]; W=max(sum(i.width+14 for i in r) for r in rows); o=Image.new('RGB',(W,H*2+14),(90,90,90))
for y,r in enumerate(rows):
    x=0
    for i in r: o.paste(i,(x,y*(H+14))); x+=i.width+14
o.save('/tmp/ui.png'); print(o.size,shots)
