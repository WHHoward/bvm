#!/usr/bin/env python3
"""Regression tests for josim-plot2.py -j phase scaling (M12).

Covers all five layouts (grid / stacked / combined / square / sep_comb) in
raw-rad and 2pi modes. The tests assert on the trace DATA values, so a
label-only change (the historical bug) fails them.
"""
from __future__ import annotations

import importlib.util
import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "josim-plot2.py"
SPEC = importlib.util.spec_from_file_location("josim_plot2", SCRIPT)
if SPEC is None or SPEC.loader is None:  # pragma: no cover
    raise RuntimeError(f"cannot import {SCRIPT}")
PLOT2 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PLOT2)

TAU = 2.0 * math.pi
LAYOUTS = ["grid", "stacked", "combined", "square", "sep_comb"]
FUNCS = {
    "grid": "grid_layout",
    "stacked": "stacked_layout",
    "combined": "combined_layout",
    "square": "square_layout",
    "sep_comb": "seperate_combined_layout",
}


class _Args:
    """Minimal argparse.Namespace stand-in for the layout functions."""

    def __init__(self, jump: str) -> None:
        self.jump = jump
        self.subset = None


def _make_df() -> pd.DataFrame:
    t = np.linspace(0.0, 1e-11, 5)
    phase = np.array([0.0, 1.0, TAU, 2.0, 3.0])  # arbitrary rad values
    volt = np.array([1e-4, 2e-4, 3e-4, 4e-4, 5e-4])
    return pd.DataFrame({"time": t, "P(B01)": phase, "V(N1)": volt})


class ClassicStackedTests(unittest.TestCase):
    def test_sample_labels_and_optional_display_limits(self):
        args = _Args("rad")
        df = pd.DataFrame({"time": [0, 1e-12], "V(X)": [-.001, .002], "V(Y)": [0., 0.]})
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.csv"
            path.write_text("source_start_ps,operation,role,sample_id\n"
                            "0,SAMPLE,final_output,1\n1,SAMPLE,final_output,2\n")
            args.source_events = path
            original = PLOT2.stacked_layout(df, args)
            args.y_range = [-1.2, 2.2]
            fig = PLOT2.stacked_layout(df, args)
        self.assertIsNone(original.layout.yaxis.range)
        for axis in (fig.layout.yaxis, fig.layout.yaxis2):
            self.assertEqual(axis.range, (-1.2, 2.2))
            self.assertFalse(axis.autorange)
        for before, after in zip(original.data, fig.data):
            np.testing.assert_array_equal(before.y, after.y)
        markers = [a.text for a in fig.layout.annotations if a.textangle == -90]
        self.assertIn("S1", markers[0])
        self.assertIn("S2", markers[1])

    def test_integrated_source_markers_use_trigger_time_and_per_page_window(self):
        args = _Args("rad")
        args.time_start_ps, args.time_end_ps = 2, 5
        with tempfile.TemporaryDirectory() as tmp:
            events = Path(tmp) / "events.csv"
            events.write_text("source_start_ps,operation,role,entry\n"
                              "1,PLANE_COUNT,P3,SE_R0\n2,READ_T1,transfer,all\n"
                              "3,SHIFT,refill,all\n4,DONE,result_capture,all\n"
                              "5,SAMPLE,final_output,all\n")
            args.source_events = events
            fig = PLOT2.stacked_layout(_make_df(), args)
            self.assertEqual([s.x0 for s in fig.layout.shapes], [2, 3, 4])
            args.time_start_ps, args.time_end_ps = 0, 6
            fig = PLOT2.stacked_layout(_make_df(), args)
            self.assertEqual([s.x0 for s in fig.layout.shapes], [1, 2, 3, 4, 5])

    def test_ps_window_filters_samples_and_fractional_events_before_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            raw = Path(tmp) / "raw.csv"
            raw.write_text("time,V(Q)\n0,0\n1e-10,0.001\n2e-10,0.002\n3e-10,0.003\n")
            events = Path(tmp) / "events.csv"
            events.write_text("operation,start_ps,role\nCOUNT,0,test\nCOUNT,100,test\n"
                              "COUNT,200.25,test\nCOUNT,300,test\n")
            argv = [str(SCRIPT), str(raw), "-t", "stacked", "-s", "V(Q)",
                    "--source-events", str(events), "--time-start-ps", "100",
                    "--time-end-ps", "300", "-x", str(Path(tmp) / "res.html")]
            with patch("sys.argv", argv), patch.object(PLOT2.go.Figure, "write_html", autospec=True) as export:
                PLOT2.main()
                fig = export.call_args.args[0]
        np.testing.assert_allclose(fig.data[0].x, [100, 200])
        np.testing.assert_allclose(fig.data[0].y, [1, 2])
        self.assertEqual([s.x0 for s in fig.layout.shapes], [100, 200.25])

    def test_source_events_preserve_classic_traces_and_labels(self):
        df = pd.DataFrame({"time": [0, 2e-12], "V(Q)": [0, .001], "I(L3)": [0, 3e-6]})
        args = _Args("rad")
        args.subset = ["I(L3)", "V(Q)"]
        with tempfile.TemporaryDirectory() as tmp:
            events = Path(tmp) / "events.csv"
            events.write_text("operation,start_ps,role\nCOUNT,1,count\n")
            args.source_events = events
            fig = PLOT2.stacked_layout(df, args)
        self.assertEqual([tr.name for tr in fig.data], args.subset)
        self.assertEqual([tr.type for tr in fig.data], ["scatter", "scatter"])
        self.assertIsNot(fig.layout.showlegend, False)
        self.assertEqual([tr.yaxis for tr in fig.data], ["y", "y2"])
        self.assertEqual(fig.layout.xaxis.matches, "x2")
        self.assertEqual(fig.layout.shapes[0].x0, 1)
        for label in fig.layout.annotations[:2]:
            self.assertEqual(label.xanchor, "right")
        np.testing.assert_allclose(fig.data[0].x, [0, 2])
        np.testing.assert_allclose(fig.data[0].y, [0, 3])
        np.testing.assert_allclose(fig.data[1].y, [0, 1])


