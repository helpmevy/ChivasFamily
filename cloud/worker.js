// Chivas English: one account per learner, kept in step between devices.
// A device holds a random key for each learner it knows. A key reads and writes that learner
// only. Getting a key for an existing learner takes their password, or the ADMIN secret that
// sits in the family's private recovery link.
import {DurableObject} from 'cloudflare:workers'

const KEEP_DAYS = 30, MAX_SIZE = 200000, MAX_ACCOUNTS = 500, NEW_PER_IP = 20, MAX_KEYS = 20
const TRIES = 10, TRY_TIME = 600000
const hex = buf => Array.from(new Uint8Array(buf), n => n.toString(16).padStart(2, '0')).join('')
const bytes = s => new TextEncoder().encode(s)
const hash = async s => hex(await crypto.subtle.digest('SHA-256', bytes(s)))
const today = () => new Date(Date.now() + 7 * 3600000).toISOString().slice(0, 10) // Vietnam time
const no = (status, error) => ({status, error})
async function derive(pass, salt = crypto.randomUUID()) {
  const k = await crypto.subtle.importKey('raw', bytes(pass), 'PBKDF2', false, ['deriveBits'])
  return {salt, pass: hex(await crypto.subtle.deriveBits({name: 'PBKDF2', salt: bytes(salt), iterations: 100000, hash: 'SHA-256'}, k, 256))}
}

export default {
  async fetch(req, env) {
    const origin = req.headers.get('Origin') || ''
    const ours = origin === 'https://helpmevy.github.io' || (env.LOCAL && /^http:\/\/(localhost|127\.0\.0\.1):\d+$/.test(origin))
    const headers = {'cache-control': 'no-store', vary: 'Origin', ...(ours && {'access-control-allow-origin': origin})}
    const answer = ({status = 200, ...body}) => Response.json(body, {status, headers})
    if (!ours) return answer(no(403, 'origin'))
    if (req.method !== 'POST') return answer(no(405, 'method'))
    if (Number(req.headers.get('Content-Length')) > MAX_SIZE) return answer(no(413, 'size'))
    const text = await req.text()
    if (text.length > MAX_SIZE) return answer(no(413, 'size'))
    let p
    try { p = JSON.parse(text) } catch {}
    if (!p || typeof p !== 'object') return answer(no(400, 'data'))
    try {
      const admin = !!env.ADMIN && typeof p.token === 'string' && await hash(p.token) === await hash(env.ADMIN)
      const ip = await hash('ip' + (req.headers.get('CF-Connecting-IP') || ''))
      return answer(await env.LEARNERS.getByName('family').handle(new URL(req.url).pathname, p, ip, admin))
    } catch (e) {
      console.error(e.name, e.message)
      return answer(no(500, 'server'))
    }
  }
}

