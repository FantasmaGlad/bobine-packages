import argparse
import datetime
import json
import os
from pathlib import Path

from .aggregate import badge_payload, count_groups, merge_github_counts, pending_days, summarize
from .sources import fetch_cloudflare_day, fetch_github_releases


def write_json(path: Path, payload: dict, indent: int | None = 2) -> None:
    text = json.dumps(payload, indent=indent) if indent is not None else json.dumps(payload)
    path.write_text(f"{text}\n", encoding="utf-8")


def load_daily_records(days_dir: Path) -> list[tuple[str, dict[str, int]]]:
    records: list[tuple[str, dict[str, int]]] = []
    for path in sorted(days_dir.glob("*.json")):
        records.append((path.stem, json.loads(path.read_text(encoding="utf-8"))))
    return records


def update_cloudflare_days(days_dir: Path, days: list[str], zone_id: str, token: str) -> None:
    for day in days:
        datetime.date.fromisoformat(day)
        counts = count_groups(fetch_cloudflare_day(zone_id, token, day))
        write_json(days_dir / f"{day}.json", counts, indent=2)
        print(day, counts)


def write_outputs(ledger_dir: Path, summary: dict) -> None:
    write_json(ledger_dir / "telechargements.json", summary, indent=2)
    channels = summary["channels"]
    badges = {
        "raw": ("Downloads", summary["raw"]),
        "total": ("Downloads", summary["total"]),
        "releases": ("Downloads", summary["github"]["all_files"]),
        "homebrew": ("Homebrew downloads", channels["homebrew"]),
        "packages": ("Package downloads", summary["repositories"] + channels["script"]),
    }
    for name, (label, value) in badges.items():
        write_json(ledger_dir / f"{name}.json", badge_payload(label, value), indent=None)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="count-downloads")
    parser.add_argument("ledger", type=Path)
    parser.add_argument("days", nargs="*")
    return parser.parse_args(argv)


def required_env(name: str) -> str:
    value = os.environ.get(name, "")
    if not value:
        raise SystemExit(f"{name} is not set: the package and site downloads cannot be counted")
    return value


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    zone_id = required_env("CLOUDFLARE_ZONE_ID")
    token = required_env("CLOUDFLARE_ANALYTICS_TOKEN")
    days_dir = args.ledger / "jours"
    days_dir.mkdir(parents=True, exist_ok=True)
    existing_days = {path.stem for path in days_dir.glob("*.json")}
    today = datetime.datetime.now(datetime.timezone.utc).date()
    update_cloudflare_days(days_dir, args.days or pending_days(existing_days, today), zone_id, token)
    github_path = args.ledger / "github.json"
    existing_github = json.loads(github_path.read_text(encoding="utf-8")) if github_path.exists() else {}
    fetched = fetch_github_releases(os.environ["BOBINE_REPOSITORY"], os.environ.get("GITHUB_TOKEN"))
    merged_github = merge_github_counts(existing_github, fetched)
    write_json(github_path, merged_github, indent=2)
    summary = summarize(load_daily_records(days_dir), merged_github)
    write_outputs(args.ledger, summary)
    print(json.dumps(summary))
    return 0
