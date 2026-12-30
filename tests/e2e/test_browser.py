"""Real Firefox, host and installed worker. Only the neighbours are fixtures."""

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
    await exercise(False, tmp_path, monkeypatch, database, clicks)


async def clicks(session: Any, host_at: Any, home: Any, assistant: Any) -> None:
    await until(home.subscribed.is_set, "subscription")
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
            "configuration": configuration(initial["configuration"]),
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
            await expect(button("Warum?")).to_have_count(3, timeout=12000)
            await expect(page.get_by_text("Abend", exact=True).first).to_be_visible(
                timeout=12000
            )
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
            await page.get_by_label("Gerät", exact=True).select_option("pc")
            standard = page.get_by_label("Standard bei Wiedergabe", exact=True)
            await standard.select_option("winter")
            await save()
            await page.reload()
            await expect(standard).to_have_value("winter", timeout=12000)
            await click("Einstellungen")
            await click("Verwaltung")
            await page.get_by_role("button", name="Bildordner Import").click()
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
            assert not errors, errors[:3]
        finally:
            await browser.close()


async def matrix(page: Any) -> None:
    """Run once in Firefox. Use the actual navigation and keyboard at each size."""
    out = Path(os.environ.get("LUMA_SHOTS", "/tmp/luma-shots"))
    out.mkdir(parents=True, exist_ok=True)
    modes: tuple[Literal["light", "dark"], ...] = ("light", "dark")
    nav = page.get_by_role("navigation", name="Luma", exact=True)

    async def capture(width: int, mode: str) -> None:
        key = await page.evaluate("sessionStorage.getItem('luma-page') || 'overview'")
        await page.locator(".lu h1").wait_for()
        await page.evaluate("document.fonts.ready")
        overflow = await page.evaluate(
            """() => [document.documentElement,document.querySelector('.lu'),document.querySelector('.lu-nav')].map(e=>e.scrollWidth-e.clientWidth)"""
        )
        assert max(overflow) <= 1, (key, width, mode, overflow)
        await page.screenshot(
            path=out / f"{width}-{mode}-{key}.png", animations="disabled"
        )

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

    for width in (1920, 1280, 390, 360):
        await page.set_viewport_size(
            {"width": width, "height": 920 if width > 400 else 800}
        )
        for mode in modes:
            await page.emulate_media(color_scheme=mode, reduced_motion="reduce")
            await expect(page.locator("html")).to_have_attribute("data-mode", mode)
            for name in ("Übersicht", "Einstellungen", "Verwaltung", "Ausprobieren"):
                tab = nav.get_by_role("button", name=name, exact=True)
                await tab.focus()
                await page.keyboard.press("Enter")
                await expect(tab).to_have_attribute("aria-current", "page")
                await visit(width, mode)
    await page.set_viewport_size({"width": 1280, "height": 920})
    await nav.get_by_role("button", name="Übersicht", exact=True).click()
