"""Shipped migrations are immutable: Kaleido refuses a changed checksum."""

import hashlib
from pathlib import Path

from kaleido.adapters.postgres import migrations_from

MIGRATIONS = Path(__file__).parents[2] / "migrations"
# Add one line per new migration. Never change an existing one.
CHECKSUMS = {
    "002_sequences.sql": "8745b161056b7abea83c499ca62adfcdd733cb17f5fd991fcbc0cbce62020236",
    "001_state.sql": "403a344dfbf30cebb09298cd619a86ce82594658403322ce793652c487c27f3c",
}


def test_every_migration_is_pinned_and_unchanged() -> None:
    found = {
        name: hashlib.sha256(sql.encode()).hexdigest()
        for name, sql in migrations_from(MIGRATIONS).items()
    }
    assert found == CHECKSUMS
