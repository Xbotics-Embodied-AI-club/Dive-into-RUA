import unittest
from robot_basics import choose, parse_request, Robot, run

class TestRobotBasics(unittest.TestCase):
    def test_observe(self):
        self.assertEqual(choose(dict(placed=False, holding=False, visible=False)), 'observe')
    def test_pick(self):
        self.assertEqual(choose(dict(placed=False, holding=False, visible=True)), 'pick')
    def test_place(self):
        self.assertEqual(choose(dict(placed=False, holding=True, visible=True)), 'place')
    def test_normal(self):
        r = run(); self.assertEqual(r['status'], 'success'); self.assertEqual(len(r['trace']), 4)
    def test_slip(self):
        r = run('slip'); self.assertEqual(r['status'], 'success'); self.assertEqual(len(r['trace']), 6)
        self.assertIn('grasp_missed', [x['result'] for x in r['trace']])
    def test_missing(self):
        r = run('missing', 3); self.assertEqual(r['status'], 'budget_exhausted'); self.assertEqual(len(r['trace']), 3)
    def test_unknown_tool(self):
        with self.assertRaises(ValueError): parse_request('{"skill":"fly","arguments":{}}')
    def test_bad_args(self):
        with self.assertRaises(ValueError): parse_request('{"skill":"pick","arguments":{}}')
    def test_no_false_finish(self):
        self.assertEqual(Robot().execute('finish'), 'precondition_failed')
    def test_no_pick_without_observation(self):
        self.assertEqual(Robot().execute('pick'), 'precondition_failed')

if __name__ == '__main__': unittest.main()
