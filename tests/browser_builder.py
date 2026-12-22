"""Exercise the Pages-prefixed builder and its actual downloads in Chromium."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
from threading import Thread
from unittest import TestCase, main

from playwright.sync_api import expect, sync_playwright


TITLE = "नदी Atlas — 水 & <trees> 🌳"
SUMMARY = "Café «मिट्टी» • A&B < 3 — an imaginary field guide."
ABOUT = "First line: São Paulo\nदूसरी पंक्ति & <leaves>\n\n最後の行"
TRY = "Choose a leaf.\nSketch its veins & compare."


class BuilderDownload(TestCase):
    def check_content(self, document, about, instructions):
        expect(document.locator("h1")).to_have_text(TITLE)
        self.assertEqual(document.locator("header > p").first.inner_text(), SUMMARY)
        for selector, value in (("#project", about), ("#try", instructions)):
            heading = document.locator(selector)
            if value:
                expect(heading).to_be_visible()
                self.assertEqual(document.locator(f"{selector} + p").inner_text(), value)
            else:
                expect(heading).to_be_hidden()
        link = document.get_by_role("link", name="Try the project")
        if instructions:
            expect(link).to_be_visible()
            expect(link).to_have_attribute("href", "#try")
        else:
            expect(link).to_be_hidden()
        return document.locator("main").inner_text()

    def test_preview_matches_offline_downloads(self):
        with TemporaryDirectory() as temp, sync_playwright() as playwright:
            root = Path(temp)
            copytree(Path(__file__).resolve().parents[1] / "public", root / "website")
            handler = partial(SimpleHTTPRequestHandler, directory=temp)
            with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
                Thread(target=server.serve_forever, daemon=True).start()
                browser = playwright.chromium.launch()
                try:
                    self.exercise_builder(browser, server.server_port, root)
                finally:
                    server.shutdown()
                    browser.close()

    def exercise_builder(self, browser, port, root):
        print(f"Chromium {browser.version}")
        page = browser.new_page()
        page.goto(f"http://127.0.0.1:{port}/website/publish/builder/")
        page.get_by_label("Project name").fill(TITLE)
        page.get_by_label("Short description").fill(SUMMARY)
        preview = page.frame_locator("#builder-preview")
        page.context.set_offline(True)
        for about, instructions in [("", ""), (ABOUT, ""), ("", TRY), (ABOUT, TRY)]:
            with self.subTest(about=bool(about), instructions=bool(instructions)):
                page.get_by_label("About the project").fill(about)
                page.get_by_label("Try it").fill(instructions)
                visible = self.check_content(preview, about, instructions)
                with page.expect_download() as event:
                    page.get_by_role("button", name="Download index.html").click()
                self.assertEqual(event.value.suggested_filename, "index.html")
                path = root / "index.html"
                event.value.save_as(path)
                self.assertIn("MIT License", path.read_text(encoding="utf-8"))
                offline = browser.new_context(offline=True)
                try:
                    saved = offline.new_page()
                    saved.goto(path.as_uri())
                    self.assertEqual(saved.title(), TITLE)
                    self.assertEqual(self.check_content(saved, about, instructions), visible)
                finally:
                    offline.close()


if __name__ == "__main__":
    main()
