import unittest
from sim import PlanarSim
from agent import SkillExecutor, RobotAgent, action, make_plan
from main import GOAL

class MockModel:
    def plan(self,goal,state,history,reflections): return make_plan(state,('red_1',) if reflections else ())
    def choose(self,goal,state,history): return make_plan(state)[0]
    def reflect(self,goal,state,failure): return {'diagnosis':'Injected slip','advice':'Retry after observe'}

class TestAgent(unittest.TestCase):
    def test_validation(self):
        ex=SkillExecutor(PlanarSim())
        self.assertEqual(ex.execute(action('finish'))['error'],'GOAL_NOT_REACHED')
        self.assertEqual(ex.execute(action('grasp',object_id='missing',slow=False))['error'],'INVALID_ACTION')
        self.assertTrue(ex.execute(action('grasp',object_id='red_1',slow=False))['ok'])
        self.assertEqual(ex.execute(action('place',object_id='red_1',bin_id='blue'))['error'],'WRONG_BIN')
    def test_mock_hybrid(self):
        r=RobotAgent(PlanarSim(inject_slip=True),model=MockModel()).run(GOAL)
        self.assertTrue(r['success']); self.assertEqual(r['llm_calls'],3)
        self.assertIn('model_review',r['reflections'][0])
    def test_modes(self):
        for mode,success in [('plan',False),('react',True),('hybrid',True)]:
            self.assertEqual(RobotAgent(PlanarSim(inject_slip=True),mode).run(GOAL)['success'],success)

if __name__=='__main__': unittest.main()
