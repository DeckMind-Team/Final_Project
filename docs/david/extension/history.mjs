// Compare public HTML lists by passcode and status, without fetching card images.
import fs from 'node:fs'
const home='data/exports/david_extension/'
const dates=['2024-12-09','2025-04-07','2025-09-15','2025-10-27','2026-02-02','2026-05-18']
for(const d of dates){
 const path=home+d+'.json'
 if(fs.existsSync(path))continue
 const base='https://omega.duelistsunite.org/banlist-timeline/'+d
 const r=await fetch(base)
 if(!r.ok||!r.url.includes(d))throw Error(d+' '+r.status)
 const s=await r.text()
 const heads=[...s.matchAll(/<h[1234][^>]*>([\s\S]*?)<\/h[1234]>/g)].map(m=>[m.index,m[1].replace(/<[^>]*>/g,'')])
 const i=heads.findIndex(x=>x[1].startsWith('Full list'))
 if(i<0)throw Error(d)
 const out={}
 for(let n=1;n<=3;n++){
   const [a,label]=heads[i+n]
   const ids=[...s.slice(a,heads[i+n+1][0]).matchAll(/href="\/wiki\/card\/(\d+)"/g)].map(x=>+x[1])
   if(ids.length!==Number(label.match(/\d+$/)?.[0]))throw Error(d+label+ids.length)
   out[label.replace(/\d+$/,'').toLowerCase().replace('-','_')]=ids
 }
 console.log(d,Object.values(out).map(a=>a.length))
 fs.writeFileSync(path,JSON.stringify(out),{flag:'wx'})
}
