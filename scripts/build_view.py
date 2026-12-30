"""Build a single, self-contained view for Kaleido's module loader."""

import base64
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UI = ROOT / "ui"
SRC = UI / "src"


def build() -> None:
    parts = [
        "// Generated with scripts/build_view.py. Edit ui/src instead.",
        'const LOGO = "data:image/png;base64,'
        + base64.b64encode((ROOT / "assets/logo.png").read_bytes()).decode()
        + '";',
        "const CSS = " + json.dumps((SRC / "layout.css").read_text("utf-8")) + ";",
    ]
    for file in [UI / "import.mjs", *sorted(SRC.glob("*.mjs"))]:
        parts.extend(["// " + file.name, file.read_text("utf-8").rstrip()])
    data = ("\n".join(parts) + "\n").encode()
    if len(data) > 1024 * 1024:
        raise ValueError("Ansicht zu groß")
    (UI / "view.mjs").write_bytes(data)


if __name__ == "__main__":
    build()
