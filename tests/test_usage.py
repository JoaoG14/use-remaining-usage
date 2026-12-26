"""Offline checks for the portable usage reader. No agent or account needed."""

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import datetime, timezone
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "usage.py"
RESET = int(time.time()) + 86400


class UsageTests(unittest.TestCase):
    def read(self, source, data, *flags, code=0):
        # With an empty PATH a fallback to Codex would fail.
        with tempfile.TemporaryDirectory() as directory:
            env = dict(os.environ, PATH=directory, HOME=directory)
            if source == "antigravity":
                agy = Path(directory) / "agy"
                agy.write_text('#!/bin/sh\ntest "$*" = "usage --json" && printf "%s" "$FIXTURE"\n')
                agy.chmod(0o700)
                env["FIXTURE"] = json.dumps(data)
            result = subprocess.run([sys.executable, SCRIPT, "--source", source, *flags],
                                    input=json.dumps(data), text=True, env=env, capture_output=True)
        self.assertEqual(result.returncode, code, result.stderr)
        return json.loads(result.stdout) if result.stdout else result.stderr

    def test_native_schedule_and_limits(self):
        quota = {"remaining": 20, "reset": RESET}
        info = self.read("native", quota)
        self.assertEqual(datetime.fromisoformat(info["runAt"]).timestamp(), RESET - 21600)
        for flag, value in [("--reset", RESET - 1), ("--until", 1), ("--leave", 20)]:
            self.assertTrue(self.read("native", quota, flag, str(value), code=2)["stop"])

    def test_claude_windows(self):
        rates = {"five_hour": {"used_percentage": 10, "resets_at": RESET - 3600},
                 "seven_day": {"used_percentage": 85, "resets_at": RESET}}
        info = self.read("claude", {"rate_limits": rates})
        self.assertEqual((info["remaining"], info["reset"]), (15, RESET - 3600))
        info = self.read("claude", {"rate_limits": rates}, "--reset", str(RESET))
        self.assertEqual((info["reset"], info["stopAt"]), (RESET, RESET - 3600))

    @unittest.skipUnless(os.name == "posix", "Shell fixture")
    def test_antigravity_group_selection(self):
        when = datetime.fromtimestamp(RESET, timezone.utc).isoformat()
        groups = [{"name": name, "buckets": [
            {"window": "weekly", "remaining_fraction": fraction, "reset_time": when},
            {"window": "5h", "remaining_fraction": 1}]} for name, fraction in (("A", 0), ("B", 0.6))]
        data = {"status": "SUCCESS", "command": {"data": {"groups": groups}}}
        self.assertIn("--group", self.read("antigravity", data, code=1))
        self.assertEqual(self.read("antigravity", data, "--group", "B")["remaining"], 60)
        self.assertTrue(self.read("antigravity", data, "--group", "A", code=2)["stop"])

    def test_uncertain_usage_never_starts_work(self):
        for data in ({}, {"remaining": True, "reset": RESET}, {"remaining": 105, "reset": RESET}):
            self.assertIn("Stopped safely", self.read("native", data, code=1))
        self.assertIn("Stopped safely", self.read("claude", {"context_window": {}}, code=1))
        for source in ("native", "claude", "antigravity"):
            self.assertIn("--repo is only", self.read(source, {}, "--repo", ".", code=2))
