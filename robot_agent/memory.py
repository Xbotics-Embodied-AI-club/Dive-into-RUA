"""Persistent episode summaries and bounded, state-aware context."""
import sqlite3,json
from pathlib import Path

class Memory:
    def __init__(self,path=':memory:'):
        self.db=sqlite3.connect(path)
        self.db.execute('CREATE TABLE IF NOT EXISTS episodes(id INTEGER PRIMARY KEY, scenario TEXT, status TEXT, codes TEXT, lesson TEXT)')
    def add(self,report):
        codes=[x['result']['code'] for x in report['trace']]
        lesson='Re-observe after a grasp miss.' if 'grasp_missed' in codes else 'Verify fresh evidence before finish.'
        self.db.execute('INSERT INTO episodes(scenario,status,codes,lesson) VALUES(?,?,?,?)',(report['scenario'],report['status'],json.dumps(codes),lesson)); self.db.commit()
    def search(self,query='',limit=3):
        rows=self.db.execute('SELECT id,scenario,status,codes,lesson FROM episodes ORDER BY id DESC').fetchall()
        q=set(query.lower().replace('_',' ').split())
        hits=[{'id':i,'scenario':s,'status':st,'codes':json.loads(c),'lesson':l,'score':len(q & set((s+' '+c+' '+l).lower().replace('_',' ').split()))} for i,s,st,c,l in rows]
        return sorted(hits,key=lambda h:(h['score'],h['id']),reverse=True)[:limit]
    def close(self): self.db.close()

def build_context(state, memories=(), budget=1000):
    """GSSC: mandatory state, fresh evidence labels, optional summary selection.
    Budget is Unicode characters (Python len), NOT tokenizer tokens.
    """
    required={'task':'bottle on living table','state':state,'rules':'Only registered skills; verify before finish.'}
    text=json.dumps(required,ensure_ascii=False,separators=(',',':'))
    if len(text)>budget: raise ValueError('mandatory context exceeds budget')
    selected=[]; rejected=[]
    for h in memories:
        item={'episode':h['id'],'lesson':h['lesson'],'status':h['status']}
        candidate=json.dumps({**required,'memory':selected+[item]},ensure_ascii=False,separators=(',',':'))
        if len(candidate)<=budget: selected.append(item)
        else: rejected.append(h['id'])
    output=json.dumps({**required,'memory':selected},ensure_ascii=False,separators=(',',':')) if selected else text
    return {'text':output,'characters':len(output),'budget':budget,'selected':selected,'rejected':rejected}
