# 用真正的系統畫面拍每一步，記下要點的位置
import json,urllib.request,urllib.parse,io,sys,os,re
from PIL import Image
from playwright.sync_api import sync_playwright
sys.path.insert(0,'/home/claude/guide'); from story import CLIPS,ORDER,T
OUT='/home/claude/guide/site/img'; os.makedirs(OUT,exist_ok=True)
DPR=2.5; NOW='2027-01-06T08:30:00'
def get(p,**k): return json.loads(urllib.request.urlopen('http://localhost:8787'+p+('?'+urllib.parse.urlencode(k) if k else '')).read())
def call(**k): return json.loads(urllib.request.urlopen(urllib.request.Request('http://localhost:8787/call',json.dumps(k).encode())).read())
FONT="""@font-face{font-family:"Noto Sans TC";src:local("Noto Sans CJK TC"),local("NotoSansCJKtc-Regular");font-weight:400 500}@font-face{font-family:"Noto Sans TC";src:local("Noto Sans CJK TC Bold"),local("NotoSansCJKtc-Bold");font-weight:600 800}@font-face{font-family:"Noto Sans TC";src:local("Noto Sans CJK TC Black"),local("NotoSansCJKtc-Black");font-weight:900}"""
NM='file:///home/claude/guide/node_modules/@fontsource/'
FIG=''.join(f'@font-face{{font-family:Figtree;src:url({NM}figtree/files/figtree-latin-{w}-normal.woff2);font-weight:{w}}}' for w in (400,600,700,800,900))
BVP=''.join(f'@font-face{{font-family:"BVP";src:url({NM}be-vietnam-pro/files/be-vietnam-pro-{s}-{w}-normal.woff2);font-weight:{w};unicode-range:{r}}}' for w in (400,600,700,800) for s,r in (('latin','U+0-FF,U+131,U+152-153,U+2C6,U+2DA,U+2DC,U+2000-206F,U+20AC,U+2212'),('vietnamese','U+102-103,U+110-111,U+128-129,U+168-169,U+1A0-1A1,U+1AF-1B0,U+300-301,U+303-304,U+308-309,U+323,U+329,U+1EA0-1EF9,U+20AB')))
VIF=BVP+'body,button,select,input,h1,h2,h3{font-family:BVP,"Noto Sans TC",sans-serif!important}'
data={}; made={}
def save(png,name):
    im=Image.open(io.BytesIO(png)).convert('RGB'); f=f'{OUT}/{name}.webp'; im.save(f,'WEBP',quality=84,method=6); return im.size
