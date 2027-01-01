"""Real Firefox, host and installed worker. Only the neighbours are fixtures."""

import asyncio
import os
from pathlib import Path
from typing import Any, Literal

import pytest
from playwright.async_api import async_playwright, expect
from test_run_through import MARKER, configuration, exercise, until
from test_run_through import database as database


async def test_module(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, database: dict[str, Any]
) -> None:
    from test_run_through import LAMPS, PINS

    for i in range(2, 6):
        entity = f"light.{'fixture'}_colour_{i}"
        monkeypatch.setitem(LAMPS, f"lamp.colour_{i}", entity)
        monkeypatch.setitem(PINS, entity, f"registry_colour_{i}")
    await exercise(False, tmp_path, monkeypatch, database, clicks)


async def clicks(session: Any, host_at: Any, home: Any, assistant: Any) -> None:
    await until(home.subscribed.is_set, "subscription")
    home.truths["media.ps5.title_class"] = {"light_look": "summer"}
    home.truths["media.lead_device"] = {
        "value": "pc",
        "playback": "playing",
        "title_key": "fixture",
        "session_id": "fixture",
    }
    await home.send()

    async def put(path: str, body: dict[str, Any]) -> None:
        async with session.put(
            host_at / "api/v1" / path, json=body, headers=MARKER
        ) as response:
            assert response.status == 200

    async def current() -> dict[str, Any]:
        async with session.get(host_at / "api/v1/plugins/luma/settings") as response:
            return dict(await response.json())

    initial = await current()
    await put("plugins/luma/active", {"enabled": True})
    await put(
        "plugins/luma/settings",
        {
            "plugin": "luma",
            "schema_version": 1,
            "revision": initial["revision"],
            "configuration": configuration(initial["configuration"])
            | {
                "screens": {
                    "pc": {
                        "areas": [
                            [0.2, 0.66, 0.8, 1],
                            [0, 0.5, 0.34, 1],
                            [0, 0, 0.34, 0.5],
                            [0.2, 0, 0.8, 0.34],
                            [0.66, 0, 1, 1],
                        ]
                    }
                },
                "lamp_colour": {
                    "fields": [
                        {"lamp": k, "field": i}
                        for i, k in enumerate(
                            ["lamp.wohnen", *[f"lamp.colour_{n}" for n in range(2, 6)]],
                            1,
                        )
                    ]
                },
                "colour_profiles": [
                    {
                        "name": "Morgenlicht",
                        "xy": {"blue": [0.2, 0.1]},
                        "lamps": [
                            "lamp.wohnen",
                            *[f"lamp.colour_{n}" for n in range(2, 6)],
                        ],
                        "locked": [],
                    },
                    {"name": "Sternenlicht", "lamps": ["lamp.nacht"], "locked": []},
                ],
                "tones": {
                    "Morgensonne": {
                        "kind": "ramp",
                        "from_kelvin": 2700,
                        "to_kelvin": 5000,
                        "duration_s": 1800,
                    }
                },
            },
        },
    )
    await home.send()
    async with async_playwright() as pw:
        browser = await pw.firefox.launch(executable_path=os.getenv("FIREFOX"))
        page = await browser.new_page(viewport={"width": 1280, "height": 920})
        page.set_default_timeout(12000)
        errors: list[str] = []

        def record_error(exc: Any) -> None:
            errors.append(str(exc.name))

        page.on("pageerror", record_error)
        page.on(
            "console",
            lambda msg: errors.append(msg.text[:110]) if msg.type == "error" else None,
        )

        def button(name: str) -> Any:
            return page.get_by_role("button", name=name, exact=True)

        async def click(name: str) -> None:
            await button(name).first.click()

        async def save() -> None:
            await click("Änderungen prüfen")
            await expect(page.get_by_role("dialog")).to_contain_text("Vorher")
            await click("Jetzt speichern")
            await expect(
                page.get_by_text("Änderungen gespeichert.", exact=True)
            ).to_be_visible(timeout=12000)

        try:
            await page.goto(str(host_at) + "#module/luma")
            await expect(
                page.get_by_role("navigation", name="Luma", exact=True).get_by_role(
                    "button"
                )
            ).to_have_count(4, timeout=12000)
            await expect(button("Warum?")).to_have_count(7, timeout=12000)
            await expect(page.get_by_text("Abend", exact=True).first).to_be_visible(
                timeout=12000
            )
            await cover_example(page)
            await click("Übersicht")
            await matrix(page)
            await click("Warum?")
            await expect(page.get_by_role("dialog")).to_contain_text(
                "Angaben aus Prisma"
            )
            await page.keyboard.press("Escape")
            await click("Einstellungen")
            await page.get_by_role("button", name="Farben Katalog").click()
            await page.get_by_role("button", name="Farbkatalog Grundfarben").click()
            strength = page.get_by_label("Stärke", exact=True)
            await strength.select_option("subtle")
            await save()
            await page.reload()
            await expect(strength).to_have_value("subtle", timeout=12000)
            await click("Einstellungen")
            await page.get_by_role("button", name="Medien Lichtwahl").click()
            await page.get_by_label("Gerät", exact=True).select_option("ps5")
            await expect(
                page.get_by_text("Sommer · Prisma", exact=True)
            ).to_be_visible()
            await expect(
                page.get_by_label("Standard bei Wiedergabe", exact=True)
            ).to_have_count(0)
            await page.get_by_label("Gerät", exact=True).select_option("pc")
            standard = page.get_by_label("Standard bei Wiedergabe", exact=True)
            await standard.select_option("winter")
            await save()
            await page.reload()
            await expect(standard).to_have_value("winter", timeout=12000)
            await click("Einstellungen")
            await click("Verwaltung")
            await page.get_by_role("button", name="Vorlagen Import").click()
            await click("Öffnen")
            wander = page.get_by_role("checkbox", name="Farben wandern")
            await wander.click()
            await save()
            await page.reload()
            await button("Öffnen").first.click(timeout=12000)
            await expect(wander).to_be_checked()
            await click("Einstellungen")
            await click("Ausprobieren")
            await page.get_by_role("button", name="Einmessen Helligkeit").click()
            settle = page.get_by_label("Wartezeit je Stufe", exact=True)
            await settle.fill("48")
            await save()
            await page.reload()
            await expect(settle).to_have_value("48", timeout=12000)
            await click("Einstellungen")
            await click("Verwaltung")
            await page.get_by_role(
                "button", name="Anwesenheitssimulation Sieben"
            ).click()
            end = page.get_by_label("Ende in Ortszeit", exact=True)
            await end.fill("01:15")
            await save()
            await page.reload()
            await expect(end).to_have_value("01:15", timeout=12000)
            await click("Einstellungen")
            await page.get_by_role("button", name="Licht Tagesphasen").click()
            await page.get_by_role("button", name="Tagesphasen Helligkeit").click()
            morning = page.get_by_label("Helligkeit Morgen · Vorgabe", exact=True)
            await page.get_by_text("Vorgabe ändern", exact=True).first.click()
            await morning.fill("93")
            await save()
            await page.reload()
            await expect(morning).to_have_value("93", timeout=12000)
            await click("Zurück zu Licht")
            await page.get_by_role("button", name="Neutrales Licht").click()
            percent = page.get_by_label("Helligkeit", exact=True)
            await percent.fill("47")
            await click("Zurück zu Licht")
            await page.get_by_role("button", name="Neutrales Licht").click()
            await expect(percent).to_have_value("47")
            await save()
            await page.reload()
            await expect(percent).to_have_value("47", timeout=12000)
            await percent.fill("49")
            other = await current()
            other["configuration"]["neutral_wish"]["brightness_percent"] = 51
            await put(
                "plugins/luma/settings",
                {k: other[k] for k in ("revision", "schema_version", "configuration")}
                | {"plugin": "luma"},
            )
            await click("Änderungen prüfen")
            await click("Jetzt speichern")
            await expect(button("Stand prüfen")).to_be_visible(timeout=12000)
            await expect(percent).to_have_value("49")
            await click("Stand prüfen")
            await click("Änderungen prüfen")
            await expect(page.get_by_role("dialog")).to_contain_text("51 %")
            await click("Jetzt speichern")
            await expect(
                page.get_by_text("Änderungen gespeichert.", exact=True)
            ).to_be_visible(timeout=12000)
            await page.reload()
            await expect(percent).to_have_value("49", timeout=12000)
            await click("Übersicht")
            await put("sending", {"enabled": True})
            await click("Nur für jetzt · Theater-Mode")
            await click("Jetzt bestätigen")
            await expect(button("Nur für jetzt · Immersiv")).to_be_visible(
                timeout=12000
            )
            await page.reload()
            await expect(button("Nur für jetzt · Immersiv")).to_be_visible(
                timeout=12000
            )
            await home.change("media.lead_device", playback="stopped")
            await expect(button("Nur für jetzt · Immersiv")).to_have_count(
                0, timeout=12000
            )
            await put("sending", {"enabled": False})
            await click("Luma pausieren")
            await click("Jetzt pausieren")
            await expect(button("Luma aktivieren")).to_be_visible(timeout=12000)
            await page.reload()
            await click("Luma aktivieren")
            await click("Jetzt aktivieren")
            await expect(button("Luma pausieren")).to_be_visible(timeout=12000)
            await custom_colours(page)
            assert not errors, errors[:3]
        finally:
            await browser.close()


