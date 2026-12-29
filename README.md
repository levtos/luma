# Luma

Licht-Plugin für [Kaleido](https://github.com/levtos/kaleido): ein gemeinsames Plugin für Lichtregeln und Lichtgestaltung, Nachfolger von `benni_light_policy` (Funkel) und `benni_scene_presets` (Pinsel).

- Lastenheft: [`docs/lastenheft-luma.md`](docs/lastenheft-luma.md)
- Umsetzungsplan: [`docs/umsetzungsplan-luma.md`](docs/umsetzungsplan-luma.md)

Luma liest Wahrheiten nur aus [Prisma](https://github.com/levtos/prisma) und sendet über den Kaleido-Sendeweg. Ab beta.7 benötigt Luma Kaleido beta.14 mit SDK 0.7.0. Die neuen [Bedienanschlüsse](docs/bedienanschluesse.md) sind für die spätere Oberfläche dokumentiert. Vor dem Test liest du [Umstieg und Rückweg](docs/umstieg.md). Entwurf: [`docs/design-luma.md`](docs/design-luma.md), Qualitätsmatrix: [`docs/qualitaetsmatrix.md`](docs/qualitaetsmatrix.md) (erzeugt mit `uv run python scripts/render_quality_matrix.py`).

Solange „Einrichtung abgeschlossen“ aus ist, ist Luma aktiv, wünscht aber nichts (auch keine Test-Aktionen).

Entwickeln: Python 3.14 und [uv](https://docs.astral.sh/uv/). `uv sync`, dann `uv run ruff check`, `uv run ruff format --check`, `uv run mypy src tests` und `uv run pytest`. Der Datenbanktest braucht `LUMA_TEST_DATABASE` (isolierte PostgreSQL-Datenbank) und wird sonst übersprungen, in der CI nicht. Der Durchlauf mit echtem Kaleido-Host (`tests/e2e`) braucht `KALEIDO_SOURCE` (Kaleido-Quellstand derselben Version wie in `pyproject.toml`).