class Shot:
    def __init__(s,b,clip,lang,tok='U3',go='',now=NOW,start_lang=None,**seed):
        s.clip,s.lang,s.n=clip,lang,0; get('/reset',lang=lang if start_lang is None else start_lang,now=now,**seed); sl=start_lang or lang
        s.ctx=b.new_context(viewport={'width':390,'height':700},locale='vi-VN' if lang=='vi' else 'zh-TW',timezone_id='Asia/Taipei',device_scale_factor=DPR,reduced_motion='reduce',color_scheme='light'); s.ctx.clock.set_fixed_time(now+'+08:00')
        s.ctx.add_init_script(f"if(!localStorage.getItem('att-lang'))localStorage.setItem('att-lang','{sl}')"); s.pg=s.ctx.new_page(); s.pg.on('pageerror',lambda e:print('頁面錯誤',clip,lang,e))
        s.pg.route('**/sdk.js',lambda r:r.fulfill(body="window.liff={init:async()=>{},isLoggedIn:()=>true,getIDToken:()=>'%s',login(){},logout(){}};"%tok,content_type='application/javascript')); s.pg.route('**fonts.g*',lambda r:r.abort()); s.pg.goto('file:///home/claude/test/app.html'+go); s.style()
    def style(s):
        s.pg.wait_for_timeout(350); vi=s.pg.evaluate("localStorage.getItem('att-lang')")=='vi'; s.pg.add_style_tag(content=FONT+FIG+(VIF if vi else '')); s.pg.wait_for_timeout(250); s.pg.evaluate('document.fonts.ready')
    def snap(s):
        s.n+=1; name=f'{s.clip}-{s.lang}-{s.n}'
        s.pg.evaluate("()=>{const t=document.querySelector('#toast');t.style.visibility='hidden';document.querySelector('nav').style.visibility='hidden';const f=document.querySelector('.foot');if(f)f.style.display='none';document.querySelector('main').style.paddingBottom='84px';if(document.activeElement)document.activeElement.blur();scrollTo(0,0)}")
        w,h=save(s.pg.screenshot(full_page=True),name); made[name]=round(h/DPR); return name
    def r(s,*sel,pad=0):
        b=s.pg.evaluate("""sels=>{const l=sels.flatMap(q=>{const m=q.match(/^(.*?)(?:@(\\d+))?$/);let e=[...document.querySelectorAll(m[1])];if(m[2]!==undefined)e=[e[+m[2]]];return e}).filter(Boolean).map(e=>e.getBoundingClientRect()).filter(r=>r.width);if(!l.length)throw new Error('找不到 '+sels);const x=Math.min(...l.map(r=>r.left)),y=Math.min(...l.map(r=>r.top)),X=Math.max(...l.map(r=>r.right)),Y=Math.max(...l.map(r=>r.bottom));return[x,y+scrollY,X-x,Y-y]}""",list(sel))
        return [round(b[0]-pad,1),round(b[1]-pad,1),round(b[2]+2*pad,1),round(b[3]+2*pad,1)]
    def has(s,sel,text): return s.pg.locator(sel,has_text=text)
    def box(s,loc):
        b=loc.bounding_box(); y=s.pg.evaluate('scrollY'); return [round(b['x'],1),round(b['y']+y,1),round(b['width'],1),round(b['height'],1)]
    def opts(s,sel): return s.pg.eval_on_selector_all(sel+' option','l=>l.map(o=>o.textContent.trim())')
    def toast(s): return (s.pg.text_content('#toast') or '').strip()
    def waitvi(s):
        for i in range(80):
            s.pg.wait_for_timeout(150)
            try:
                # 剛拍完整頁，點擊偶爾會落空 → 還是中文就再點一次
                if i%14==13 and s.pg.evaluate("localStorage.getItem('att-lang')==='zh'&&document.querySelector('#langBtn').textContent==='Tiếng Việt'"): s.pg.click('#langBtn')
                if s.pg.evaluate("document.documentElement.lang==='vi'&&document.querySelector('#langBtn').textContent==='中文'&&document.querySelector('#view').textContent.length>40&&/Liên kết|Của tôi/.test(document.body.innerText)"): return
            except Exception: pass
        print(s.pg.evaluate("[document.documentElement.lang,document.querySelector('#langBtn')&&document.querySelector('#langBtn').textContent,localStorage.getItem('att-lang'),document.body.innerText.slice(0,300)]"))
        raise SystemExit('沒有換成越南文')
    def navshot(s,which):
        name=f'nav-{which}-{s.lang}'
        if name in made: return
        s.pg.evaluate("document.querySelector('nav').style.visibility=''"); save(s.pg.locator('nav').screenshot(),name); made[name]=round(s.pg.locator('nav').bounding_box()['height'])
    def tr(s,zh): return s.pg.evaluate("z=>z",zh)
    def close(s): s.ctx.close()
def step(k,lang,img,focus=None,acts=None,**o):
    a,b,c,d=T[k]; m,u=(a,b) if lang=='zh' else (c,d); return dict(id=k,m=m,s=u,img=img,focus=focus,acts=acts or [],**o)
tap=lambda r,to=None,**o:dict(k='tap',r=r,to=to,**o)
W=lambda s,ms=250:s.pg.wait_for_timeout(ms)

