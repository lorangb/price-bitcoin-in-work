import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))  # run from anywhere; paths are repo-relative
import asyncio, aiohttp, json, os, sys, time
OUT='../data/blocks.jsonl'; TIP=int(sys.argv[1])  # usage: python fetch_headers.py <tip_height> [concurrency]

# chunk tips: endpoint returns 15 blocks at heights tip..tip-14
dense = list(range(14, 60000, 15))
sparse = list(range(60014, TIP+1, 15))
done=set()
if os.path.exists(OUT):
    for l in open(OUT): done.add(json.loads(l)['_req'])
todo=[t for t in dense+sparse if t not in done]
print('todo', len(todo), flush=True)
sem=asyncio.Semaphore(int(sys.argv[2]) if len(sys.argv)>2 else 6)
KEEP=['height','timestamp','mediantime','bits','nonce','difficulty','version','tx_count']
async def get(sess, t, fo, stats):
    async with sem:
        for attempt in range(8):
            try:
                async with sess.get(f'https://mempool.space/api/v1/blocks/{t}', timeout=aiohttp.ClientTimeout(total=30)) as r:
                    if r.status==429: stats['429']+=1; await asyncio.sleep(5*(attempt+1)); continue
                    d=await r.json()
                    rec={'_req':t,'blocks':[{k:b[k] for k in KEEP}|{'reward':b.get('extras',{}).get('reward'),'fees':b.get('extras',{}).get('totalFees')} for b in d]}
                    fo.write(json.dumps(rec)+'\n'); stats['ok']+=1; return
            except Exception as e:
                stats['err']+=1; await asyncio.sleep(3)
async def main():
    stats={'ok':0,'429':0,'err':0}; t0=time.time()
    async with aiohttp.ClientSession(headers={'User-Agent':'research-script'}) as sess:
        with open(OUT,'a') as fo:
            tasks=[get(sess,t,fo,stats) for t in todo]
            for i in range(0,len(tasks),200):
                await asyncio.gather(*tasks[i:i+200]); fo.flush()
                print(i+200, stats, round(time.time()-t0), flush=True)
asyncio.run(main())
