"""Pictures of the app for the README, from the demo's invented editions: app[-zh]-light.png and app[-zh]-dark.png (a wide
window with a source line open) and app[-zh]-phone.png (an edition, and a story with its earlier days).

    uv run --project ../../.. --with playwright --with pillow python app_shots.py [en] [zh]   (uses the installed Google Chrome)
"""
import contextlib
import io
import sys
import tempfile
import threading
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import Page, sync_playwright

from factpack import demo, reader

OUT = Path(__file__).resolve().parents[1]
DAY = "2026-11-26"


def framed(shots: list[bytes], scale: int, radius: int, gap: int = 28) -> Image.Image:
    """Screens side by side, each with round corners and a hairline, on nothing."""
    ims = [Image.open(io.BytesIO(s)).convert("RGBA") for s in shots]
    sheet = Image.new("RGBA", (sum(i.width for i in ims) + gap * scale * (len(ims) - 1), ims[0].height), (0, 0, 0, 0))
    x = 0
    for im in ims:
        mask = Image.new("L", im.size, 0)
        box = (0, 0, im.width - 1, im.height - 1)
        ImageDraw.Draw(mask).rounded_rectangle(box, radius * scale, fill=255)
        ImageDraw.Draw(im).rounded_rectangle(box, radius * scale, outline=(128, 134, 145, 255), width=scale)
        sheet.paste(im, (x, 0), mask)
        x += im.width + gap * scale
    return sheet


def story(page: Page, url: str, word: str) -> None:
    page.goto(url)
    card = page.locator(".story", has_text=word).first
    page.goto(url + card.locator("h3 a").get_attribute("href"))
    page.locator(".whole").wait_for()


def main() -> None:
    for lang in sys.argv[1:] or ["en", "zh"]:  # one language per process runs them side by side
        suffix = "" if lang == "en" else f"-{lang}"
        with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
            root = Path(tmp)
            with contextlib.redirect_stdout(io.StringIO()):
                assert demo.run(root, color=False, lang=lang) == 0
            server, url, _ = reader.make_server(demo.settings_for(root, lang), root, root / "reader", 0)
            threading.Thread(target=server.serve_forever, daemon=True).start()
            chrome = p.chromium.launch(channel="chrome")
            for scheme in ("light", "dark"):
                page = chrome.new_context(viewport={"width": 1360, "height": 800}, device_scale_factor=2, color_scheme=scheme).new_page()
                page.goto(url)
                page.locator(".story .tick").nth(1).click()
                page.wait_for_timeout(400)
                framed([page.screenshot()], 2, 14).save(OUT / f"app{suffix}-{scheme}.png", optimize=True)
            phone = chrome.new_context(viewport={"width": 390, "height": 960}, device_scale_factor=2, has_touch=True, is_mobile=True).new_page()
            phone.goto(url)
            phone.locator(".story").first.wait_for()
            phone.wait_for_timeout(400)
            first = phone.screenshot()
            story(phone, url, "Lumen")
            phone.locator(".whole .text .tick").first.click()
            phone.locator(".tools").scroll_into_view_if_needed()
            phone.evaluate("scrollTo(0, document.querySelector('.whole .text').getBoundingClientRect().top + scrollY - 24)")
            phone.wait_for_timeout(400)
            framed([first, phone.screenshot()], 2, 28).save(OUT / f"app{suffix}-phone.png", optimize=True)
            server.shutdown()
        print(f"app pictures: {lang}")


if __name__ == "__main__":
    main()
