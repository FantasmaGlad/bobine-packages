import datetime
import io
import json
import os
import tempfile
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest import mock

from counters import aggregate, cli, policy, sources


def cf_group(path: str, status: int, count: int) -> dict:
    return {"count": count, "dimensions": {"clientRequestPath": path, "edgeResponseStatus": status}}


class PolicyTests(unittest.TestCase):
    def test_signed_and_redirected_channels(self):
        cases = [
            ("/debian/pool/main/b/bobine/bobine_6.0.0_amd64.deb", 200, "apt"),
            ("/debian/pool/main/b/bobine/bobine_6.1.0_arm64.deb", 200, "apt"),
            ("/debian/pool/main/b/bobine/bobine_5.2.2_amd64.deb", 200, None),
            ("/debian/pool/main/b/bobine/bobine_6.0.0~0.canary.1170_amd64.deb", 200, None),
            ("/debian/pool/main/b/bobine/bobine_6.0.0_amd64.deb", 304, None),
            ("/debian/dists/stable/InRelease", 200, None),
            ("/fedora/stable/x86_64/bobine-6.0.0-1.x86_64.rpm", 200, "dnf"),
            ("/fedora/stable/aarch64/bobine-6.0.0-1.aarch64.rpm", 200, "dnf"),
            ("/fedora/stable/x86_64/bobine-5.2.2-1.x86_64.rpm", 200, None),
            ("/fedora/canary/x86_64/bobine-canary.x86_64.rpm", 200, None),
            ("/fedora/beta/x86_64/bobine-beta.x86_64.rpm", 200, None),
            ("/arch/stable/x86_64/bobine-6.0.0-1-x86_64.pkg.tar.zst", 200, "pacman"),
            ("/arch/stable/aarch64/bobine-6.0.0-1-aarch64.pkg.tar.zst", 200, "pacman"),
            ("/arch/stable/x86_64/bobine-6.0.0-1-x86_64.pkg.tar.zst.sig", 200, None),
            ("/arch/stable/x86_64/bobine-5.2.2-1-x86_64.pkg.tar.zst", 200, None),
            ("/arch/canary/x86_64/bobine-canary-x86_64.pkg.tar.zst", 200, None),
            ("/dl/site/V6.0.0/Bobine-Setup-6.0.0.exe", 302, "site"),
            ("/dl/site/V6.0.0/Bobine-Setup-6.0.0-arm64.exe", 302, "site"),
            ("/dl/site/V6.0.0/Bobine-TV-6.0.0.apk", 302, "site"),
            ("/dl/site/V6.0.0/bobine_6.0.0_amd64.deb", 302, "site"),
            ("/dl/site/V6.0.0/Bobine-Setup-5.2.2.exe", 302, None),
            ("/dl/site/V5.2.2/Bobine-Setup-5.2.2.exe", 302, None),
            ("/dl/site/V6.0.0/SHA256SUMS", 302, None),
            ("/dl/homebrew/V6.0.0/Bobine-6.0.0.dmg", 302, "homebrew"),
            ("/dl/homebrew/V6.0.0/Bobine-6.0.0.dmg", 404, None),
            ("/dl/script/V6.0.0/Bobine-Setup-6.0.0.exe", 302, "script"),
        ]
        for path, status, expected in cases:
            with self.subTest(path=path, status=status):
                self.assertEqual(policy.classify_request(path, status), expected)

    def test_github_tags_and_assets(self):
        self.assertTrue(policy.is_counted_tag("V6.0.0"))
        self.assertTrue(policy.is_counted_tag("V6.2.1"))
        self.assertTrue(policy.is_counted_tag("V7.0.0"))
        for ignored in ("V5.2.2", "V5.1.0", "beta", "canary", "6.0.0", "v6.0.0"):
            self.assertFalse(policy.is_counted_tag(ignored))
        asset_cases = [
            ("Bobine-Setup-6.0.0.exe", "installer"),
            ("Bobine-Setup-6.0.0-arm64.exe", "installer"),
            ("Bobine-6.0.0.dmg", "installer"),
            ("bobine_6.0.0_amd64.deb", "package"),
            ("bobine_6.0.0_arm64.deb", "package"),
            ("bobine-6.0.0-1.x86_64.rpm", "package"),
            ("bobine-6.0.0-1-aarch64.pkg.tar.zst", "package"),
            ("Bobine-6.0.0.apk", "android"),
            ("Bobine-TV-6.0.0.apk", "android"),
            ("Bobine-Setup-5.2.2.exe", None),
            ("bobine-6.0.0-1-x86_64.pkg.tar.zst.sig", None),
            ("SHA256SUMS", None),
            ("SHA256SUMS.asc", None),
            ("FantasmaGlad.Bobine.yaml", None),
            ("install.ps1", None),
        ]
        for name, expected in asset_cases:
            with self.subTest(name=name):
                self.assertEqual(policy.classify_github_asset(name), expected)
        self.assertEqual(policy.github_asset_key("V6.0.0", "Bobine-6.0.0.dmg"), "Bobine-6.0.0.dmg")
        self.assertEqual(policy.github_asset_key("V6.0.0", "SHA256SUMS"), "V6.0.0/SHA256SUMS")


