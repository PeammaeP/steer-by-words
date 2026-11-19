"""Tests for the Stage 3 visual-graph inputs (harness/visual_graph.py), added 20 Nov 2026."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import build          # noqa: E402
import visual_graph as vg  # noqa: E402

SPG = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'data/SketchX-PRIS-Dataset/Perceptual Grouping/house.ndjson')


@unittest.skipUnless(os.path.exists(SPG), 'SPG dataset not present')
class TestVisualInputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import spg
        cls.data = spg.load(SPG)
        cls.sp = build.splits(spg.qualifying_indices(cls.data))
        cls.edits = [e for e in build.make_edits(cls.sp) if e['set'] == 'test']

    def test_only_image_and_note_differ_from_c1(self):
        e = self.edits[0]
        h = build.house(self.data, e['house'])
        c1 = build.build_input(h, e, 'C1')
        imgs = set()
        for cond in vg.VIS_CONDS:
            v = vg.build_input(h, e, cond)
            self.assertEqual(v['system'], c1['system'])
            self.assertEqual(v['messages'][:2], c1['messages'][:2])
            self.assertEqual(v['messages'][2]['content'][1]['text'], vg.NOTE + '\n' + c1['messages'][2]['content'][1]['text'])
            imgs.add(v['messages'][2]['content'][0]['data'])
        self.assertEqual(len(imgs), 3)

    def test_edges_true_in_v1_false_in_v2_for_all_test_houses(self):
        for idx in self.sp['test']:
            h = build.house(self.data, idx)
            self.assertEqual(len(vg.edges_for(h['parts'], 'V1')), 6)   # validate() raises on any wrong edge
            self.assertEqual(len(vg.edges_for(h['parts'], 'V2')), 6)
            self.assertEqual(vg.edges_for(h['parts'], 'V0'), [])

    def test_no_overlapping_edge_labels(self):
        vg.LABEL_STATS.update(labels=0, overlapping=0)
        for idx in self.sp['test']:
            for cond in ('V1', 'V2'):
                vg.draw(build.house(self.data, idx), cond)
        self.assertEqual(vg.LABEL_STATS['labels'], 720)
        self.assertEqual(vg.LABEL_STATS['overlapping'], 0)


if __name__ == '__main__':
    unittest.main()