async def matrix(page: Any) -> None:
    """Run once in Firefox. Use the actual navigation and keyboard at each size."""
    out = Path(os.environ.get("LUMA_SHOTS", "/tmp/luma-shots"))
    out.mkdir(parents=True, exist_ok=True)
    modes: tuple[Literal["light", "dark"], ...] = ("light", "dark")
    nav = page.get_by_role("navigation", name="Luma", exact=True)

    sketch = await page.context.browser.new_page()
    source = (Path(__file__).parents[2] / "docs/ux/mockups/index.html").as_uri()
    gallery = [
        """<!doctype html><html lang="de"><meta charset="utf-8">
    <title>Luma · Firefox</title><style>
    body{font:16px system-ui;background:#20212a;color:white;margin:1rem}
    a{color:inherit}section{display:grid;grid-template-columns:1fr 1fr;gap:12px}
    img{display:block;width:100%;margin-top:8px}summary{cursor:pointer;padding:12px}
    details{border-top:1px solid #6c6d77}
    </style><h1>Luma · Firefox</h1><p>Links siehst du die Skizze, rechts Luma in Kaleido. Öffne ein Bild für die volle Größe. Alle Daten sind erfunden.</p>"""
    ]
    scenes = {
        "modes": "special",
        "waking": "wake",
        "balance": "calibrate",
        "colorTest": "calibrate",
        "folderTest": "test",
        "simulation": "simulate",
        "neutral": "light",
    }
    details = {
        "lamps": ["lamp"],
        "phases": ["phase"],
        "catalog": ["color"],
        "whites": ["white"],
        "folders": ["folder", "import"],
        "evenings": ["evening"],
    }

    async def with_evening(route: Any) -> None:
        # Keep the real host read. Supplement this empty test household with one Monday.
        response = await route.fetch()
        assert response.ok
        data = await response.json()
        data["rows"].update(
            {
                "2030-01-07": {"end": 7200000, "ticks": [0]},
                "2030-01-07:0": {
                    "frames": [
                        [0, {"lamp.wohnen": 2700}],
                        [1800000, {"lamp.wohnen": [0.23, 0.42]}],
                        [3600000, {"lamp.wohnen": 5000}],
                    ]
                },
            }
        )
        await route.fulfill(response=response, json=data)

    evenings = "**/browse?table=evenings*"
    await page.route(evenings, with_evening)

    async def capture(width: int, mode: str) -> None:
        key = await page.evaluate("sessionStorage.getItem('luma-page') || 'overview'")
        await page.locator(".lu h1").wait_for()
        await page.evaluate("document.fonts.ready")
        if key == "direction":
            await expect(page.locator(".lu-point")).to_have_count(10)
            await expect(
                page.get_by_role("checkbox", name="Steht dem Fernseher gegenüber")
            ).to_be_checked()
        if key == "colorTest":
            await expect(page.locator(".lu-palette button")).to_have_count(40)
            await expect(page.get_by_label("Hex", exact=True)).to_have_value("#ff0000")
        if key == "evenings":
            await expect(page.get_by_text("Sonntag", exact=True)).to_be_visible()
            await expect(page.get_by_text("Verlauf", exact=True).first).to_be_visible()
        overflow = await page.evaluate(
            """() => [document.documentElement,document.querySelector('.lu'),document.querySelector('.lu-nav')].map(e=>e.scrollWidth-e.clientWidth)"""
        )
        assert max(overflow) <= 1, (key, width, mode, overflow)
        assert (
            await page.locator(".lu button:disabled:not([aria-description])").count()
            == 0
        ), (key, width, mode)
        name = f"{width}-{mode}-{key}"
        await page.screenshot(
            path=out / f"{name}.png", animations="disabled", full_page=True
        )
        if width not in (1920, 1058, 360):
            return
        title = await page.locator(".lu h1").inner_text()
        gallery.append(
            f"<details><summary>{title} · {width} px · {'hell' if mode == 'light' else 'dunkel'}</summary>"
        )
        for scene in [scenes.get(key, key), *details.get(key, [])]:
            await sketch.goto("about:blank")
            await sketch.goto(source + "#" + scene)
            await sketch.locator("#main h1").wait_for()
            if mode == "light":
                await sketch.locator("#theme").click()
            await expect(sketch.locator("html")).to_have_attribute("data-mode", mode)
            ref = f"{name}-skizze-{scene}.png"
            await sketch.screenshot(
                path=out / ref, animations="disabled", full_page=True
            )
            actual = f"{name}.png"
            trigger = {
                "lamp": page.get_by_text("Lampe bearbeiten", exact=True).first,
                "white": page.get_by_text("Weißton bearbeiten", exact=True).first,
                "evening": page.get_by_text("Verlauf", exact=True).first,
                "phase": page.get_by_text("Frühmorgen · Ändern", exact=True),
                "color": page.get_by_text("Farbe bearbeiten", exact=True).first,
                "folder": page.get_by_role("button", name="Öffnen", exact=True).first,
                "import": page.get_by_role("button", name="Neue Vorlage", exact=True),
            }.get(scene)
            if trigger:
                await trigger.click()
                actual = f"{name}-detail-{scene}.png"
                await page.screenshot(
                    path=out / actual, animations="disabled", full_page=True
                )
                if scene in {"folder", "import"}:
                    await page.get_by_role(
                        "button", name="Zur Vorlagenliste", exact=True
                    ).click()
                else:
                    await trigger.click()
            gallery.append(
                f'<section><a href="{ref}">Skizze · {scene}<img loading="lazy" src="{ref}" alt="Skizze"></a><a href="{actual}">Luma · {title}<img loading="lazy" src="{actual}" alt="Luma"></a></section>'
            )
        if key == "setup":
            gallery.append(
                f'<section><a href="{name}-skizze-setup.png">Skizze<img loading="lazy" src="{name}-skizze-setup.png" alt="Skizze"></a><a href="{width}-{mode}-progress.png">Einrichtung im neuen Tab<img loading="lazy" src="{width}-{mode}-progress.png" alt="Fortschritt"></a></section>'
            )
        gallery.append("</details>")

    async def visit(width: int, mode: str) -> None:
        await capture(width, mode)
        tiles = page.locator(".lu .kd-tile")
        for i in range(await tiles.count()):
            tile = tiles.nth(i)
            await tile.focus()
            await page.keyboard.press("Enter")
            await visit(width, mode)
            await (
                page.locator(".lu")
                .get_by_role("button", name="Zurück zu ")
                .first.click()
            )

    for width in (1920, 1280, 1058, 390, 360):
        await page.set_viewport_size(
            {"width": width, "height": 920 if width > 400 else 800}
        )
        await sketch.set_viewport_size(page.viewport_size)
        for mode in modes:
            await page.emulate_media(color_scheme=mode, reduced_motion="reduce")
            await expect(page.locator("html")).to_have_attribute("data-mode", mode)
            for name in ("Übersicht", "Einstellungen", "Verwaltung", "Ausprobieren"):
                tab = nav.get_by_role("button", name=name, exact=True)
                await tab.focus()
                await page.keyboard.press("Enter")
                await expect(tab).to_have_attribute("aria-current", "page")
                await visit(width, mode)
    await page.unroute(evenings, with_evening)
    await sketch.close()
    (out / "index.html").write_text("\n".join(gallery), encoding="utf-8")
    await page.set_viewport_size({"width": 1280, "height": 920})
    await nav.get_by_role("button", name="Übersicht", exact=True).click()


