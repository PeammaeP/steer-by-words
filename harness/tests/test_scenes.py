"""Tests for Study 2 (harness/scenes.py), added 19 Nov 2026. Synthetic scenes test the rules; the real-data tests
run only when the derived SketchyScene files are present (tools/ss_extract.py)."""
import collections
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import scenes  # noqa: E402

HAVE = all(os.path.exists(os.path.join(scenes.DERIVED, f'{s}_objects.json')) for s in scenes.SPLITS)


def synth():
    objs = [{'cat': 'tree', 'box': [5, 10, 10, 20]}, {'cat': 'tree', 'box': [30, 10, 35, 20]},
            {'cat': 'house', 'box': [15, 10, 25, 22]}, {'cat': 'sun', 'box': [40, 40, 46, 46]}]
    cnt = collections.Counter()
    for i, o in enumerate(objs, 1):
        cnt[o['cat']] += 1
        o.update({'id': f"{o['cat']}#{cnt[o['cat']]}", 'neutral': f'obj_{i}', 'inst': i})
    return {'key': 'synth:1', 'objects': objs, 'extent': [5, 10, 46, 46], 'drawing': None}


class TestRules(unittest.TestCase):
    def test_repeated_candidates_disambiguate(self):
        sc = synth()
        cands = scenes.repeated_candidates(sc)
        self.assertTrue(cands)
        for t, r, p in cands:
            others = [o for o in sc['objects'] if o['cat'] == t['cat'] and o is not t]
            self.assertTrue(all(scenes.gi.relation(o['box'], r['box']) != p for o in others))

    def test_classify_classes(self):
        sc = synth()
        e = {'anchor_id': 'tree#1', 'relation': 'left of'}
        left_of_t1 = [[(2, 14), (4, 16)]]
        left_of_t2 = [[(27, 14), (29, 16)]]
        self.assertEqual(scenes.classify(e, sc['objects'], left_of_t1), 'success')
        self.assertEqual(scenes.classify(e, sc['objects'], left_of_t2), 'wrong_instance')
        self.assertEqual(scenes.classify(e, sc['objects'], [[(12, 14), (14, 16)]]), 'wrong_object')
        self.assertEqual(scenes.classify(e, sc['objects'], []), 'no_output')

    def test_graph_true_and_inverted(self):
        sc = synth()
        self.assertTrue(scenes.validate_graph(sc, scenes.graph(sc, 'S2'), 'S2'))
        self.assertTrue(scenes.validate_graph(sc, scenes.graph(sc, 'S4'), 'S4'))
        self.assertNotIn('edges', scenes.graph(sc, 'S1'))
        self.assertEqual([n['id'] for n in scenes.graph(sc, 'S0')['nodes']], ['obj_1', 'obj_2', 'obj_3', 'obj_4'])

    def test_derangement_renames_every_node_when_possible(self):
        ids, kept = scenes.deranged_names(synth())
        self.assertEqual(kept, 0)
        self.assertTrue(all(a.split('#')[0] != o['cat'] for a, o in zip(ids, synth()['objects'])))


@unittest.skipUnless(HAVE, 'derived SketchyScene files not present')
class TestRealData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.P = scenes.plan()

    def test_selection_and_edit_counts(self):
        s = self.P['selection']
        self.assertEqual((len(s['pilot']), len(s['test'])), (50, 100))
        self.assertFalse(set(s['pilot']) & set(s['test']))
        self.assertEqual(len(self.P['pilot']), 50)
        self.assertEqual(len(self.P['test']), 400)
        self.assertEqual(collections.Counter(e['kind'] for e in self.P['test']), {'unique': 200, 'repeated': 200})
        self.assertEqual(len({e['edit_id'] for e in self.P['test'] + self.P['pilot']}), 450)
        self.assertEqual(self.P['short'], [])

    def test_inputs_differ_only_in_objects_block(self):
        for e in self.P['test'][:8]:
            sc = scenes.load_scene(e['scene'])
            base = scenes.build_input(sc, e, 'S1')
            for c in scenes.CONDS:
                inp = scenes.build_input(sc, e, c)
                self.assertEqual(inp['system'], base['system'])
                self.assertEqual(inp['messages'][0], base['messages'][0])
                self.assertEqual(inp['messages'][2], base['messages'][2])
                self.assertIn(inp['sketch_xml'], inp['messages'][1]['content'][0]['text'])

    def test_every_test_graph_validates(self):
        for k in self.P['selection']['test']:
            sc = scenes.load_scene(k)
            scenes.validate_graph(sc, scenes.graph(sc, 'S2'), 'S2')
            scenes.validate_graph(sc, scenes.graph(sc, 'S4'), 'S4')

    def test_requested_object_not_in_scene(self):
        for e in self.P['test']:
            cats = {o['cat'] for o in scenes.load_scene(e['scene'])['objects']}
            self.assertNotIn(e['object'], cats)


if __name__ == '__main__':
    unittest.main()
