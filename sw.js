// Opens Chivas English from this device: at once, and without a network.
// tools/build.py writes the next line: every file the app starts from, with its content hash.
const VERSION='20261225-1f6874',FILES={"index.html":"7aea3c84603c","ui/app.js":"7ec42fe12a1d","ui/sync.js":"8d39ac8a55ec","ui/style.css":"49eb5a03ad46","ui/data.json":"867121f76725","ui/nunito-latin-wght-normal.woff2":"ba344451eab2","ui/nunito-vietnamese-wght-normal.woff2":"61e5958cf3c7","ui/grape-logo.webp":"cb745a88b571","ui/grape-hero.webp":"6e5bcd4a3577","ui/units.webp":"41a6d63c9d0a"}
const base=self.registration.scope,CODE='chivas-english-app-'+VERSION,MEDIA='chivas-english-media'

// Every file is checked against its hash, so a half-published update is never taken:
// the browser tries again the next time the app opens.
async function bring(path){
 const cache=await caches.open(CODE),url=base+path+'?v='+FILES[path]
 let res=await caches.match(url) // here already, or unchanged since the version before
 if(!res){
 res=await fetch(url,{cache:'no-store'})
 const sum=new Uint8Array(await crypto.subtle.digest('SHA-256',await res.clone().arrayBuffer()))
 if(!res.ok||Array.from(sum.slice(0,6),n=>n.toString(16).padStart(2,'0')).join('')!==FILES[path])throw Error('not published yet: '+path)
 }
 await cache.put(url,res.clone())
 return res
}
self.addEventListener('install',e=>e.waitUntil(Promise.all(Object.keys(FILES).map(bring)).then(()=>self.skipWaiting())))
self.addEventListener('activate',e=>e.waitUntil((async()=>{
 // other apps share this address, so only our own old versions go
 for(const name of await caches.keys())if(name.startsWith('chivas-english-app-')&&name!==CODE)await caches.delete(name)
 await self.clients.claim()
})()))

const file=async(path,request)=>await(await caches.open(CODE)).match(base+path+'?v='+FILES[path])||bring(path).catch(()=>fetch(request))
// Sounds and pictures never change under the same address, so one download is enough.
async function media(e){
 const {request}=e,cache=await caches.open(MEDIA),hit=await cache.match(request.url),range=/^bytes=(\d+)-(\d*)$/.exec(request.headers.get('range'))
 if(!hit){
 const res=await fetch(request)
 if(res.status===200)e.waitUntil(cache.put(request.url,res.clone()).catch(()=>{}))
 return res
 }
 if(!range)return hit
 const all=await hit.blob(),from=+range[1],to=Math.min(range[2]?+range[2]:Infinity,all.size-1)
 if(from>to)return new Response(null,{status:416,headers:{'content-range':'bytes */'+all.size}})
 return new Response(all.slice(from,to+1),{status:206,headers:{'content-type':hit.headers.get('content-type')||'audio/mpeg','accept-ranges':'bytes','content-range':`bytes ${from}-${to}/${all.size}`,'content-length':to-from+1}})
}
self.addEventListener('fetch',e=>{
 const {request}=e,url=new URL(request.url),path=(url.origin+url.pathname).slice(base.length)
 if(request.method!=='GET'||!request.url.startsWith(base))return
 if(request.mode==='navigate'){if(/^(grape\/)?(index\.html)?$/.test(path))e.respondWith(file('index.html',request))}
 else if(Object.hasOwn(FILES,path))e.respondWith(file(path,request))
 else if(/^(heart\/\w+\.mp3|pictures\/[^/]+\.webp)$/.test(path))e.respondWith(media(e))
})
