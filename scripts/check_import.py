"""LH §4.3, R34: Firefox against image-colors raster.py reference digests."""

import hashlib
import io
import os
import zipfile
from base64 import b64decode
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright


def fixtures():
    for name, w, h in [
        ("portrait", 64, 120),
        ("pattern", 139, 77),
        ("points", 320, 180),
    ]:
        pic = Image.new("RGB", (w, h))
        for y in range(h):
            for x in range(w):
                if name == "portrait":
                    color = (0, 255, 0) if 42 <= y < 78 else (255, 0, 0)
                elif name == "pattern":
                    color = ((x + y) % 2 * 255, x * 7 % 256, y * 11 % 256)
                else:
                    color = (
                        255 if x % 10 == 0 and y % 4 == 0 else 0,
                        255 if x % 8 == 0 and y % 5 == 0 else 0,
                        120,
                    )
                pic.putpixel((x, y), color)
        yield name, pic


expected = {
    "portrait": "76f590ce90509eaad90c2479915bfaf930d2d893116ac63261520e5f4fdede08",
    "pattern": "d77bc9540e7104d926df26ab1ea4956ed5a8243b7b9bd82c2ffa7ca9c0aef575",
    "points": "95408756bd5b7a84414dae316c2c918715a294ad1db13e0bd7693d07df7a6c10",
}

if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.firefox.launch(executable_path=os.getenv("FIREFOX"))
        page = browser.new_page()
        page.set_content("<input type=file>")
        page.add_script_tag(
            content=Path("ui/import.mjs").read_text().replace("export async", "async")
        )
        for name, pic in fixtures():
            buf = io.BytesIO()
            pic.save(buf, format="PNG")
            page.set_input_files(
                "input",
                {
                    "name": name + ".png",
                    "mimeType": "image/png",
                    "buffer": buf.getvalue(),
                },
            )
            data = page.evaluate(
                "async()=> (await importFrames(document.querySelector('input').files))[0]"
            )
            assert hashlib.sha256(b64decode(data)).hexdigest() == expected[name], name
            print(browser.version, name, "OK")
        archive = io.BytesIO()
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
            for i in reversed(range(1000)):
                raw = bytes((n + i if n % 3 else i // 256) % 256 for n in range(1728))
                png = io.BytesIO()
                Image.frombytes("RGB", (32, 18), raw).save(png, format="PNG")
                z.writestr(f"{i + 1}.png", png.getvalue())
        page.set_input_files(
            "input",
            {
                "name": "frames.zip",
                "mimeType": "application/zip",
                "buffer": archive.getvalue(),
            },
        )
        frames = page.evaluate(
            "async()=>importFrames(document.querySelector('input').files)"
        )
        assert len(frames) == 1000
        for i, frame in enumerate(frames):
            assert b64decode(frame) == bytes(
                (n + i if n % 3 else i // 256) % 256 for n in range(1728)
            ), i
        print("1000 PNG 32 × 18 OK")
        browser.close()
