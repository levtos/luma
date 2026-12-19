"""Write ``docs/qualitaetsmatrix.md`` from the matrix data, or check that it is current.

uv run python scripts/render_quality_matrix.py          # write
uv run python scripts/render_quality_matrix.py --check  # exit 1 when outdated
"""

import sys
from pathlib import Path

from kaleido_luma.quality import render_markdown

TARGET = Path(__file__).parents[1] / "docs" / "qualitaetsmatrix.md"


def main(argv: list[str]) -> int:
    document = render_markdown()
    if "--check" in argv:
        current = TARGET.read_text(encoding="utf-8") if TARGET.exists() else ""
        return 0 if current.replace("\r\n", "\n") == document else 1
    TARGET.write_text(document, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
