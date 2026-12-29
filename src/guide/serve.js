// 測試用網站：和 GitHub Pages 一樣支援「從中間開始播」（Range）
const http=require('http'),fs=require('fs'),path=require('path');
const T={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.webp':'image/webp','.png':'image/png','.mp3':'audio/mpeg'};
const serve=(root,port)=>http.createServer((q,s)=>{
  let f=path.join(root,decodeURIComponent(q.url.split('?')[0]));if(f.endsWith('/'))f+='index.html';
  fs.stat(f,(e,st)=>{
    if(e||!st.isFile()){s.writeHead(404);return s.end()}
    const h={'Content-Type':T[path.extname(f)]||'application/octet-stream','Accept-Ranges':'bytes','Cache-Control':'no-cache'},m=/bytes=(\d+)-(\d*)/.exec(q.headers.range||'');
    if(m){const a=+m[1],b=m[2]?Math.min(+m[2],st.size-1):st.size-1;s.writeHead(206,{...h,'Content-Range':`bytes ${a}-${b}/${st.size}`,'Content-Length':b-a+1});return fs.createReadStream(f,{start:a,end:b}).pipe(s)}
    s.writeHead(200,{...h,'Content-Length':st.size});fs.createReadStream(f).pipe(s);
  });
}).listen(port,()=>console.log(root,port));
serve('/home/claude/guide/site',8802);serve('/home/claude/guide/pages',8803);
