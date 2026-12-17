"""Check links, assets and the starter download at the GitHub Pages project path."""

from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urljoin, urlsplit

if __package__:
    from .offline_css import offline_css_errors
else:
    from offline_css import offline_css_errors


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.ids = set()
        self.links = []
        self.downloads = []
        self.canonical = []
        self.language = ""
        self.resources = []
        self.styles = []
        self.style_block = None
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "html":
            self.language = (attrs.get("lang") or "").strip()
        if "id" in attrs:
            if attrs["id"] in self.ids:
                raise ValueError(f"duplicate id {attrs['id']!r}")
            self.ids.add(attrs["id"])
        self.links.extend(attrs[key] for key in ("href", "src") if attrs.get(key))
        href = attrs.get("href")
        if tag == "link" and "canonical" in (attrs.get("rel") or "").lower().split():
            self.canonical.append(href)
        if tag == "a" and href and "download" in attrs:
            self.downloads.append((href, attrs["download"]))
        if attrs.get("style"):
            self.styles.append(attrs["style"])
        if tag == "style":
            self.style_block = []
        for key in ("src", "srcset", "poster"):
            if attrs.get(key):
                self.resources.append((key, attrs[key]))
        if tag == "link" and href:
            self.resources.append(("href", href))
        if tag == "object" and attrs.get("data"):
            self.resources.append(("data", attrs["data"]))

    def handle_data(self, data):
        if self.style_block is not None:
            self.style_block.append(data)

    def handle_endtag(self, tag):
        if tag == "style" and self.style_block is not None:
            self.styles.append("".join(self.style_block))
            self.style_block = None


def check_site(public):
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
    guide = "publish/index.html"
    starter = "publish/starter/index.html"
    for entry in ("index.html", guide, starter):
        if entry not in pages:
            raise SystemExit(f"Missing entry page {entry}")

    errors = []
    if not any(
        urljoin(prefix + guide, href) == prefix + starter and filename == "index.html"
        for href, filename in pages[guide].downloads
    ):
        errors.append(f"{guide}: expected a download of the starter named index.html")
    for attr, resource in pages[starter].resources:
        if attr == "srcset":
            errors.append(f"{starter}: use one inline data URL in src instead of srcset")
        elif urlsplit(resource).scheme != "data":
            errors.append(f"{starter}: {attr}={resource!r} must use one inline data URL")
    for style in pages[starter].styles:
        errors.extend(f"{starter}: {error}" for error in offline_css_errors(style))

    for filename, page in pages.items():
        if not page.language:
            errors.append(f"{filename}: set a document language on the html element")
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
    check_site(Path(__file__).resolve().parents[1] / "public")
