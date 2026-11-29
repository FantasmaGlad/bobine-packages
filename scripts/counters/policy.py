import re

HOST = "packages.bobine.fit"
SCHEMA_VERSION = 1
MIN_VERSION = (6, 0, 0)
SAMPLED = ("total", "raw", "repositories", "channels")
REPOSITORIES = ("apt", "dnf", "pacman")
CHANNEL_NAMES = ("apt", "dnf", "pacman", "site", "homebrew", "script")
GITHUB_TYPES = ("installer", "package", "android")

SEMVER_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")
TAG_RE = re.compile(r"^V(\d+\.\d+\.\d+)$")
PROGRAM_PATTERN = (
    r"(?:Bobine-Setup-\d+\.\d+\.\d+(?:-arm64)?\.exe"
    r"|Bobine-\d+\.\d+\.\d+\.dmg"
    r"|Bobine(?:-TV)?-\d+\.\d+\.\d+\.apk"
    r"|bobine_\d+\.\d+\.\d+_(?:amd64|arm64)\.deb"
    r"|bobine-\d+\.\d+\.\d+-1\.(?:x86_64|aarch64)\.rpm"
    r"|bobine-\d+\.\d+\.\d+-1-(?:x86_64|aarch64)\.pkg\.tar\.zst)"
)

CHANNEL_RULES = {
    "apt": (200, re.compile(r"^/debian/pool/main/b/bobine/bobine_(\d+\.\d+\.\d+)_(?:amd64|arm64)\.deb$")),
    "dnf": (200, re.compile(r"^/fedora/stable/(?:x86_64|aarch64)/bobine-(\d+\.\d+\.\d+)-1\.(?:x86_64|aarch64)\.rpm$")),
    "pacman": (200, re.compile(r"^/arch/stable/(?:x86_64|aarch64)/bobine-(\d+\.\d+\.\d+)-1-(?:x86_64|aarch64)\.pkg\.tar\.zst$")),
    "site": (302, re.compile(rf"^/dl/site/V(\d+\.\d+\.\d+)/({PROGRAM_PATTERN})$")),
    "homebrew": (302, re.compile(r"^/dl/homebrew/V(\d+\.\d+\.\d+)/(Bobine-\1\.dmg)$")),
    "script": (302, re.compile(rf"^/dl/script/V(\d+\.\d+\.\d+)/({PROGRAM_PATTERN})$")),
}

GITHUB_ASSET_RULES = {
    "installer": re.compile(r"^(?:Bobine-Setup-(\d+\.\d+\.\d+)(?:-arm64)?\.exe|Bobine-(\d+\.\d+\.\d+)\.dmg)$"),
    "package": re.compile(
        r"^(?:bobine_(\d+\.\d+\.\d+)_(?:amd64|arm64)\.deb"
        r"|bobine-(\d+\.\d+\.\d+)-1\.(?:x86_64|aarch64)\.rpm"
        r"|bobine-(\d+\.\d+\.\d+)-1-(?:x86_64|aarch64)\.pkg\.tar\.zst)$"
    ),
    "android": re.compile(r"^Bobine(?:-TV)?-(\d+\.\d+\.\d+)\.apk$"),
}


def parse_semver(raw: str) -> tuple[int, int, int] | None:
    match = SEMVER_RE.fullmatch(raw)
    if not match:
        return None
    return (int(match.group(1)), int(match.group(2)), int(match.group(3)))


def is_counted_version(raw: str) -> bool:
    parsed = parse_semver(raw)
    return parsed is not None and parsed >= MIN_VERSION


def is_counted_tag(tag: str) -> bool:
    match = TAG_RE.fullmatch(tag)
    return bool(match and is_counted_version(match.group(1)))


def classify_request(path: str, status: int) -> str | None:
    for name, (expected_status, pattern) in CHANNEL_RULES.items():
        if status != expected_status:
            continue
        match = pattern.fullmatch(path)
        if not match or not is_counted_version(match.group(1)):
            continue
        if match.lastindex and match.lastindex >= 2 and match.group(1) not in match.group(2):
            continue
        return name
    return None


def classify_github_asset(name: str) -> str | None:
    for kind, pattern in GITHUB_ASSET_RULES.items():
        match = pattern.fullmatch(name)
        if not match:
            continue
        version = next((group for group in match.groups() if group is not None), "")
        if is_counted_version(version):
            return kind
    return None


def github_asset_key(tag: str, name: str) -> str:
    return name if classify_github_asset(name) else f"{tag}/{name}"
