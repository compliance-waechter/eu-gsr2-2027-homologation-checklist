import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import gsr2_filter  # noqa: E402


class TestGsr2Filter(unittest.TestCase):
    def setUp(self) -> None:
        self.csv_path = ROOT / "data" / "gsr2_2027_regulations.csv"
        self.json_path = ROOT / "data" / "gsr2_2027_regulations.json"
        self.rows = gsr2_filter.load_dataset_csv(self.csv_path)

    def test_csv_and_json_datasets_match(self) -> None:
        json_rows = json.loads(self.json_path.read_text(encoding="utf-8"))
        self.assertEqual(len(self.rows), len(json_rows))
        self.assertEqual(
            [r["reg_id"] for r in self.rows],
            [r["reg_id"] for r in json_rows],
        )

    def test_nine_new_un_regulations_exact(self) -> None:
        new_regs = gsr2_filter.filter_regulations(self.rows, change_type="new_un_reg")
        ids = {r["reg_id"] for r in new_regs}
        expected = {
            "UN R164",
            "UN R170",
            "UN R172",
            "UN R173",
            "UN R174",
            "UN R178",
            "UN R182",
            "UN R183",
            "UN R185",
        }
        self.assertEqual(ids, expected)

    def test_thirteen_small_series_regulations_exact(self) -> None:
        ss = gsr2_filter.filter_regulations(self.rows, small_series="yes")
        self.assertEqual(len(ss), 13)
        prefixes = {r["reg_id"].split(".")[0] for r in ss}
        expected = {
            "UN R10",
            "UN R12",
            "UN R13",
            "UN R13-H",
            "UN R17",
            "UN R26",
            "UN R39",
            "UN R48",
            "UN R94",
            "UN R95",
            "UN R100",
            "UN R125",
            "UN R145",
        }
        self.assertEqual(prefixes, expected)

    def test_r167_not_on_sep_2027_grace_list(self) -> None:
        no_grace = gsr2_filter.filter_regulations(self.rows, category="N3", grace_2027_09="no")
        ids = [r["reg_id"] for r in no_grace]
        self.assertEqual(ids, ["UN R167.01"])
        warnings = gsr2_filter.collect_warnings(no_grace, small_series="any")
        self.assertTrue(any("UN R167.01" in w and "NOT on the 1 Sep 2027" in w for w in warnings))

    def test_cli_m1_ev_china_and_ice_exclusions(self) -> None:
        m1_ice = gsr2_filter.filter_regulations(
            self.rows, category="M1", powertrain="ice", include_china=True
        )
        m1_ice_ids = {r["reg_id"] for r in m1_ice}
        self.assertNotIn("UN R100.05", m1_ice_ids)
        self.assertNotIn("GB 38031-2025", m1_ice_ids)
        self.assertIn("GB 47955-2026", m1_ice_ids)

        with tempfile.TemporaryDirectory() as tmpdir:
            out_csv = Path(tmpdir) / "m1.csv"
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "gsr2_filter.py"),
                    "--category",
                    "M1",
                    "--powertrain",
                    "ev",
                    "--include-china",
                    "--format",
                    "csv",
                    "--output",
                    str(out_csv),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0)
            self.assertTrue(out_csv.exists())
            text = out_csv.read_text(encoding="utf-8")
            self.assertIn("UN R100.05", text)
            self.assertIn("GB 38031-2025", text)
            self.assertNotIn("UN R167.01", text)


if __name__ == "__main__":
    unittest.main()
