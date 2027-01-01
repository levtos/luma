"""Firefox coverage for Luma #74 with the installed plugin and synthetic inputs."""

import os
from pathlib import Path
from typing import Any

import pytest
from playwright.async_api import async_playwright, expect
from test_run_through import MARKER, configuration, exercise, until
from test_run_through import database as database


async def test_overview(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, database: dict[str, Any]
) -> None:
    await exercise(False, tmp_path, monkeypatch, database, overview_matrix)


async def overview_matrix(
    session: Any, address: Any, home: Any, assistant: Any
) -> None:
    await until(home.subscribed.is_set, "current Prisma subscription")
    home.truths["media.lead_device"] = {"value": "pc", "playback": "playing"}
    home.truths["media.pc.title_class"] = {"light_look": "immersive"}
    home.truths["room.dark_living"]["lux"] = 3
    home.lamps["lamp.wohnen"]["changes"] = 1
    await home.send()

    async def put(path: str, data: dict[str, Any]) -> None:
        async with session.put(
            address / "api/v1" / path, headers=MARKER, json=data
        ) as reply:
            assert reply.status == 200, (path, reply.status)

    async with session.get(address / "api/v1/plugins/luma/settings") as reply:
        settings = await reply.json()
    await put("plugins/luma/active", {"enabled": True})
    config = configuration(settings["configuration"])
    config["night_path"]["lamps"] = []
    config["lamp_colour"] = {}
    config["light_sources"] |= {"roles": {"winter": "winter"}}
    config["sources"] |= {"tv": {"standard": "immersive"}}
    await put(
        "plugins/luma/settings",
        {
            "plugin": "luma",
            "schema_version": 1,
            "revision": settings["revision"],
            "configuration": config,
        },
    )

    directory = os.getenv("LUMA_OVERVIEW_SHOTS")
    out = Path(directory) if directory else None
    if out:
        out.mkdir(parents=True, exist_ok=True)

    async with async_playwright() as pw:
        browser = await pw.firefox.launch(executable_path=os.getenv("FIREFOX"))
        page = await browser.new_page(locale="de-DE")
        page.set_default_timeout(12000)
        try:
            await page.goto(str(address) + "#module/luma")
            overview = page.get_by_role("button", name="Übersicht", exact=True)
            for scene in (
                "bildquelle",
                "bildquelle-ohne-bild",
                "musik",
                "schalten-aus",
                "lampe-ohne-gruppe",
            ):
                await put("sending", {"enabled": scene != "schalten-aus"})
                lead = {"bildquelle": "tv", "musik": "homepods"}.get(scene, "pc")
                await home.change("media.lead_device", value=lead)
                await overview.click()
                if scene == "musik":
                    await expect(
                        page.get_by_text(
                            "Musik läuft. Das Licht folgt Tagesphase und Jahreszeit."
                        )
                    ).to_be_visible()
                    await expect(
                        page.get_by_text("Lichtwahl:", exact=False)
                    ).to_have_count(0)
                    await expect(
                        page.get_by_text("Mediathek", exact=False)
                    ).to_have_count(0)
                elif scene == "schalten-aus":
                    await expect(
                        page.get_by_text(
                            "Kaleido darf gerade nicht schalten", exact=True
                        )
                    ).to_be_visible()
                    await expect(
                        page.get_by_role("button", name="Zum Schalter")
                    ).to_have_attribute("href", "#status/schalten")
                elif scene == "lampe-ohne-gruppe":
                    await expect(
                        page.get_by_text("Luma steuert diese Lampe nicht", exact=True)
                    ).to_be_visible()
                    await expect(
                        page.get_by_role(
                            "button", name="In eine Lichtgruppe aufnehmen"
                        )
                    ).to_be_visible()
                elif scene == "bildquelle":
                    await expect(
                        page.get_by_text("Fernseher · Wiedergabe", exact=True)
                    ).to_be_visible()
                    await expect(
                        page.get_by_text("Lichtwahl: Immersiv", exact=False)
                    ).to_be_visible()
                    await expect(
                        page.get_by_text("Immersiv wartet", exact=False)
                    ).to_have_count(0)
                else:
                    await expect(
                        page.get_by_text("Lichtwahl: Immersiv", exact=False)
                    ).to_be_visible()
                    await expect(
                        page.get_by_text(
                            "Immersiv wartet auf das Bild vom PC.", exact=False
                        )
                    ).to_be_visible()
                    await expect(
                        page.get_by_text("deshalb läuft die Wintervorlage", exact=False)
                    ).to_be_visible()
                    await expect(
                        page.get_by_text("Prisma → Mediathek → Titel", exact=False)
                    ).to_be_visible()
                    await expect(
                        page.get_by_text("Zuletzt von Luma geschaltet", exact=True)
                    ).to_be_visible()
                    await expect(
                        page.get_by_text("Ohne Lampenlicht wäre es dunkel", exact=True)
                    ).to_be_visible()
                    await expect(
                        page.get_by_role("button", name="Jahreszeit", exact=False)
                    ).to_be_visible()
                for width in (360, 1058, 1920):
                    await page.set_viewport_size({"width": width, "height": 940})
                    for mode in ("light", "dark"):
                        await page.emulate_media(
                            color_scheme=mode, reduced_motion="reduce"
                        )
                        await expect(page.locator("main .lu h1")).to_have_text(
                            "Übersicht"
                        )
                        assert (
                            await page.evaluate("document.documentElement.scrollWidth")
                            == width
                        )
                        if out:
                            await page.screenshot(
                                path=out / f"{scene}-{width}-{mode}.png",
                                full_page=True,
                                animations="disabled",
                            )

            for label, destination in (
                ("Tagesphase", "Tagesphasen"),
                ("Raum dunkel", "Einmessen"),
                ("Jahreszeit", "Anlässe"),
                ("In eine Lichtgruppe aufnehmen", "Lichtgruppen"),
            ):
                tile = page.get_by_role("button", name=label, exact=False).first
                await tile.click()
                await expect(page.locator("main .lu h1")).to_have_text(destination)
                await overview.click()
            await page.get_by_role("button", name="Warum?", exact=True).first.click()
            await expect(page.get_by_role("dialog")).to_contain_text(
                "Licht ohne Lampen: 3 lx"
            )
            await page.keyboard.press("Escape")
            await page.get_by_role("button", name="Einstellungen", exact=True).click()
            await page.get_by_text("Zeiten", exact=True).click()
            await page.locator("main input[type=number]").first.fill("2")
            await expect(
                page.get_by_role("button", name="Änderungen prüfen", exact=True)
            ).to_be_visible()
            page.once("dialog", lambda dialog: dialog.accept())
            await overview.click()
            await expect(page.get_by_text("Aktiv", exact=True)).to_be_visible()
        finally:
            await browser.close()
