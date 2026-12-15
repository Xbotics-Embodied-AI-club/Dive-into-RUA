import unittest
from robot_agent.rua import GridWorld,run
class RUATests(unittest.TestCase):
    def test_no_hidden_map(self):
        w=GridWorld(0); self.assertNotIn('objects',w.observation()); self.assertTrue(all(sum(abs(a-b) for a,b in zip(x['xy'],w.pos))<=1 for x in w.observation()['visible']))
    def test_guard(self):
        w=GridWorld(); self.assertEqual(w.act('move',{'direction':'left'})['code'],'out_of_bounds'); self.assertEqual(w.pos,(0,0)); self.assertEqual(w.act('finish',{})['code'],'not_verified'); self.assertEqual(w.act('unknown',{})['code'],'bad_request')
    def test_task_variants(self):
        for seed in range(20):
            for target in ('red','blue'):
                for slip in (False,True): self.assertTrue(run(seed,target,slip)['success'],(seed,target,slip))
