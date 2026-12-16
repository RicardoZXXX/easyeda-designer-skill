"""Run the bundled read-only detector and report whether the editor is reachable."""

import json
import shutil
import subprocess
import sys
from pathlib import Path


VENDOR = Path(__file__).resolve().parents[1] / "vendor" / "easyeda-cli"


def command():
    if sys.platform == "win32":
        shell = shutil.which("pwsh.exe") or "powershell.exe"
        return [shell, "-NoProfile", "-NonInteractive", "-File",
                str(VENDOR / "detect-easyeda-cli.ps1"), "-Doctor"]
    return ["bash", str(VENDOR / "detect-easyeda-cli.sh"), "--doctor"]


def result(status, selected=None, connected=None, match=None):
    selected = selected or {}
    code = 2 if status.endswith("_error") else int(status != "ready")
    return code, {
        "ok": code == 0,
        "status": status,
        "executable": selected.get("executable"),
        "version": selected.get("version") or None,
        "connected": connected,
        "versionMatch": match,
    }


def probe():
    try:
        run = subprocess.run(command(), capture_output=True, timeout=210)
        report = json.loads(run.stdout)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return result("detector_error")
    if not isinstance(report, dict):
        return result("detector_error")
    if run.returncode == 1 and report.get("ok") is False:
        return result("not_found")
    if run.returncode or report.get("ok") is not True:
        return result("detector_error")
    if report.get("ambiguous") is True:
        return result("ambiguous")
    selected = report.get("selected")
    if not isinstance(selected, dict) or report.get("ambiguous") is not False:
        return result("detector_error")
    exe = selected.get("executable")
    if not isinstance(exe, str) or not exe.strip() or not isinstance(selected.get("version"), str):
        return result("detector_error")
    if selected.get("cliCapable") is not True:
        return result("cli_unavailable", selected)

    # Both upstream scripts retain versionMatch only in the original doctor JSON.
    try:
        doctor = json.loads(report["doctor"]["raw"])
        value = doctor["value"]
        if doctor["ok"] is not True or not isinstance(value, dict):
            return result("doctor_error", selected)
    except (KeyError, TypeError, ValueError):
        return result("doctor_error", selected)
    connected = value.get("connected")
    match = value.get("versionMatch")
    if not isinstance(connected, bool) or (match is not None and not isinstance(match, bool)):
        return result("doctor_error", selected)
    if not connected:
        return result("disconnected", selected, False, match)
    if match is None:
        return result("version_unknown", selected, True)
    return result("ready" if match else "version_mismatch", selected, True, match)


if __name__ == "__main__":
    status_code, summary = probe()
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    print(json.dumps(summary, ensure_ascii=False))
    sys.exit(status_code)
