"""Capture real packaged-application screens in a scripted Chromium session."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from playwright.sync_api import sync_playwright

binary = Path(sys.argv[1]).resolve()
folder = Path(sys.argv[2]).resolve()
folder.mkdir(exist_ok=True, parents=True)
with tempfile.TemporaryDirectory(dir=Path(".build").resolve()) as data:
    server = subprocess.Popen([binary, "--serve-only"], stdout=subprocess.PIPE, text=True,
                              env=dict(os.environ, XDG_DATA_HOME=data))
    try:
        url = server.stdout.readline().strip()
        assert url.startswith("http://127.0.0.1:"), url
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=os.getenv("CHROMIUM", "/usr/bin/chromium"))
            page = browser.new_page(viewport={"width": 1440, "height": 1000})
            page.goto(url)
            page.get_by_text("Getting started").wait_for()
            page.screenshot(path=folder / "01-first-run.png")
            page.get_by_text("العربية", exact=True).click()
            page.get_by_text("بدء الاستخدام").wait_for()
            assert page.locator("html").get_attribute("dir") == "rtl"
            page.screenshot(path=folder / "02-arabic-rtl.png")
            page.get_by_text("English", exact=True).click()
            page.get_by_text("Run synthetic sample").click()
            page.get_by_text("Edit piece 1").first.click(timeout=30000)
            page.wait_for_selector("#cad polygon")
            page.screenshot(path=folder / "03-synthetic-editor.png")
            browser.close()
            print("Captured first run, Arabic RTL, and synthetic pattern editor from the frozen application.")
    finally:
        server.terminate()
        assert server.wait(timeout=15) == 0