# ---------- 聊天室畫面 ----------
def chat(b,lang,name,msgs):
    menu='file:///home/claude/menu/出勤系統圖文選單.png'
    esc=lambda t:t.replace('&','&amp;').replace('<','&lt;').replace('\n','<br>')
    bub=''.join(f'<div class="b" id="m{i}">{esc(t)}</div>' for i,t in enumerate(msgs))
    html=f"""<meta charset=utf-8><style>{FONT}{FIG}{BVP}*{{box-sizing:border-box}}body{{margin:0;width:390px;height:660px;display:flex;flex-direction:column;font:15px/1.6 {'BVP,' if lang=='vi' else 'Figtree,'}"Noto Sans TC",sans-serif;color:#111418;background:#dfe5ec}}
    .h{{flex:none;height:58px;background:#fff;display:flex;align-items:center;gap:10px;padding:0 16px;font-weight:800;font-size:18px;border-bottom:1px solid #d5dbe3}}.av{{width:34px;height:34px;border-radius:50%;overflow:hidden;display:flex;border:1px solid #e4e6ea}}.av i{{flex:1}}
    .c{{flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:flex-start;gap:8px;padding:14px 16px}}.b{{background:#fff;border-radius:4px 18px 18px 18px;padding:10px 14px;max-width:300px;overflow-wrap:anywhere}}
    .menu{{flex:none;display:block;width:390px;height:263px}}.k{{flex:none;height:44px;background:#fff;border-top:1px solid #d5dbe3;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:15px}}</style>
    <div class=h><span class=av><i style="background:#e6261f"></i><i style="background:#d99600"></i><i style="background:#0a5cff"></i><i style="background:#00a05a"></i></span>出勤系統</div><div class=c>{bub}</div><img class=menu src="{menu}"><div class=k>出勤系統 ▾</div>"""
    f=f'/tmp/chat_{name}.html'; open(f,'w',encoding='utf-8').write(html); c=b.new_context(viewport={'width':390,'height':660},device_scale_factor=DPR); g=c.new_page(); g.goto('file://'+f); g.wait_for_timeout(400); save(g.screenshot(),name); made[name]=660
    last=g.locator('.b').last.bounding_box() if msgs else None; c.close(); return [last['x'],last['y'],last['width'],last['height']] if last else None
TILE=lambda c,r:[c*130+8,660-44-263+r*131.5+9,114,114]

