"""Shipped migrations are immutable: Kaleido refuses a changed checksum."""

import hashlib
from pathlib import Path

from kaleido.adapters.postgres import migrations_from

MIGRATIONS = Path(__file__).parents[2] / "migrations"
# Add one line per new migration. Never change an existing one.
CHECKSUMS = {
    "005_thumbnail.sql": "617a0ce30b3c92fef923876e57460608728757392e1b80098c71347d8c8d1108",
    "004_titles.sql": "b4a607a34176e83e5aeb98ea7da2df54d7be5bac310b11ed0fd247ea328bfc27",  # LH §9
    "003_evenings.sql": "7a373fca11dc3840d9c012d607aa4c7e4af9ccbcbf43e564345a7d631a4d2f4f",  # LH §5.6 R17
    "002_sequences.sql": "8745b161056b7abea83c499ca62adfcdd733cb17f5fd991fcbc0cbce62020236",
    "001_state.sql": "403a344dfbf30cebb09298cd619a86ce82594658403322ce793652c487c27f3c",
}


def test_every_migration_is_pinned_and_unchanged() -> None:
    found = {
        name: hashlib.sha256(sql.encode()).hexdigest()
        for name, sql in migrations_from(MIGRATIONS).items()
    }
    assert found == CHECKSUMS