class PhaseScalingTests(unittest.TestCase):
    """AC1/AC3: P(...) traces scale by pfact(jump) in ALL layouts."""

    def test_phase_traces_scale_in_all_layouts(self) -> None:
        df = _make_df()
        expected = {
            "rad": df["P(B01)"].values,
            "2pi": df["P(B01)"].values / TAU,
        }
        for layout in LAYOUTS:
            for jump, want in expected.items():
                with self.subTest(layout=layout, jump=jump):
                    fig = getattr(PLOT2, FUNCS[layout])(df, _Args(jump))
                    p_traces = [tr for tr in fig.data if tr.name.startswith("P(")]
                    self.assertTrue(p_traces, f"{layout}: no P trace found")
                    for trace in p_traces:
                        np.testing.assert_allclose(
                            np.asarray(trace.y, dtype=float), want,
                            err_msg=f"{layout}/{jump} P trace not scaled correctly",
                        )

    def test_raw_rad_is_unscaled(self) -> None:
        """-j rad (default) must keep raw radians."""
        df = _make_df()
        for layout in LAYOUTS:
            with self.subTest(layout=layout):
                fig = getattr(PLOT2, FUNCS[layout])(df, _Args("rad"))
                p_traces = [tr for tr in fig.data if tr.name.startswith("P(")]
                for trace in p_traces:
                    np.testing.assert_allclose(
                        np.asarray(trace.y, dtype=float),
                        df["P(B01)"].values,
                        err_msg=f"{layout}/rad must be raw radians",
                    )


class NonPhaseScalingTests(unittest.TestCase):
    """AC1: non-phase traces must NOT be scaled by -j."""

    def test_voltage_traces_unaffected_by_jump(self) -> None:
        df = _make_df()
        for layout in LAYOUTS:
            with self.subTest(layout=layout):
                rad_fig = getattr(PLOT2, FUNCS[layout])(df, _Args("rad"))
                pi_fig = getattr(PLOT2, FUNCS[layout])(df, _Args("2pi"))
                v_rad = [tr for tr in rad_fig.data if tr.name.startswith("V(")]
                v_pi = [tr for tr in pi_fig.data if tr.name.startswith("V(")]
                self.assertTrue(v_rad, f"{layout}: no V trace found")
                for a, b in zip(v_rad, v_pi):
                    np.testing.assert_allclose(
                        np.asarray(a.y, dtype=float),
                        np.asarray(b.y, dtype=float),
                        err_msg=f"{layout}: V trace must not scale with -j",
                    )


class LabelTests(unittest.TestCase):
    """AC2: -j 2pi label states turns / rad/2pi and never SFQ count."""

    def test_2pi_label_is_turns_not_sfq(self) -> None:
        label = PLOT2.y_axis_title("P(B01)", _Args("2pi"))
        self.assertNotIn("SFQ", label)
        self.assertNotIn("sfq", label)
        self.assertIn("turns", label.lower())
        self.assertIn("2pi", label.lower().replace(" ", ""))

    def test_rad_label_is_radians(self) -> None:
        label = PLOT2.y_axis_title("P(B01)", _Args("rad"))
        self.assertIn("rad", label.lower())


if __name__ == "__main__":
    unittest.main(verbosity=2)
