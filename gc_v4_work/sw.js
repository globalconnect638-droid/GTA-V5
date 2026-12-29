const CACHE='grand-city-v9-network-first-20261229';
const SHELL=['/','/index.html','/manifest.webmanifest','/icon-192.png','/icon-512.png'];

self.addEventListener('install',event=>{
  event.waitUntil((async()=>{
    const cache=await caches.open(CACHE);
    await Promise.all(SHELL.map(async path=>{
      try{
        const response=await fetch(path,{cache:'reload'});
        if(response.ok) await cache.put(path,response);
      }catch(error){}
    }));
    await self.skipWaiting();
  })());
});

self.addEventListener('activate',event=>{
  event.waitUntil((async()=>{
    for(const key of await caches.keys()){
      if(key!==CACHE) await caches.delete(key);
    }
    await self.clients.claim();
  })());
});

self.addEventListener('fetch',event=>{
  const request=event.request;
  if(request.method!=='GET') return;
  const url=new URL(request.url);
  if(url.pathname.startsWith('/api/')||url.pathname.startsWith('/ws/')) return;

  event.respondWith((async()=>{
    const cache=await caches.open(CACHE);
    try{
      const response=await fetch(request);
      if(response.ok && (url.origin===self.location.origin || url.hostname==='cdn.jsdelivr.net')){
        await cache.put(request,response.clone());
      }
      return response;
    }catch(error){
      const cached=await cache.match(request);
      if(cached) return cached;
      if(request.mode==='navigate'){
        const shell=await cache.match('/index.html');
        if(shell) return shell;
      }
      return new Response('This resource is unavailable offline. Reconnect and try again.',{
        status:503,
        headers:{'Content-Type':'text/plain; charset=utf-8'}
      });
    }
  })());
});
