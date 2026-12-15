import unittest
from studio.workflow import Workflow, default_graph, agent_graph, validate_graph
from studio.agent import SkillExecutor, action
from studio.sim import PlanarSim
class TestWorkflow(unittest.TestCase):
    def test_default_and_agent(self):
        for factory in (default_graph,agent_graph):
            for slip in (False,True):
                for seed in range(20):
                    with self.subTest(factory=factory.__name__,slip=slip,seed=seed):
                        r=Workflow(factory(),seed,slip).run()
                        self.assertTrue(r['success']); self.assertEqual(r['retries'],int(slip)); self.assertTrue(all(o['in_bin'] for o in r['state']['objects'].values()))
    def test_bad_edge(self):
        g=default_graph(); g['nodes'][0]['next']['ok']='missing'
        with self.assertRaises(ValueError): validate_graph(g)
    def test_missing_branch(self):
        g=default_graph(); del next(n for n in g['nodes'] if n['type']=='grasp')['next']['fail']
        with self.assertRaises(ValueError): validate_graph(g)
    def test_bound(self):
        r=Workflow(max_steps=2).run(); self.assertTrue(r['finished']); self.assertFalse(r['success'])
    def test_wrong_skill(self):
        e=SkillExecutor(PlanarSim()); self.assertFalse(e.execute(action('finish'))['ok']); self.assertFalse(e.execute(action('grasp',object_id='bad',slow=False))['ok']); self.assertTrue(e.execute(action('grasp',object_id='red_1',slow=False))['ok']); self.assertFalse(e.execute(action('place',object_id='red_1',bin_id='blue'))['ok'])
    def test_mock_model(self):
        from studio.agent import make_plan
        class Mock:
            def choose(self,goal,state,history): return make_plan(state)[0]
        self.assertTrue(Workflow(agent_graph(),slip=True,model=Mock()).run()['success'])
if __name__=='__main__':unittest.main()
