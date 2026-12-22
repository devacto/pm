# /// script
# requires-python = ">=3.12"
# dependencies = ["playwright>=1.49", "pillow>=11"]
# ///
"""Take one screenshot for the Tools section and save it as a small WebP.

    uv run command-centre/shot.py page  <url> <out.webp> [--full] [--selector CSS] [--wait MS]
                                        [--width 1440] [--height 900] [--scroll PX]
                                        [--click TEXT]... [--hide CSS]... [--dark]
    uv run command-centre/shot.py image <url-or-file> <out.webp>
    uv run command-centre/shot.py video <url> <out.webp> --at SECONDS

`page` opens the address in a headless browser and saves what a visitor sees. It uses this
machine's Chrome when there is one, and otherwise Playwright's own Chromium
(`uv run --with playwright playwright install chromium`, once).
`image` fetches a picture the vendor publishes (or reads a local file) and converts it.
`video` saves one frame of a public video, through yt-dlp and ffmpeg.

Every output is at most 1600 px wide and 4000 px tall. The script prints the size so the
caller can keep to the budget. What is fetched is untrusted: it is only ever decoded as an
image, never run.
"""

from __future__ import annotations

import argparse
import io
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

from PIL import Image

MAX_W, MAX_H = 1600, 4000
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36")
# Buttons that close a cookie notice. Tried in order; a miss is not an error.
CONSENT = [
    "#onetrust-accept-btn-handler", "#truste-consent-button", "#CybotCookiebotDialogBodyLevelButtonLevelOptinAllowAll",
    "#CybotCookiebotDialogBodyButtonAccept", "button#accept-recommended-btn-handler", "[data-testid='uc-accept-all-button']",
    "button:has-text('Accept all')", "button:has-text('Accept All')", "button:has-text('Allow all')",
    "button:has-text('Accept cookies')", "button:has-text('I agree')", "button:has-text('Agree')",
    "button:has-text('Got it')", "button:has-text('Alle akzeptieren')", "button:has-text('Accept')",
]


def save(img: Image.Image, out: Path) -> None:
    img = img.convert("RGB")
    if img.width > MAX_W:
        img = img.resize((MAX_W, round(img.height * MAX_W / img.width)), Image.LANCZOS)
    if img.height > MAX_H:
        img = img.crop((0, 0, img.width, MAX_H))
    out.parent.mkdir(parents=True, exist_ok=True)
    quality = 80
    while True:
        buf = io.BytesIO()
        img.save(buf, "WEBP", quality=quality, method=6)
        if buf.tell() <= 320_000 or quality <= 50:
            break
        quality -= 10
    out.write_bytes(buf.getvalue())
    print(f"{out}  {img.width}x{img.height}  {buf.tell() / 1000:.0f} kB  q{quality}")


def launch(p):
    """Chrome if it is installed, otherwise the Chromium that Playwright downloads."""
    try:
        return p.chromium.launch(channel="chrome", headless=True)
    except Exception:
        pass
    try:
        return p.chromium.launch(headless=True)
    except Exception as err:
        sys.exit("error: no browser to take the screenshot with. Install one with: "
                 f"uv run --with playwright playwright install chromium ({type(err).__name__})")


def page(args) -> None:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = launch(p)
        ctx = browser.new_context(
            viewport={"width": args.width, "height": args.height}, user_agent=UA, locale="en-US",
            color_scheme="dark" if args.dark else "light", device_scale_factor=1,
        )
        tab = ctx.new_page()
        try:
            tab.goto(args.url, wait_until="domcontentloaded", timeout=60_000)
        except Exception as err:  # a slow tracker must not lose the screenshot
            print(f"warn: {type(err).__name__} while loading; capturing what is there", file=sys.stderr)
        try:
            tab.wait_for_load_state("networkidle", timeout=15_000)
        except Exception:
            pass
        for sel in CONSENT:
            try:
                btn = tab.locator(sel).first
                if btn.is_visible(timeout=300):
                    btn.click(timeout=1500)
                    tab.wait_for_timeout(600)
                    break
            except Exception:
                continue
        for text in args.click or []:
            try:
                tab.get_by_text(text, exact=False).first.click(timeout=5000)
                tab.wait_for_timeout(1200)
            except Exception as err:
                print(f"warn: could not click {text!r}: {type(err).__name__}", file=sys.stderr)
        for sel in args.hide or []:
            tab.add_style_tag(content=f"{sel}{{display:none!important}}")
        if args.scroll:
            tab.evaluate("y => window.scrollTo(0, y)", args.scroll)
        tab.wait_for_timeout(args.wait)
        if args.selector:
            data = tab.locator(args.selector).first.screenshot(timeout=15_000)
        else:
            data = tab.screenshot(full_page=args.full)
        print(f"title: {tab.title()!r}  final url: {tab.url}")
        browser.close()
    save(Image.open(io.BytesIO(data)), Path(args.out))


def image(args) -> None:
    src = args.url
    if src.startswith(("http://", "https://")):
        req = urllib.request.Request(src, headers={"User-Agent": UA, "Accept": "image/*,*/*"})
        with urllib.request.urlopen(req, timeout=60) as res:
            data = res.read(40_000_000)
    else:
        data = Path(src).read_bytes()
    img = Image.open(io.BytesIO(data))
    img.seek(0)  # first frame of an animation
    save(img, Path(args.out))


def video(args) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        frame = Path(tmp) / "frame.png"
        direct = subprocess.run(
            ["yt-dlp", "-g", "-f", "bv*[height<=1080]/b[height<=1080]/b", "--", args.url],
            capture_output=True, text=True, timeout=120,
        )
        if direct.returncode != 0 or not direct.stdout.strip():
            sys.exit(f"error: yt-dlp could not resolve the video: {direct.stderr.strip()[-300:]}")
        stream = direct.stdout.strip().splitlines()[0]
        got = subprocess.run(
            ["ffmpeg", "-loglevel", "error", "-ss", str(args.at), "-i", stream, "-frames:v", "1", "-y", str(frame)],
            capture_output=True, text=True, timeout=180,
        )
        if got.returncode != 0 or not frame.exists():
            sys.exit(f"error: ffmpeg could not read a frame: {got.stderr.strip()[-300:]}")
        save(Image.open(frame), Path(args.out))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    pg = sub.add_parser("page")
    pg.add_argument("url")
    pg.add_argument("out")
    pg.add_argument("--full", action="store_true")
    pg.add_argument("--selector")
    pg.add_argument("--wait", type=int, default=1500)
    pg.add_argument("--width", type=int, default=1440)
    pg.add_argument("--height", type=int, default=900)
    pg.add_argument("--scroll", type=int, default=0)
    pg.add_argument("--click", action="append")
    pg.add_argument("--hide", action="append")
    pg.add_argument("--dark", action="store_true")
    pg.set_defaults(run=page)
    im = sub.add_parser("image")
    im.add_argument("url")
    im.add_argument("out")
    im.set_defaults(run=image)
    vd = sub.add_parser("video")
    vd.add_argument("url")
    vd.add_argument("out")
    vd.add_argument("--at", type=float, required=True)
    vd.set_defaults(run=video)
    args = parser.parse_args()
    if not args.out.endswith(".webp"):
        sys.exit("error: the output file must end in .webp")
    args.run(args)


if __name__ == "__main__":
    main()
