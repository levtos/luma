"""Migration test against a real PostgreSQL, the way Kaleido applies it.

Kaleido creates ``kaleido_plugin_<id>``, sets the search path and runs
``migrate``. This test does the same in a throw-away schema of the test database.
"""

import hashlib
import json
import os
import uuid
from collections.abc import AsyncIterator
from pathlib import Path

import asyncpg
import pytest
from kaleido.adapters.postgres import migrate, migrations_from

from kaleido_luma.state import State

DSN = os.environ.get("LUMA_TEST_DATABASE")
MIGRATIONS = migrations_from(Path(__file__).parents[2] / "migrations")
pytestmark = pytest.mark.database


@pytest.fixture
async def connection() -> AsyncIterator[asyncpg.Connection]:
    if not DSN:
        if os.environ.get("CI"):
            pytest.fail("LUMA_TEST_DATABASE is required in CI")
        pytest.skip("LUMA_TEST_DATABASE is not set")
    connection = await asyncpg.connect(DSN)
    schema = f"luma_test_{uuid.uuid4().hex[:12]}"
    await connection.execute(f"CREATE SCHEMA {schema}")
    await connection.execute(f"SET search_path TO {schema}")
    try:
        yield connection
    finally:
        await connection.execute("RESET search_path")
        await connection.execute(f"DROP SCHEMA {schema} CASCADE")
        await connection.close()


async def test_migration_on_an_empty_schema_is_idempotent(
    connection: asyncpg.Connection,
) -> None:
    await migrate(connection, MIGRATIONS)
    await migrate(connection, MIGRATIONS)
    rows = await connection.fetch(
        "SELECT version, checksum FROM schema_migrations ORDER BY version"
    )
    assert [(row["version"], row["checksum"]) for row in rows] == [
        (
            "001_state.sql",
            hashlib.sha256(MIGRATIONS["001_state.sql"].encode()).hexdigest(),
        ),
        (
            "002_sequences.sql",
            hashlib.sha256(MIGRATIONS["002_sequences.sql"].encode()).hexdigest(),
        ),  # LH R34
        (
            "003_evenings.sql",
            hashlib.sha256(MIGRATIONS["003_evenings.sql"].encode()).hexdigest(),
        ),  # LH §5.6 R17
        (
            "004_titles.sql",
            hashlib.sha256(MIGRATIONS["004_titles.sql"].encode()).hexdigest(),
        ),  # LH §9
        (
            "005_thumbnail.sql",
            hashlib.sha256(MIGRATIONS["005_thumbnail.sql"].encode()).hexdigest(),
        ),
    ]


async def test_thumbnail_upgrade_keeps_old_sequences(
    connection: asyncpg.Connection,
) -> None:
    await migrate(
        connection, {k: v for k, v in MIGRATIONS.items() if not k.startswith("005_")}
    )
    await connection.execute(
        "INSERT INTO sequence_index (key,name,interval_ms,fade_ms,total) VALUES ('test','Test',2000,300,1)"
    )
    await connection.execute(
        "INSERT INTO sequence_frames VALUES ('test',0,$1)", bytes(1728)
    )
    await migrate(connection, MIGRATIONS)
    row = await connection.fetchrow(
        "SELECT name,thumbnail,pixels FROM sequence_index JOIN sequence_frames USING(key) WHERE key='test'"
    )
    assert row is not None and tuple(row) == ("Test", None, bytes(1728))


async def test_state_comes_back_unchanged_through_jsonb(
    connection: asyncpg.Connection,
) -> None:
    await migrate(connection, MIGRATIONS)
    document = {**State().to_document(), "nested": {"a": [1, 2, 3], "b": None}}
    for key, value in document.items():
        await connection.execute(
            "INSERT INTO plugin_state VALUES ($1, $2::jsonb)", key, json.dumps(value)
        )
    rows = await connection.fetch("SELECT key, value FROM plugin_state")
    assert {row["key"]: json.loads(row["value"]) for row in rows} == document


async def test_a_changed_migration_is_refused(connection: asyncpg.Connection) -> None:
    await migrate(connection, MIGRATIONS)
    changed = {
        **MIGRATIONS,
        "001_state.sql": MIGRATIONS["001_state.sql"] + "-- changed\n",
    }
    with pytest.raises(ValueError, match="checksum"):
        await migrate(connection, changed)


async def test_clear_only_one_day(connection: asyncpg.Connection) -> None:
    """LH D7 R17. Clear data atomically, retaining other days."""
    await migrate(connection, MIGRATIONS)
    for k in ("2030-01-01", "2030-01-01:0", "2030-01-01:1", "2030-01-02:0"):
        await connection.execute(
            "INSERT INTO evenings VALUES ($1,$2::jsonb)", k, '{"frames":[]}'
        )
    await connection.execute("UPDATE evenings SET value='{}' WHERE key='2030-01-01'")
    assert await connection.fetchval(
        "SELECT array_agg(key ORDER BY key) FROM evenings"
    ) == ["2030-01-01", "2030-01-02:0"]
