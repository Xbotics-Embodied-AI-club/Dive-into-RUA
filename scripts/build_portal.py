"""Generate static chapter pages and recorded RUA traces. Build-only dependency: mistune.
Learners can open checked-in HTML without installing anything.
"""
import json,sys,re,html,posixpath
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from robot_agent.rua import run
from robot_agent.rua_tools import hybrid_run
from robot_agent.benchmark import benchmark

def build():
    paths=sorted(ROOT.glob('chapters/*/*.md'),key=lambda p:p.name)
    data=[{'n':int(p.name[:2]),'title':p.read_text(encoding='utf-8').splitlines()[0].split(' · ',1)[1],'path':p.relative_to(ROOT).as_posix(),'part':min(int(p.name[:2])//4,5)} for p in paths]
    (ROOT/'docs/curriculum.js').write_text('window.CURRICULUM='+json.dumps(data,ensure_ascii=False)+';\n',encoding='utf-8')
    traces={f'{mode}-{target}-{int(slip)}':fn(4,target,slip) for mode,fn in [('primitive',run),('hybrid',hybrid_run)] for target in ('red','blue') for slip in (False,True)}
    data={'traces':traces,'benchmark':benchmark()}
    (ROOT/'docs/rua-data.js').write_text('window.RUA_DATA='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
    import mistune
    render=mistune.create_markdown(escape=True,plugins=['table','task_lists','strikethrough'])
    dest=ROOT/'docs/course'; dest.mkdir(exist_ok=True)
    known={p.resolve():p.stem+'.html' for p in paths}
    for i,p in enumerate(paths):
        text=p.read_text(encoding='utf-8')
        def resolve(m):
            target=m[1]
            if '://' in target or target.startswith('#'): return m[0]
            path=(p.parent/target.split('#')[0]).resolve()
            if path in known: return ']('+known[path]+')'
            if path==ROOT/'README.md': return '](../index.html)'
            if path.name=='studio.png': return '](../assets/studio.png)'
            if path.is_relative_to(ROOT): return '](https://github.com/Xbotics-Embodied-AI-club/Dive-into-RUA/blob/main/'+path.relative_to(ROOT).as_posix()+')'
            return m[0]
        content=render(re.sub(r'\]\(([^)]+)\)',resolve,text))
        page='<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+html.escape(data_title(p))+'</title><link rel="stylesheet" href="../course.css"></head><body><nav><a href="../index.html">← Dive-into-RUA</a><span>第 '+str(i).zfill(2)+' / 22 章</span></nav><article>'+content+'</article></body></html>'
        (dest/(p.stem+'.html')).write_text(page,encoding='utf-8')
    print('Built',len(paths),'chapter pages and',len(traces),'RUA traces')
def data_title(p): return p.read_text(encoding='utf-8').splitlines()[0].lstrip('# ')
if __name__=='__main__': build()
