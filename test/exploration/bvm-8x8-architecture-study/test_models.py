"""Targeted protocol and overflow tests; no simulator imports or invocations."""
import unittest
from behavior_model import Capture8, Widths, ParallelFour, DualTwo, SerialOne, ideal_core4


class ModelTests(unittest.TestCase):
    def test_all_core_inputs_and_v9_onehot_mapping(self):
        for a in range(16):
            for b in range(16):
                self.assertEqual(ideal_core4(a, b), a*b)
        for row in range(4):
            for col in range(4):
                self.assertEqual(ideal_core4(1 << row, 1 << (3-col)), 1 << (row+3-col))

    def test_state_clears_and_asymmetric_inputs(self):
        for cls in (ParallelFour, DualTwo, SerialOne):
            arch = cls()
            for a,b in ((255,255),(0,0),(18,52),(52,18),(171,205),(0,255),(255,0)):
                before = sum(c.calls for c in arch.cores)
                self.assertEqual(arch.execute(a,b), a*b)
                self.assertEqual(sum(c.calls for c in arch.cores)-before,4)
                self.assertEqual(len({x['slot'] for x in arch.schedule}),4//len(arch.cores))

    def test_exact_width_rejection(self):
        for value,width in ((450,8),(65025,15),(-1,16)):
            with self.assertRaises(OverflowError):
                Widths().unsigned('test',value,width)

    def test_close_requires_matching_slot(self):
        capture=Capture8();capture.begin(('tx',1))
        with self.assertRaises(ValueError):capture.close(('tx',2))

    def test_capture_window_must_be_open(self):
        capture=Capture8()
        with self.assertRaises(ValueError):capture.close(None)
        with self.assertRaises(ValueError):capture.pulse_present(0)
        capture.begin('slot')
        with self.assertRaises(ValueError):capture.begin('overlap')
        capture.close('slot')
        with self.assertRaises(ValueError):capture.pulse_present(0)

    def test_reject_non_unsigned_operands(self):
        for cls in (ParallelFour,DualTwo,SerialOne):
            for a,b in ((-1,0),(256,0),(0,256),(True,1)):
                with self.assertRaises(ValueError):cls().execute(a,b)


if __name__ == '__main__':
    unittest.main()
