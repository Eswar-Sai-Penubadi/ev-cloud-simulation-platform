"""Capture a local demo after CI verifies the sample data and the application."""

from pathlib import Path
from playwright.sync_api import sync_playwright

out = Path("demo")
out.mkdir(exist_ok=True)
with sync_playwright() as engine:
    browser = engine.chromium.launch()
    ctx = browser.new_context(viewport={"width": 1440, "height": 980})
    page = ctx.new_page()
    page.set_default_timeout(60000)
    page.goto("http://127.0.0.1:5173")
    page.locator("tr .badge.completed").first.click()
    page.locator(".results-panel").wait_for()
    page.wait_for_timeout(1500)
    page.screenshot(path=out / "dashboard.png", full_page=True)
    ctx.close()
    browser.close()
