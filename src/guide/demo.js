// 使用說明用的示範系統：真正的出勤程式＋假資料（人名、廠商都是編的）
const A=require('/home/claude/test/gas.js'),http=require('http'),url=require('url');const {sheets,G,pushes,call}=A;
const emp=sheets['員工'],H=emp.d[0].slice();const col=k=>{let i=emp.d[0].indexOf(k);if(i<0){i=emp.d[0].length;emp.d[0].push(k)}return i};
const E=[['E01','王大明','管理部','管理者','2005-03-01','U1',''],['E02','陳志明','製造部','主管','2010-06-01','U2','E07'],['E03','林小美','製造部','員工','2022-07-01','U3',''],['E04','張家豪','製造部','員工','2019-07-16','U4',''],['E05','許文彬','製造部','員工','2020-01-06','U5',''],['E06','李建國','設計部','員工','2018-05-05','U6',''],['E07','蘇柏翰','管理部','人事','2015-04-01','U7','']];
emp.d.splice(1);E.forEach(([id,n,dp,r,h,u,s])=>{const row=[];const set=(k,v)=>{row[col(k)]=v};set('員工編號',id);set('姓名',n);set('部門',dp);set('角色',r);set('到職日',h);set('狀態','在職');set('綁定碼',id==='E03'?'482915':'1'+id.slice(1).padStart(5,'0'));set('LINE使用者ID',u);set('簽核人',s);for(let i=0;i<emp.d[0].length;i++)row[i]=row[i]??'';emp.d.push(row)});
const at=t=>{global.__now=new Date(t+'+08:00')};
const cal=()=>{A.run('CAL_CACHE=null')};
function reset(o){ // o.bound：林小美有沒有綁定；o.lang；o.seed
  ['紀錄','外包','異動紀錄'].forEach(k=>{if(sheets[k])sheets[k].d.splice(1)});pushes.length=0;
  emp.d.find(r=>r[0]==='E03')[col('LINE使用者ID')]=o.bound==='0'?'':'U3';
  emp.d.forEach((r,i)=>{if(i)r[col('語言')]=(r[0]==='E03'&&o.lang==='vi')?'越南文':''});
  const must=(d,m)=>{if(d.error)throw new Error(m+'：'+d.error);return d};
  const sub=(tok,t,rec)=>{at(t);return must(call({action:'submit',idToken:tok,rec}),JSON.stringify(rec))};
  const S=o.seed||'';
  if(S==='mine'){
    sub('U3','2027-01-04T20:00:00',{uid:'E03',type:'ot',from:'2027-01-04',to:'2027-01-04',start:'16:30',end:'19:00',meal:true,hrs:2,comp:false,people:['E03'],note:'趕出貨'});
    sub('U3','2027-01-05T07:40:00',{uid:'E03',type:'trip',from:'2027-01-05',to:'2027-01-05',st:'07:30',et:'16:30',people:['E03'],note:'台中客戶拜訪'});
    const l=sub('U3','2027-01-05T17:00:00',{uid:'E03',type:'leave',sub:'事假',from:'2027-01-15',to:'2027-01-15',st:'07:30',et:'16:30',agent:'E04',note:'家中有事'});const r=l.rec||l.recs[0];at('2027-01-05T17:20:00');must(call({action:'decide',idToken:'U2',id:r.id,ok:true}),'核准');
    sub('U3','2027-01-06T08:00:00',{uid:'E03',type:'leave',sub:'特休',from:'2027-01-08',to:'2027-01-08',st:'07:30',et:'16:30',agent:'E04',note:''});
  }
  if(S==='started'){const l=sub('U3','2027-01-05T17:00:00',{uid:'E03',type:'leave',sub:'特休',from:'2027-01-06',to:'2027-01-06',st:'07:30',et:'16:30',agent:'E04',note:''});const r=l.rec||l.recs[0];at('2027-01-05T17:20:00');must(call({action:'decide',idToken:'U2',id:r.id,ok:true}),'核准')}
  if(S==='trip'){sub('U3','2027-01-06T07:40:00',{uid:'E03',type:'trip',from:'2027-01-06',to:'2027-01-06',st:'07:30',et:'16:30',people:['E03','E04','E05'],note:'台中客戶拜訪'})}
  if(S==='vend'){at('2027-01-05T08:00:00');must(call({action:'vendAdd',idToken:'U3',rec:{vendor:'大成工程',from:'2027-01-05',to:'2027-01-05',n:2,names:'',st:'07:30',et:'16:30',lunch:2,veg:0,note:''}}),'外包')}
  at(o.now||'2027-01-06T08:30:00');cal();return 1;
}
http.createServer((q,res)=>{let b='';q.on('data',c=>b+=c);q.on('end',()=>{res.setHeader('Access-Control-Allow-Origin','*');res.setHeader('Content-Type','application/json');const u=url.parse(q.url,true),J=x=>res.end(JSON.stringify(x));
 try{if(u.pathname==='/reset')return J(reset(u.query));if(u.pathname==='/now'){at(u.query.t);return J(1)}if(u.pathname==='/push')return J(pushes.map(x=>[x.to,x.messages[0].text]));if(u.pathname==='/call'){return J(call(JSON.parse(b)))}
 if(q.method!=='POST')return res.end('ok');res.end(G.doPost({postData:{contents:b}}).s)}catch(e){res.statusCode=500;res.end(String(e.stack))}})}).listen(8787,()=>console.log('demo up'));
