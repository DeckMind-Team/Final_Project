import fs from 'node:fs'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
const dir='data/exports/david_phases_1_2/', schema='david_plan_b_20261215'
const sha=t=>createHash('sha256').update(t).digest('hex')
const read=p=>fs.readFileSync(p,'utf8')
const original=read('db/schema.sql'),sql=read(new URL('stage.sql',import.meta.url)),raw=read(dir+'input.json')
assert.equal(sha(original),'9e1e09687cc304dd3be97f3d870fbd8ea33088e73e1d06e163495f1cb01dd41c')
assert.equal(sha(sql),'ed82744da35b6503857182466876f0ad48ceefbdb4aa1cced7edd5d6cace1365')
assert.equal(sha(raw),'946ccd68e3629f21112520ab63a48d983538a2f7ae41860229020f812922214f')
const payload=JSON.parse(raw)
const q=(query,...params)=>({query,params})
const batch=sql.split(';').map(x=>x.trim()).filter(Boolean).map(t=>{
 if(!t.includes('$1'))return q(t)
 const table=t.match(/INSERT INTO (\w+)/)[1]
 const key={cards:'cards',banlists:'dates',banlist_entries:'entries',tournaments:'events',decks:'decks',deck_cards:'members',data_quality_issues:'issues'}[table]
 if(table==='ingestion_runs')return q(t,sha(raw))
 assert(key)
 return q(t,JSON.stringify(payload[key]))
})
const views=['v_deck_summary','v_deck_legality'].map(n=>q(original.match(new RegExp('CREATE VIEW '+n+' AS[^;]+'))[0]))
batch.push(...views)
const verify=q("SELECT 1 / CASE WHEN (SELECT count(*) FROM cards)=780 AND (SELECT count(*) FROM banlists)=10 AND (SELECT count(*) FROM banlist_entries)=2230 AND (SELECT count(*) FROM tournaments)=4 AND (SELECT count(*) FROM decks)=100 AND (SELECT count(*) FROM deck_cards)=4281 AND (SELECT sum(quantity) FROM deck_cards)=7225 AND (SELECT count(*) FROM v_deck_legality WHERE is_legal)=100 AND (SELECT count(*) FROM data_quality_issues)=18 AND (SELECT count(DISTINCT near_duplicate_group) FROM decks)=38 AND NOT EXISTS (SELECT FROM decks GROUP BY event_name HAVING count(*)<>25) AND NOT EXISTS (SELECT FROM tournaments t WHERE banlist_id IS DISTINCT FROM (SELECT max(effective_date) FROM banlists WHERE effective_date<=t.start_date)) AND NOT EXISTS (SELECT FROM deck_cards JOIN decks USING(deck_id) JOIN cards USING(card_id) WHERE tcg_release_date IS NULL OR tcg_release_date>event_date) AND NOT EXISTS (SELECT FROM pg_namespace n CROSS JOIN LATERAL aclexplode(coalesce(n.nspacl,acldefault('n',n.nspowner))) a WHERE n.nspname='david_plan_b_20261215' AND a.grantee<>n.nspowner) THEN 1 ELSE 0 END AS verified")
batch.push(verify)
const audit=[q('SET LOCAL search_path TO david_plan_b_20261215, pg_catalog'),verify,
 q('select event_name,event_date,banlist_id,count(*) as decks,sum(main_count+extra_count+side_count) as copies from decks join v_deck_legality using(deck_id) where is_legal group by 1,2,3 order by 2'),
 q('select deck_id,section,card_id,quantity from deck_cards order by 1,2,3'),
 q('select banlist_id::text as banlist_id,card_id,status from banlist_entries order by 1,2'),
 q('select deck_id,placement,content_hash,near_duplicate_group from decks order by 1'),
 q('select source_id,fetched,loaded,rejected,reserve,payload_sha256 from ingestion_runs order by run_id')]
const snapshot=q("select current_database() as db, (select count(*) from public.decks) decks,(select count(*) from public.tournaments) events,(select count(*) from public.banlists) lists,(select count(*) from public.banlist_entries) entries,(select count(*) from public.deck_cards) members,(select count(*) from public.ingestion_runs) runs,(select md5(string_agg(to_jsonb(d)::text,',' order by source_id)) from public.data_sources d) sources_hash,(select md5(string_agg(to_jsonb(b)::text,',' order by card_id)) from public.banlist_entries b) rules_hash,to_regnamespace('david_plan_b_20261215') is not null as exists_already")
function check(r){
 const cmp=(a,b)=>assert.deepEqual(a.map(row=>row.map(String).join('|')).sort(),b.map(row=>row.map(String).join('|')).sort())
 cmp(r[3].map(x=>[x.deck_id,x.section,x.card_id,x.quantity]),payload.members.map(x=>[x.id,x.section,x.cid,x.qty]))
 cmp(r[4].map(x=>[String(x.banlist_id).slice(0,10),x.card_id,x.status]),payload.entries.map(x=>[x.day,x.cid,x.status]))
 cmp(r[5].map(x=>[x.deck_id,x.placement,x.content_hash,x.near_duplicate_group]),payload.decks.map(x=>[x.id,x.placement,x.digest,x.grp]))
 assert(r[6].every(x=>x.payload_sha256===sha(raw)))
 console.log(r[2])
}
async function run(){
 const mode=process.argv[2]
 if(mode==='local'){
  const {PGlite}=await import('../../../data/exports/david_phases_1_2/node_modules/@electric-sql/pglite/dist/index.js')
  const db=new PGlite()
  const exec=qs=>db.transaction(async t=>{let rows=[];for(const [i,item] of qs.entries()){try{rows.push((await t.query(item.query,item.params)).rows)}catch(e){console.log(i,e.message);throw e}}return rows})
  await exec(batch)
  check(await exec(audit))
  await db.close()
  return
 }
 assert(['publish','verify','preflight'].includes(mode))
 const uri=process.env.DATABASE_URL,u=new URL(uri)
 assert(u.hostname.endsWith('.neon.tech')&&u.pathname==='/deckmind')
 async function neon(queries,write=false){
  const resp=await fetch('https://'+u.hostname+'/sql',{method:'POST',redirect:'error',signal:AbortSignal.timeout(45000),headers:{'Neon-Connection-String':uri,'Content-Type':'application/json','Neon-Batch-Read-Only':write?'false':'true'},body:JSON.stringify({queries})})
  const v=await resp.json()
  if(!resp.ok){console.log('PG',v.code,resp.status,v.position);throw Error('Batch failed')}
  return v.results.map(x=>x.rows)
 }
 const before=(await neon([snapshot]))[0][0]
 console.log(before)
 if(mode==='preflight')return
 if(mode==='publish'){
  assert(before.db==='deckmind'&&before.exists_already===false)
  assert(before.decks==='245'&&before.events==='0'&&before.lists==='1')
  await neon([q("select 1 / case when current_database()='deckmind' then 1 else 0 end"),...batch],true)
 }
 const r=await neon([...audit,snapshot])
 check(r)
 const after=r.at(-1)[0]
 assert.deepEqual(after,{...before,exists_already:true})
 console.log('verified private scope and shared snapshot')
 if(mode==='publish')fs.writeFileSync(dir+'receipt.json',JSON.stringify({before,after,events:r[2],runs:r[6],payload:sha(raw)},null,2),{flag:'wx'})
}
run().catch(e=>{console.error(e.name,e.code||e.cause?.code,e.message.slice(0,140));process.exitCode=1})
