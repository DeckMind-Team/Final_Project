import fs from 'node:fs'
import {createHash} from 'node:crypto'
const dir='data/exports/david_20261215/history'
fs.mkdirSync(dir,{recursive:true})
const base='https://api.github.com/repos/DawnbrandBots/yaml-yugi-limit-regulation/contents/data/tcg'
const list=await (await fetch(base)).json()
for(const f of list.filter(x=>x.name.endsWith('.vector.json')&&x.name>='2024-12-09'&&x.name<'2026-11-30')){
  const p=dir+'/'+f.name
  if(fs.existsSync(p)) continue
  const data=await (await fetch(f.url)).json()
  const bytes=Buffer.from(data.content,'base64')
  if(createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex')!==f.sha) throw Error(f.name)
  const v=JSON.parse(bytes)
  console.log(f.name,Object.keys(v),Object.keys(v.regulation).length)
  fs.writeFileSync(p,bytes,{flag:'wx'})
}
