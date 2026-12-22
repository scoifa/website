"""Verify the files served by the public SCOIFA Pages deployment."""

import argparse
import sys
from http.client import HTTPException
from urllib.parse import urljoin, urlsplit
from urllib.request import urlopen

if __package__:
    from .check_site import Page
else:
    from check_site import Page


PUBLIC_BASE = "https://scoifa.github.io/website/"
TIMEOUT_SECONDS = 8
MAX_HTML = 1024 * 1024


def get(url, expected_type, limit):
    with urlopen(url, timeout=TIMEOUT_SECONDS) as response:
        if response.status != 200 or response.geturl() != url:
            raise ValueError(f"expected HTTP 200 at the requested URL, got {response.geturl()}")
        actual_type = response.headers.get_content_type()
        if actual_type != expected_type:
            raise ValueError(f"expected {expected_type}, got {actual_type}")
        return response.read(limit)


def check_page(url, canonical=None, download_url=None):
    body = get(url, "text/html", MAX_HTML + 1)
    if len(body) > MAX_HTML:
        raise ValueError("HTML exceeds the smoke test size limit")
    page = Page(body.decode("utf-8"))
    if not page.language:
        raise ValueError("missing document language")
    if canonical and page.canonical != [canonical]:
        raise ValueError(f"expected canonical URL {canonical}")
    if download_url and not any(
        urljoin(url, href) == download_url and filename == "index.html"
        for href, filename in page.downloads
    ):
        raise ValueError("missing starter download named index.html")


def check_share_image(url):
    if get(url, "image/png", 8) != b"\x89PNG\r\n\x1a\n":
        raise ValueError("missing PNG signature")


def smoke_site(base):
    starter = urljoin(base, "publish/starter/index.html")
    checks = [
        (urljoin(base, path), check_page, {"canonical": urljoin(PUBLIC_BASE, path)})
        for path in ("", "start/", "community/", "docs/", "infrastructure/", "publish/builder/")
    ]
    checks.extend((
        (urljoin(base, "publish/"), check_page, {
            "canonical": urljoin(PUBLIC_BASE, "publish/"), "download_url": starter,
        }),
        (starter, check_page, {}),
        (urljoin(base, "share.png"), check_share_image, {}),
    ))
    passed = True
    for url, check, options in checks:
        try:
            check(url, **options)
            print(f"ok {url}")
        except (OSError, HTTPException, ValueError) as error:
            print(f"{url}: {error}", file=sys.stderr)
            passed = False
    return passed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default=PUBLIC_BASE, help="site URL including the project prefix")
    args = parser.parse_args()
    url = urlsplit(args.base_url)
    if url.scheme not in {"http", "https"} or not url.hostname or url.query or url.fragment:
        parser.error("--base-url must be an HTTP(S) site URL without a query or fragment")
    return 0 if smoke_site(args.base_url.rstrip("/") + "/") else 1


if __name__ == "__main__":
    raise SystemExit(main())
