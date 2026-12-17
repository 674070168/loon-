// BTR multi-thread for Loon/Egern-compat runtime
const HOSTS=["upos-tf-all-hw.bilivideo.com", "upos-tf-all-tx.bilivideo.com", "upos-sz-mirrorhwb.bilivideo.com", "upos-sz-mirror08ct.bilivideo.com", "upos-sz-mirrorcos.bilivideo.com", "upos-sz-mirrorali.bilivideo.com", "upos-sz-mirrorhwo1.bilivideo.com", "upos-sz-mirrorcoso1.bilivideo.com", "upos-sz-mirroralio1.bilivideo.com", "upos-sz-mirror14b.bilivideo.com"];
const CHUNK=512*1024;
(function(){
  const url=$request.url;
  const headers=$request.headers||{};
  const range=headers.Range||headers.range;
  const m=range&&/^bytes=(\d+)-(\d*)$/.exec(String(range).trim());
  if(!m||!m[2]) return $done({});
  const start=+m[1],end=+m[2],total=end-start+1;
  if(total<CHUNK) return $done({});
  let stats={};
  try{stats=JSON.parse($persistentStore.read("biliBtrStats")||"{}")}catch(e){}
  const hosts=[...HOSTS].sort((a,b)=>(stats[b]||0)-(stats[a]||0));
  const chunks=[];
  for(let s=start,i=0;s<=end;s+=CHUNK,i++)chunks.push({s,e:Math.min(s+CHUNK-1,end),host:hosts[i%hosts.length]});
  let done=0,failed=false;const parts=new Array(chunks.length);
  chunks.forEach((c,idx)=>{
    const u=url.replace(/^https:\/\/[^/]+/,"https://"+c.host);
    const t0=Date.now();
    $httpClient.get({url:u,headers:{Range:`bytes=${c.s}-${c.e}`},"binary-mode":true,timeout:15},(err,resp,data)=>{
      if(failed)return;
      if(err||!resp||(resp.status!==206&&resp.status!==200)||!data||data.length!==c.e-c.s+1){failed=true;return $done({});}
      const speed=data.length/Math.max(1,Date.now()-t0);
      stats[c.host]=stats[c.host]?stats[c.host]*0.7+speed*0.3:speed;
      parts[idx]=data;
      if(++done===chunks.length){
        try{$persistentStore.write(JSON.stringify(stats),"biliBtrStats")}catch(e){}
        const body=new Uint8Array(total);let off=0;
        for(const p of parts){body.set(p,off);off+=p.length;}
        $done({response:{status:206,headers:{"Content-Type":"video/mp4","Content-Length":String(total),"Content-Range":`bytes ${start}-${end}/*`,"Accept-Ranges":"bytes"},body}});
      }
    });
  });
})();
