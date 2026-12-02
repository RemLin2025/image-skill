"""Render an HTML page to a PNG with headless Chrome (Playwright).

The page must set `window.RENDER_DONE = true` when the frame is final.
Usage: python3 render.py page.html out.png --size 1080x1080 [--scale 2]
"""
import argparse, functools, http.server, os, shutil, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent  # skill dir: served at / (fonts/, node_modules/, lib/)

ap = argparse.ArgumentParser()
ap.add_argument("html"); ap.add_argument("out")
ap.add_argument("--size", default="1080x1080", help="CSS pixels, WxH")
ap.add_argument("--scale", type=float, default=2, help="device pixel ratio (2 = retina-sharp)")
ap.add_argument("--transparent", action="store_true", help="transparent background (page must not paint one)")
ap.add_argument("--timeout", type=int, default=180, help="seconds to wait for RENDER_DONE")
a = ap.parse_args()
w, h = map(int, a.size.lower().split("x"))

# Serve over http so ES-module imports work; the page is copied next to the skill's files.
work = ROOT / ".work"; work.mkdir(exist_ok=True)
page = f"{os.getpid()}.html"  # unique per run so parallel renders don't collide
shutil.copy(a.html, work / page)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(
    type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *_: None}), directory=str(ROOT)))
threading.Thread(target=srv.serve_forever, daemon=True).start()

errors = []
with sync_playwright() as p:
    # Playwright's own Chromium by default; CHROME_PATH or a system Chrome on Linux servers without it.
    exe = os.environ.get("CHROME_PATH") or next((c for c in ["/usr/bin/google-chrome"] if Path(c).exists()), None)
    b = p.chromium.launch(executable_path=exe, args=["--ignore-gpu-blocklist", "--enable-unsafe-swiftshader", "--use-angle=default"])
    pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=a.scale)
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.on("console", lambda m: m.type == "error" and "status of 404" not in m.text and errors.append(m.text))
    pg.on("response", lambda r: r.status >= 400 and not r.url.endswith("favicon.ico") and errors.append(f"HTTP {r.status} {r.url}"))
    pg.goto(f"http://127.0.0.1:{srv.server_port}/.work/{page}")
    try:
        pg.wait_for_function("window.RENDER_DONE === true", timeout=a.timeout * 1000, polling=200)
    except Exception:
        sys.exit("Timed out waiting for window.RENDER_DONE. Errors: " + "; ".join(errors or ["none"]))
    pg.screenshot(path=a.out, omit_background=a.transparent, clip={"x": 0, "y": 0, "width": w, "height": h})
    b.close()
srv.shutdown(); (work / page).unlink()
if errors:
    print("PAGE ERRORS:\n  " + "\n  ".join(errors), file=sys.stderr)
print(f"Saved {a.out} ({int(w * a.scale)}x{int(h * a.scale)})")
