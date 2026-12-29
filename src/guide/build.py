# 把步驟資料放進網頁
import json,re,sys,subprocess,hashlib
sys.path.insert(0,'/home/claude/guide'); from story import CLIPS,ORDER,T
d=json.load(open('/home/claude/guide/steps.json')); import os
VO=json.load(open('/home/claude/guide/voice.json')) if os.path.exists('/home/claude/guide/voice.json') else {}
G=dict(v=sys.argv[1] if len(sys.argv)>1 else '1',order=ORDER,h=d['h'],clips={})
CP='tiền ăn|tăng ca|công tác|nghỉ phép|quản lý|bộ phận|tổng vụ|đăng ký|nhà thầu|thầu phụ|nghỉ bù|3 ngày|30 phút|hôm nay|hôm đó|Nhân sự|đồng nghiệp|liên kết|tự động|kết thúc|bắt đầu|bên dưới|bên phải|Đã duyệt|Chờ duyệt|cần duyệt|lần sau|buổi sáng|buổi chiều|cơm trưa|cuối tháng|quá hạn|thay thế|loại phép|cả ngày|thông báo|ngày nghỉ|không cần|ai đi cùng|mã liên kết|bản ghi|số tiền|sau khi'
nb=lambda z:re.sub(r'«[^»]{1,20}»|\([^)]{1,20}\)|(?i:'+CP+')',lambda m:m.group(0).replace(' ','\u00a0'),z)
# 09:30 和「前」不要斷開
zb=lambda z:re.sub(r'(?<=\d:\d\d) (?=[\u4e00-\u9fff])','\u00a0',z)
for k in ORDER:
    c=CLIPS[k]; o=dict(c=c['color'],t=c['tint'])
    for l in ('zh','vi'):
        st=[]
        for s in d['steps'][l][k]:
            a,b,x,y=T[s['id']]; s=dict(s); s['m'],s['s']=(zb(a),zb(b)) if l=='zh' else (nb(x),nb(y)); v=VO.get(l,{}).get(k,{}).get(s['id'])
            if v: s['v']=v['ms']
            del s['id']; st.append(s)
        o[l]=dict(n=c[l][0],d=c[l][1],key=[nb(z) if l=='vi' else zb(z) for z in c['key'+l]],steps=st)
        if VO.get(l,{}).get(k): assert all('v' in s for s in st),(l,k,'有步驟沒有旁白'); o[l]['vo']=dict(t=VO[l][k]['title']['ms'],k=VO[l][k]['keys']['ms'])
        if k=='start' and l=='vi': o[l]['b']='Lần đầu'
        if k=='mine': o[l]['b']={'zh':'我的紀錄','vi':'Lịch sử'}[l]
    G['clips'][k]=o
h=open('/home/claude/guide/page.html',encoding='utf-8').read(); js=json.dumps(G,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
h=h.replace('/*DATA*/null',js)
# 舊手機也能跑
i=h.rindex('<script>\n{'); j=h.index('</script>',i); open('/tmp/g_in.js','w').write(h[i+8:j]); subprocess.run(['npx','-y','esbuild@0.24.0','/tmp/g_in.js','--target=safari12','--outfile=/tmp/g_out.js','--log-level=error','--charset=utf8'],check=True)
h=h[:i]+'<script>\n'+open('/tmp/g_out.js').read()+h[j:]
open('/home/claude/guide/site/index.html','w',encoding='utf-8').write(h); print('網頁',len(h.encode())//1024,'KB')
