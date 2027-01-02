"""One run-through with the real Kaleido host before every Luma beta (#34).

Kaleido installs Luma from the shipped files, spawns its worker, talks to a
simulated Prisma and Home Assistant over loopback, and is operated through its
own HTTP API. The contract shapes come from Kaleido's tests.

Needs a Kaleido source tree of the pinned version in ``KALEIDO_SOURCE``. With
``LUMA_TEST_DATABASE`` the host uses PostgreSQL, as in CI; without it a memory
store stands in locally. All names here are invented.
"""

import asyncio
import copy
import json
import os
import shutil
import socket
import sys
import uuid
from base64 import b64encode
from collections.abc import AsyncIterator, Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit, urlunsplit

import aiohttp
import pytest
from aiohttp import web
from pydantic import SecretStr
from yarl import URL

KALEIDO = os.environ.get("KALEIDO_SOURCE")
if not KALEIDO:
    if os.environ.get("CI"):
        raise RuntimeError("KALEIDO_SOURCE is required in CI")
    pytest.skip("KALEIDO_SOURCE is not set", allow_module_level=True)
sys.path.insert(0, str(Path(KALEIDO) / "tests"))

from kaleido.host import __main__ as host  # noqa: E402
from kaleido.host.options import (  # noqa: E402
    ColorOption,
    Options,
    OwnerOption,
    PluginOption,
)
from kaleido_sdk.testing import published  # noqa: E402
from lamps import Store, lamp  # type: ignore[import-not-found]  # noqa: E402
from test_e0 import FakePrisma  # type: ignore[import-not-found]  # noqa: E402
from test_prisma_events import Peer  # type: ignore[import-not-found]  # noqa: E402
from test_prisma_lamps import Registry  # type: ignore[import-not-found]  # noqa: E402

ROOT = Path(__file__).parents[2]
SHIPPED = ("manifest.json", "pyproject.toml", "migrations", "src", "ui")
DSN = os.environ.get("LUMA_TEST_DATABASE")
INSTALLATION = "fixture-installation"
# Invented lamps. Entity IDs and addresses are put together here: the privacy
# check allows none written out, not even made-up ones.
WOHNEN, WECKEN, NACHT = (
    f"light.{'fixture'}_{n}" for n in ("wohnen", "wecken", "nacht")
)
# The colour grid of one image folder, plain red.
RASTER = f"sensor.{'fixture'}_raster"
# Logical Prisma lamp -> Home Assistant entity.
LAMPS = {"lamp.wohnen": WOHNEN, "lamp.wecken": WECKEN, "lamp.nacht": NACHT}
LOOPBACK = socket.gethostbyname("localhost")
PINS = {entity: f"registry_{entity.split('.')[1]}" for entity in LAMPS.values()}
MARKER = {"X-Kaleido-Request": "1"}


async def until(check: Callable[[], object], what: str, timeout: float = 30) -> None:
    try:
        async with asyncio.timeout(timeout):
            while not check():
                await asyncio.sleep(0.05)
    except TimeoutError:
        raise AssertionError(f"Timed out waiting for {what}") from None


