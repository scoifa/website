"""Check links and assets at the GitHub Pages project path."""

from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urljoin, urlsplit


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.ids = set()
        self.links = []
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if "id" in attrs:
            if attrs["id"] in self.ids:
                raise ValueError(f"duplicate id {attrs['id']!r}")
            self.ids.add(attrs["id"])
        self.links.extend(attrs[key] for key in ("href", "src") if attrs.get(key))


def main():
    public = Path(__file__).resolve().parents[1] / "public"
    if not public.is_dir() or public.is_symlink():
        raise SystemExit("Expected public/ to be a regular directory in the checkout")

    paths = sorted(public.rglob("*"))
    for path in paths:
        if path.is_symlink():
            raise SystemExit(f"Symbolic link in public/: {path.relative_to(public)}")

    prefix = "/website/"
    pages = {
        path.relative_to(public).as_posix(): Page(path.read_text(encoding="utf-8"))
        for path in paths
        if path.suffix == ".html" and path.is_file()
    }
    for entry in ("index.html", "publish/index.html"):
        if entry not in pages:
            raise SystemExit(f"Missing entry page {entry}")

    errors = []
    for filename, page in pages.items():
        for link in page.links:
            if urlsplit(link).scheme or urlsplit(link).netloc:
                continue
            url = urlsplit(urljoin(prefix + filename, link))
            url_path = unquote(url.path)
            if not url_path.startswith(prefix):
                errors.append(f"{filename}: {link!r} leaves the project path")
                continue
            path = url_path[len(prefix):]
            if url_path.endswith("/"):
                path += "index.html"
            if ".." in PurePosixPath(path).parts or not (public / path).is_file():
                errors.append(f"{filename}: {link!r} points to a missing file")
            elif url.fragment and path in pages and unquote(url.fragment) not in pages[path].ids:
                errors.append(f"{filename}: {link!r} points to a missing fragment")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Checked local links and assets for {len(pages)} pages at {prefix}")


if __name__ == "__main__":
    main()
