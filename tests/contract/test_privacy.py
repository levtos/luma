"""Privacy check (design §8.2): no entity IDs, addresses, secrets or images.

Replay fixtures use invented names, round values and dates from 2030 on.
"""

import base64
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[2]
SKIP_DIRS = {
    ".git",
    ".venv",
    "__pycache__",
    ".ruff_cache",
    ".pytest_cache",
    ".mypy_cache",
    "dist",
}
SKIP_FILES = {"uv.lock", "LICENSE"}
IMAGE_SUFFIXES = {
    ".avif", ".bmp", ".gif", ".heic", ".ico", ".jpeg", ".jpg", ".png", ".svg", ".tif", ".tiff", ".webp",
}  # fmt: skip
# The only image in the repository: Luma's own logo, no photo and no title art.
LOGO = "assets/logo.png"
HA_DOMAINS = (
    "alarm_control_panel|automation|binary_sensor|button|calendar|camera|climate|cover|"
    "device_tracker|event|fan|group|humidifier|input_[a-z]+|light|lock|media_player|"
    "number|person|remote|scene|script|select|sensor|siren|sun|switch|text|todo|update|"
    "vacuum|water_heater|weather|zone"
)
ENTITY_ID = re.compile(
    rf"\b(?:{HA_DOMAINS})\.(?!(?:turn_on|turn_off|toggle)\b)[a-z0-9_]+\b"
)
IPV4 = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
MAC = re.compile(r"\b(?:[0-9a-f]{2}[:-]){5}[0-9a-f]{2}\b", re.IGNORECASE)
URL = re.compile(r"https?://[^\s)\"'>\]]+", re.IGNORECASE)
URL_ALLOWED = (
    "https://github.com/Levtos/",
    "https://github.com/levtos/",
    "http://www.apache.org/",
    "https://docs.astral.sh/uv/",
)
SECRET = re.compile(
    r"gh[pousr]_[A-Za-z0-9]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY|eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}"
)  # fmt: skip
# Prisma contract names that look like an entity ID but are not one.
PRISMA_CONTRACTS = {"button.events"}
YEAR = re.compile(r"\b(20\d\d)-\d\d-\d\dT")


def _files() -> list[Path]:
    return [
        path
        for path in sorted(ROOT.rglob("*"))
        if path.is_file()
        and not SKIP_DIRS & set(path.relative_to(ROOT).parts)
        and path.name not in SKIP_FILES
    ]


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def test_the_scan_sees_the_repository() -> None:
    names = {path.name for path in _files()}
    assert {"manifest.json", "pyproject.toml", "001_state.sql"} <= names


def test_no_image_files() -> None:
    found = {
        path.relative_to(ROOT).as_posix()
        for path in _files()
        if path.suffix.lower() in IMAGE_SUFFIXES
    }
    assert found == {LOGO}


@pytest.mark.parametrize(
    ("name", "pattern"),
    [
        ("entity ID", ENTITY_ID),
        ("IPv4 address", IPV4),
        ("MAC address", MAC),
        ("secret", SECRET),
    ],
)
def test_no_private_pattern_in_tracked_files(
    name: str, pattern: re.Pattern[str]
) -> None:
    hits = [
        f"{path.relative_to(ROOT)}: {match.group(0)}"
        for path in _files()
        for match in pattern.finditer(_text(path))
        if match.group(0) not in PRISMA_CONTRACTS
        # The Prisma type in lighting-templates-v1 is also syntactically a
        # light entity. Exempt only the exact manifest/type declaration.
        and not (
            match.group(0) == "light" + ".group"
            and (
                (
                    path == ROOT / "manifest.json"
                    and match.string[: match.start()].endswith('"contract_type": "')
                )
                or (
                    path == ROOT / "src/kaleido_luma/contracts.py"
                    and match.string[: match.start()].endswith(
                        'LIGHT_GROUP_TYPE: Final = "'
                    )
                )
            )
        )
    ]
    assert hits == [], f"{name} found"


def test_only_known_urls() -> None:
    hits = [
        f"{path.relative_to(ROOT)}: {match.group(0)}"
        for path in _files()
        for match in URL.finditer(_text(path))
        if not match.group(0).startswith(URL_ALLOWED)
    ]
    assert hits == []


def test_replay_fixtures_use_dates_from_2030_on() -> None:
    years = [
        int(match.group(1))
        for path in (ROOT / "tests" / "replay").glob("*.json")
        for match in YEAR.finditer(_text(path))
    ]
    assert years and min(years) >= 2030


def test_the_scanner_catches_what_it_should() -> None:
    # Assembled at run time so this file does not trip its own scan.
    sample = " ".join(
        [
            "light" + ".living_room",
            ".".join(["192", "0", "2", "7"]),
            ":".join(["aa"] * 6),
        ]
        + ["ghp" + "_" + "a" * 24]
    )
    for pattern in (ENTITY_ID, IPV4, MAC, SECRET):
        assert pattern.search(sample)
    assert not ENTITY_ID.search("light.turn_on switch.turn_off lamp_01")


def test_the_view_shows_exactly_the_logo() -> None:
    view = (ROOT / "ui" / "view.mjs").read_text(encoding="utf-8")
    images = re.findall(r"data:image/[^\"']+", view)
    logo = base64.b64encode((ROOT / LOGO).read_bytes()).decode()
    assert images == [f"data:image/png;base64,{logo}"]
