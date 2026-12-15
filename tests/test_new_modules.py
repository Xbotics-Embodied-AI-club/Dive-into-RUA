import unittest,json,math
from robot_agent.grounding import unproject,camera_to_base,planar_reachable
from robot_agent.rua_tools import Session,execute_program,hybrid_run,pick_visible
from robot_agent.native_tools import run_native,schemas
from robot_agent.rua import FeedbackPolicy
from robot_agent.benchmark import benchmark
class NewModules(unittest.TestCase):
    def test_projection(self):
        p=unproject(420,240,1,500,500,320,240,3)
        q=camera_to_base(p,math.pi/2,(.1,.2,0),3)
        self.assertAlmostEqual(q.xyz[0],.1); self.assertAlmostEqual(q.xyz[1],.4)
        with self.assertRaises(ValueError): camera_to_base(p,0,(0,0,0),4)
        with self.assertRaises(ValueError): unproject(0,0,0,1,1,0,0)
        self.assertFalse(planar_reachable(1,1)); self.assertTrue(planar_reachable(.4,.2))
    def test_program_atomic_validation(self):
        s=Session(); p=[{'tool':'move','arguments':{'direction':'right'}},{'tool':'exec','arguments':{}}]
        with self.assertRaises(ValueError): execute_program(s,p)
        self.assertEqual(s.world.steps,0)
    def test_program_fail_stop(self):
        s=Session(); r=execute_program(s,[{'tool':'move','arguments':{'direction':'left'}},{'tool':'move','arguments':{'direction':'right'}}]); self.assertEqual(r['steps'],1); self.assertEqual(s.world.pos,(0,0))
    def test_hybrid(self):
        for s in range(20):
            for t in ('red','blue'):
                for f in (False,True): self.assertTrue(hybrid_run(s,t,f)['success'])
    def test_no_privileged_pick(self):
        s=Session(); self.assertFalse(pick_visible(s,'unknown')['ok']); self.assertEqual(s.world.steps,0)
    def test_native_mock(self):
        p=FeedbackPolicy()
        def mock(messages,tools):
            obs=json.loads(messages[-1]['content']); obs=obs.get('observation',obs); name,args=p.choose(obs,None)
            return {'tool_calls':[{'id':str(len(messages)),'function':{'name':name,'arguments':json.dumps(args)}}]}
        r=run_native(Session(4,'blue',True),mock); self.assertTrue(r['success']); self.assertEqual(r['reason'],'verified'); self.assertEqual(r['messages'][-1]['role'],'tool')
    def test_native_invalid(self):
        def mock(messages,tools): return {'tool_calls':[{'id':'x','function':{'name':'move','arguments':'{}'}}]}
        r=run_native(Session(),mock,max_turns=2); self.assertFalse(r['success']); self.assertEqual(r['steps'],2); self.assertEqual(r['trace'][0]['result']['code'],'bad_request')
    def test_benchmark(self):
        r=benchmark()['rows']; self.assertEqual(sum(x['episodes'] for x in r),160); self.assertTrue(all(x['episodes']==x['successes'] for x in r))
