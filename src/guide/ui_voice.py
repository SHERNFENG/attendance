# 旁白在手機上的行為：點了就播、跟畫面同步、暫停、上一步下一步、關聲音、看完唸重點、沒點過不會亂播
import sys
from playwright.sync_api import sync_playwright
sys.path.insert(0,'/home/claude/guide'); from look import fonts
fails=[];errs=[]
def ok(c,m):
    print(('PASS ' if c else 'FAIL ')+m,flush=True); fails.append(m) if not c else None
SPY="""(()=>{const A=window.Audio;window.__au=[];window.Audio=function(...x){const a=new A(...x);window.__au.push(a);return a}})()"""
A="(()=>{const a=window.__au[0];return {t:a.currentTime*1000,p:a.paused,src:(a.src||'').split('/').pop(),d:a.duration,r:a.readyState,e:a.error&&a.error.code}})()"
SEG="(()=>{const l=[...document.querySelectorAll('.seg b')].map(b=>+(b.style.transform.match(/scaleX\\(([\\d.e-]+)\\)/)||[0,0])[1]);return l.reduce((a,b)=>a+b,0)})()"
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=user-gesture-required'])
    def page(url='',w=390,h=664):
        c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=2,has_touch=True,is_mobile=True); fonts(c); c.add_init_script(SPY); g=c.new_page(); g.on('pageerror',lambda e:errs.append(str(e))); g.on('response',lambda r:errs.append(f'{r.status} {r.url}') if r.status>=400 and 'favicon' not in r.url else None); g.goto('http://localhost:8802/'+url); g.wait_for_timeout(500); return g
    g=page(); ok('聽說明' in g.inner_text('.lead'),'選單上寫有說明可以聽')
    g.tap('.item >> nth=1'); g.wait_for_timeout(2500); a=g.evaluate(A); ok(not a['p'] and a['src'].startswith('leave-zh.mp3') and a['e'] is None,f'點請假就有旁白 {a}'); ok(a['t']>900,'旁白有在走')
    g.wait_for_timeout(4000); a=g.evaluate(A); s=g.evaluate(SEG); st=g.evaluate("[...document.querySelectorAll('.no')].map(x=>x.textContent)[0]"); ok(a['t']>4500 and st=='2',f'播到第 2 步，聲音 {a["t"]:.0f} 毫秒')
    ok(g.get_attribute('.snd','aria-label')=='聲音：開','有聲音開關'); g.screenshot(path='/tmp/w_play.png')
    g.tap('.ctl .main'); g.wait_for_timeout(200); a=g.evaluate(A); g.wait_for_timeout(500); ok(a['p'] and g.evaluate(A)['t']==a['t'],'暫停時聲音也停'); g.tap('.ctl .main'); g.wait_for_timeout(700); ok(not g.evaluate(A)['p'],'繼續播')
    q=page('?lang=zh&video=leave'); LS=q.evaluate('__clip.st.map(x=>x.t0-__clip.title)'); n0=int(g.inner_text('.no')); g.tap('.ctl [data-a=next]'); g.wait_for_timeout(500); a=g.evaluate(A); ok(int(g.inner_text('.no'))==n0+1 and not a['p'] and 0<=a['t']-LS[n0]<900,f'下一步，聲音跳到第 {n0+1} 步開頭 {a["t"]:.0f}（開頭 {LS[n0]:.0f}）')
    g.tap('[data-a=txt]'); g.wait_for_timeout(200); ok(g.evaluate(A)['p'],'看文字步驟時不出聲'); g.tap('.txt li button >> nth=6'); g.wait_for_timeout(600); a=g.evaluate(A); ok(g.inner_text('.no')=='7' and not a['p'],'點文字步驟，從那一步開始唸')
    # 關聲音：同一步繼續，步調變快；再打開
    g.tap('.snd'); g.wait_for_timeout(300); a=g.evaluate(A); ok(a['p'] and g.inner_text('.no')=='7' and g.get_attribute('.snd','aria-label')=='聲音：關' and '暫停' in g.inner_text('.ctl .main'),'關聲音後動畫繼續'); g.tap('.snd'); g.wait_for_timeout(600); a=g.evaluate(A); ok(not a['p'] and g.inner_text('.no')=='7','再打開聲音，還在同一步')
    g.tap('.ctl [data-a=next]'); g.wait_for_timeout(200); g.tap('.ctl [data-a=next]'); g.wait_for_timeout(900); a=g.evaluate(A); ok(g.is_visible('.fin') and not a['p'] and a['t']>43000,f'看完接著唸重點 {a["t"]:.0f}'); g.screenshot(path='/tmp/w_fin.png'); g.wait_for_function('window.__au[0].paused',timeout=15000); ok(g.evaluate(A)['t']>45000 or g.evaluate(A)['t']==0,'重點唸完就停')
    g.tap('.fin [data-a=again]'); g.wait_for_timeout(1200); a=g.evaluate(A); ok(not a['p'] and a['t']<2500 and g.inner_text('.no')=='1','再看一次，從頭唸')
    g.tap('.bar [data-a=home]'); g.wait_for_timeout(200); ok(g.evaluate(A)['p'] and g.is_visible('#home'),'回選單就不唸了')
    # 越南文
    g.tap('[data-a=lang]'); g.wait_for_timeout(200); g.tap('.item >> nth=5'); g.wait_for_timeout(1800); a=g.evaluate(A); ok(a['src'].startswith('vend-vi.mp3') and not a['p'] and a['t']>500,'越南文唸越南文'); g.screenshot(path='/tmp/w_vi.png')
    # 記得關聲音
    g.tap('.snd'); g.wait_for_timeout(200); g.reload(); g.wait_for_timeout(600); a=g.evaluate(A); ok(g.get_attribute('.snd','aria-label').endswith('tắt') and a['p'] and 'Dừng' in g.inner_text('.ctl .main'),'關掉聲音會記住，下次安靜地播')
    # 直接開某一段的網址：手機不准自己出聲 → 停在開頭等人點
    k=page('#trip'); k.wait_for_timeout(900); a=k.evaluate(A); ok(a['p'] and k.is_visible('.pau') and k.inner_text('.pau b')=='點一下開始','直接開網址：等人點一下才開始'); k.screenshot(path='/tmp/w_tap.png'); k.tap('.win'); k.wait_for_timeout(1200); a=k.evaluate(A); ok(not a['p'] and a['t']>400 and not k.is_visible('.pau'),'點一下就開始唸')
    # 聲音檔載不到：照樣播動畫
    c=b.new_context(viewport={'width':390,'height':664},has_touch=True,is_mobile=True); fonts(c); c.add_init_script(SPY); m=c.new_page(); m.route('**/*.mp3*',lambda r:r.abort()); m.goto('http://localhost:8802/'); m.wait_for_timeout(500); m.tap('.item >> nth=2'); m.wait_for_timeout(6500); ok(m.evaluate(SEG)>.6 and '暫停' in m.inner_text('.ctl .main'),'聲音載不到時，動畫照樣播'); c.close()
    # 從頭播到尾：每一步開始時，畫面和聲音差不到 0.3 秒
    k=page(); k.evaluate("""()=>{window.__log=[];let last='';setInterval(()=>{const n=document.querySelector('.no');const a=window.__au[0];if(n&&n.textContent!==last&&a&&!a.paused){last=n.textContent;window.__log.push([last,Math.round(a.currentTime*1000)])}},15)}"""); k.tap('.item >> nth=0'); k.wait_for_selector('.fin:not([hidden])',timeout=45000); lg=k.evaluate('window.__log')
    q=page('?lang=zh&video=start'); st=q.evaluate('__clip.st.map(x=>x.t0-__clip.title)'); df=[abs(x[1]-t) for x,t in zip(lg,st)]; print('  每一步聲音位置',lg,'應該',[round(x) for x in st]); ok(len(lg)==len(st) and max(df[1:])<300,f'全程同步，最多差 {max(df[1:]):.0f} 毫秒')
    for lang in('zh','vi'):
        z=page(f'?lang={lang}',320,520)
        for id_ in ['start','leave','trip','ot','meal','vend','mine']:
            z.evaluate(f"location.hash='{id_}'"); z.wait_for_timeout(200); r=z.evaluate("(()=>{const n=document.querySelector('.bar .name');return [n.scrollWidth<=n.clientWidth+1,document.documentElement.scrollWidth<=innerWidth]})()");
            if not all(r): ok(False,f'{lang} {id_} 小螢幕上方放不下 {r}')
    b.close()
print('錯誤',errs[:5],'失敗',fails)
