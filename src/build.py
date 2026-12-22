# Build a version that also runs on older iPhones: CSS colour fallback + script downlevelled for old Safari
import re,subprocess,sys
src,out,cfg=sys.argv[1],sys.argv[2],sys.argv[3:]
s=open(src).read()
# 1. colours: plain light values first, light-dark() only where supported
m=re.search(r'^:root\{color-scheme:light dark;(.*?)\}$',s,re.M)
pairs=re.findall(r'(--[\w-]+):light-dark\((#[0-9a-f]+),(#[0-9a-f]+)\)',m.group(1))
plain=';'.join(f'{k}:{a}' for k,a,b in pairs)
s=s.replace(m.group(0),':root{color-scheme:light;'+plain+'}\n@supports (color:light-dark(#000,#fff)){'+m.group(0).replace(':root{color-scheme:light dark;',':root{color-scheme:light dark;')+'}')
# 2. show errors on screen instead of a blank page, and a hint if loading takes too long
guard="""<script>
window.onerror=function(m){var v=document.getElementById('view');if(v)v.innerHTML='<h2>無法載入</h2><p>'+String(m).replace(/</g,'&lt;')+'</p><p>請把 LINE 和手機系統更新到最新版後再試，或截圖給管理者。</p>'};
setTimeout(function(){var v=document.getElementById('view');if(v&&(!v.innerHTML||/載入中/.test(v.innerHTML))){var ua=navigator.userAgent,io=(ua.match(/OS (\\d+[_\\d]*)/)||[])[1]||'',ln=(ua.match(/Line\\/([\\d.]+)/)||[])[1]||'';v.innerHTML='<h2>載入時間太久</h2><p>請確認網路連線，把這個畫面關掉後再從選單打開一次。若一直出現，請截圖給管理者。</p><p style="font-size:13px;color:#5b6270">停在：'+(window.__stage||'載入程式')+'<br>iOS '+io.replace(/_/g,'.')+'・LINE '+ln+'<br>'+(window.liff?'LIFF '+(liff.getVersion?liff.getVersion():''):'LIFF 未載入')+'</p>'}},15000);
</script>
"""
s=s.replace('<script src="https://static.line-scdn.net/liff/edge/2/sdk.js"></script>',guard+'<script src="https://static.line-scdn.net/liff/edge/2/sdk.js"></script>')
# 3. downlevel the app script for Safari 12+
i=s.rindex('<script>\n{'); j=s.index('</script>',i)
js=s[i+len('<script>'):j]
open('/tmp/in.js','w').write(js)
subprocess.run(['npx','-y','esbuild@0.24.0','/tmp/in.js','--target=safari12','--outfile=/tmp/out.js','--log-level=error','--charset=utf8'],check=True)
s=s[:i]+'<script>\n'+open('/tmp/out.js').read()+s[j:]
for kv in cfg:
    k,v=kv.split('=',1); s=s.replace(k,v)
open(out,'w').write(s)
print('built',out)