class Home(FakePrisma):  # type: ignore[misc]
    """Prisma and the lamps behind it, as one little world."""

    def __init__(self, renamed: bool) -> None:
        super().__init__(INSTALLATION)
        self.sequence = 0
        now = datetime.now(UTC)
        self.lamps: dict[str, dict[str, Any]] = {
            name: {"power": False, "at": now, "changes": 0} for name in LAMPS
        }
        self.truths: dict[str, dict[str, Any]] = {
            "day.phase": {
                "value": "evening",
                "main": "evening",
                "start": now.isoformat(),
            },
            "presence.location": {"value": "home"},
            "season.meteorological": {"value": "winter"},
            "day.occasions": {"occasions": ""},  # LH §4.3 D5
            "room.dark_living": {"value": True, "raw_primary": 3.0},
            "sleep.state_view": {
                "value": "awake",
                "last_sleep_entered_at": None,
                "last_sleep_episode_id": None,
            },
            "lightgroup.slot_01": {"members": {"lamp.wohnen": False}},
        }

        self.names: dict[str, str] = {}
        manifest = json.loads((ROOT / "manifest.json").read_bytes())
        self.kinds: dict[str, str] = {
            ref["contract"]: ref["contract_type"] for ref in manifest["inputs"]
        }
        if renamed:
            for ref in manifest["inputs"]:
                logical = ref["contract"]
                self.names[logical] = "fixture." + logical
                self.truths.setdefault(logical, {}).setdefault(
                    ref["field"], {} if ref["field"] == "members" else None
                )
            # Every advertised meter needs a numeric reading during calibration.
            self.truths["room.dark_living"]["raw_secondary"] = 2.0
            self.truths["room.dark_hallway"].update(value=True, raw_primary=4.0)
            self.truths["fixture.backup"] = {"value": "home"}
            self.kinds["fixture.backup"] = "presence.location"

    def lamp_fields(self, name: str) -> dict[str, Any]:
        state = self.lamps[name]
        changed = state["changes"] > 0
        extra = {key: state[key] for key in ("brightness", "kelvin") if key in state}
        row = lamp(
            name,
            state["power"],
            at=state["at"],
            origin="automatic" if changed else None,
            observation=f"{name}:{state['changes']}" if changed else None,
            modes=["color_temp", "xy"]
            if name == "lamp.wohnen" or name.startswith("lamp.colour_")
            else ["color_temp"],
            minimum_kelvin=2000,
            maximum_kelvin=6500,
            transition=True,
            **extra,
        )
        if changed:
            row["producer_id"] = published("kaleido.luma")
        return dict(row)

    async def send(self) -> None:
        self.sequence += 1
        rows = {
            name: {field: published(value) for field, value in values.items()}
            for name, values in self.truths.items()
        }
        rows.update({name: self.lamp_fields(name) for name in LAMPS})
        await self.socket.send_json(
            {
                "type": "snapshot" if self.sequence == 1 else "delta",
                "epoch_id": "epoch-a",
                "prev_seq": self.sequence - 1,
                "publication_seq": self.sequence,
                "publication_confirmed": True,
                "registry_revision": 2,
                "contracts": {
                    self.names.get(name, name): {
                        "type": {
                            "id": self.kinds.get(name, "resource.light"),
                            "version": 1,
                        },
                        "fields": {
                            field: value.model_dump(mode="json")
                            for field, value in fields.items()
                        },
                    }
                    for name, fields in rows.items()
                },
            }
        )

    async def change(self, contract: str, **values: Any) -> None:
        self.truths[contract] = {**self.truths[contract], **values}
        await self.send()


def raster() -> dict[str, Any]:
    return {
        "entity_id": RASTER,
        "state": "ready",
        "attributes": {
            "format_version": 1,
            "columns": 32,
            "rows": 18,
            "sequence": 1,
            "captured_at": datetime.now(UTC).isoformat(),
            "grid": b64encode(bytes((255, 0, 0)) * (32 * 18)).decode(),
        },
    }


class HomeAssistant:
    """Verifies the three lamps and lets them follow every call."""

    def __init__(self, home: Home) -> None:
        self.home = home
        self.calls: list[tuple[str, str, dict[str, Any]]] = []
        self.app = web.Application()
        self.app.router.add_get("/ws", self.connect)

    async def connect(self, request: web.Request) -> web.WebSocketResponse:
        client = web.WebSocketResponse()
        await client.prepare(request)
        await client.send_json({"type": "auth_required"})
        await client.receive_json()
        await client.send_json({"type": "auth_ok"})
        entities = list(LAMPS.values())
        async for message in client:
            data = message.json()
            kind = data["type"]
            result: Any = {}
            follow: str | None = None
            if kind == "get_services":
                result = {
                    "light": {"turn_on": {}, "turn_off": {}},
                    "fixture": {
                        "register_context": {
                            "fields": {
                                "context_id": {},
                                "producer_id": {},
                                "lifetime_s": {},
                            }
                        }
                    },
                }
            elif kind == "get_states":
                result = [{"entity_id": name, "state": "off"} for name in entities]
                result.append(raster())
            elif kind == "config/device_registry/list":
                result = [
                    {
                        "id": f"device_{index}",
                        "identifiers": [["mqtt", f"zigbee2mqtt_0x{index:016x}"]],
                    }
                    for index in range(len(entities))
                ]
            elif kind == "config/entity_registry/get":
                entity = data["entity_id"]
                result = {
                    "entity_id": entity,
                    "platform": "mqtt",
                    "id": PINS[entity],
                    "unique_id": f"unique_{entity}",
                    "device_id": f"device_{entities.index(entity)}",
                }
            elif kind == "call_service" and data["domain"] == "fixture":
                result = {"response": {"status": "accepted"}}
            elif kind == "call_service":
                entity = data["target"]["entity_id"]
                service = f"{data['domain']}.{data['service']}"
                self.calls.append((entity, service, data["service_data"]))
                result = {"context": {"id": f"context_{len(self.calls)}"}}
                follow = entity
            await client.send_json(
                {"id": data["id"], "type": "result", "success": True, "result": result}
            )
            if follow:
                await self.follow(follow, *self.calls[-1][1:])
        return client

    async def follow(self, entity: str, service: str, data: dict[str, Any]) -> None:
        name = next(key for key, value in LAMPS.items() if value == entity)
        previous = self.home.lamps[name]
        state: dict[str, Any] = {
            "power": service == "light.turn_on",
            "at": datetime.now(UTC),
            "changes": previous["changes"] + 1,
        }
        if state["power"]:
            state["brightness"] = data.get("brightness", 255)
            if "color_temp_kelvin" in data:
                state["kelvin"] = data["color_temp_kelvin"]
        self.home.lamps[name] = state
        await self.home.send()


