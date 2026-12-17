from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
from unittest import TestCase

from scripts.check_site import check_site


class SiteChecks(TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.public = Path(scratch.name) / "public"
        copytree(Path(__file__).resolve().parents[1] / "public", self.public)

    def insert_in_starter(self, html):
        starter = self.public / "publish/starter/index.html"
        page = starter.read_text(encoding="utf-8")
        starter.write_text(page.replace("</body>", html + "\n</body>", 1), encoding="utf-8")

    def test_current_pages_pass_with_an_inline_starter_asset(self):
        self.insert_in_starter('<img src="data:image/png;base64,AA==" alt="">')
        with redirect_stdout(StringIO()):
            check_site(self.public)

    def test_missing_document_language_is_reported(self):
        home = self.public / "index.html"
        page = home.read_text(encoding="utf-8")
        home.write_text(page.replace(' lang="en"', "", 1), encoding="utf-8")
        with self.assertRaisesRegex(SystemExit, "index.html: set a document language"):
            check_site(self.public)

    def test_starter_external_script_and_existing_local_image_are_reported(self):
        self.insert_in_starter(
            '<script src="https://example.com/app.js"></script>'
            '<img src="../../share.png" alt="">'
        )
        with self.assertRaises(SystemExit) as failure:
            check_site(self.public)
        message = str(failure.exception)
        self.assertIn("src='https://example.com/app.js' must use one inline data URL", message)
        self.assertIn("src='../../share.png' must use one inline data URL", message)

    def test_starter_css_rejects_import_and_relative_asset(self):
        self.insert_in_starter(
            '<style>@import "https://example.com/extra.css";</style>'
            '<div style="background: url(../../share.png)"></div>'
        )
        with self.assertRaises(SystemExit) as failure:
            check_site(self.public)
        self.assertIn("CSS @import", str(failure.exception))
        self.assertIn("CSS url('../../share.png')", str(failure.exception))

    def test_starter_css_allows_data_fragments_and_ignores_literal_text(self):
        self.insert_in_starter(
            '<style>/* url(remote.png) */ p::after { content: "url(remote.png)"; }'
            'p { filter: url(#mask); }</style>'
            '<div style="background: url(data:image/png;base64,AA==)"></div>'
        )
        with redirect_stdout(StringIO()):
            check_site(self.public)

    def test_starter_css_recognizes_escaped_url_function(self):
        self.insert_in_starter(r'<style>p { background: u\72l("elsewhere.png"); }</style>')
        with self.assertRaisesRegex(SystemExit, "CSS url.*elsewhere.png"):
            check_site(self.public)