def run(b,lang):
    vi=lang=='vi'; L=lambda z,v:v if vi else z; menu=f'menu-{lang}'
    chat(b,lang,menu,[L('這裡是出勤系統。\n請假、出差、加班、誤餐費，點下方選單就可以登記。','Đây là hệ thống chuyên cần.\nBấm menu bên dưới để đăng ký nghỉ phép, công tác, tăng ca, tiền ăn.')])
    C={}
    # 第一次使用
    s=Shot(b,'start',lang,bound='0',start_lang='zh'); st=[]
    a=s.snap(); go=tap(TILE(1,1),a,page=True); st.append(step('start.menu',lang,menu,TILE(1,1),[go]))
    if vi:
        rl=s.r('#langBtn'); s.pg.click('#langBtn'); s.waitvi(); W(s,300); s.style(); a2=s.snap(); st.append(step('start.lang0',lang,a,rl,[tap(rl,a2)])); a=a2
    rc=s.r('#bcode'); s.pg.fill('#bcode','482915'); a3=s.snap(); st.append(step('start.code',lang,a,rc,[dict(k='type',r=rc,text='482915',to=a3)]))
    rb=s.r('#bindf .primary'); s.pg.click('#bindf .primary'); W(s,500); to=s.toast(); a4=s.snap(); s.navshot('mine'); st.append(step('start.bind',lang,a3,rb,[tap(rb,a4,page=True,toast=to,nav='mine')]))
    rw=s.r('#who'); st.append(step('start.done',lang,a4,rw,nav='mine',toast=to))
    if not vi:
        rl=s.r('#langBtn'); s.lang='zh'; s.pg.click('#langBtn'); s.waitvi(); W(s,300); s.style(); a5=s.snap(); s.lang='vi'; s.navshot('mine'); s.lang='zh'; st.append(step('start.lang',lang,a4,rl,[tap(rl,a5,navto='mine-vi')],nav='mine'))
    s.close(); C['start']=st
    # 請假
    s=Shot(b,'leave',lang,go='?go=leave'); st=[]; a=s.snap(); s.navshot('form'); N=dict(nav='form')
    st.append(step('leave.menu',lang,menu,TILE(0,0),[tap(TILE(0,0),a,page=True,nav='form')]))
    rk,rh=s.r('#f-sub'),s.r('#f-bal'); st.append(step('leave.kind',lang,a,rk,[dict(k='pick',r=rk,opts=s.opts('#f-sub'),i=0,to=a,see=s.r('#f-sub','#f-bal'))],**N))
    ra=s.r('#f-agent'); names=[x for x in s.opts('#f-agent')[1:]]; names=[n for n in names if n in('張家豪','許文彬','李建國','陳志明')]; s.pg.select_option('#f-agent','E04'); W(s); a2=s.snap(); st.append(step('leave.agent',lang,a,ra,[dict(k='pick',r=ra,opts=names,i=names.index('張家豪'),to=a2)],**N))
    st.append(step('leave.part',lang,a2,s.r('.presets'),**N))
    f,t=s.r('#f-from'),s.r('#f-to'); s.pg.fill('#f-from','2027-01-08'); s.pg.dispatch_event('#f-from','change'); W(s); a3=s.snap(); s.pg.fill('#f-to','2027-01-08'); s.pg.dispatch_event('#f-to','change'); W(s); a4=s.snap(); st.append(step('leave.date',lang,a2,s.r('#f-from','#f-to'),[tap(f,a3),tap(t,a4,see=s.r('#f-from','#f-to','#f-lh'))],**N))
    rs=s.r('#f .primary'); s.pg.click('#f .primary'); W(s,600); to=s.toast(); a5=s.snap(); s.navshot('mine'); st.append(step('leave.send',lang,a4,rs,[tap(rs,a5,page=True,toast=to,nav='mine')],**N))
    st.append(step('leave.wait',lang,a5,s.r('.row@0'),nav='mine'))
    rec=[r for r in get('/push') if r[0]=='U2']; x=json.loads(json.dumps(s.pg.evaluate("1")))
    init=call(action='init',idToken='U2'); lid=[r for r in init['recs'] if r['type']=='leave' and r['uid']=='E03'][0]['id']; get('/now',t='2027-01-06T09:10:00'); call(action='decide',idToken='U2',id=lid,ok=True); msg=[t for u,t in get('/push') if u=='U3'][-1].split('\n\nhttps')[0]; chat(b,lang,f'wait-{lang}',[]); rm=chat(b,lang,f'note-{lang}',[msg]); st.append(step('leave.note',lang,f'wait-{lang}',None,[dict(k='auto',r=rm,to=f'note-{lang}',see=rm)],cut=True)); s.close(); C['leave']=st
    # 出差
    s=Shot(b,'trip',lang,go='?go=trip'); st=[]; a=s.snap(); st.append(step('trip.menu',lang,menu,TILE(1,0),[tap(TILE(1,0),a,page=True,nav='form')]))
    st.append(step('trip.when',lang,a,s.r('.presets','#f-from','#f-to','#f-st'),**N))
    rp=s.r('#f-add'); names=[n for n in s.opts('#f-add')[1:] if n in('張家豪','許文彬','李建國','陳志明')]; s.pg.select_option('#f-add','E04'); W(s); a2=s.snap(); st.append(step('trip.ppl',lang,a,s.r('#f-ppl') if False else rp,[dict(k='pick',r=rp,opts=names,i=names.index('張家豪'),to=a2,see=s.r('#f-ppl .nm.x'))],**N))
    rn=s.r('#f-note'); nt=L('台中客戶拜訪','Thăm khách hàng ở Đài Trung'); s.pg.fill('#f-note',nt); W(s); a3=s.snap(); st.append(step('trip.note',lang,a2,rn,[dict(k='type',r=rn,text=nt,to=a3)],**N))
    rs=s.r('#f .primary'); s.pg.click('#f .primary'); W(s,600); to=s.toast(); a4=s.snap(); st.append(step('trip.send',lang,a3,rs,[tap(rs,a4,page=True,toast=to,nav='form')],**N))
    st.append(step('trip.meal',lang,a4,s.r('#f > .hint@0'),**N)); s.close(); C['trip']=st
    # 加班
    s=Shot(b,'ot',lang,go='?go=ot'); st=[]; a=s.snap(); st.append(step('ot.menu',lang,menu,TILE(2,0),[tap(TILE(2,0),a,page=True,nav='form')]))
    rd=s.r('#f-date'); s.pg.fill('#f-date','2027-01-05'); s.pg.dispatch_event('#f-date','change'); W(s); a2=s.snap(); st.append(step('ot.date',lang,a,rd,[tap(rd,a2)],**N))
    re_=s.r('#f-e'); s.pg.fill('#f-e','20:00'); s.pg.dispatch_event('#f-e','change'); W(s); a3=s.snap(); st.append(step('ot.time',lang,a2,s.r('#f-s','#f-e'),[tap(re_,a3,see=s.r('#f-oth'))],**N))
    st.append(step('ot.eat',lang,a3,s.r('.checks label@0','#f-oth'),**N))
    rp=s.r('#f-add'); names=[n for n in s.opts('#f-add')[1:] if n in('張家豪','許文彬','李建國','陳志明')]; s.pg.select_option('#f-add','E05'); W(s); a4=s.snap(); st.append(step('ot.ppl',lang,a3,rp,[dict(k='pick',r=rp,opts=names,i=names.index('許文彬'),to=a4,see=s.r('#f-ppl .nm.x'))],**N))
    rs=s.r('#f .primary'); s.pg.click('#f .primary'); W(s,600); to=s.toast(); a5=s.snap()
    h=Shot(b,'ot',lang,go='?go=ot'); h.n=20; h.pg.fill('#f-date','2027-01-03'); h.pg.dispatch_event('#f-date','change'); W(h); a6=h.snap(); st.insert(4,step('ot.off',lang,a6,h.r('#f-compw'),nav='form',cut=True)); h.close()
    st.append(step('ot.send',lang,a4,rs,[tap(rs,a5,page=True,toast=to,nav='mine')],**N)); s.navshot('mine'); s.close(); C['ot']=st
    # 誤餐費
    s=Shot(b,'meal',lang,go='?go=meal',seed='trip'); st=[]; a=s.snap(); st.append(step('meal.menu',lang,menu,TILE(0,1),[tap(TILE(0,1),a,page=True,nav='form')]))
    st.append(step('meal.date',lang,a,s.r('#f-date'),**N))
    ck=s.pg.locator('#f .checks label').nth(2); rk=s.box(ck); ck.click(); W(s); a2=s.snap(); st.append(step('meal.kind',lang,a,s.r('#f .checks'),[tap(rk,a2)],**N))
    p1=s.box(s.pg.locator('[data-act=padd][data-v=E04]')); s.pg.click('[data-act=padd][data-v=E04]'); W(s); a3=s.snap(); p2=s.box(s.pg.locator('[data-act=padd][data-v=E05]')); s.pg.click('[data-act=padd][data-v=E05]'); W(s); a4=s.snap(); st.append(step('meal.ppl',lang,a2,p1,[tap(p1,a3),tap(p2,a4,see=s.r('#f-ppl .nm.x'))],**N))
    st.append(step('meal.sum',lang,a4,s.r('#f-ppl > p:last-child'),**N))
    rs=s.r('#f .primary'); s.pg.click('#f .primary'); W(s,600); to=s.toast(); a5=s.snap(); s.navshot('mine'); st.append(step('meal.send',lang,a4,rs,[tap(rs,a5,page=True,toast=to,nav='mine')],**N)); s.close(); C['meal']=st
    # 外包
    s=Shot(b,'vend',lang,go='?go=leave',seed='vend'); st=[]; a=s.snap(); st.append(step('vend.menu',lang,menu,TILE(0,0),[tap(TILE(0,0),a,page=True,nav='form')]))
    rt=s.r('.seg button@4'); s.pg.click('.seg button >> nth=4'); W(s); a2=s.snap(); st.append(step('vend.tab',lang,a,rt,[tap(rt,a2)],**N))
    ro=s.r('#v-sel'); op=[o for o in s.opts('#v-sel')][1:]; s.pg.select_option('#v-sel','大成工程'); W(s); a3=s.snap(); st.append(step('vend.org',lang,a2,ro,[dict(k='pick',r=ro,opts=op,i=0,to=a3)],**N))
    s.pg.click('[data-v="v-n,-1"]'); W(s); a3b=s.snap()  # 帶入上次 2 人，先回到 1 人的畫面不用
    s.pg.click('[data-v="v-n,1"]'); W(s)
    rf=s.r('#v-to'); s.pg.fill('#v-to','2027-01-08'); s.pg.dispatch_event('#v-to','change'); W(s); a4=s.snap(); st.append(step('vend.date',lang,a3,s.r('#v-from','#v-to'),[tap(rf,a4)],**N))
    rn=s.r('[data-v="v-n,1"]'); rr=s.r('.step@0'); s.pg.click('[data-v="v-n,1"]'); W(s); a5=s.snap(); st.append(step('vend.n',lang,a4,rr,[tap(rn,a5)],**N))
    st.append(step('vend.eat',lang,a5,s.r('.step@1','.step@2','#v-lh'),**N))
    rs=s.r('#f .primary'); s.pg.click('#f .primary'); W(s,700); to=s.toast(); a6=s.snap(); s.navshot('mine'); st.append(step('vend.send',lang,a5,rs,[tap(rs,a6,page=True,toast=to,nav='mine')],**N))
    st.append(step('vend.mine',lang,a6,s.r('#myv','#myv + .row'),nav='mine')); s.close(); C['vend']=st
    # 我的紀錄
    s=Shot(b,'mine',lang,go='?go=mine',seed='mine'); st=[]; M=dict(nav='mine'); a=s.snap(); st.append(step('mine.menu',lang,menu,TILE(1,1),[tap(TILE(1,1),a,page=True,nav='mine')]))
    st.append(step('mine.bal',lang,a,s.r('.quota'),**M)); st.append(step('mine.list',lang,a,s.r('main > .row'),**M))
    row=s.pg.locator('main > .row').filter(has=s.pg.locator('[data-act=cancel]')).first; re2=s.box(row.locator('[data-act=edit]')); row.locator('[data-act=edit]').click(); W(s,400); a2=s.snap(); s.navshot('mine'); st.append(step('mine.edit',lang,a,re2,[tap(re2,a2,page=True,nav='mine')],**M))
    n2=L('高雄客戶拜訪','Thăm khách hàng ở Cao Hùng'); s.pg.fill('#f-note',n2); a3=s.snap(); rn=s.r('#f-note'); rs=s.r('#f .primary'); s.pg.click('#f .primary'); W(s,600); to=s.toast(); a4=s.snap(); st.append(step('mine.save',lang,a2,rn,[dict(k='type',r=rn,text=n2,to=a3),tap(rs,a4,page=True,toast=to,nav='mine',keep=True)],**M))
    row=s.pg.locator('main > .row').filter(has=s.pg.locator('[data-act=cancel]')).first; rc=s.box(row.locator('[data-act=cancel]')); row.locator('[data-act=cancel]').click(); W(s); a5=s.snap(); rc2=s.box(row.locator('[data-act=cancel]')); row.locator('[data-act=cancel]').click(); W(s,500); to=s.toast(); a6=s.snap(); st.append(step('mine.del',lang,a4,rc,[tap(rc,a5,see=rc2,now=True),tap(rc2,a6,toast=to,clear=True)],**M))
    lv=s.pg.locator('main > .row').filter(has=s.pg.locator('[data-act=withdraw],[data-act=lcancel]')); bx=[s.box(lv.nth(i)) for i in range(lv.count())]; un=[min(b[0] for b in bx),min(b[1] for b in bx),max(b[0]+b[2] for b in bx)-min(b[0] for b in bx),max(b[1]+b[3] for b in bx)-min(b[1] for b in bx)]; st.append(step('mine.leave',lang,a6,un,**M)); s.close()
    # 假已經開始：申請銷假
    s=Shot(b,'mine',lang,go='?go=mine',seed='started',now='2027-01-06T10:00:00'); s.n=20; a7=s.snap(); rx=s.r('main > .row@0'); st.append(step('mine.started',lang,a7,rx,cut=True,**M)); s.close(); C['mine']=st
    return C
with sync_playwright() as p:
    res={}
    for lang in ('zh','vi'):
        l={'zh':'zh-TW','vi':'vi-VN'}[lang]; b=p.chromium.launch(args=[f'--lang={l}'],env={**os.environ,'LANGUAGE':l.replace('-','_'),'LANG':l.replace('-','_')+'.UTF-8'}); res[lang]=run(b,lang); b.close()
used={st['img'] for l in res.values() for c in l.values() for st in c}|{a['to'] for l in res.values() for c in l.values() for st in c for a in st['acts'] if a.get('to')}|{k for k in made if k.startswith('nav-')}
for f in os.listdir(OUT):
    if f[:-5] not in used: os.remove(f'{OUT}/{f}')
json.dump(dict(steps=res,h={k:v for k,v in made.items() if k in used}),open('/home/claude/guide/steps.json','w'),ensure_ascii=False,indent=1)
print('畫面',len(used),'張',round(sum(os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT))/1e6,2),'MB'); 
for lang in res: print(lang,{k:len(v) for k,v in res[lang].items()})
for lang in res:
    for c in res[lang].values():
        for st in c:
            for a in st['acts']:
                if a.get('toast'): print(lang,st['id'],'→',a['toast'])