class LocalStore(Store):  # type: ignore[misc]
    """Kaleido's memory store plus what only the HTTP API and the host ask for."""

    def __init__(self) -> None:
        super().__init__()
        self.uploads: dict[str, Any] = {}
        self.saved: dict[str, tuple[int, int, dict[str, Any]]] = {}
        self.pool = self
        self.links: tuple[int, dict[str, str]] = (0, {})

    async def data_page(
        self, manifest: Any, table: str, after: str, prefix: str, limit: int
    ) -> Any:
        assert table in manifest.data_tables
        return {"rows": {}, "next": None}

    async def read_data(self, manifest: Any, query: Any) -> Any:
        return {key: {} for key in manifest.data_tables}

    async def sequences(self, manifest: Any, change: Any = None) -> Any:
        if change:
            self.uploads[change["key"]] = change
        return [
            {key: value for key, value in v.items() if key != "frames"}
            | {"total": len(v["frames"]), "revision": 1}
            for v in self.uploads.values()
        ]

    async def sequence_grids(self, manifest: Any, query: Any) -> Any:
        from base64 import b64decode

        from kaleido_sdk import ColorGrid, ColorSample, SequenceInfo

        if not self.uploads:
            return {}
        return {
            k: ColorGrid(
                sample=ColorSample(
                    state="ready",
                    frame=SequenceInfo(
                        revision=1,
                        index=0,
                        count=1,
                        remaining_ms=0,
                        interval_ms=15000,
                        fade_ms=5000,
                    ),
                ),
                pixels=b64decode(self.uploads[v.key]["frames"][0]),
            )
            for k, v in query.sequences.items()
            if v.key in self.uploads
        }

    async def read_links(self, plugin: str) -> tuple[int, dict[str, str]]:
        return self.links

    async def write_links(
        self, plugin: str, expected: int, choices: dict[str, str]
    ) -> int | None:
        if self.links[0] != expected:
            return None
        self.links = (expected + 1, choices)
        return expected + 1

    async def fetchval(self, query: str) -> int:
        return 1

    async def close(self) -> None:
        pass

    async def record_start(self) -> None:
        pass

    async def prune_events(self) -> int:
        return 0

    async def read_settings(self, plugin: str) -> Any:
        return copy.deepcopy(self.saved.get(plugin))

    async def write_settings(
        self, plugin: str, expected: int, schema_version: int, configuration: Any
    ) -> int | None:
        if expected != (self.saved[plugin][0] if plugin in self.saved else 0):
            return None
        self.saved[plugin] = expected + 1, schema_version, configuration
        return expected + 1

    def public_parameters(self, value: Any) -> bool:
        return True

    async def event_status(self, plugin: str, epoch: str, key: str) -> Any:
        for found, row in self.events.items():
            if (found[0], found[1], found[3], found[4]) == (plugin, "view", epoch, key):
                return row["event"], row["status"], row.get("correlation")
        return None


