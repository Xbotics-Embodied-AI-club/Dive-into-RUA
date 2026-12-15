"""Small policy variants; no external framework required."""
import json,os,urllib.request
from .core import RulePolicy, CATALOG, intent
from .memory import build_context

class PlanPolicy:
    def __init__(self, plan=None):
        self.plan=iter(plan if plan is not None else [intent('navigate',room='kitchen'),intent('open_fridge'),intent('observe'),intent('pick',object_id='bottle'),intent('navigate',room='living'),intent('place',target_id='table'),intent('verify'),intent('finish')])
    def __call__(self,state,last,evaluation): return next(self.plan,intent('help'))

class TeamPolicy:
    """Didactic message-passing example, not AutoGen/CAMEL/AgentScope/LangGraph."""
    def __init__(self): self.messages=[]; self.planner=RulePolicy()
    def __call__(self,state,last,evaluation):
        self.messages.append({'sender':'Observer','receiver':'Planner','payload':state})
        proposed=self.planner(state,last,evaluation)
        self.messages.append({'sender':'Planner','receiver':'Executor','payload':proposed})
        self.messages.append({'sender':'Reviewer','receiver':'Executor','payload':{'evaluation':evaluation}})
        return proposed

class LLMPolicy:
    def __init__(self,memory=None):
        self.memory=memory; self.base=os.environ['LLM_BASE_URL'].rstrip('/'); self.model=os.environ['LLM_MODEL']; self.key=os.getenv('LLM_API_KEY','')
    def __call__(self,state,last,evaluation):
        hits=self.memory.search((last or {}).get('code','')) if self.memory else []
        ctx=build_context(state,hits,1800)
        schema={name:{'arguments':s.args,'precondition':s.precondition} for name,s in CATALOG.items()}
        prompt={'context':json.loads(ctx['text']),'evaluation':evaluation,'last_result':(last or {}).get('code'),'skills':schema}
        payload={'model':self.model,'temperature':0,'messages':[{'role':'system','content':'Simulation only. Return only one JSON object with skill and arguments. Never invent skills. If unsafe, help. Verify before finish.'},{'role':'user','content':json.dumps(prompt)}]}
        headers={'Content-Type':'application/json'}
        if self.key: headers['Authorization']='Bearer '+self.key
        req=urllib.request.Request(self.base+'/chat/completions',json.dumps(payload).encode(),headers)
        with urllib.request.urlopen(req,timeout=30) as response: content=json.load(response)['choices'][0]['message']['content']
        return json.loads(content)
