import fs from 'node:fs'
const dir='data/exports/david_extension'
fs.mkdirSync(dir,{recursive:true})
const uri=process.env.DATABASE_URL
const host=new URL(uri).hostname
if(!host.endsWith('.neon.tech'))throw Error()
const r=await fetch('https://'+host+'/sql',{method:'POST',redirect:'error',headers:{'Neon-Connection-String':uri,'Content-Type':'application/json','Neon-Read-Only':'true'},body:JSON.stringify({query:'SELECT image_id,card_id FROM card_images WHERE image_id<>card_id',params:[]})})
if(!r.ok)throw Error(r.status)
const {rows}=await r.json()
fs.writeFileSync(dir+'/aliases.json',JSON.stringify(Object.fromEntries(rows.map(x=>[x.image_id,x.card_id]))),{flag:'wx'})
console.log(rows.length)