@pytest.fixture
async def database(monkeypatch: pytest.MonkeyPatch) -> AsyncIterator[dict[str, Any]]:
    """Options for a fresh PostgreSQL database, or a memory store without one."""
    if not DSN:
        store = LocalStore()

        async def opened(*args: object) -> LocalStore:
            return store

        monkeypatch.setattr(host, "open_database", opened)
        yield {"postgres_host": "unused", "postgres_password": "unused"}
        return
    import asyncpg

    name = f"luma_host_{uuid.uuid4().hex[:12]}"
    parts = urlsplit(DSN)
    admin = await asyncpg.connect(urlunsplit(parts))
    await admin.execute(f"CREATE DATABASE {name}")
    try:
        yield {
            "postgres_host": parts.hostname,
            "postgres_port": parts.port or 5432,
            "postgres_database": name,
            "postgres_user": parts.username,
            # The CI service trusts every login; Kaleido still wants a value.
            "postgres_password": parts.password or "synthetic-database-placeholder",
        }
    finally:
        await admin.execute(f"DROP DATABASE {name} WITH (FORCE)")
        await admin.close()


async def serve(app: web.Application) -> tuple[web.AppRunner, URL]:
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, LOOPBACK, 0).start()
    port = runner.addresses[0][1]
    return runner, URL.build(scheme="http", host=LOOPBACK, port=port)


def configuration(defaults: dict[str, Any]) -> dict[str, Any]:
    return {
        **defaults,
        "setup_complete": True,
        "lamp_colour": {
            "white_lamps": ["lamp.wohnen"]
        },  # LH §4.3: explicitly test white before switching to the folder
        "resources": [{"template": "light", "resource": name} for name in LAMPS],
        "groups": [{"contract": "lightgroup.slot_01"}],
        "room_controls": [{"source": "wohnraum", "groups": ["lightgroup.slot_01"]}],
        "night_path": {**defaults["night_path"], "lamps": ["lamp.nacht"]},
        "waking": {**defaults["waking"], "lamps": ["lamp.wecken"]},
        "calibration": {"settle_s": 10},
    }


@pytest.mark.parametrize("renamed", [False, True])
async def test_install_setup_light_button_sleep_waking_deactivate(
    renamed: bool,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    database: dict[str, Any],
) -> None:
    await exercise(renamed, tmp_path, monkeypatch, database)


@pytest.mark.skipif(not DSN, reason="Durable MCP receipts require PostgreSQL")
async def test_mcp_hand_control(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, database: dict[str, Any]
) -> None:
    await exercise(False, tmp_path, monkeypatch, database, manual=True)


async def exercise(
    renamed: bool,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    database: dict[str, Any],
    browser_case: Any = None,
    manual: bool = False,
) -> None:
    assert KALEIDO
    source = tmp_path / "source"
    source.mkdir()
    for name in SHIPPED:
        origin = ROOT / name
        if origin.is_dir():
            ignore = shutil.ignore_patterns("__pycache__")
            shutil.copytree(origin, source / name, ignore=ignore)
        else:
            shutil.copy2(origin, source / name)
    root = tmp_path / "host"
    shutil.copytree(Path(KALEIDO) / "migrations", root / "migrations")

    if browser_case:
        shutil.copytree(Path(KALEIDO) / "frontend/dist", root / "frontend")
    home = Home(renamed)
    assistant = HomeAssistant(home)
    buttons = Peer()
    hall = home.names.get("presence.hallway", "presence.hallway")
    buttons.rows[hall], buttons.heads[hall] = [], 0

    async def names(request: web.Request) -> web.Response:
        return web.json_response(
            {"lightgroup.slot_01": {"display_name": "Wolkenzimmer"}}
        )

    home.app.router.add_get("/api/v1/contracts", names)
    targets = Registry(dict(LAMPS))
    home.app.router.add_get("/api/v1/button-events", buttons.handle)
    home.app.router.add_get("/api/v1/registry/active", targets.handle)
    prisma_runner, prisma_at = await serve(home.app)
    ha_runner, ha_at = await serve(assistant.app)

    options = Options(
        **database,
        postgres_sslmode="disable",
        prisma_url=str(prisma_at),
        prisma_token=SecretStr("fixture-consumer"),
        prisma_target_read_token=SecretStr("fixture-admin"),
        prisma_installation_id=SecretStr(INSTALLATION),
        ha_url=str(ha_at.with_scheme("ws") / "ws"),
        ha_token=SecretStr("fixture-ha"),
        plugin_directory=tmp_path / "installed",
        plugins=(PluginOption(id="luma", source=str(source), version=version()),),
        color_sources=()
        if renamed
        else (ColorOption(plugin="luma", source="screen", entity=RASTER),),
        authority=tuple(
            OwnerOption(entity=entity, owner="kaleido:luma", registry_id=pin)
            for entity, pin in PINS.items()
        ),
    )
    monkeypatch.setattr(host, "SUPERVISOR_INGRESS_PEER", LOOPBACK)
    host_runner, host_at = await serve(host.app_for(options, root))
    try:
        async with aiohttp.ClientSession() as session:
            if browser_case:
                await browser_case(session, host_at, home, assistant)
                return
            await run(
                session,
                str(host_at / "api/v1"),
                home,
                assistant,
                buttons,
                renamed=renamed,
                manual_app=host_runner.app if manual else None,
            )
            if manual:
                return
            # LH K7/R34: restart the host itself with its previous storage.
            await host_runner.cleanup()
            home.sequence = 0
            home.subscribed.clear()
            host_runner, host_at = await serve(host.app_for(options, root))
            await run(
                session,
                str(host_at / "api/v1"),
                home,
                assistant,
                buttons,
                restarted=True,
            )
    finally:
        await host_runner.cleanup()
        await ha_runner.cleanup()
        await prisma_runner.cleanup()


