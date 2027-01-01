"""Firefox check of the live direction editor against Kaleido with synthetic pixels."""

import asyncio
import os
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from playwright.async_api import Route, async_playwright, expect
from test_run_through import MARKER, configuration, exercise, until
from test_run_through import database as database


async def test_live_direction(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, database: dict[str, Any]
) -> None:
    await exercise(False, tmp_path, monkeypatch, database, direction_matrix)


async def direction_matrix(
    session: Any, address: Any, home: Any, assistant: Any
) -> None:
    await until(home.subscribed.is_set, "current Prisma subscription")
    home.truths["media.lead_device"] = {
        "value": "tv",
        "playback": "playing",
        "title_key": "fixture",
        "session_id": "fixture",
    }
    await home.send()
    endpoint = address / "api/v1/plugins/luma/settings"

    async def current() -> dict[str, Any]:
        async with session.get(endpoint) as response:
            assert response.status == 200
            return dict(await response.json())

    initial = await current()
    config = configuration(initial["configuration"])
    config["sources"] = {"tv": {"standard": "immersive"}}
    config["lamp_colour"] = {"fields": [{"lamp": "lamp.wohnen", "field": 1}]}
    config["screens"] = {"screen": {"width_cm": 100, "height_cm": 56}}
    async with session.put(
        endpoint,
        headers=MARKER,
        json={
            "plugin": "luma",
            "schema_version": 1,
            "revision": initial["revision"],
            "configuration": config,
        },
    ) as response:
        assert response.status == 200
    for _ in range(3):
        async with session.put(
            address / "api/v1/plugins/luma/active",
            headers=MARKER,
            json={"enabled": True},
        ) as response:
            status = response.status
            if status == 200:
                break
            assert status == 409
        await asyncio.sleep(0.2)
    assert status == 200
    revision = (await current())["revision"]

    directory = os.getenv("LUMA_DIRECTION_SHOTS")
    out = Path(directory) if directory else None
    if out:
        out.mkdir(parents=True, exist_ok=True)

    calls: list[str] = []
    old_picture = False

    async def check_preview(route: Route) -> None:
        request = route.request
        assert request.method == "POST"
        assert request.headers.get("x-kaleido-request") == "1"
        calls.append(request.url.rsplit("/", 1)[-1])
        response = await route.fetch()
        assert response.status == 200
        assert response.headers["cache-control"] == "no-store"
        if old_picture:
            body = await response.json()
            body["captured_at"] = (
                datetime.now(UTC) - timedelta(seconds=25)
            ).isoformat()
            await route.fulfill(response=response, json=body)
        else:
            await route.fulfill(response=response)

    async with async_playwright() as pw:
        browser = await pw.firefox.launch(executable_path=os.getenv("FIREFOX"))
        page = await browser.new_page(locale="de-DE")
        page.set_default_timeout(12000)
        await page.route("**/live-color/*", check_preview)
        try:
            await page.goto(str(address) + "#module/luma")
            await expect(
                page.get_by_text("Farbe und Helligkeit aus dem Bild", exact=True).first
            ).to_be_visible()
            if out:
                for width in (360, 1058, 1920):
                    await page.set_viewport_size({"width": width, "height": 940})
                    for mode in ("light", "dark"):
                        await page.emulate_media(
                            color_scheme="dark" if mode == "dark" else "light",
                            reduced_motion="reduce",
                        )
                        await page.screenshot(
                            path=out / f"uebersicht-immersiv-{width}-{mode}.png",
                            full_page=True,
                            animations="disabled",
                        )
            await page.get_by_role("button", name="Einstellungen", exact=True).click()
            await page.get_by_role(
                "button", name="Licht Tagesphasen, Gruppen und besondere Zeiten"
            ).click()
            await page.get_by_role(
                "button", name="Blickrichtung Bildschirme und Messfelder"
            ).click()
            screen = page.get_by_label("Bildschirm", exact=True)
            canvas = page.get_by_role("img", name="Farbraster vom Bildschirm")
            await expect(screen).to_have_value("screen")
            await expect(canvas).to_be_visible()
            assert await canvas.evaluate(
                "canvas => [...canvas.getContext('2d').getImageData(0,0,1,1).data]"
            ) == [255, 0, 0, 255]
            assert (
                await page.locator(".lu-direction-swatches")
                .get_by_text("100 %", exact=True)
                .count()
                == 6
            )
            assigned = page.locator(".lu-direction-swatches li").filter(
                has_text="1 · Vorn oben"
            )
            await expect(assigned).not_to_contain_text("Keine Farblampe")

            for scene in ("bild", "kein-bild", "altes-bild"):
                old_picture = scene == "altes-bild"
                await screen.select_option("pc" if scene == "kein-bild" else "screen")
                if scene == "kein-bild":
                    await expect(
                        page.get_by_text(
                            "Kein Bild. Wähle eine Farbquelle", exact=False
                        )
                    ).to_be_visible()
                    await expect(canvas).to_have_count(0)
                elif old_picture:
                    await expect(
                        page.get_by_text("Das Bild ist alt.", exact=False)
                    ).to_be_visible()
                    await expect(canvas).to_be_visible()
                for width in (360, 1058, 1920):
                    await page.set_viewport_size({"width": width, "height": 940})
                    for mode in ("light", "dark"):
                        await page.emulate_media(
                            color_scheme="dark" if mode == "dark" else "light",
                            reduced_motion="reduce",
                        )
                        dimensions = await page.evaluate(
                            """() => [document.documentElement, document.querySelector('.lu')]
                                .map(el => el.scrollWidth-el.clientWidth)"""
                        )
                        assert max(dimensions) <= 1, (scene, width, mode, dimensions)
                        if out:
                            await page.screenshot(
                                path=out / f"blickrichtung-{scene}-{width}-{mode}.png",
                                full_page=True,
                                animations="disabled",
                            )

            lamp_calls = len(assistant.calls)
            field = page.get_by_label("Messfeld Links", exact=True)
            field_handle = page.get_by_role(
                "button", name="Messfeld 1 ziehen", exact=True
            )
            before_field = float(await field.input_value())
            await field_handle.press("ArrowRight")
            assert float(await field.input_value()) == pytest.approx(
                before_field + 1, abs=0.1
            )
            await field.fill("22")
            await expect(field).to_have_value("22")
            await page.get_by_label("Bearbeiten").select_option("crop")
            margin = page.get_by_label("Bildrand Links", exact=True)
            handle = page.get_by_role("button", name="Bildrand Links ziehen")
            await handle.press("ArrowRight")
            await expect(margin).to_have_value("4")
            bounds = await handle.bounding_box()
            assert bounds
            x, y = bounds["x"] + bounds["width"] / 2, bounds["y"] + bounds["height"] / 2
            await page.mouse.move(x, y)
            await page.mouse.down()
            await page.mouse.move(x + 25, y, steps=4)
            await page.mouse.up()
            assert int(await margin.input_value()) > 4
            await margin.fill("7")
            await expect(margin).to_have_value("7")
            assert (await current())["revision"] == revision
            assert len(assistant.calls) == lamp_calls

            await page.get_by_role(
                "button", name="Änderungen prüfen", exact=True
            ).click()
            await page.get_by_role("button", name="Jetzt speichern", exact=True).click()
            await expect(
                page.get_by_text("Änderungen gespeichert.", exact=True)
            ).to_be_visible()
            stored = (await current())["configuration"]["screens"]["screen"]
            assert stored["cm"] == [7, 3, 3, 3]
            assert stored["areas"][0][0] == pytest.approx(22 / 94, abs=1e-6)

            # The in-memory host fixture cannot write plugin data tables.
            if os.getenv("LUMA_TEST_DATABASE"):
                scope = page.get_by_label("Ändern für", exact=True)
                await scope.select_option("title")
                await expect(margin).to_have_value("7")
                await margin.fill("4")
                await page.get_by_role(
                    "button", name="Änderungen prüfen", exact=True
                ).click()
                await page.get_by_role(
                    "button", name="Jetzt speichern", exact=True
                ).click()
                await expect(
                    page.get_by_text("Anfrage verarbeitet.", exact=False)
                ).to_be_visible()
                await expect(margin).to_have_value("4")
                await scope.select_option("source")
                await expect(margin).to_have_value("7")

            await page.get_by_role("button", name="Auf Vorgabe zurücksetzen").click()
            await expect(margin).to_have_value("3")
            assert (await current())["configuration"]["screens"]["screen"] == stored
            page.once("dialog", lambda dialog: dialog.accept())
            await page.get_by_role("button", name="Übersicht", exact=True).click()
            await expect(page.locator("main .lu h1")).to_have_text("Übersicht")
            settled = len(calls)
            await asyncio.sleep(1.2)
            assert len(calls) == settled
        finally:
            await browser.close()
