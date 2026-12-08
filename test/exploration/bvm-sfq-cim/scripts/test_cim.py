"""Static regression checks for CIM single and continuous input rendering."""
import csv
import io
import json
from pathlib import Path
import tempfile
import unittest

from cim import ROOT, RUN_ID, check_frozen, read_config, render, run_name


class ReadScheduleTest(unittest.TestCase):
    def test_historical_single_read_snapshots(self):
        for case in ("SJTL1211_W1111_X1111_A01",
                     "SJTL1121_W1111_X1010_A01",
                     "SJTL1211_W0000_X1111_A01"):
            with self.subTest(case=case):
                cfg, _, frozen = check_frozen(ROOT / "runs" / case)
                self.assertEqual(run_name(cfg, "A01"), case)
                self.assertNotIn("read_windows.json", frozen)

    def load_settings(self, **changes):
        settings = read_config(ROOT / "USER_CASE.env")
        settings.pop("SELECTION")
        settings.update(WEIGHTS="1010", READ_INTERVAL_PS="20", SELECTION_SEQUENCE="0000,1111,0101",
                        STOP_PS="110")
        settings.update(changes)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "case.env"
            path.write_text("".join(f"{k}={v}\n" for k, v in settings.items()))
            return read_config(path)

    def test_continuous_read_has_one_write_and_quiet_bl(self):
        config = self.load_settings()
        files, signals = render(config)
        self.assertEqual(len(signals), 27)
        self.assertRegex(run_name(config, "A01"), RUN_ID)
        sources = {line.split()[0]: line for line in files["stimulus.inc"].decode().splitlines()}
        self.assertEqual(sources["I_BL_1"], "I_BL_1 0 BL_1 PWL(0 0 15p 0 16p -100u 25p -100u 26p 0 110p 0)")
        self.assertEqual(sources["I_WL_0"], "I_WL_0 0 WL_0 PWL(0 0 15p 0 16p 100u 25p 100u 26p 0 70p 0 71p 100u 80p 100u 81p 0 110p 0)")
        self.assertEqual(sources["I_SE_1"], "I_SE_1 0 SE_1 PWL(0 0 70p 0 71p 100u 80p 100u 81p 0 90p 0 91p 100u 100p 100u 101p 0 110p 0)")
        windows = json.loads(files["read_windows.json"])["rounds"]
        self.assertEqual([row["window_ps"] for row in windows], [[50, 70], [70, 90], [90, 110]])
        self.assertEqual([row["selected_cells"] for row in windows],
                         [[], ["C0", "C1", "C2", "C3"], ["C1", "C3"]])

    def test_invalid_multiread_settings(self):
        for changes in ({"SELECTION": "1111"}, {"SELECTION_SEQUENCE": "0000,10"},
                        {"READ_INTERVAL_PS": "11"}, {"STOP_PS": "101"}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.load_settings(**changes)

    def test_array_uses_lsb_first_columns_and_four_output_plots(self):
        config = dict(read_config(ROOT / "USER_CASE.env"), LAYOUT="E3_4X4",
                      WEIGHTS="1,2,4,8", SELECTION="1011")
        files, signals = render(config)
        self.assertEqual(len(signals), 52)
        self.assertEqual(files["plot_signals.txt"].decode().splitlines(),
                         [f"V(OUT_C{col})" for col in range(4)])
        self.assertIsNotNone(RUN_ID.fullmatch(run_name(config, "A01")))
        sources = {line.split()[0]: line for line in files["stimulus.inc"].decode().splitlines()}
        deck = files["deck.cir"].decode().splitlines()
        for col in range(4):
            self.assertIn(f"R_TERM_C{col} OUT_C{col} 0 2", deck)
            for row in range(4):
                with self.subTest(row=row, col=col):
                    expected = "100u" if row == col else "-100u"
                    self.assertIn(f"16p {expected} 25p {expected}", sources[f"I_BL_{row}_C{col}"])
                    self.assertEqual("51p 100u" in sources[f"I_SE_{row}_C{col}"], row != 1)

    def test_shared_se_adds_one_source_per_row_and_keeps_wl_bl(self):
        config = dict(read_config(ROOT / "USER_CASE.env"), LAYOUT="E3_4X4",
                      WEIGHTS="13,6,9,3", SELECTION="1011")
        baseline, base_signals = render(config)
        config["ROW_SE_UA"] = "375"
        files, signals = render(config)
        self.assertEqual(signals[:52], base_signals)
        self.assertEqual(len(signals), 68)
        self.assertEqual(files["plot_signals.txt"], baseline["plot_signals.txt"])
        pulses = files["stimulus.inc"].decode().splitlines()
        self.assertEqual([line for line in pulses if not line.startswith("I_SE_")],
                         [line for line in baseline["stimulus.inc"].decode().splitlines()
                          if not line.startswith("I_SE_")])
        self.assertEqual([line.split()[0] for line in pulses if line.startswith("I_SE_")],
                         [f"I_SE_R{row}" for row in range(4)])
        self.assertIn("I_SE_R1 0 SE_R1 PWL(0 0 100p 0)", pulses)
        self.assertIn("I_SE_R0 0 SE_R0 PWL(0 0 50p 0 51p 375u 60p 375u 61p 0 100p 0)", pulses)
        deck = files["deck.cir"].decode().splitlines()
        probes = {probe["signal"]: probe for probe in csv.DictReader(io.StringIO(files["probe_manifest.csv"].decode()))}
        for row in range(4):
            for col in range(4):
                self.assertIn(f"XBVM_{row}_C{col} WL_{row}_C{col} BL_{row}_C{col} SE_R{row} SL_{row}_C{col} BVM", deck)
                self.assertEqual(probes[f"I(R_SE|XBVM_{row}_C{col})"]["positive_from"], f"SE_R{row}")
        self.assertIsNotNone(RUN_ID.fullmatch(run_name(config, "A01")))

    def test_p2_margin_reuses_frozen_source_and_corrects_probe_role(self):
        old = ROOT / "runs/E3_SHARED1X4_5JJ_C2_P2_W1000_A01"
        cfg, signals, initial = check_frozen(old)
        cfg.update(SE_PULSE_PROFILE="P2_MARGIN", SE_ROW_CURRENT="420")
        files, rendered_signals = render(cfg)
        self.assertEqual(rendered_signals, signals)
        self.assertEqual(files["sources_frozen/01_bvm_cell_0923.cir"],
                         (old / "sources_frozen/01_bvm_cell_0923.cir").read_bytes())
        self.assertIn(b"50p 0 51p 420u 56p 420u 57p 0", files["stimulus.inc"])
        self.assertEqual(run_name(cfg, "A01"), "E3_SHARED1X4_5JJ_C2_P2_SE420_W1000_A01")
        probes = {p["signal"]: p for p in csv.DictReader(io.StringIO(files["probe_manifest.csv"].decode()))}
        self.assertEqual(probes["P(BJ2|XBQ_2)"]["role"], "XBQ_2 junction BJ2")
        self.assertEqual(probes["P(B_SE|XBVM_3)"]["negative_to"], "SE_IN|XBVM_3")
        self.assertEqual(check_frozen(old)[2], initial)

    def test_shared_row_timelines_preserve_74_probes_and_write_schedule(self):
        old = ROOT / "runs/E3_SHARED1X4_5JJ_C2_P2_SE460_W1000_A01"
        cfg, original, _ = check_frozen(old)
        cfg.update(SE_PULSE_PROFILE="P2_CONTINUOUS", READ_INTERVAL_PS="50",
                   READ_SEQUENCE="01110110", ROUNDS="8", STOP_PS="450")
        continuous, signals = render(cfg)
        timeline = json.loads(continuous["event_schedule.json"])
        self.assertEqual([entry["start_ps"] for entry in timeline["reads"] if entry["enabled"]],
                         [100, 150, 200, 300, 350])
        self.assertEqual(len(timeline["writes"]), 1)
        self.assertEqual(signals[:74], original)
        self.assertEqual(len(signals), 106)
        probes = {p["signal"]: p for p in csv.DictReader(io.StringIO(continuous["probe_manifest.csv"].decode()))}
        self.assertEqual(probes["I(R_S|XBVM_3)"]["negative_to"], "10|XBVM_3")
        self.assertEqual(probes["P(B_JM1|XBVM_2)"]["unit"], "rad")

        for field in ("WEIGHTS", "READ_SEQUENCE", "ROUNDS"):
            cfg.pop(field)
        cfg.update(SE_PULSE_PROFILE="P2_REWRITE", WEIGHT_SEQUENCE="1000,0111,0000,1111,1010,0101,1000",
                   WRITE_INTERVAL_PS="150", STOP_PS="1050")
        rewrite, signals = render(cfg)
        timeline = json.loads(rewrite["event_schedule.json"])
        self.assertEqual([entry["start_ps"] for entry in timeline["writes"]], list(range(15, 1050, 150)))
        self.assertEqual([entry["start_ps"] for entry in timeline["reads"]],
                         [i + 150 * k for k in range(7) for i in (50, 100)])
        stimulus = rewrite["stimulus.inc"].decode().splitlines()
        first_wl = next(line for line in stimulus if line.startswith("I_WL_0 "))
        self.assertIn("165p 0 166p -100u 175p -100u 176p 0", first_wl)
        self.assertNotIn("51p 100u", first_wl)
        self.assertIsNotNone(RUN_ID.fullmatch(run_name(cfg, "A01")))


if __name__ == "__main__":
    unittest.main()
