from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from scripts import smoke_site


BASE = "http://127.0.0.1:8080/website/"
PUBLIC = Path(__file__).resolve().parents[1] / "public"


def local_response(url, expected_type, limit):
    path = PUBLIC / url.removeprefix(BASE)
    if path.is_dir():
        path = path / "index.html"
    return path.read_bytes()[:limit]


class SmokeTests(TestCase):
    def test_launch_routes_under_project_prefix(self):
        output = StringIO()
        with patch.object(smoke_site, "get", local_response), redirect_stdout(output):
            self.assertTrue(smoke_site.smoke_site(BASE))
        for path in ("start/", "community/", "docs/", "infrastructure/", "publish/builder/"):
            self.assertIn(f"ok {BASE}{path}", output.getvalue().splitlines())

    def test_wrong_canonical_reports_route_and_continues(self):
        def wrong_docs(url, expected_type, limit):
            if url == BASE + "docs/":
                return b'<html lang="en"><link rel="canonical" href="https://example.org/">'
            return local_response(url, expected_type, limit)

        output, errors = StringIO(), StringIO()
        with patch.object(smoke_site, "get", wrong_docs), redirect_stdout(output), redirect_stderr(errors):
            self.assertFalse(smoke_site.smoke_site(BASE))
        self.assertIn(BASE + "docs/", errors.getvalue())
        self.assertIn(smoke_site.PUBLIC_BASE + "docs/", errors.getvalue())
        self.assertIn("ok " + BASE + "share.png", output.getvalue())
