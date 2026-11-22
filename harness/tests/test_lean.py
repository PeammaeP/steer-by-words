import json
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import lean    # noqa: E402
import scenes  # noqa: E402


def block(inp):
    return json.loads(re.search(r'<objects>(.*)</objects>', inp['messages'][1]['content'][0]['text']).group(1))


@unittest.skipUnless(os.path.exists(scenes.DERIVED), 'SketchyScene derived data not present')
class LeanTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.edits = scenes.plan()['test']
        cls.sc = {}

    def scene(self, e):
        return self.sc.setdefault(e['scene'], scenes.load_scene(e['scene']))

    def test_all_edits_build_and_validate(self):
        n_edges = []
        for e in self.edits:
            sc = self.scene(e)
            s1, s2 = block(scenes.build_input(sc, e, 'S1')), block(scenes.build_input(sc, e, 'S2'))
            l1, l2, l3 = (block(lean.build_input(sc, e, c)) for c in lean.CONDS)
            self.assertEqual(l1['nodes'], s1['nodes'])
            self.assertEqual(l3['nodes'], s1['nodes'])
            self.assertTrue(all(x in s2['edges'] for x in l1['edges']))
            self.assertEqual(len(l1['edges']), len(l2['edges']))
            self.assertEqual([[s, o] for s, _, o in l3['pairs']], [[s, o] for s, _, o in s2['edges']])
            self.assertNotIn('edges', l3)
            if e['kind'] == 'repeated':
                self.assertTrue(any(e['anchor_id'] in (s, o) and e['ref_id'] in (s, o) for s, _, o in l1['edges']))
                self.assertTrue(any([e['anchor_id'], e['ref_pred'], e['ref_id']] == x for x in l1['edges'])
                                or any(e['anchor_id'] in (x[0], x[2]) for x in l1['edges']))
            n_edges.append(len(l1['edges']))
        self.assertEqual(len(n_edges), 400)
        self.assertGreaterEqual(min(n_edges), 2)

    def test_only_the_block_differs(self):
        e = self.edits[2]
        sc = self.scene(e)
        a, b = scenes.build_input(sc, e, 'S1'), lean.build_input(sc, e, 'L1')
        self.assertEqual(a['system'], b['system'])
        self.assertEqual(a['messages'][0], b['messages'][0])
        self.assertEqual(a['messages'][2], b['messages'][2])
        self.assertEqual(b['cond'], 'L1')
        self.assertEqual(scenes.build_input(sc, e, 'S2')['cond'], 'S2')


if __name__ == '__main__':
    unittest.main()
