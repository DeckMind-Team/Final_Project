// Run from repository root. Only SELECT, only public community/tournament fields.
import fs from 'node:fs'
const uri = process.env.DATABASE_URL
const host = new URL(uri).hostname
if (!host.endsWith('.neon.tech')) throw Error('Expected the project Neon endpoint')
const out = 'data/exports/david_20261215'
fs.mkdirSync(out,{recursive:true})
const src = fs.readFileSync('etl/loaders/export_decks.py','utf8')
const decks = src.split('DECKS_SQL = """')[1].split('"""')[0]
  .replaceAll('%(source)s','NULL').replaceAll('%(verified)s','false')
  .replace('d.external_id AS deck_key, d.name AS deck_name,','')
const cards = src.split('CARDS_SQL = """')[1].split('"""')[0].replace('c.description','c.konami_id')
const queries = {decks_export:decks,cards_export:cards,
  db_banlist:'select format,effective_date,card_id,name as card_name,status from banlists join banlist_entries using(banlist_id) join cards using(card_id) order by effective_date,card_id',
  checks:'select l.* from v_deck_legality l join decks d using(deck_id) where d.origin in (\'community\',\'tournament\') order by deck_id',
  issues:'select issue_type,severity,count(*) as n from data_quality_issues group by 1,2 order by 1,2'}
const csv = x => '"'+String(x??'').replaceAll('"','""')+'"'
for(const [file,query] of Object.entries(queries)){
  const path=out+'/'+file+'.csv'
  if(fs.existsSync(path)) continue
  if(!/^\s*select\s/i.test(query)||query.includes(';')) throw Error('Unexpected query')
  const res=await fetch('https://'+host+'/sql',{method:'POST',redirect:'error',headers:{'Neon-Connection-String':uri,'Content-Type':'application/json','Neon-Read-Only':'true','Neon-Array-Mode':'true'},body:JSON.stringify({query,params:[]})})
  const data=await res.json()
  if(!res.ok) throw Error(file+' '+data.code)
  let cols=data.fields.map(x=>x.name)
  if(!data.rows.length||!Array.isArray(data.rows[0])) throw Error('Empty or invalid result')
  fs.writeFileSync(path,[cols,...data.rows].map(r=>r.map(csv).join(',')).join('\n')+'\n',{flag:'wx'})
  console.log(file,data.rows.length)
}
