"""Exercise the detector boundary without running a shell or connecting to EDA."""

import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.easyeda import client


def report(connected=True, match=True):
    raw = {"ok": True, "value": {"connected": connected, "versionMatch": match},
           "logs": ["private diagnostic"]}
    return {
        "ok": True,
        "ambiguous": False,
        "selected": {"cliCapable": True, "version": "4.1.118", "executable": "/a b/lceda-pro"},
        "doctor": {"ok": True, "connected": connected, "raw": json.dumps(raw)},
    }


class ClientTests(unittest.TestCase):
    def check(self, data, code, status, detector_code=0):
        output = data if isinstance(data, bytes) else json.dumps(data).encode()
        process = subprocess.CompletedProcess([], detector_code, stdout=output)
        with patch.object(subprocess, "run", return_value=process) as runner:
            actual_code, summary = client.probe()
        runner.assert_called_once()
        self.assertIn(runner.call_args.args[0][-1], ("-Doctor", "--doctor"))
        self.assertEqual((actual_code, summary["status"], summary["ok"]), (code, status, code == 0))
        self.assertNotIn("private diagnostic", json.dumps(summary))
        return summary

    def test_ready(self):
        ready = self.check(report(), 0, "ready")
        self.assertEqual(ready["executable"], "/a b/lceda-pro")
        self.assertEqual(ready["version"], "4.1.118")
        self.assertIs(ready["connected"], True)
        self.assertIs(ready["versionMatch"], True)

    def test_installation_is_not_readiness(self):
        self.check({"ok": False, "selected": None}, 1, "not_found", detector_code=1)
        ambiguous = self.check(dict(report(), ambiguous=True), 1, "ambiguous")
        self.assertIsNone(ambiguous["executable"])
        unsupported = report()
        unsupported["selected"]["cliCapable"] = False
        self.check(unsupported, 1, "cli_unavailable")
        self.check(report(False, None), 1, "disconnected")
        self.check(report(True, False), 1, "version_mismatch")
        self.check(report(True, None), 1, "version_unknown")

    def test_failed_doctor(self):
        for doctor in (None, {"raw": "bad json"}, {"raw": '{"ok":false,"value":{}}'}):
            self.check(dict(report(), doctor=doctor), 2, "doctor_error")
        self.check(report("false", True), 2, "doctor_error")

    def test_failed_detector(self):
        for output in (b"", b"not JSON", [], {}, dict(report(), selected=None)):
            self.check(output, 2, "detector_error")
        self.check(report(), 2, "detector_error", detector_code=1)
        for error in (FileNotFoundError(), subprocess.TimeoutExpired("detector", 1)):
            with patch.object(subprocess, "run", side_effect=error):
                code, summary = client.probe()
            self.assertEqual((code, summary["status"]), (2, "detector_error"))


if __name__ == "__main__":
    unittest.main()