async def test_setup_across_tabs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, database: dict[str, Any]
) -> None:
    await exercise(False, tmp_path, monkeypatch, database, setup_clicks)


async def setup_clicks(session: Any, host_at: Any, home: Any, assistant: Any) -> None:
    # Missing optional links must not prevent a basic installation.
    await until(home.subscribed.is_set, "subscription")
    await home.send()
    plugin = host_at / "api/v1/plugins/luma"
    async with session.get(plugin / "settings") as response:
        initial = await response.json()
    cfg = configuration(initial["configuration"]) | {"setup_complete": False}
    async with session.put(
        plugin / "active", json={"enabled": True}, headers=MARKER
    ) as response:
        assert response.status == 200
    async with session.put(
        plugin / "settings",
        json={
            "plugin": "luma",
            "schema_version": 1,
            "revision": initial["revision"],
            "configuration": cfg,
        },
        headers=MARKER,
    ) as response:
        assert response.status == 200
    await home.send()
    async with async_playwright() as pw:
        browser = await pw.firefox.launch(executable_path=os.getenv("FIREFOX"))
        try:

            async def visit() -> Any:
                tab = await browser.new_page(viewport={"width": 1058, "height": 700})
                tab.set_default_timeout(12000)
                await tab.goto(str(host_at) + "#module/luma")
                await tab.get_by_role("button", name="Einrichtung fortsetzen").click()
                return tab

            page = await visit()

            def button(name: str) -> Any:
                return page.get_by_role("button", name=name, exact=True)

            steps = page.locator(".lu-step")
            await expect(steps).to_have_count(9)
            await expect(
                page.get_by_text("Homeoffice fehlt.", exact=False)
            ).to_be_visible(timeout=12000)
            await steps.nth(1).click()
            selection = page.get_by_role("checkbox", name="Wolkenzimmer", exact=True)
            await expect(selection).to_be_visible(timeout=12000)
            await expect(selection).to_be_checked()
            await selection.click()
            await expect(selection).not_to_be_checked()
            await expect(selection).to_be_enabled()
            await selection.click()
            await expect(selection).to_be_checked()
            await expect(selection).to_be_enabled()
            await expect(
                page.get_by_role("heading", name="Einstellungen · Wolkenzimmer")
            ).to_be_visible()
            await expect(page.get_by_text("Lichtgruppe 12", exact=True)).to_have_count(
                0
            )
            await button("Zurück zur Einrichtung").click()
            await steps.nth(2).scroll_into_view_if_needed()
            top = await page.evaluate("window.scrollY")
            await steps.nth(2).click()
            await expect(page.locator(".lu-guide")).to_be_in_viewport()
            await button("Lampen zuordnen").click()
            await expect(page.locator(".lu-guide")).to_contain_text("Schritt 3 von 9")
            await button("Zurück zu Herstellerprofile").click()
            await expect(page.locator("h1").last).to_have_text("Herstellerprofile")
            await button("Geprüft, weiter").click()
            await expect(steps.nth(2)).to_contain_text("Geprüft")
            await page.wait_for_function("top => window.scrollY === top", arg=top)
            await page.close()
            page = await visit()
            steps = page.locator(".lu-step")
            await expect(steps.nth(2)).to_contain_text("Geprüft")
            await capture_progress(page)
            await steps.nth(3).click()
            await expect(button("Farbe testen")).to_be_disabled()
            await expect(
                page.get_by_text("Kaleido darf noch nicht schalten.", exact=False).first
            ).to_be_visible()
            await button("Zurück zur Einrichtung").click()
            await steps.nth(2).click()
            await button("Lampen zuordnen").click()
            await button("Zurück zur Einrichtung").click()
            await expect(steps).to_have_count(9)
            for i in range(9):
                if i != 2:
                    await steps.nth(i).click()
                    await button("Geprüft, weiter").click()
                    await expect(steps.nth(i)).to_contain_text("Geprüft")
            await expect(button("Einrichtung abschließen")).to_be_disabled()
            await page.get_by_role(
                "checkbox", name="Light Policy und Scene Presets sind deaktiviert"
            ).click()
            await button("Einrichtung abschließen").click()
            await button("Änderungen prüfen").click()
            await button("Jetzt speichern").click()
            await expect(
                page.get_by_text("Änderungen gespeichert.", exact=True)
            ).to_be_visible(timeout=12000)
            async with session.get(plugin / "settings") as response:
                saved = (await response.json())["configuration"]
                assert saved["setup_complete"] is True
                assert len(saved["setup_steps"]) == 9
                assert saved["resources"] == cfg["resources"]
        finally:
            await browser.close()