class AggregateTests(unittest.TestCase):
    def test_summary_avoids_double_counting_and_preserves_deleted_releases(self):
        groups = [
            cf_group("/debian/pool/main/b/bobine/bobine_6.0.0_amd64.deb", 200, 12),
            cf_group("/fedora/stable/x86_64/bobine-6.0.0-1.x86_64.rpm", 200, 5),
            cf_group("/arch/stable/x86_64/bobine-6.0.0-1-x86_64.pkg.tar.zst", 200, 3),
            cf_group("/dl/site/V6.0.0/Bobine-Setup-6.0.0.exe", 302, 7),
            cf_group("/dl/homebrew/V6.0.0/Bobine-6.0.0.dmg", 302, 4),
            cf_group("/index.html", 200, 99),
        ]
        day_counts = aggregate.count_groups(groups)
        self.assertEqual(day_counts["apt"], 12)
        self.assertEqual(day_counts["dnf"], 5)
        self.assertEqual(day_counts["pacman"], 3)
        self.assertEqual(day_counts["site"], 7)
        self.assertEqual(day_counts["homebrew"], 4)
        merged = aggregate.merge_github_counts(
            {"Bobine-6.0.0.dmg": 40, "Bobine-Setup-6.0.0.exe": 10},
            {"Bobine-Setup-6.0.0.exe": 25, "V6.0.0/SHA256SUMS": 60},
        )
        summary = aggregate.summarize([("2026-12-01", day_counts)], merged)
        self.assertEqual(summary["schema_version"], 1)
        self.assertEqual(summary["counted_until"], "2026-12-01")
        self.assertEqual(summary["github"]["total"], 65)
        self.assertEqual(summary["github"]["all_files"], 125)
        self.assertEqual(summary["repositories"], 20)
        self.assertEqual(summary["total"], 85)
        self.assertEqual(summary["raw"], 145)

    def test_pending_days_and_compact_formatting(self):
        days = aggregate.pending_days({"2026-11-27"}, datetime.date(2026, 11, 29))
        self.assertEqual((days[0], days[-1]), ("2026-10-30", "2026-11-28"))
        self.assertNotIn("2026-11-27", days)
        self.assertEqual(len(days), 29)
        for value, expected in ((0, "0"), (7, "7"), (1000, "1k"), (1799, "1.8k"), (2_500_000, "2.5M")):
            self.assertEqual(aggregate.compact_number(value), expected)


class SourceAndCliTests(unittest.TestCase):
    def test_retry_policy_and_size_bound(self):
        server_err = urllib.error.HTTPError("https://h/", 502, "bad gateway", {}, None)
        client_err = urllib.error.HTTPError("https://h/", 404, "not found", {}, None)
        net_err = urllib.error.URLError("reset")
        request = urllib.request.Request("https://h/")
        with mock.patch.object(sources, "fetch_json", side_effect=[net_err, server_err, {"ok": 1}]) as fn:
            self.assertEqual(sources.read_json(request, wait=0), {"ok": 1})
            self.assertEqual(fn.call_count, 3)
        with mock.patch.object(sources, "fetch_json", side_effect=[client_err]) as fn:
            with self.assertRaises(urllib.error.HTTPError):
                sources.read_json(request, wait=0)
            self.assertEqual(fn.call_count, 1)

        oversized = io.BytesIO(b"x" * (sources.MAX_RESPONSE_BYTES + 1))
        with mock.patch.object(urllib.request, "urlopen", return_value=mock.MagicMock(__enter__=lambda s: oversized)):
            with self.assertRaises(ValueError):
                sources.fetch_json(request)

    def test_github_release_filtering_and_cli_github_only(self):
        releases = [
            {"tag_name": "V5.2.2", "draft": False, "prerelease": False, "assets": [{"name": "Bobine-5.2.2.dmg", "download_count": 99}]},
            {"tag_name": "canary", "draft": False, "prerelease": True, "assets": [{"name": "Bobine-canary.dmg", "download_count": 50}]},
            {"tag_name": "V6.0.0", "draft": True, "prerelease": False, "assets": [{"name": "Bobine-6.0.0.dmg", "download_count": 5}]},
            {"tag_name": "V6.0.0", "draft": False, "prerelease": False, "assets": [{"name": "Bobine-6.0.0.dmg", "download_count": 14}, {"name": "SHA256SUMS", "download_count": 30}]},
        ]
        with mock.patch.object(sources, "read_json", return_value=releases):
            counts = sources.fetch_github_releases("FantasmaGlad/Bobine")
        self.assertEqual(counts, {"Bobine-6.0.0.dmg": 14, "V6.0.0/SHA256SUMS": 30})

        with tempfile.TemporaryDirectory() as tmp:
            ledger = Path(tmp)
            with mock.patch.object(cli, "fetch_github_releases", return_value={}):
                with mock.patch.dict(os.environ, {"BOBINE_REPOSITORY": "FantasmaGlad/Bobine"}, clear=False):
                    self.assertEqual(cli.main([str(ledger), "--github-only"]), 0)
            data = json.loads((ledger / "telechargements.json").read_text(encoding="utf-8"))
            self.assertEqual(data["counted_until"], None)
            self.assertEqual(data["total"], 0)
            self.assertEqual(list((ledger / "jours").glob("*.json")), [])


if __name__ == "__main__":
    unittest.main()
