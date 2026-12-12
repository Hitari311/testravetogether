const http=require('http'),fs=require('fs'),path=require('path');
const root='/tmp/pt';
http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p==='/')p='/index.html';const f=path.join(root,p);
 fs.stat(f,(e,st)=>{if(e){r.writeHead(404);return r.end();}
  const type=f.endsWith('.html')?'text/html':f.endsWith('.mp4')?'video/mp4':f.endsWith('.js')?'text/javascript':'application/octet-stream';
  const m=/bytes=(\d*)-(\d*)/.exec(q.headers.range||'');
  if(m){const s=+m[1]||0,en=m[2]?+m[2]:st.size-1;r.writeHead(206,{'Content-Type':type,'Content-Range':`bytes ${s}-${en}/${st.size}`,'Accept-Ranges':'bytes','Content-Length':en-s+1,'Access-Control-Allow-Origin':'*'});fs.createReadStream(f,{start:s,end:en}).pipe(r);}
  else{r.writeHead(200,{'Content-Type':type,'Content-Length':st.size,'Accept-Ranges':'bytes','Access-Control-Allow-Origin':'*'});fs.createReadStream(f).pipe(r);}
 });}).listen(8765,()=>console.log('up'));
