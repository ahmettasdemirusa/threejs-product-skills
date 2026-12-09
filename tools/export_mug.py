"""Export the demo mug to assets/mug.glb using headless Chrome and three.js' GLTFExporter.

    python tools/export_mug.py

MIT License, Ahmet Tasdemir.
"""
import base64
import os
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = ROOT / "tools" / "export-mug.html"
OUT = ROOT / "assets" / "mug.glb"


def find_chrome():
    if os.environ.get("CHROME"):
        return os.environ["CHROME"]
    for candidate in (
        "google-chrome", "chromium", "chromium-browser",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    ):
        executable = shutil.which(candidate)
        if executable:
            return executable
    sys.exit("Chrome or Chromium not found. Set CHROME to its executable path.")


CHROME = find_chrome()

cmd = [CHROME, "--headless=new", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
       "--virtual-time-budget=30000", "--dump-dom", PAGE.as_uri()]
dom = subprocess.run(cmd, capture_output=True, timeout=180).stdout.decode("utf-8", "replace")
if "@@GLB@@" not in dom:
    sys.exit("Export failed:\n" + dom[-1500:])
data = "".join(dom.split("@@GLB@@", 1)[1].split("@@END@@", 1)[0].split())
OUT.parent.mkdir(exist_ok=True)
OUT.write_bytes(base64.b64decode(data))
print("wrote %s (%.1f KB)" % (OUT.relative_to(ROOT), OUT.stat().st_size / 1024))
