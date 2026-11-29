import json
import sys
import time
import urllib.error
import urllib.request

from .policy import HOST, github_asset_key, is_counted_tag

GRAPHQL_URL = "https://api.cloudflare.com/client/v4/graphql"
RELEASES_URL = "https://api.github.com/repos/{repo}/releases?per_page=100&page={page}"
GROUP_LIMIT = 10000
ATTEMPTS = 3
RETRY_WAIT = 20
TIMEOUT_SECONDS = 60
MAX_RESPONSE_BYTES = 10 * 1024 * 1024
MAX_PAGES = 100

CLOUDFLARE_QUERY = (
    "query($zone: String!, $day: Date!) { viewer { zones(filter: {zoneTag: $zone}) { "
    f'httpRequestsAdaptiveGroups(limit: {GROUP_LIMIT}, filter: {{date: $day, clientRequestHTTPHost: "{HOST}"}}) '
    "{ count dimensions { clientRequestPath edgeResponseStatus } } } } }"
)


def fetch_json(request: urllib.request.Request):
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        payload = response.read(MAX_RESPONSE_BYTES + 1)
    if len(payload) > MAX_RESPONSE_BYTES:
        raise ValueError(f"response exceeded {MAX_RESPONSE_BYTES} bytes: {request.full_url}")
    return json.loads(payload.decode("utf-8"))


def read_json(request: urllib.request.Request, wait: float = RETRY_WAIT):
    for attempt in range(1, ATTEMPTS):
        try:
            return fetch_json(request)
        except urllib.error.HTTPError as error:
            if error.code < 500:
                raise
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            pass
        print(f"retry {attempt}/{ATTEMPTS - 1}: {request.full_url}", file=sys.stderr)
        time.sleep(wait)
    return fetch_json(request)


def fetch_cloudflare_day(zone_id: str, token: str, day: str) -> list[dict]:
    body = json.dumps({"query": CLOUDFLARE_QUERY, "variables": {"zone": zone_id, "day": day}}).encode("utf-8")
    request = urllib.request.Request(
        GRAPHQL_URL,
        data=body,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    data = read_json(request)
    if data.get("errors"):
        raise RuntimeError(f"Cloudflare error on {day}: {data['errors']}")
    zones = data["data"]["viewer"]["zones"]
    if not zones:
        raise RuntimeError(f"Cloudflare zone not found for {day}")
    groups = zones[0]["httpRequestsAdaptiveGroups"]
    if len(groups) >= GROUP_LIMIT:
        raise RuntimeError(f"Cloudflare groups truncated on {day} at limit {GROUP_LIMIT}")
    return groups


def fetch_github_releases(repo: str, token: str | None = None) -> dict[str, int]:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "bobine-packages"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    files: dict[str, int] = {}
    for page in range(1, MAX_PAGES + 1):
        request = urllib.request.Request(RELEASES_URL.format(repo=repo, page=page), headers=headers)
        releases = read_json(request)
        for release in releases:
            if release.get("draft") or release.get("prerelease"):
                continue
            tag = release.get("tag_name", "")
            if not is_counted_tag(tag):
                continue
            for asset in release.get("assets", []):
                files[github_asset_key(tag, asset["name"])] = int(asset["download_count"])
        if len(releases) < 100:
            break
    return files
