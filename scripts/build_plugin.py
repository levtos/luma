"""Build the reproducible single-file package consumed by Kaleido (#60)."""

import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).parents[1]


def build(directory: Path) -> Path:
    directory.mkdir(exist_ok=True, parents=True)
    version = json.loads((ROOT / "manifest.json").read_bytes())["version"]
    changes = (ROOT / "CHANGELOG.md").read_text("utf-8").split(f"## {version} (", 1)[1]
    metadata = {
        "name": "Luma",
        "description": "Luma steuert dein Licht. Du wählst Lampen, Farben und Zeiten.",
        "changes": changes.split("\n", 1)[1].split("\n## ", 1)[0].strip(),
        "repository": "Levtos/luma",
    }
    files = (
        [
            ROOT / path
            for path in (
                "manifest.json",
                "pyproject.toml",
                "README.md",
                "LICENSE",
                "ui/view.mjs",
                "assets/logo.png",
            )
        ]
        + sorted(ROOT.glob("src/kaleido_luma/**/*.py"))
        + sorted(ROOT.glob("migrations/*.sql"))
    )
    payload = {path.relative_to(ROOT).as_posix(): path.read_bytes() for path in files}
    payload["kaleido.json"] = json.dumps(metadata, ensure_ascii=False).encode()
    package = directory / "luma.kaleido"
    with zipfile.ZipFile(package, "w") as archive:
        for name, content in payload.items():
            entry = zipfile.ZipInfo(name, (2030, 1, 1, 0, 0, 0))
            # Normalize ZIP creator metadata across Windows and the Linux release job.
            entry.create_system = 3
            archive.writestr(entry, content)
    return package


if __name__ == "__main__":
    print(build(Path(sys.argv[1])))
