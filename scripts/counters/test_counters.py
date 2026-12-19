import datetime
import io
import json
import os
import tempfile
import urllib.error
import urllib.request
from pathlib import Path
from unittest import TestCase, main, mock

from counters import aggregate, cli, policy, sources


CLI_ENVIRONMENT = {
    "BOBINE_REPOSITORY": "FantasmaGlad/Bobine",
    "CLOUDFLARE_ANALYTICS_TOKEN": "token",
    "CLOUDFLARE_ZONE_ID": "zone",
}


def cf_group(path: str, status: int, count: int, method: str = "GET") -> dict:
    return {
        "count": count,
        "dimensions": {"clientRequestPath": path, "edgeResponseStatus": status, "clientRequestHTTPMethodName": method},
    }


class PolicyTests(TestCase):
    def test_signed_and_redirected_channels(self):
        cases = [
            ("/debian/pool/main/b/bobine/bobine_5.2.2_amd64.deb", 200, "apt"),
            ("/debian/pool/main/b/bobine/bobine_6.0.0_arm64.deb", 200, "apt"),
            ("/debian/pool/main/b/bobine/bobine_6.0.0~0.canary.1170_amd64.deb", 200, "apt"),
            ("/debian/pool/main/o/other/other_0.1.0_amd64.deb", 200, None),
            ("/debian/pool/main/b/bobine/bobine_6.0.0_amd64.deb", 304, None),
            ("/debian/dists/stable/InRelease", 200, None),
            ("/fedora/stable/x86_64/bobine-5.2.2-1.x86_64.rpm", 200, "dnf"),
            ("/fedora/canary/aarch64/bobine-canary.aarch64.rpm", 200, "dnf"),
            ("/fedora/stable/x86_64/repodata/repomd.xml", 200, None),
            ("/arch/stable/x86_64/bobine-5.2.2-1-x86_64.pkg.tar.zst", 200, "pacman"),
            ("/arch/beta/aarch64/bobine-beta-aarch64.pkg.tar.zst", 200, "pacman"),
            ("/arch/stable/x86_64/bobine-6.0.0-1-x86_64.pkg.tar.zst.sig", 200, None),
            ("/arch/stable/x86_64/bobine.db", 200, None),
            ("/dl/site/V5.2.2/Bobine-Setup-5.2.2.exe", 302, "site"),
            ("/dl/site/V6.0.0/Bobine-Setup-6.0.0-arm64.exe", 302, "site"),
            ("/dl/site/V6.0.0/Bobine-TV-6.0.0.apk", 302, "site"),
            ("/dl/site/V6.0.0/bobine_6.0.0_amd64.deb", 302, "site"),
            ("/dl/site/V6.0.0/SHA256SUMS", 302, None),
            ("/dl/homebrew/V5.2.2/Bobine-5.2.2.dmg", 302, "homebrew"),
            ("/dl/homebrew/V6.0.0/Bobine-6.0.0.dmg", 404, None),
            ("/dl/script/V6.0.0/Bobine-Setup-6.0.0.exe", 302, "script"),
        ]
        for path, status, expected in cases:
            with self.subTest(path=path, status=status):
                self.assertEqual(policy.classify_request(path, status, "GET"), expected)

    def test_only_a_get_is_a_download(self):
        path = "/debian/pool/main/b/bobine/bobine_5.2.2_amd64.deb"
        for method in ("HEAD", "OPTIONS", "POST"):
            with self.subTest(method=method):
                self.assertIsNone(policy.classify_request(path, 200, method))
        self.assertIsNone(policy.classify_request("/dl/site/V6.0.0/Bobine-6.0.0.dmg", 302, "HEAD"))

    def test_github_assets_and_keys(self):
        asset_cases = [
            ("Bobine-Setup-5.2.2.exe", "installer"),
            ("Bobine-Setup-6.0.0-arm64.exe", "installer"),
            ("Bobine-5.2.2.dmg", "installer"),
            ("canary/Bobine-canary.dmg", "installer"),
            ("bobine_5.2.2_amd64.deb", "package"),
            ("bobine-6.0.0-1.x86_64.rpm", "package"),
            ("bobine-6.0.0-1-aarch64.pkg.tar.zst", "package"),
            ("Bobine-6.0.0.apk", "android"),
            ("Bobine-TV-5.2.2.apk", "android"),
            ("bobine-6.0.0-1-x86_64.pkg.tar.zst.sig", None),
            ("V5.2.2/SHA256SUMS", None),
            ("SHA256SUMS.asc", None),
            ("FantasmaGlad.Bobine.yaml", None),
            ("install.ps1", None),
        ]
        for name, expected in asset_cases:
            with self.subTest(name=name):
                self.assertEqual(policy.classify_github_asset(name), expected)
        self.assertEqual(policy.github_asset_key("V5.2.2", "Bobine-5.2.2.dmg"), "Bobine-5.2.2.dmg")
        self.assertEqual(policy.github_asset_key("canary", "Bobine-canary.dmg"), "canary/Bobine-canary.dmg")
        self.assertEqual(policy.github_asset_key("V5.2.2", "SHA256SUMS"), "V5.2.2/SHA256SUMS")


