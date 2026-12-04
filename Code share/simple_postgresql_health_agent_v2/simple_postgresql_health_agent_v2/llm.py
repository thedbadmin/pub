import os
import time
import requests


def llm(messages, structured=False, progress=None):
    payload={'model':os.getenv('OLLAMA_MODEL','llama3.1:latest'),'messages':messages,'stream':True,'options':{'temperature':0.1}}
    if structured: payload['format']='json'
    import json
    start=time.perf_counter(); first=None; parts=[]; final=None
    with requests.post(os.environ['OLLAMA_URL'].rstrip('/')+'/api/chat',json=payload,timeout=(5,180),stream=True) as r:
        r.raise_for_status()
        for line in r.iter_lines():
            if not line: continue
            item=json.loads(line)
            if item.get('error'): raise RuntimeError(item['error'])
            chunk=item.get('message',{}).get('content','')
            if chunk:
                if first is None: first=time.perf_counter()-start
                parts.append(chunk)
                if progress: progress(''.join(parts),time.perf_counter()-start,first)
            if item.get('done'): final=item; break
    if final is None: raise RuntimeError('Ollama stream ended before completion')
    elapsed=time.perf_counter()-start
    stats={'wall_seconds':round(elapsed,3),'first_token_seconds':round(first,3) if first is not None else None}
    for key in ('total_duration','load_duration','prompt_eval_duration','eval_duration'):
        if key in final: stats[key.replace('_duration','_seconds')]=round(final[key]/1e9,3)
    for key in ('prompt_eval_count','eval_count'):
        if key in final: stats[key]=final[key]
    if final.get('eval_duration',0)>0: stats['tokens_per_second']=round(final.get('eval_count',0)*1e9/final['eval_duration'],2)
    return ''.join(parts),stats