export class Learners extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env)
    this.sql = ctx.storage.sql
    this.sql.exec(`
      CREATE TABLE IF NOT EXISTS accounts (acc TEXT PRIMARY KEY, name TEXT, login TEXT UNIQUE, salt TEXT, pass TEXT,
        rev INTEGER, at INTEGER, json TEXT, device TEXT, ip TEXT, created TEXT);
      CREATE TABLE IF NOT EXISTS keys (k TEXT PRIMARY KEY, acc TEXT, at INTEGER);
      CREATE TABLE IF NOT EXISTS copies (acc TEXT, day TEXT, at INTEGER, json TEXT, PRIMARY KEY (acc, day));
      CREATE TABLE IF NOT EXISTS tries (acc TEXT PRIMARY KEY, at INTEGER, n INTEGER);
    `)
  }
  run(q, ...args) { return this.sql.exec(q, ...args).toArray() }
  account(acc) { return this.run('SELECT * FROM accounts WHERE acc=?', acc)[0] }
  holder(k) { return this.run('SELECT a.* FROM keys k JOIN accounts a ON a.acc=k.acc WHERE k.k=?', k)[0] }
  link(k, acc) {
    this.run('INSERT OR REPLACE INTO keys VALUES (?,?,?)', k, acc, Date.now())
    this.run('DELETE FROM keys WHERE acc=? AND k NOT IN (SELECT k FROM keys WHERE acc=? ORDER BY at DESC LIMIT ?)', acc, acc, MAX_KEYS)
  }
  create(k, device, ip) {
    const day = today(), count = (q, ...args) => this.run('SELECT count(*) n FROM accounts' + q, ...args)[0].n
    if (count('') >= MAX_ACCOUNTS || count(' WHERE ip=? AND created=?', ip, day) >= NEW_PER_IP) return
    const acc = crypto.randomUUID()
    this.run('INSERT INTO accounts VALUES (?,?,NULL,NULL,NULL,0,?,?,?,?,?)', acc, '', Date.now(), '{}', String(device || '').slice(0, 40), ip, day)
    this.link(k, acc)
    return this.account(acc)
  }
  who({acc, name, pass, rev}) { return {acc, name, locked: !!pass, rev} }
  full(a) { return {...this.who(a), state: JSON.parse(a.json)} }

  // Checks and writes that belong together have no await between them, so requests cannot mix.
  async handle(path, p, ip, admin) {
    if (['/list', '/copy', '/open'].includes(path) && !admin) return no(403, 'token')
    if (path === '/list') return {list: this.list()}
    if (path === '/copy') {
      const json = this.run('SELECT json FROM copies WHERE acc=? AND day=?', String(p.acc), String(p.day))[0]?.json
      return json ? {state: JSON.parse(json)} : no(404, 'missing')
    }
    if (typeof p.key !== 'string' || !/^[\w-]{30,64}$/.test(p.key)) return no(400, 'data')
    const k = await hash(p.key)
    if (path === '/open') {
      const a = this.account(String(p.acc))
      if (!a) return no(404, 'missing')
      this.link(k, a.acc)
      return this.full(a)
    }
    if (path === '/sync') return this.sync(k, p, ip)
    if (path === '/account') return this.rename(k, p, ip)
    if (path === '/login') return this.login(k, p)
    return no(404, 'path')
  }
  sync(k, {state, rev, device}, ip) {
    if (state !== undefined && (!state || typeof state !== 'object' || Array.isArray(state))) return no(400, 'data')
    let a = this.holder(k)
    if (!a) {
      if (!state) return {unknown: true}
      a = this.create(k, device, ip)
      if (!a) return no(429, 'limit')
    }
    if (rev !== a.rev) return this.full(a) // another device saved since: the sender merges and tries again
    if (!state) return this.who(a)
    const json = JSON.stringify(state), now = Date.now()
    this.run('UPDATE accounts SET rev=?, at=?, json=? WHERE acc=?', a.rev + 1, now, json, a.acc)
    // one copy a day, so a mistake today never replaces yesterday's
    this.run('INSERT OR REPLACE INTO copies VALUES (?,?,?,?)', a.acc, today(), now, json)
    this.run('DELETE FROM copies WHERE acc=? AND day NOT IN (SELECT day FROM copies WHERE acc=? ORDER BY day DESC LIMIT ?)', a.acc, a.acc, KEEP_DAYS)
    return {...this.who(a), rev: a.rev + 1, saved: true}
  }
  async rename(k, p, ip) {
    const name = String(p.name || '').normalize('NFC').replace(/\s+/g, ' ').trim(), login = name.toLowerCase()
    if (!name || name.length > 24) return no(400, 'name')
    if (typeof p.pass !== 'string' || p.pass.length < 4 || p.pass.length > 64) return no(400, 'short')
    const {salt, pass} = await derive(p.pass)
    let a = this.holder(k)
    if (this.run('SELECT 1 FROM accounts WHERE login=? AND acc<>?', login, a?.acc || '').length) return no(409, 'taken')
    a ??= this.create(k, p.device, ip)
    if (!a) return no(429, 'limit')
    this.run('UPDATE accounts SET name=?, login=?, salt=?, pass=? WHERE acc=?', name, login, salt, pass, a.acc)
    return this.who(this.account(a.acc))
  }
  // Without a name: checks the password of a learner this device already knows.
  async login(k, p) {
    const known = p.name === undefined
    const a = known ? this.holder(k) : this.run('SELECT * FROM accounts WHERE login=?', String(p.name).normalize('NFC').replace(/\s+/g, ' ').trim().toLowerCase())[0]
    if (!a) return no(403, 'wrong')
    if (a.pass) {
      const t = this.run('SELECT at, n FROM tries WHERE acc=?', a.acc)[0], open = t && Date.now() - t.at < TRY_TIME
      if (open && t.n >= TRIES) return no(429, 'wait')
      this.run('INSERT OR REPLACE INTO tries VALUES (?,?,?)', a.acc, open ? t.at : Date.now(), open ? t.n + 1 : 1)
      if ((await derive(String(p.pass || ''), a.salt)).pass !== a.pass) return no(403, 'wrong')
      this.run('DELETE FROM tries WHERE acc=?', a.acc)
    }
    if (!known) this.link(k, a.acc)
    return this.full(this.account(a.acc))
  }
  list() {
    const size = l => Array.isArray(l) ? l.length : 0
    return this.run('SELECT acc, name, device, pass, rev, at, json FROM accounts WHERE rev > 0 OR pass IS NOT NULL ORDER BY at DESC LIMIT 50').map(({json, device, at, ...a}) => {
      const units = Object.entries(JSON.parse(json)).filter(([k]) => /^U\d\d$/.test(k)).map(([, u]) => u || {})
      const sum = f => units.reduce((n, u) => n + size(u[f]), 0)
      return {...this.who(a), device, at, words: sum('words'), books: sum('books'), scores: sum('scores'),
        days: this.run('SELECT day FROM copies WHERE acc=? ORDER BY day DESC', a.acc).map(r => r.day)}
    })
  }
}
