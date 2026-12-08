"""Static regression checks for CIM single and continuous input rendering."""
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


if __name__ == "__main__":
    unittest.main()
