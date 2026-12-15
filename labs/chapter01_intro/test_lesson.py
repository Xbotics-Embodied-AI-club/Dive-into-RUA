import unittest
from lesson import run, verify_demo, safety_demo
from robot_agent.core import World, Gateway, intent

class LessonTests(unittest.TestCase):
    def test_chatbot_no_effect(self):
        r=run('chatbot','normal'); self.assertEqual(r['initial'],r['final']); self.assertFalse(r['success'])
    def test_workflow_normal(self): self.assertTrue(run('workflow','normal')['success'])
    def test_agent_normal(self): self.assertTrue(run('agent','normal')['success'])
    def test_slip(self):
        self.assertFalse(run('workflow','slip')['success']); self.assertTrue(run('agent','slip')['success'])
    def test_empty_fridge(self):
        self.assertFalse(run('workflow','empty-fridge')['success']); self.assertTrue(run('agent','empty-fridge')['success'])
    def test_missing(self): self.assertEqual(run('agent','missing-object')['status'],'needs_help')
    def test_missing_evidence(self):
        r=verify_demo(); self.assertEqual(r[5]['result']['code'],'ok'); self.assertEqual(r[6]['result']['evaluation'],'inconclusive'); self.assertEqual(r[7]['result']['code'],'not_verified'); self.assertEqual(r[9]['result']['code'],'complete')
    def test_stale(self):
        r=run('agent','stale-evidence'); self.assertTrue(r['success']); self.assertEqual(sum(e['request']['skill']=='verify' for e in r['trace']),2)
    def test_low_battery(self):
        d=safety_demo(); self.assertEqual(d['result']['code'],'low_battery'); self.assertFalse(d['result']['allowed']); self.assertEqual(d['before'],d['after'])
    def test_privileged_state(self):
        w=World('empty-fridge'); self.assertNotIn('bottle_location',w.state()); self.assertEqual(w.snapshot()['bottle_location'],'storage')
    def test_invalid_skill(self): self.assertEqual(Gateway(World()).invoke(intent('invented'))['code'],'unknown_skill')
    def test_budget(self): self.assertEqual(run('agent','normal',2)['status'],'budget_exhausted')

if __name__=='__main__': unittest.main()
