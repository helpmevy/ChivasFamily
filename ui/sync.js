// Keeps each learner's progress on this device in step with the family's Cloudflare store.
// The app always works from localStorage: nothing here may stop a lesson when the network fails.
// The first learner stays in the slot the app has always used; anyone added gets a slot of their own.
export const local=['localhost','127.0.0.1'].includes(location.hostname)
const url=local?'http://127.0.0.1:8918':'https://chivas-english-progress.home-ccf811c72c.workers.dev'
const FIRST='chivasEnglish1',USERS='chivasEnglishUsers'
let timer=0,busy=false,again=false,adopt=()=>{}

const get=k=>{try{return localStorage.getItem(k)}catch{return null}}
const parse=t=>{try{const v=JSON.parse(t);if(v&&typeof v==='object'&&!Array.isArray(v))return v}catch{}return {}}
const mark=t=>{let h=5381;for(let n=0;n<t.length;n++)h=(h*33^t.charCodeAt(n))>>>0;return h+':'+t.length}
const units=s=>Object.entries(s).filter(([k,u])=>/^U\d\d$/.test(k)&&u)
const studied=s=>!!s.days?.length||units(s).some(([,u])=>u.words?.length||u.books?.length||u.scores?.length)
const text=at=>get(at)||'{}'
// Beside each learner's progress lies the text the store last confirmed.
const base=at=>get(at+'.base')||'{}',agree=(at,t)=>localStorage.setItem(at+'.base',t)

// {now: slot of the learner studying, list: [{slot,key,acc,name,locked,rev,tries,at}]}
// It is read again before every change, as another tab may have written it.
export const users=()=>{const u=parse(get(USERS));return u.list?.length?u:{now:FIRST,list:[{slot:FIRST}]}}
const write=u=>localStorage.setItem(USERS,JSON.stringify(u))
const find=slot=>users().list.find(u=>u.slot===slot)
const set=(slot,more)=>{const u=users(),me=u.list.find(x=>x.slot===slot);if(me){Object.assign(me,more);write(u)}}
export const current=()=>{const u=users();return find(u.now)||u.list[0]}
export const slot=current().slot
export const waiting=(at=slot)=>text(at)!==base(at)&&studied(parse(text(at)))
export const learned=at=>parse(text(at))

async function post(path,data,keepalive=false){
 // no custom headers, so the browser needs no extra permission request
 const res=await fetch(url+path,{method:'POST',body:JSON.stringify(data),keepalive,signal:AbortSignal.timeout(20000)})
 const body=await res.json().catch(()=>({}))
 if(!res.ok)throw Object.assign(Error(body.error||'HTTP '+res.status),{code:body.error})
 return body
}
let model
const device=async()=>model??=(await navigator.userAgentData?.getHighEntropyValues?.(['model','platform']).then(m=>/^KF/.test(m.model)?'Máy tính bảng Fire':m.model||m.platform).catch(()=>''))||/iPhone|iPad/.exec(navigator.userAgent)?.[0]||'Máy khác'

// Both sides moved on since they last agreed on `from`: what either one learned stays, what
// either one took back goes, and the learner's place follows whoever moved it, this device first.
function merge(mine,other,from){
 const list=l=>Array.isArray(l)?l:[],same=(a,b)=>JSON.stringify(a)===JSON.stringify(b)
 const latest=(m,o,b)=>{const out={...o,...m};for(const k in o)if(same(m[k],b[k]))out[k]=o[k];return out}
 const both=(m,o,b)=>[...new Set([...m,...o])].filter(x=>!b.includes(x)||m.includes(x)&&o.includes(x))
 const out=latest(mine,other,from)
 for(const [k,m] of units(mine)){
  const o=other[k],b=from[k]||{words:[],books:[],w:0,r:0,scores:[]}
  if(!o)continue
  out[k]=latest(m,o,b)
  for(const f of ['words','books'])out[k][f]=both(list(m[f]),list(o[f]),list(b[f]))
  const a=list(m.scores),c=list(o.scores);let n=0
  while(n<a.length&&a[n]===c[n])n++
  out[k].scores=[...c,...a.slice(n)]
 }
 out.days=[...new Set([...list(mine.days),...list(other.days)])].sort()
 return out
}