async def capture_progress(page: Any) -> None:
    out = Path(os.environ.get("LUMA_SHOTS", "/tmp/luma-shots"))
    out.mkdir(parents=True, exist_ok=True)
    modes: tuple[Literal["light", "dark"], ...] = ("light", "dark")
    await expect(
        page.get_by_text("Nötige Verknüpfungen bereit", exact=True)
    ).to_be_visible(timeout=12000)
    for width in (1920, 1058, 360):
        await page.set_viewport_size(
            {"width": width, "height": 920 if width > 400 else 800}
        )
        for mode in modes:
            await page.emulate_media(color_scheme=mode, reduced_motion="reduce")
            await expect(page.locator("html")).to_have_attribute("data-mode", mode)
            await page.screenshot(
                path=out / f"{width}-{mode}-progress.png",
                animations="disabled",
                full_page=True,
            )
    await page.set_viewport_size({"width": 1058, "height": 700})


async def custom_colours(page: Any) -> None:
    out = Path(os.environ.get("LUMA_SHOTS", "/tmp/luma-shots"))
    for mode in ("light", "dark"):
        await page.evaluate(
            """mode=>{
            const roles={accent:"#ffbb33",primary:"#6366dd",good:"#22bb99",bad:"#dd3355",warn:"#995500"}
            const light={...roles,background:"#ffffff",surface:"#ffffff",text:"#111111"}
            const dark={...roles,background:"#000000",surface:"#111111",text:"#eeeeee"}
            localStorage.setItem("prisma.colours.v1",JSON.stringify({id:"demo",name:"Test",light,dark}))
            localStorage.setItem("prisma.appearance.v1",JSON.stringify({palette:"own:demo",mode}))
        }""",
            mode,
        )
        await page.reload()
        await expect(page.locator("html")).to_have_attribute("data-mode", mode)
        form = page.locator(".lu")
        for role, colour in {
            "accent": "#ffbb33",
            "primary": "#6366dd",
            "success": "#22bb99",
            "error": "#dd3355",
        }.items():
            await expect(form).to_have_css("--" + role, colour)
        await page.screenshot(path=out / f"custom-{mode}.png", full_page=True)


