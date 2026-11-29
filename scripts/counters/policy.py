import re

HOST = "packages.bobine.fit"
SCHEMA_VERSION = 1
SAMPLED = ("total", "raw", "repositories", "channels")
REPOSITORIES = ("apt", "dnf", "pacman")
CHANNEL_NAMES = ("apt", "dnf", "pacman", "site", "homebrew", "script")
GITHUB_TYPES = ("installer", "package", "android")
COUNTED_METHOD = "GET"

STABLE_TAG_RE = re.compile(r"^V\d+\.\d+\.\d+$")
PROGRAM_PATTERN = (
    r"(?:Bobine-Setup-[^/]+\.exe"
    r"|Bobine-[^/]+\.dmg"
    r"|Bobine(?:-TV)?-[^/]+\.apk"
    r"|bobine_[^/]+\.deb"
    r"|bobine-[^/]+\.(?:rpm|pkg\.tar\.zst))"
)

CHANNEL_RULES = {
    "apt": (200, re.compile(r"^/debian/pool/main/b/bobine/bobine_[^/]+\.deb$")),
    "dnf": (200, re.compile(r"^/fedora/(?:stable|beta|canary)/(?:x86_64|aarch64)/bobine-[^/]+\.rpm$")),
    "pacman": (
        200,
        re.compile(r"^/arch/(?:stable|beta|canary)/(?:x86_64|aarch64)/bobine-[^/]+\.pkg\.tar\.zst$"),
    ),
    "site": (302, re.compile(rf"^/dl/site/[^/]+/{PROGRAM_PATTERN}$")),
    "homebrew": (302, re.compile(r"^/dl/homebrew/V[^/]+/Bobine-[^/]+\.dmg$")),
    "script": (302, re.compile(rf"^/dl/script/[^/]+/{PROGRAM_PATTERN}$")),
}

GITHUB_ASSET_RULES = {
    "installer": re.compile(r"^(?:Bobine-Setup-[^/]+\.exe|Bobine-[^/]+\.dmg)$"),
    "package": re.compile(r"^(?:bobine_[^/]+\.deb|bobine-[^/]+\.(?:rpm|pkg\.tar\.zst))$"),
    "android": re.compile(r"^Bobine(?:-TV)?-[^/]+\.apk$"),
}


def classify_request(path: str, status: int, method: str) -> str | None:
    if method != COUNTED_METHOD:
        return None
    for name, (expected_status, pattern) in CHANNEL_RULES.items():
        if status == expected_status and pattern.fullmatch(path):
            return name
    return None


def classify_github_asset(name: str) -> str | None:
    base = name.rsplit("/", 1)[-1]
    for kind, pattern in GITHUB_ASSET_RULES.items():
        if pattern.fullmatch(base):
            return kind
    return None


def github_asset_key(tag: str, name: str) -> str:
    if STABLE_TAG_RE.fullmatch(tag) and classify_github_asset(name):
        return name
    return f"{tag}/{name}"
