"""Build a single, self-contained view for Kaleido's module loader."""

import base64
import json
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UI = ROOT / "ui"
SRC = UI / "src"


def build() -> None:
    generator = runpy.run_path(str(ROOT / "scripts/build_images.py"))
    aliases = dict(
        zip(
            ("fruehling", "sommer", "herbst"),
            ("spring", "summer", "autumn"),
            strict=True,
        )
    )
    frames = {
        aliases.get(key, key): [
            base64.b64encode(generator["season_frame"](colors, i, 32, 18)).decode()
            for i in range(5)
        ]
        for key, colors in generator["SEASONS"].items()
    }
    frames["sunrise"] = [
        base64.b64encode(generator["sunrise_frame"](i, 32, 18)).decode()
        for i in range(generator["SUNRISE_FRAMES"])
    ]
    schema = json.loads((ROOT / "manifest.json").read_bytes())["config_schema"]
    occasions = schema["properties"]["light_sources"]["default"]["occasions"]
    names = {item["source"]: item["name"] for item in occasions}
    if not names.keys() <= frames.keys():
        raise ValueError("Anlass ohne Bildfolge")
    parts = [
        "const supplied = " + json.dumps(frames) + ";",
        "const occasionNames = " + json.dumps(names) + ";",
        "// Generated with scripts/build_view.py. Edit ui/src instead.",
        'const LOGO = "data:image/png;base64,'
        + base64.b64encode((ROOT / "assets/logo.png").read_bytes()).decode()
        + '";',
        "const CSS = " + json.dumps((SRC / "layout.css").read_text("utf-8")) + ";",
    ]
    for file in [UI / "import.mjs", *sorted(SRC.glob("*.mjs"))]:
        parts.extend(["// " + file.stem, file.read_text("utf-8").rstrip()])
    data = ("\n".join(parts) + "\n").encode()
    if len(data) > 1024 * 1024:
        raise ValueError("Ansicht zu groß")
    (UI / "view.mjs").write_bytes(data)


if __name__ == "__main__":
    build()