async def cover_example(page: Any) -> None:
    from base64 import b64decode

    await page.get_by_role("button", name="Verwaltung", exact=True).click()
    await page.get_by_role("button", name="Vorlagen Import").click()
    await expect(page.get_by_text("5 Bilder ·", exact=False).first).to_be_visible()
    await expect(
        page.get_by_role("button", name="Eigene Bilder hinzufügen").first
    ).to_be_enabled()
    await page.get_by_role("button", name="Original kopieren").first.click()
    await expect(page.get_by_label("Name der Vorlage", exact=True)).to_have_value(
        "Frühling – Kopie"
    )
    await page.get_by_role("button", name="Nächstes", exact=True).click()
    await expect(page.get_by_text("2 / 5", exact=True)).to_be_visible()
    await page.get_by_role("button", name="Zur Vorlagenliste").click()
    await page.get_by_role("button", name="Neue Vorlage").click()
    await page.get_by_label("Name der Vorlage", exact=True).fill("Abendbogen")
    # Synthetic geometric example drawn offline in the test browser.
    data = await page.evaluate("""() => {
        const c = document.createElement("canvas")
        c.width=640;c.height=360
        const ctx=c.getContext("2d")
        ctx.fillStyle="darkblue";ctx.fillRect(0,0,640,360)
        ctx.fillStyle="orange";ctx.beginPath();ctx.arc(190,190,126,0,Math.PI*2);ctx.fill()
        ctx.fillStyle="teal";ctx.fillRect(0,255,640,105)
        return c.toDataURL().split(",")[1]
    }""")
    await page.locator("input[type=file]").set_input_files(
        {"name": "test.png", "mimeType": "image/png", "buffer": b64decode(data)}
    )
    await expect(page.locator("canvas.lu-cover")).to_be_visible()
    await page.get_by_role("button", name="Vorlage übernehmen", exact=True).click()
    await page.get_by_role("button", name="Jetzt übernehmen").click()
    await expect(page.get_by_text("Vorlage gespeichert.", exact=True)).to_be_visible(
        timeout=12000
    )
    await page.reload()
    cover = page.locator("canvas.lu-cover")
    await expect(cover).to_be_visible(timeout=12000)
    await page.wait_for_function(
        """()=>document.querySelector("canvas.lu-cover")?.getContext("2d").getImageData(76,76,1,1).data[0]>200"""
    )


