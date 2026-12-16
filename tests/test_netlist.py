import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "validation" / "netlist.py"
DESIGN = {
    "project": {"name": "分压"},
    "components": [
        {"ref": "R1", "value": "10k", "footprint": "0603", "pins": ["1", "2"]},
        {"ref": "R2", "value": "20k", "footprint": "0603", "pins": ["1", "2"]},
    ],
    "nets": [
        {"name": "3.3V", "pins": ["R1.1"]},
        {"name": "OUT", "pins": ["R1.2", "R2.1"]},
        {"name": "GND", "pins": ["R2.2"]},
    ],
}


class NetlistTests(unittest.TestCase):
    def assert_cli(self, status, *models):
        with tempfile.TemporaryDirectory() as folder:
            paths = []
            for i, model in enumerate(models):
                path = Path(folder) / f"设计 {i}.json"
                content = model if isinstance(model, str) else json.dumps(model, ensure_ascii=False)
                path.write_text(content, encoding="utf-8-sig")
                paths.append(path)
            proc = subprocess.run(
                [sys.executable, SCRIPT, *paths], capture_output=True, encoding="utf-8"
            )
        self.assertEqual(proc.returncode, status, proc.stdout + proc.stderr)
        result = json.loads(proc.stdout)
        self.assertEqual(result["ok"], status == 0)
        self.assertIsInstance(result["errors"], list)
        self.assertEqual(bool(result["errors"]), bool(status))
        return result["errors"]

    def test_normalized_equality(self):
        self.assert_cli(0, DESIGN)
        actual = copy.deepcopy(DESIGN)
        actual["project"]["name"] = "回读"
        actual["components"].reverse()
        actual["components"][0]["pins"].reverse()
        actual["nets"].reverse()
        actual["nets"][1]["pins"].reverse()
        self.assert_cli(0, DESIGN, actual)

    def test_swapped_nets_and_changed_part(self):
        actual = copy.deepcopy(DESIGN)
        actual["components"][0].update(value="1k", footprint="0805")
        actual["nets"][0]["pins"] = ["R2.2"]
        actual["nets"][2]["pins"] = ["R1.1"]
        details = "\n".join(self.assert_cli(1, DESIGN, actual))
        for token in ("R1", "1k", "0805", "3.3V", "GND", "R1.1", "R2.2"):
            self.assertIn(token, details)

    def test_invalid_connections(self):
        for pins in ([], ["R1.2"], ["U1.1"], ["R2.3"], ["R2.1"] * 2, ["R1.1"], [{}]):
            with self.subTest(pins=pins):
                actual = copy.deepcopy(DESIGN)
                actual["nets"][1]["pins"] = pins
                self.assert_cli(2, DESIGN, actual)

    def test_invalid_collections(self):
        for key in ("components", "nets"):
            for items in ([], None, DESIGN[key] * 2):
                with self.subTest(key=key, items=items):
                    self.assert_cli(2, {**DESIGN, key: items})

    def test_invalid_json_and_shape(self):
        self.assert_cli(2)
        self.assert_cli(2, "{")
        self.assert_cli(2, '{"x":1,"x":2}')
        self.assert_cli(2, {**DESIGN, "project": {"name": " "}})
        self.assert_cli(2, {**DESIGN, "unexpected": True})
        actual = copy.deepcopy(DESIGN)
        actual["components"][0]["pins"] = ["1", "1", "2"]
        self.assert_cli(2, actual)


if __name__ == "__main__":
    unittest.main()
