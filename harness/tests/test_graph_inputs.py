"""Tests for the Stage 1 graph inputs (harness/graph_inputs.py), added 19 Nov 2026.

Synthetic boxes test the relation rule; the real-SPG tests run only when the dataset is present
(data/README.md) and check every test-set house.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import build          # noqa: E402
import graph_inputs as gi  # noqa: E402

SPG = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'data/SketchX-PRIS-Dataset/Perceptual Grouping/house.ndjson')


class TestRelationRule(unittest.TestCase):
    def test_mutual_containment_puts_smaller_inside(self):
        body, door = (0, 0, 20, 20), (8, 2, 14, 18)          # each box holds the other's centre
        self.assertEqual(gi.relation(door, body), 'inside')
        self.assertEqual(gi.relation(body, door), 'contains')

    def test_old_rule_got_this_wrong(self):
        body, door = (0, 0, 20, 20), (8, 2, 14, 18)
        self.assertEqual(build.relation(body, door), 'inside')  # Study 1 rule: "body inside door"

    def test_directions(self):
        a, b = (0, 0, 2, 2), (10, 0, 12, 2)
        self.assertEqual(gi.relation(a, b), 'left of')
        self.assertEqual(gi.relation(b, a), 'right of')
        self.assertEqual(gi.relation((0, 10, 2, 12), a), 'above')

    def test_inverted_edges_are_all_false(self):
        parts = {'roof': (0, 20, 20, 30), 'body': (0, 0, 20, 20), 'window': (2, 10, 6, 14), 'door': (12, 0, 16, 10)}
        ge = gi.graph(parts, 'GE')
        gr = gi.graph(parts, 'GR')
        self.assertTrue(gi.validate(ge, parts, expect_true=True))
        self.assertTrue(gi.validate(gr, parts, expect_true=False))
        self.assertEqual(ge['nodes'], gr['nodes'])
        self.assertNotIn('edges', gi.graph(parts, 'GN'))

    def test_validator_rejects_a_false_edge(self):
        parts = {'roof': (0, 20, 20, 30), 'body': (0, 0, 20, 20), 'window': (2, 10, 6, 14), 'door': (12, 0, 16, 10)}
        g = gi.graph(parts, 'GE')
        g['edges'][0] = [g['edges'][0][0], 'below', g['edges'][0][2]]
        with self.assertRaises(AssertionError):
            gi.validate(g, parts, expect_true=True)


@unittest.skipUnless(os.path.exists(SPG), 'SPG dataset not present')
class TestRealHouses(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import spg
        cls.data = spg.load(SPG)
        cls.sp = build.splits(spg.qualifying_indices(cls.data))
        cls.edits = [e for e in build.make_edits(cls.sp) if e['set'] == 'test']

    def test_every_test_house_validates(self):
        for idx in self.sp['test']:
            h = build.house(self.data, idx)
            gi.validate(gi.graph(h['parts'], 'GE'), h['parts'], expect_true=True)
            gi.validate(gi.graph(h['parts'], 'GR'), h['parts'], expect_true=False)

    def test_inputs_differ_from_c1_only_by_the_graph_block(self):
        e = self.edits[0]
        h = build.house(self.data, e['house'])
        c1 = build.build_input(h, e, 'C1')
        for cond in gi.GRAPH_CONDS:
            g = gi.build_input(h, e, cond)
            self.assertEqual(g['system'], c1['system'])
            self.assertEqual(g['messages'][0], c1['messages'][0])
            self.assertEqual(g['messages'][2], c1['messages'][2])
            self.assertEqual(g['sketch_xml'], c1['sketch_xml'] + '\n' + gi.graph_block(h['parts'], cond))
        self.assertEqual(build.input_hash(build.build_input(h, e, 'C1')), build.input_hash(c1))  # C1 untouched


if __name__ == '__main__':
    unittest.main()