async def test_colour_test_flow(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, database: dict[str, Any]
) -> None:
    """One confirmed colour test survives the daily work on it (#72, A4 and A5)."""
    await exercise(False, tmp_path, monkeypatch, database, colour_flow)


async def colour_flow(session: Any, host_at: Any, home: Any, assistant: Any) -> None:
    api = host_at / "api/v1"
    plugin = api / "plugins/luma"
    lamp = f"light.{'fixture'}_wohnen"

    async def get(path: str) -> Any:
        async with session.get(plugin / path) as response:
            assert response.status == 200
            return await response.json()

    async def put(path: Any, body: dict[str, Any]) -> None:
        async with session.put(path, json=body, headers=MARKER) as response:
            assert response.status == 200

    await until(home.subscribed.is_set, "subscription")
    await home.send()
    initial = await get("settings")
    await put(plugin / "active", {"enabled": True})
    await put(
        plugin / "settings",
        {
            "plugin": "luma",
            "schema_version": 1,
            "revision": initial["revision"],
            "configuration": configuration(initial["configuration"]),
        },
    )
    await put(api / "sending", {"enabled": True})
    await home.send()

    async def core(running: bool) -> None:
        """What the worker itself says, not what the page shows."""
        async with asyncio.timeout(20):
            while True:
                decision = (await get("decision"))["lastDecision"]
                if decision is not None and running == any(
                    r["rule_id"] == "test_mode" for r in decision["reasons"]
                ):
                    return
                await asyncio.sleep(0.2)

    async def stored(colour: str) -> Any:
        xy = (await get("settings"))["configuration"]["lamp_colour"].get("xy", {})
        return xy.get("lamp.wohnen", {}).get(colour)

    def received() -> Any:
        return next(
            (
                data["xy_color"]
                for entity, _, data in reversed(assistant.calls)
                if entity == lamp and "xy_color" in data
            ),
            None,
        )

    out = Path(os.environ.get("LUMA_SHOTS", "/tmp/luma-shots")) / "farbtest"
    out.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as pw:
        browser = await pw.firefox.launch(executable_path=os.getenv("FIREFOX"))
        page = await browser.new_page(viewport={"width": 1280, "height": 920})
        page.set_default_timeout(20000)
        errors: list[str] = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))

        def button(name: str) -> Any:
            return page.get_by_role("button", name=name, exact=True)

        running = button("Test beenden")
        dialog = page.get_by_role("dialog")

        async def shown() -> list[float]:
            return [
                float(await page.get_by_label(axis, exact=True).input_value())
                for axis in ("X", "Y")
            ]

        async def arrives() -> list[float]:
            xy = await shown()
            await until(lambda: received() == xy, f"{xy}, last was {received()}")
            return xy

        async def drag(to: float) -> None:
            slider = page.get_by_label("Farbton", exact=True)
            await slider.scroll_into_view_if_needed()
            area = await slider.bounding_box()
            assert area
            middle = area["y"] + area["height"] / 2
            await page.mouse.move(area["x"] + area["width"] * 0.05, middle)
            await page.mouse.down()
            await page.mouse.move(area["x"] + area["width"] * to, middle, steps=25)
            await page.mouse.up()

        async def open_test() -> None:
            await (
                page.get_by_role("navigation", name="Luma", exact=True)
                .get_by_role("button", name="Ausprobieren", exact=True)
                .click()
            )
            await page.get_by_role("button", name="Farbtest Farbe").click()

        async def start() -> None:
            await button("Farbe testen").click()
            await button("Jetzt bestätigen").click()
            await expect(running).to_be_enabled()
            await core(True)

        try:
            await page.goto(str(host_at) + "#module/luma")
            await open_test()

            # Start and confirm once; drag, and the last value arrives.
            await start()
            before = await shown()
            await drag(0.1)
            assert await arrives() != before
            await expect(dialog).to_have_count(0)

            # Accept: saved at once, ticked, the test goes on.
            accepted = await shown()
            await button("Korrektur übernehmen").click()
            await expect(button("Rot")).to_have_text("✓")
            await expect(
                page.get_by_text("Korrektur gespeichert.", exact=True)
            ).to_be_visible()
            assert await stored("red") == accepted
            await expect(page.get_by_text("ungesicherte Änderungen")).to_have_count(0)
            await expect(dialog).to_have_count(0)
            await expect(running).to_be_enabled()
            await core(True)

            # Dragging stays quiet.
            await drag(0.05)
            x, y = await arrives()
            # The banner carries the core's words: wait until it has caught up.
            await expect(page.get_by_text("Luma-Test.")).to_contain_text(
                f"Nachher {x:.4f}/{y:.4f}"
            )
            await expect(page.get_by_text("Anfrage verarbeitet")).to_have_count(0)
            await expect(running).to_be_enabled()

            for width in (1920, 1058, 360):
                await page.set_viewport_size(
                    {"width": width, "height": 920 if width > 400 else 800}
                )
                for mode in ("light", "dark"):
                    await page.emulate_media(color_scheme=mode, reduced_motion="reduce")
                    await expect(page.locator("html")).to_have_attribute(
                        "data-mode", mode
                    )
                    await expect(running).to_be_enabled()
                    await expect(button("Rot")).to_have_text("✓")
                    overflow = await page.evaluate(
                        "() => document.querySelector('.lu').scrollWidth"
                        " - document.querySelector('.lu').clientWidth"
                    )
                    assert overflow <= 1, (width, mode, overflow)
                    # A scrolled page puts Kaleido's sticky header across the picture.
                    await page.evaluate(
                        "() => { window.scrollTo(0, 0);"
                        " document.querySelector('main')?.scrollTo(0, 0) }"
                    )
                    await page.screenshot(
                        path=out / f"{width}-{mode}-farbtest.png",
                        animations="disabled",
                        full_page=True,
                    )
            await page.set_viewport_size({"width": 1280, "height": 920})

            # An open change: discard and switch, without a new confirmation.
            await button("Orange").click()
            await expect(dialog).to_contain_text("Änderung verwerfen?")
            await button("Verwerfen und wechseln").click()
            await expect(dialog).to_have_count(0)
            orange = await arrives()
            assert orange != accepted
            await expect(running).to_be_enabled()
            await core(True)

            # Next tile and "Nächste Farbe": the colour arrives directly.
            await button("Gelb").click()
            yellow = await arrives()
            assert yellow != orange
            await button("Nächste Farbe").click()
            await expect(dialog).to_have_count(0)
            assert await arrives() != yellow
            await expect(running).to_be_enabled()

            # Back to the default: saved at once as well.
            await button("Rot").click()
            assert await arrives() == accepted
            await button("Übernommenen Wert verwenden").click()
            await expect(button("Rot")).to_have_text("")
            assert await stored("red") is None
            assert await arrives() != accepted
            await expect(running).to_be_enabled()
            await core(True)

            # A lost browser connection: afterwards the page shows the core's state.
            await page.context.set_offline(True)
            await expect(running).to_be_disabled()
            await page.context.set_offline(False)
            await expect(running).to_be_enabled()
            await core(True)

            await running.click()
            await expect(button("Farbe testen")).to_be_enabled()
            await core(False)

            # Leaving the page ends the test.
            await start()
            await button("Zurück zu Ausprobieren").click()
            await core(False)

            # So does a withdrawn sending approval, and granting it starts nothing.
            await open_test()
            await start()
            await put(api / "sending", {"enabled": False})
            await expect(button("Farbe testen")).to_be_disabled()
            await core(False)
            await put(api / "sending", {"enabled": True})
            await expect(button("Farbe testen")).to_be_enabled()
            await core(False)

            # Luma off and on again: the worker drops the test by itself.
            await start()
            await put(plugin / "active", {"enabled": False})
            await expect(button("Farbe testen")).to_be_disabled()
            await put(plugin / "active", {"enabled": True})
            await core(False)
            await expect(button("Farbe testen")).to_be_enabled()
            assert not errors, errors[:3]
        except BaseException:
            await page.screenshot(path=out / "failure.png", full_page=True)
            raise
        finally:
            await browser.close()
