"""Take the own brightness values of benni_light_policy into Luma's settings.

Run it on your own machine with a JSON file that holds the old settings (for
example the diagnostics download of the integration). It reads only the
brightness profile, lays it over the old defaults, prints a fragment for Luma's settings and says for every old
value where it went. Nothing is sent anywhere.

    python scripts/import_light_policy.py alte-einstellungen.json
"""

import json
import sys
from pathlib import Path
from typing import Any

# Old phase names (0 to 255) to Luma's detail phases (percent).
PHASES = {
    "early_morning": "early_morning",
    "late_morning": "late_morning",
    "forenoon": "forenoon",
    "midday": "midday",
    "afternoon": "afternoon",
    "late_afternoon": "late_afternoon",
    "early_evening": "early_evening",
    "evening": "evening",
    "late_evening": "late_evening",
    "early_night": "early_night",
    "late_night": "night",
}
# What the old integration used where nothing of one's own was saved (v0.3.13).
OLD_DEFAULTS = {
    "early_morning": 255,
    "late_morning": 255,
    "forenoon": 255,
    "midday": 255,
    "afternoon": 255,
    "late_afternoon": 220,
    "early_evening": 220,
    "evening": 220,
    "late_evening": 200,
    "early_night": 150,
    "late_night": 100,
    "work_home": 220,
    "private_time": 80,
}
MODES = {"work_home": "homeoffice_percent", "private_time": "private_time_percent"}
ELSEWHERE = {"waking": "steht in Luma unter „Wecken“ (Helligkeit am Ende)"}


def find_profile(document: Any) -> dict[str, Any] | None:
    if isinstance(document, dict):
        found = document.get("brightness_profile")
        if isinstance(found, dict):
            return found
        children: list[Any] = list(document.values())
    elif isinstance(document, list):
        children = document
    else:
        return None
    return next((hit for child in children if (hit := find_profile(child))), None)


def percent(value: int | float) -> int:
    return min(100, max(1, round(value * 100 / 255)))


def convert(profile: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    """The fragment for Luma and one line of proof for every old value."""
    details: dict[str, int] = {}
    modes: dict[str, int] = {}
    proof: list[str] = []
    for name, value in sorted(profile.items()):
        if isinstance(value, bool) or not isinstance(value, int | float):
            proof.append(f"{name}: nicht übernommen, keine Zahl")
        elif name in PHASES:
            details[PHASES[name]] = percent(value)
            proof.append(
                f"{name}: {value} → brightness.details.{PHASES[name]} = "
                f"{percent(value)} %"
            )
        elif name in MODES:
            modes[MODES[name]] = percent(value)
            proof.append(f"{name}: {value} → modes.{MODES[name]} = {percent(value)} %")
        else:
            reason = ELSEWHERE.get(name, "kein Feld in Luma")
            proof.append(f"{name}: {value} nicht übernommen, {reason}")
    fragment: dict[str, Any] = {}
    if details:
        fragment["brightness"] = {"details": details}
    if modes:
        fragment["modes"] = modes
    return fragment, proof


def main(path: str) -> int:
    profile = find_profile(json.loads(Path(path).read_text(encoding="utf-8")))
    if profile is None:
        print("Kein eigenes Helligkeitsprofil gefunden: es gelten die alten Vorgaben.")
    fragment, proof = convert(OLD_DEFAULTS | (profile or {}))
    print("\n".join(proof))
    print()
    print(json.dumps(fragment, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
