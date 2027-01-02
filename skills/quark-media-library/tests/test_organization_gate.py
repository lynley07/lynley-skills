"""Offline regression for Quark organization-before-sync. No live data."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts/update_catalog.py"
SOURCE = "虚构影视/英剧"
SECOND = "虚构影视/电影"


def check(count=1):
    return {"scan_complete": True, "postcheck_passed": True,
            "checked_entries": count, "pending": [],
            "evidence": "fixture: complete listing and season directory verified"}


class OrganizationGateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.catalog = self.dir / "catalog.json"
        self.html = self.dir / "index.html"
        self.proposal = self.dir / "proposal.json"
        self.data = {"media_quark_folders": [SOURCE, SECOND],
                     "media_quark_categories": {},
                     "rows": [["虚构剧", "Fictional Show", "2026", "S01", "", "待补"]],
                     "cards": {"Fictional Show|2026": {"categories": ["英剧"]}},
                     "organization_check": {SOURCE: check(), SECOND: check(0)}}

    def command(self, mode, data=None):
        args = [sys.executable, "-B", str(CLI), mode, str(self.catalog)]
        if data is not None:
            self.proposal.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            args.append(str(self.proposal))
        return subprocess.run(args, text=True, capture_output=True)

    def assert_blocked(self, data, mode="init"):
        before = tuple(p.read_bytes() if p.exists() else None for p in (self.catalog, self.html))
        result = self.command(mode, data)
        self.assertNotEqual(0, result.returncode, result.stdout)
        self.assertIn("整理验收失败", result.stderr)
        self.assertEqual(before, tuple(p.read_bytes() if p.exists() else None for p in (self.catalog, self.html)))
        self.assertFalse((self.dir / ".media-library.lock").exists())

    def test_missing_audit_blocks(self):
        self.data.pop("organization_check")
        self.assert_blocked(self.data)

    def test_pending_thirteen_blocks(self):
        self.data["organization_check"][SECOND]["pending"] = ["待整理"] * 13
        self.assert_blocked(self.data)

    def test_partial_scan_blocks(self):
        self.data["organization_check"][SOURCE]["scan_complete"] = False
        self.assert_blocked(self.data)

    def test_rename_submitted_but_no_postcheck_blocks(self):
        self.data["organization_check"][SOURCE]["postcheck_passed"] = False
        self.assert_blocked(self.data)

    def test_missing_or_extra_source_blocks(self):
        self.data["organization_check"].pop(SECOND)
        self.assert_blocked(self.data)
        self.data["organization_check"][SECOND] = check()
        self.data["organization_check"]["其他目录"] = check()
        self.assert_blocked(self.data)

    def test_missing_evidence_blocks(self):
        self.data["organization_check"][SOURCE]["evidence"] = " "
        self.assert_blocked(self.data)

    def test_invalid_count_blocks(self):
        self.data["organization_check"][SOURCE]["checked_entries"] = -1
        self.assert_blocked(self.data)

    def test_verified_init_and_repeat_are_idempotent(self):
        r = self.command("init", self.data)
        self.assertEqual(r.returncode, 0, r.stderr)
        original = self.catalog.read_bytes()
        html = self.html.read_bytes()
        self.assertNotIn("organization_check", json.loads(original))
        self.assertNotIn(b"organization_check", html)
        apply = copy.deepcopy(self.data)
        apply["fingerprint"] = hashlib.sha256(original).hexdigest()
        result = self.command("apply", apply)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(json.loads(result.stdout)["changed"])
        self.assertEqual(original, self.catalog.read_bytes())
        self.assertEqual(html, self.html.read_bytes())

    def test_blocked_apply_preserves_last_good_version_then_passes(self):
        r = self.command("init", self.data)
        self.assertEqual(r.returncode, 0, r.stderr)
        apply = copy.deepcopy(self.data)
        apply["fingerprint"] = hashlib.sha256(self.catalog.read_bytes()).hexdigest()
        apply["rows"].append(["虚构电影", "Fictional Film", "2026", "电影", "", "待补"])
        apply["cards"]["Fictional Film|2026"] = {"categories": ["电影"]}
        apply["organization_check"][SECOND]["pending"] = ["散文件待归位"]
        self.assert_blocked(apply, "apply")
        apply["organization_check"][SECOND] = check()
        result = self.command("apply", apply)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["rows"], 2)

    def test_render_can_recover_existing_verified_catalog_without_changes(self):
        r = self.command("init", self.data)
        self.assertEqual(r.returncode, 0, r.stderr)
        original = self.catalog.read_bytes()
        self.html.unlink()
        result = self.command("render")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.html.exists())
        self.assertEqual(original, self.catalog.read_bytes())


if __name__ == "__main__":
    unittest.main()
