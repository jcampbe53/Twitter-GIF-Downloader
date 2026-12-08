// In Cloudflare Worker settings, set ALLOWED_ORIGIN to https://YOURNAME.github.io (no path or trailing slash).
// Optional browser-facing bridge: only FxEmbed lookup and video.twimg.com MP4 media, never arbitrary URLs.
export default {async fetch(request,env){
 const origin=request.headers.get('Origin');const allowed=env.ALLOWED_ORIGIN;
 if(!allowed||origin!==allowed)return new Response('Origin not allowed',{status:403});
 const cors={'Access-Control-Allow-Origin':allowed,'Vary':'Origin','Access-Control-Allow-Methods':'GET, OPTIONS','Access-Control-Allow-Headers':'Content-Type','Cache-Control':'no-store'};
 const fail=(msg,status=400)=>new Response(msg,{status,headers:cors});
 if(request.method==='OPTIONS')return new Response(null,{status:204,headers:cors});if(request.method!=='GET')return fail('Method not allowed',405);
 try{const u=new URL(request.url);let target;
 if(u.pathname==='/post'){const id=u.searchParams.get('id')||'';if(!/^\d{1,25}$/.test(id))return fail('Invalid post ID');target=new URL(`https://api.fxtwitter.com/status/${id}`)}
 else if(u.pathname==='/media'){target=new URL(u.searchParams.get('url')||'');if(target.protocol!=='https:'||target.hostname!=='video.twimg.com'||target.port||target.username||target.password||!/\.mp4$/i.test(target.pathname))return fail('Invalid media URL')}
 else return fail('Not found',404);
 const r=await fetch(target.toString(),{redirect:'manual',headers:{'Accept':u.pathname==='/post'?'application/json':'video/mp4'}});if(!r.ok)return fail(`Upstream HTTP ${r.status}`,r.status>=400?r.status:502);
 const max=u.pathname==='/post'?2*1024*1024:50*1024*1024;const len=Number(r.headers.get('content-length'));if(len>max){await r.body?.cancel();return fail('Response too large',413)}
 let total=0;const stream=r.body.pipeThrough(new TransformStream({transform(chunk,controller){total+=chunk.byteLength;if(total>max){controller.error(new Error('Response too large'));return}controller.enqueue(chunk)}}));
 return new Response(stream,{headers:{...cors,'Content-Type':u.pathname==='/post'?'application/json':'video/mp4',...(len>0?{'Content-Length':String(len)}:{})}});
 }catch{return fail('Upstream request failed',502)}
}};
