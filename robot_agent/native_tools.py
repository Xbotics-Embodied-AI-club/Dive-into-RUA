"""Optional OpenAI-compatible native tool calling on grid simulation only.
A transport can be injected for offline tests. No arbitrary tool execution.
"""
import argparse,json,os,urllib.request
from .rua import TOOLS
from .rua_tools import Session

def schemas():
    return [{'type':'function','function':{'name':name,'description':f'Grid simulator: {name}', 'parameters':{'type':'object','properties':{k:{'type':'string','enum':list(v)} for k,v in spec.items()},'required':list(spec),'additionalProperties':False}}} for name,spec in TOOLS.items()]

def http_transport(messages,tools):
    base=os.environ['LLM_BASE_URL'].rstrip('/'); model=os.environ['LLM_MODEL']; key=os.getenv('LLM_API_KEY','')
    headers={'Content-Type':'application/json'}
    if key: headers['Authorization']='Bearer '+key
    data={'model':model,'messages':messages,'tools':tools,'temperature':0}
    req=urllib.request.Request(base+'/chat/completions',json.dumps(data).encode(),headers)
    with urllib.request.urlopen(req,timeout=30) as response:
        return json.load(response)['choices'][0]['message']

def run_native(session,transport=http_transport,max_turns=30):
    messages=[{'role':'system','content':'You operate only a 4x4 teaching simulator. Select registered tools using the latest local observation. Move one cell, pick only at the object cell, release at bin, finish only when verified. Do not invent tools. No hardware.'}, {'role':'user','content':json.dumps(session.world.observation())}]
    reason='turn_budget'; turns=0
    for _ in range(max_turns):
        if session.world.done or session.world.steps>=60: break
        turns+=1
        try:
            raw=transport(messages,schemas()); calls=raw.get('tool_calls') or []
            if not isinstance(calls,list) or len(calls)!=1: reason='expected_one_tool'; break
            c=calls[0]; name=c['function']['name']; call_id=c['id']; arg_text=c['function']['arguments']
            if not all(isinstance(v,str) for v in (name,call_id,arg_text)) or len(arg_text)>4096: reason='invalid_tool_message'; break
            args=json.loads(arg_text)
        except Exception as e:
            reason='transport_or_parse:'+type(e).__name__; break
        messages.append({'role':'assistant','content':raw.get('content') or '', 'tool_calls':[{'id':call_id,'type':'function','function':{'name':name,'arguments':arg_text}}]})
        result=session.call(name,args)
        messages.append({'role':'tool','tool_call_id':call_id,'content':json.dumps(result)})
    if session.world.done: reason='verified'
    elif session.world.steps>=60: reason='action_budget'
    return {**session.report(),'turns':turns,'reason':reason,'messages':messages}

def main():
    p=argparse.ArgumentParser(); p.add_argument('--seed',type=int,default=4); p.add_argument('--target',choices=['red','blue'],default='blue'); p.add_argument('--slip',action='store_true'); a=p.parse_args()
    print(json.dumps(run_native(Session(a.seed,a.target,a.slip)),ensure_ascii=False,indent=2))
if __name__=='__main__': main()
