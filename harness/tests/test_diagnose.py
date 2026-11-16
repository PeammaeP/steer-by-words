"""Controls for tools/diagnose_outputs.py: a copied example must be flagged, a small mark must not."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.dirname(HERE)]
import diagnose_outputs as d   # noqa: E402
import score                   # noqa: E402
from sketchagent_prompts import gt_example   # noqa: E402

COPY = '<answer>' + gt_example.split('and here is the complete example:')[1].split('</example>')[0] + '</answer>'
MARK = "<answer><strokes><s1><points>'x40y40', 'x41y41'</points><t_values>0,1</t_values><id>star</id></s1></strokes></answer>"


def row(cond, raw, cls='wrong_direction'):
    return {'cond': cond, 'raw': raw, 'added': score.parse(raw), 'class': cls}


class TestDiagnose(unittest.TestCase):
    def test_flags(self):
        out = d.diagnose([row('C0', COPY), row('C0', MARK), row('C1', 'I cannot draw that.', 'no_output'),
                          row('C1', '<thinking>left of the door</thinking>' + MARK, 'success')])
        self.assertEqual(out['C0']['copied_example'], 1)                 # control: the copy is caught
        self.assertNotIn('copied_example', out['C1'])                    # a small mark is not
        self.assertEqual(out['C1']['no_strokes_block'], 1)
        self.assertEqual(out['C1']['has_thinking_text'], 1)
        self.assertEqual(out['C0']['n'], 2)

    def test_dropped_repeats_counted(self):
        raw = MARK
        r = {'cond': 'C2', 'raw': raw, 'added': [], 'class': 'no_output'}   # parser dropped the stroke as a repeat
        self.assertEqual(d.diagnose([r])['C2']['dropped_repeats_of_input'], 1)


if __name__ == '__main__':
    unittest.main()
