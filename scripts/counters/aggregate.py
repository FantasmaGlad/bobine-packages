import datetime

from .policy import (
    CHANNEL_NAMES,
    GITHUB_TYPES,
    REPOSITORIES,
    SAMPLED,
    SCHEMA_VERSION,
    classify_github_asset,
    classify_request,
)

RETENTION_DAYS = 30


def count_groups(groups: list[dict]) -> dict[str, int]:
    counts = dict.fromkeys(CHANNEL_NAMES, 0)
    for group in groups:
        dimensions = group["dimensions"]
        channel = classify_request(
            dimensions["clientRequestPath"],
            dimensions["edgeResponseStatus"],
            dimensions["clientRequestHTTPMethodName"],
        )
        if channel:
            counts[channel] += int(group["count"])
    return counts


def merge_github_counts(existing: dict[str, int], fetched: dict[str, int]) -> dict[str, int]:
    merged = dict(existing)
    for key, value in fetched.items():
        merged[key] = max(int(merged.get(key, 0)), int(value))
    return dict(sorted(merged.items()))


def summarize(daily_records: list[tuple[str, dict[str, int]]], github_counts: dict[str, int]) -> dict:
    channels = dict.fromkeys(CHANNEL_NAMES, 0)
    for _, record in sorted(daily_records, key=lambda item: item[0]):
        for name in CHANNEL_NAMES:
            channels[name] += int(record.get(name, 0))
    by_type = dict.fromkeys(GITHUB_TYPES, 0)
    for asset_name, count in github_counts.items():
        kind = classify_github_asset(asset_name)
        if kind:
            by_type[kind] += int(count)
    repositories = sum(channels[name] for name in REPOSITORIES)
    github_total = sum(by_type.values())
    all_files = sum(int(value) for value in github_counts.values())
    counted_until = max((day for day, _ in daily_records), default=None)
    return {
        "schema_version": SCHEMA_VERSION,
        "sampled": list(SAMPLED),
        "counted_until": counted_until,
        "total": github_total + repositories,
        "raw": all_files + repositories,
        "github": {"total": github_total, **by_type, "all_files": all_files},
        "repositories": repositories,
        "channels": channels,
    }


def compact_number(value: int) -> str:
    for threshold, suffix in ((1_000_000, "M"), (1_000, "k")):
        if value >= threshold:
            return f"{value / threshold:.1f}".rstrip("0").rstrip(".") + suffix
    return str(value)


def badge_payload(label: str, value: int) -> dict:
    return {
        "schemaVersion": 1,
        "label": label,
        "message": compact_number(value),
        "color": "brightgreen",
    }


def pending_days(
    existing_days: set[str],
    today: datetime.date,
    retention: int = RETENTION_DAYS,
) -> list[str]:
    candidates = [
        (today - datetime.timedelta(days=offset)).isoformat()
        for offset in range(retention, 0, -1)
    ]
    return [day for day in candidates if day not in existing_days]