// One exchange with the store. Answers whether there is more to send.
async function step(at){
 const me=find(at)
 if(!me)return false
 const before=text(at),state=parse(before),blank=!studied(state)
 if(blank&&!me.key)return false // nobody has studied here: no account is needed
 const push=waiting(at),key=me.key||crypto.randomUUID()
 // a page closed while saving never hears the answer, so it remembers what it sent
 const tries=push?[...(me.tries||[]),mark(before)].slice(-8):me.tries||[]
 set(at,{key,tries})
 const r=await post('/sync',{key,rev:blank?0:me.rev||0,...(push&&{state,device:await device()})},before.length<50000)
 if(r.unknown){agree(at,'{}');set(at,{rev:0,tries:[]});return !blank}
 const facts={acc:r.acc,name:r.name,locked:r.locked,rev:r.rev,at:Date.now()}
 if(!r.state){
  if(r.saved){agree(at,before);facts.tries=[]}
  set(at,facts);return !!r.saved&&waiting(at)
 }
 // the store holds something newer than this device last heard of, unless it is our own save
 const theirs=JSON.stringify(r.state),now=text(at),ours=!blank&&(theirs===base(at)||tries.includes(mark(theirs)))
 if(!ours){
  const next=blank||now===base(at)?theirs:JSON.stringify(merge(parse(now),r.state,parse(base(at))))
  localStorage.setItem(at,next)
  if(at===slot)adopt(next)
 }
 agree(at,theirs);set(at,{...facts,tries:[]})
 return waiting(at)
}
export async function sync(){
 clearTimeout(timer);timer=0
 if(busy){again=true;return}
 busy=true
 try{
  do{
   again=false
   for(const {slot:at} of users().list)if(at===slot||waiting(at))for(let n=0;n<6&&await step(at);n++);
  }while(again)
 }catch{clearTimeout(timer);timer=setTimeout(sync,60000)}finally{busy=false}
}
// called after every change: sends at most one save every few seconds
export function queue(){timer||=setTimeout(sync,8000)}
export function start(fn){
 adopt=fn;sync()
 addEventListener('online',sync)
 document.addEventListener('visibilitychange',()=>{if(!document.hidden||waiting())sync()})
}

// Remembers a learner on this device and makes them the one studying.
function enter(r,key){
 const u=users(),now=current(),known=u.list.find(x=>x.acc===r.acc)
 // on a device nobody has used yet the learner takes the first place
 const me=known||(!now.name&&!studied(parse(text(now.slot)))?now:{slot:FIRST+'.'+r.acc.slice(0,8)})
 const mine=u.list.find(x=>x.slot===me.slot)||(u.list.push(me),me)
 if(!known){
  const t=JSON.stringify(r.state);localStorage.setItem(me.slot,t);agree(me.slot,t)
  Object.assign(mine,{rev:r.rev,tries:[],at:Date.now()})
 }
 Object.assign(mine,{key,acc:r.acc,name:r.name,locked:r.locked})
 u.now=me.slot;write(u)
}
// sets or changes the name and password of the learner now studying
export async function secure(name,pass){
 const key=find(slot).key||crypto.randomUUID()
 set(slot,{key})
 const r=await post('/account',{key,name,pass,device:await device()})
 set(slot,{acc:r.acc,name:r.name,locked:true})
}
export async function add(name,pass){
 const key=crypto.randomUUID(),r=await post('/account',{key,name,pass,device:await device()}),u=users()
 u.list.push({slot:FIRST+'.'+r.acc.slice(0,8),key,acc:r.acc,name:r.name,locked:true,rev:0});write(u)
 return r.name
}
export async function login(name,pass){const key=crypto.randomUUID();enter(await post('/login',{key,name,pass}),key)}
export async function change(at,pass){
 const me=find(at)
 if(me.locked)await post('/login',{key:me.key,pass})
 await sync() // the last steps of whoever was studying go up first
 const u=users();u.now=at;write(u)
}
// takes an added learner off this device once everything of theirs is online
export async function forget(at,pass){
 const me=find(at)
 if(at===FIRST||at===slot||!me.locked)return
 await post('/login',{key:me.key,pass})
 for(let n=0;n<6&&await step(at);n++);
 if(waiting(at))throw Error('waiting')
 const u=users();u.list=u.list.filter(x=>x.slot!==at);write(u)
 localStorage.removeItem(at);localStorage.removeItem(at+'.base')
}
// the family's private link opens any learner without a password
export const everyone=async token=>(await post('/list',{token})).list
export async function open(token,acc){const key=crypto.randomUUID();enter(await post('/open',{token,acc,key}),key)}