class AggregateTests(TestCase):
    def test_summary_avoids_double_counting_and_preserves_deleted_releases(self):
        groups = [
            cf_group("/debian/pool/main/b/bobine/bobine_5.2.2_amd64.deb", 200, 12),
            cf_group("/fedora/stable/x86_64/bobine-5.2.2-1.x86_64.rpm", 200, 5),
            cf_group("/arch/stable/x86_64/bobine-5.2.2-1-x86_64.pkg.tar.zst", 200, 3),
            cf_group("/dl/site/V5.2.2/Bobine-Setup-5.2.2.exe", 302, 7),
            cf_group("/dl/homebrew/V5.2.2/Bobine-5.2.2.dmg", 302, 4),
            cf_group("/index.html", 200, 99),
            cf_group("/debian/pool/main/b/bobine/bobine_5.2.2_amd64.deb", 200, 6, "HEAD"),
        ]
        day_counts = aggregate.count_groups(groups)
        merged = aggregate.merge_github_counts(
            {"Bobine-5.1.0.dmg": 40, "Bobine-Setup-5.2.2.exe": 10},
            {"Bobine-Setup-5.2.2.exe": 25, "V5.2.2/SHA256SUMS": 60, "canary/Bobine-canary.dmg": 5},
        )
        summary = aggregate.summarize([("2026-11-28", day_counts)], merged)
        self.assertEqual(summary["schema_version"], 1)
        self.assertEqual(summary["counted_until"], "2026-11-28")
        self.assertEqual(summary["github"]["total"], 70)
        self.assertEqual(summary["github"]["all_files"], 130)
        self.assertEqual(summary["repositories"], 20)
        self.assertEqual(summary["total"], 90)
        self.assertEqual(summary["raw"], 150)

    def test_pending_days_and_compact_formatting(self):
        days = aggregate.pending_days({"2026-11-27"}, datetime.date(2026, 11, 29))
        self.assertEqual((days[0], days[-1]), ("2026-10-30", "2026-11-28"))
        self.assertEqual(len(days), 29)
        for value, expected in ((0, "0"), (7, "7"), (1000, "1k"), (1799, "1.8k"), (2_500_000, "2.5M")):
            self.assertEqual(aggregate.compact_number(value), expected)


class SourceAndCliTests(TestCase):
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

    def test_cloudflare_day_asks_for_the_request_method(self):
        groups = [cf_group("/debian/pool/main/b/bobine/bobine_5.2.2_amd64.deb", 200, 6, "HEAD")]
        response = {"data": {"viewer": {"zones": [{"httpRequestsAdaptiveGroups": groups}]}}}
        with mock.patch.object(sources, "read_json", return_value=response) as read:
            self.assertEqual(sources.fetch_cloudflare_day("zone", "token", "2026-11-28"), groups)
        query = json.loads(read.call_args.args[0].data)["query"]
        self.assertIn("clientRequestHTTPMethodName", query)
        self.assertEqual(aggregate.count_groups(groups)["apt"], 0)

    def test_github_release_counts_all_published_releases_and_writes_raw_badge(self):
        releases = [
            {"tag_name": "V5.2.2", "draft": False, "prerelease": False, "assets": [{"name": "Bobine-5.2.2.dmg", "download_count": 9}, {"name": "SHA256SUMS", "download_count": 46}]},
            {"tag_name": "canary", "draft": False, "prerelease": True, "assets": [{"name": "Bobine-canary.dmg", "download_count": 5}]},
            {"tag_name": "V6.0.0", "draft": True, "prerelease": False, "assets": [{"name": "Bobine-6.0.0.dmg", "download_count": 99}]},
        ]
        with mock.patch.object(sources, "read_json", return_value=releases):
            counts = sources.fetch_github_releases("FantasmaGlad/Bobine")
        self.assertEqual(counts, {"Bobine-5.2.2.dmg": 9, "V5.2.2/SHA256SUMS": 46, "canary/Bobine-canary.dmg": 5})

        with tempfile.TemporaryDirectory() as tmp:
            ledger = Path(tmp)
            with mock.patch.object(cli, "fetch_github_releases", return_value=counts):
                with mock.patch.object(cli, "fetch_cloudflare_day", return_value=[]):
                    with mock.patch.dict(os.environ, CLI_ENVIRONMENT, clear=False):
                        self.assertEqual(cli.main([str(ledger), "2026-11-28"]), 0)
            data = json.loads((ledger / "telechargements.json").read_text(encoding="utf-8"))
            self.assertEqual(data["raw"], 60)
            self.assertEqual(data["total"], 14)
            self.assertEqual(json.loads((ledger / "raw.json").read_text(encoding="utf-8"))["message"], "60")

    def test_a_missing_cloudflare_setting_stops_the_count(self):
        for name in ("CLOUDFLARE_ANALYTICS_TOKEN", "CLOUDFLARE_ZONE_ID"):
            with tempfile.TemporaryDirectory() as tmp:
                ledger = Path(tmp)
                environment = {**CLI_ENVIRONMENT, name: ""}
                with mock.patch.object(cli, "fetch_github_releases") as github:
                    with mock.patch.object(cli, "fetch_cloudflare_day") as cloudflare:
                        with mock.patch.dict(os.environ, environment, clear=False):
                            with self.assertRaises(SystemExit) as stopped:
                                cli.main([str(ledger)])
                self.assertIn(name, str(stopped.exception.code))
                github.assert_not_called()
                cloudflare.assert_not_called()
                self.assertEqual(list(ledger.iterdir()), [])


if __name__ == "__main__":
    main()
