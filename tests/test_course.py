import unittest,tempfile
from pathlib import Path
from robot_agent.core import *
from robot_agent.policies import PlanPolicy,TeamPolicy
from robot_agent.memory import Memory,build_context
from robot_agent.rl import advantages,train

class CourseTests(unittest.TestCase):
    def test_recovery(self):
        for s in ('normal','slip','empty-fridge','missing-evidence','stale-evidence'):
            with self.subTest(s=s): self.assertTrue(Runtime(World(s)).run()['success'])
    def test_safe_stops(self):
        for s in ('low-battery','estop','collision','offline'):
            w=World(s); g=Gateway(w); self.assertFalse(g.invoke(intent('navigate',room='kitchen'))['allowed']); self.assertEqual(w.version,0)
            self.assertFalse(Runtime(w).run()['success'])
    def test_schema(self):
        g=Gateway(World()); self.assertEqual(g.invoke(intent('invented'))['code'],'unknown_skill'); self.assertEqual(g.invoke(intent('navigate'))['code'],'bad_arguments'); self.assertEqual(g.invoke({'skill':[],'arguments':{}})['code'],'unknown_skill'); self.assertEqual(g.invoke(intent('pick',object_id='bottle'))['code'],'pick_precondition')
    def test_finish_not_verified(self):
        w=World('missing-evidence'); g=Gateway(w)
        for a in [intent('navigate',room='kitchen'),intent('open_fridge'),intent('observe'),intent('pick',object_id='bottle'),intent('navigate',room='living'),intent('place',target_id='table')]: self.assertTrue(g.invoke(a)['ok'])
        self.assertFalse(g.invoke(intent('finish'))['ok']); self.assertEqual(g.invoke(intent('verify'))['evaluation'],'inconclusive'); self.assertFalse(g.invoke(intent('finish'))['ok']); self.assertEqual(g.invoke(intent('verify'))['evaluation'],'satisfied'); self.assertTrue(g.invoke(intent('finish'))['ok'])
    def test_stale(self):
        r=Runtime(World('stale-evidence')).run(); self.assertEqual([t['result']['evaluation'] for t in r['trace'] if t['request']['skill']=='verify'],['inconclusive','satisfied'])
    def test_budget(self):
        self.assertEqual(Runtime(World(),lambda *x:intent('observe'),max_steps=2).run()['status'],'budget_exhausted'); self.assertEqual(Runtime(World(),lambda *x:intent('bad')).run()['status'],'failure_budget')
        self.assertFalse(Runtime(World('missing-object')).run()['success'])
    def test_plan_vs_react(self): self.assertFalse(Runtime(World('slip'),PlanPolicy()).run()['success']); self.assertTrue(Runtime(World('slip')).run()['success'])
    def test_team(self):
        p=TeamPolicy(); r=Runtime(World(),p).run(); self.assertTrue(r['success']); self.assertEqual(len(p.messages),3*r['steps'])
    def test_memory(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'db'; m=Memory(path); m.add(Runtime(World('slip')).run()); m.close(); m=Memory(path); hits=m.search('grasp missed'); self.assertIn('grasp_missed',hits[0]['codes']); ctx=build_context(World().state(),hits,850); self.assertLessEqual(ctx['characters'],850); self.assertTrue(ctx['selected']); self.assertRaises(ValueError,build_context,World().state(),hits,1); m.close()
    def test_advantage(self): self.assertEqual(advantages([1,1,1,1]),[0]*4); self.assertAlmostEqual(sum(advantages([1,0,1,0])),0)
    def test_training(self):
        r=train(100); self.assertGreater(r['rl']['success_rate'],r['base']['success_rate']); self.assertEqual(r['rl']['episodes'],100)
if __name__=='__main__': unittest.main()
