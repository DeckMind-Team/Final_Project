// Allowlisted, public HF revision. Raw bytes go only to the parser's pipe.
const rev='fec4b99af4353978c2efd5320c9c52c3c75f479b'
const id=Number(process.argv[2])
if(!Number.isInteger(id)||id<1||id>74) throw Error('Unknown shard')
const r=await fetch('https://huggingface.co/datasets/feregrino/yugioh-decks/resolve/'+rev+'/'+String(id).padStart(8,'0')+'.csv',{signal:AbortSignal.timeout(90000)})
if(!r.ok) throw Error(String(r.status))
process.stdout.write(Buffer.from(await r.arrayBuffer()))
