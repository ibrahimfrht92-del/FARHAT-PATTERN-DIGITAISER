const version='farhat-shell-1'
const shell=['./','Cairo.ttf','farhat.png','upload.js','capture.js','app.webmanifest','192.png','512.png']
const urls=new Set(shell.map(path=>new URL(path,self.registration.scope).href))
self.addEventListener('install',event=>event.waitUntil(
 caches.open(version).then(cache=>cache.addAll(shell))
))
self.addEventListener('activate',event=>event.waitUntil((async()=>{
 for(const name of await caches.keys()){
  if(name.startsWith('farhat-shell-')&&name!==version)await caches.delete(name)
 }
 await self.clients.claim()
})()))
self.addEventListener('fetch',event=>{
 if(event.request.method==='GET'&&urls.has(event.request.url)){
  event.respondWith(caches.open(version).then(cache=>cache.match(event.request)).then(hit=>hit||fetch(event.request)))
 }
})