def version() -> str:
    return str(json.loads((ROOT / "manifest.json").read_text("utf-8"))["version"])


async def run(
    session: aiohttp.ClientSession,
    api: str,
    home: Home,
    assistant: HomeAssistant,
    buttons: Any,
    restarted: bool = False,
    renamed: bool = False,
    manual_app: web.Application | None = None,
) -> None:
    async def get(path: str) -> Any:
        async with session.get(f"{api}/{path}") as response:
            assert response.status == 200, (path, response.status)
            return await response.json()

    async def put(path: str, body: dict[str, Any]) -> None:
        async with session.put(f"{api}/{path}", json=body, headers=MARKER) as answer:
            assert answer.status == 200, (path, answer.status, await answer.text())

    async def ready(check: Callable[[Any], bool], path: str, what: str) -> Any:
        last: Any = None
        try:
            async with asyncio.timeout(60):
                while True:
                    async with session.get(f"{api}/{path}") as response:
                        assert response.status not in (400, 401, 403), (
                            path,
                            response.status,
                        )
                        if response.status == 200:
                            last = await response.json()
                            if check(last):
                                return last
                    await asyncio.sleep(0.1)
        except TimeoutError:
            raise AssertionError(f"Timed out waiting for {what}: {last}") from None

    def seen(entity: str, service: str, since: int) -> dict[str, Any] | None:
        for name, called, data in assistant.calls[since:]:
            if (name, called) == (entity, service):
                return data | {"called": True}
        return None

    async def switched(entity: str, service: str, since: int) -> dict[str, Any]:
        await until(
            lambda: seen(entity, service, since),
            f"{service} for {entity}, got {assistant.calls[since:]}",
        )
        found = seen(entity, service, since)
        assert found is not None
        return found

    async def press(key: str) -> None:
        buttons.add(button=key, gesture="short", source="wohnraum")

    async def calibrate(action: str, **more: str) -> None:
        await view_event("calibrate", f"calibrate-{action}", action=action, **more)

    async def view_event(kind: str, key: str, **payload: Any) -> None:
        live = await get("plugins/luma/decision")
        body = {
            "event_id": key,
            "kind": kind,
            "payload": payload,
            "version": version(),
            "revision": (await get("plugins/luma/settings"))["revision"],
            "epoch": live["epoch"],
        }
        async with session.post(
            f"{api}/plugins/luma/events", json=body, headers=MARKER
        ) as answer:
            assert answer.status in (200, 202), (answer.status, await answer.text())

    # Installation: Kaleido installed Luma and started it in setup mode.
    listed = await ready(bool, "plugins", "Luma to be installed")
    assert [entry["id"] for entry in listed] == ["luma"]
    assert listed[0]["view"]["title"] == "Licht"
    await until(home.subscribed.is_set, "the Prisma subscription")
    await home.send()
    await ready(lambda s: s["prisma"] and s["home_assistant"], "status", "connectors")

    if restarted:
        stored = await ready(
            lambda s: s.get("configuration", {}).get("lamp_colour", {}).get("xy"),
            "plugins/luma/settings",
            "the previous correction",
        )
        assert stored["configuration"]["lamp_colour"]["xy"]["lamp.wohnen"]["red"] == [
            0.55,
            0.35,
        ]
        assert {item["key"] for item in await get("plugins/luma/sequences")} == {
            "demo",
            "season_demo",
        }
        await put("plugins/luma/active", {"enabled": True})
        await home.change("room.dark_living", value=True)
        await ready(
            lambda d: (
                (d.get("lastDecision") or {})
                .get("desired", {})
                .get("lamp.wohnen", {})
                .get("xy")
                == [0.55, 0.35]
            ),
            "plugins/luma/decision",
            "the corrected occasion after restart",
        )
        return
    if home.names:
        path = "plugins/luma/links"
        page = await ready(
            lambda p: (
                p["ready"]
                and p["revision"] > 0
                and any(r["key"] == "color:screen" and r["options"] for r in p["rows"])
            ),
            path,
            "Prisma and grid",
        )
        rows = {r["key"]: r for r in page["rows"]}
        assert (
            rows["sleep.state_view"]["automatic"]
            and rows["sleep.state_view"]["selected"] == home.names["sleep.state_view"]
        )
        assert rows["presence.location"]["suggestion"] is None
        assert not rows["presence.location"]["selected"]
        assert not rows["lightgroup.slot_01"]["selected"]
        manual = {k: v for k, v in home.names.items() if not rows[k]["selected"]}
        manual.update({k: RASTER for k in rows if k.startswith("color:")})
        await put(path, {"revision": page["revision"], "changes": manual})
        assert all(r["status"] == "connected" for r in (await get(path))["rows"])
        await put(
            path,
            {
                "revision": page["revision"] + 1,
                "changes": {"presence.location": "fixture.backup"},
            },
        )
        assert not assistant.calls

    # LH §7.1, K7. The previous beta fixture has selected lamps and setup is still open.
    fixture = "beta7.json" if renamed else "beta6.json"
    before = json.loads((ROOT / "tests/e2e" / fixture).read_bytes())
    original = await get("plugins/luma/settings")
    await put("plugins/luma/active", {"enabled": True})
    await put(
        "plugins/luma/settings",
        {
            "plugin": "luma",
            "schema_version": 1,
            "revision": original["revision"],
            "configuration": before,
        },
    )
    migrated = await get("plugins/luma/settings")
    for name, value in before.items():
        assert migrated["configuration"][name] == value
    await put("sending", {"enabled": True})
    await home.send()
    await ready(
        lambda d: (
            (d.get("lastDecision") or {}).get("revision") == migrated["revision"]
            and d["lastDecision"]["desired"] == {}
        ),
        "plugins/luma/decision",
        "open setup after migration",
    )
    await asyncio.sleep(1)
    assert not assistant.calls
    await put("sending", {"enabled": False})
    # Setup through the same API the settings view uses.
    settings = await get("plugins/luma/settings")
    await put("plugins/luma/active", {"enabled": True})
    await put(
        "plugins/luma/settings",
        {
            "plugin": "luma",
            "revision": settings["revision"],
            "schema_version": settings["schema_version"],
            "configuration": configuration(settings["configuration"]),
        },
    )
    decided = await ready(
        lambda d: bool((d["lastDecision"] or {}).get("desired", {}).get("lamp.wohnen")),
        "plugins/luma/decision",
        "a wish for the living room lamp",
    )
    assert decided["lastDecision"]["desired"]["lamp.wohnen"]["on"] is True
    # Sending is off by default: a wish alone switches nothing.
    await asyncio.sleep(1)
    assert assistant.calls == []

    if home.names:
        await until(
            lambda: any(
                key == home.names["presence.hallway"] for key, _ in buttons.asked
            ),
            "linked motion stream",
        )

    # Lamp on.
    mark = len(assistant.calls)
    await put("sending", {"enabled": True})
    await home.send()
    lit = await switched(WOHNEN, "light.turn_on", mark)
    assert (lit["brightness"], lit["color_temp_kelvin"]) == (
        219,
        2800 if renamed else 4000,
    )

    if manual_app is not None:
        from kaleido.api.http import RUNTIME
        from kaleido.host import mcp

        key = uuid.uuid4().hex + uuid.uuid4().hex
        server, url = await serve(
            mcp.diagnostic_app(
                Options(mcp_enabled=True, mcp_read_token=SecretStr(key)),
                manual_app[RUNTIME],
            )
        )

        async def call(tool: str, **args: Any) -> Any:
            async with session.post(
                url / "mcp",
                headers={
                    "Authorization": "Bearer " + key,
                    "Accept": "application/json, text/event-stream",
                    "MCP-Protocol-Version": "2025-11-25",
                },
                json={
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": {"name": tool, "arguments": {"plugin": "luma", **args}},
                },
            ) as response:
                assert response.status == 200
                return (await response.json())["result"]["structuredContent"]

        try:
            why = await call("warum", resource="lamp.wohnen")
            result = why["decision"]["payload"]["result"]
            target = result["desired"]["lamp.wohnen"]["value"]
            assert target["on"] is True
            assert target["brightness_percent"] > 0
            assert any(
                "lamp.wohnen" in text["resources"]
                and text["rule_id"]
                and text["message"]
                for text in result["explanations"]
            )
            choices = await call("lampen")
            assert any(row["resource"] == "lamp.wohnen" for row in choices["lamps"])
            epoch = choices["epoch"]
            for on in (False, True):
                request = uuid.uuid4().hex
                args = dict(
                    epoch=epoch,
                    resource="lamp.wohnen",
                    request_id=request,
                    explicit_user_request=True,
                    on=on,
                )
                mark = len(assistant.calls)
                if not on:
                    assert (await call("licht_schalten", **args))[
                        "status"
                    ] == "abgelehnt"
                    await put("mcp-actions", {"enabled": True})
                result = await call("licht_schalten", **args)
                async with asyncio.timeout(15):
                    while result["status"] == "unklar" and "journal_id" not in result:
                        await asyncio.sleep(0.2)
                        result = await call(
                            "licht_auftrag", epoch=epoch, request_id=request
                        )
                assert result["status"] == "gesendet", result
                assert (await call("licht_schalten", **args))["journal_id"] == result[
                    "journal_id"
                ]
                await home.change("room.dark_living", value=not on)
                await asyncio.sleep(3)
                assert [
                    service
                    for entity, service, _ in assistant.calls[mark:]
                    if entity == WOHNEN
                ] == ["light.turn_on" if on else "light.turn_off"]
        finally:
            await server.cleanup()
        return

    # Room buttons. Kaleido first draws its cursor, then takes new presses.
    await until(
        lambda: any(row == (None, "epoch-a:0") for row in buttons.asked),
        "the button cursor",
    )
    mark = len(assistant.calls)
    await press("off_key")
    await switched(WOHNEN, "light.turn_off", mark)
    mark = len(assistant.calls)
    await press("on_key")
    await switched(WOHNEN, "light.turn_on", mark)

    # Sleep: one hard off, then the night path on a short "on".
    mark = len(assistant.calls)
    await home.change(
        "sleep.state_view",
        value="sleep",
        last_sleep_entered_at=datetime.now(UTC).isoformat(),
        last_sleep_episode_id="episode-1",
    )
    await switched(WOHNEN, "light.turn_off", mark)
    mark = len(assistant.calls)
    await press("on_key")
    low = await switched(NACHT, "light.turn_on", mark)
    assert low["brightness"] == 13 and low["color_temp_kelvin"] == 2200
    assert not seen(WOHNEN, "light.turn_on", mark)
    mark = len(assistant.calls)
    await press("off_key")
    await switched(NACHT, "light.turn_off", mark)

    # Waking: the wake lamp starts dim and warm.
    mark = len(assistant.calls)
    await home.change("sleep.state_view", value="waking")
    woken = await switched(WECKEN, "light.turn_on", mark)
    assert woken["brightness"] <= 13 and woken["color_temp_kelvin"] <= 2100

    # Calibration, started as the view does it: all off, then the first level.
    await home.change("sleep.state_view", value="awake")
    await switched(WOHNEN, "light.turn_on", mark)
    mark = len(assistant.calls)
    await calibrate("start", room="living")
    await switched(WOHNEN, "light.turn_off", mark)
    first = await switched(WOHNEN, "light.turn_on", mark)
    assert (first["brightness"], first["color_temp_kelvin"]) == (1, 4000)
    mark = len(assistant.calls)
    await calibrate("stop")
    # The rules take over again: the living room lamp returns to its evening wish.
    back = await switched(WOHNEN, "light.turn_on", mark)
    assert (back["brightness"], back["color_temp_kelvin"]) == (
        219,
        2800 if renamed else 4000,
    )

    # A light source, set up in the running plugin: the colour lamp takes the
    # red of the folder, the worker measures the grid. LH R34
    await put(
        "plugins/luma/sequences",
        {
            "plugin": "luma",
            "key": "demo",
            "name": "Demo",
            "revision": 0,
            "frames": [b64encode(bytes((255, 0, 0)) * 576).decode()],
        },
    )
    assert (await get("plugins/luma/sequences"))[0]["total"] == 1
    stored = await get("plugins/luma/settings")
    mark = len(assistant.calls)
    await put(
        "plugins/luma/settings",
        {
            "plugin": "luma",
            "schema_version": stored["schema_version"],
            "configuration": {
                **stored["configuration"],
                "lamp_colour": {},
                "light_sources": {"roles": {"standard": "demo"}},
            },
            "revision": stored["revision"],
        },
    )
    coloured = await switched(WOHNEN, "light.turn_on", mark)
    assert coloured["xy_color"] == [0.64, 0.33] and coloured["brightness"] == 219

    # The switch of the view is accepted by the host; without playback it does
    # nothing.
    await view_event("light_choice", "choice-1", choice="immersive")

    # The colour test of the view sends a catalogue colour; stopping it brings the
    # picture colour of the source back.
    mark = len(assistant.calls)
    await view_event(
        "test", "test-1", action="colour", colour="blue", lamps=["lamp.wohnen"]
    )
    tested = await switched(WOHNEN, "light.turn_on", mark)
    assert tested["brightness"] == 255 and tested["xy_color"] != [0.64, 0.33]
    mark = len(assistant.calls)
    await view_event("test", "test-2", action="stop")
    assert (await switched(WOHNEN, "light.turn_on", mark))["xy_color"] == [0.64, 0.33]

    # LH §4.3 D5 / T3 / S29: green season, red occasion, lamp correction.
    await put(
        "plugins/luma/sequences",
        {
            "plugin": "luma",
            "key": "season_demo",
            "name": "Season",
            "revision": 0,
            "frames": [b64encode(bytes((0, 255, 0)) * 576).decode()],
        },
    )

    async def configure_picture(**changes: Any) -> None:
        current = await get("plugins/luma/settings")
        await put(
            "plugins/luma/settings",
            {
                "plugin": "luma",
                "schema_version": current["schema_version"],
                "revision": current["revision"],
                "configuration": {**current["configuration"], **changes},
            },
        )

    mark = len(assistant.calls)
    await configure_picture(
        light_sources={
            "roles": {"winter": "season_demo", "standard": "demo"},
            "occasions": [{"name": "fixture_day", "source": "demo"}],
        }
    )
    seasonal = await switched(WOHNEN, "light.turn_on", mark)
    assert seasonal["xy_color"] == [0.3, 0.6] and seasonal["brightness"] == 219
    mark = len(assistant.calls)
    await home.change("day.occasions", occasions="fixture_day")
    assert (await switched(WOHNEN, "light.turn_on", mark))["xy_color"] == [0.64, 0.33]
    mark = len(assistant.calls)
    await configure_picture(lamp_colour={"xy": {"lamp.wohnen": {"red": [0.55, 0.35]}}})
    corrected = await switched(WOHNEN, "light.turn_on", mark)
    assert corrected["xy_color"] == [0.55, 0.35] and corrected["brightness"] == 219
    # Deactivate: from now on nothing is sent, whatever changes.
    await put("plugins/luma/active", {"enabled": False})
    await asyncio.sleep(1)
    mark = len(assistant.calls)
    await home.change("sleep.state_view", value="awake")
    await home.change("room.dark_living", value=False)
    await asyncio.sleep(3)
    assert assistant.calls[mark:] == []
