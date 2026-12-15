import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from robot_agent.core import Runtime,World,SCENARIOS
from robot_agent.policies import PlanPolicy
from robot_agent.rl import train
root=Path(__file__).resolve().parents[1]
reports={s:{mode:Runtime(World(s),PlanPolicy() if mode=='plan' else None).run() for mode in ('react','plan')} for s in SCENARIOS}
data={'runs':reports,'training':train()}
(root/'docs'/'demo-data.js').write_text('window.COURSE_DATA='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
print('Built',len(reports)*2,'recorded traces')
