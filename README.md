# SCOIFA website

A static introduction to [SCOIFA](https://github.com/scoifa), an independent
student-run open-source computing collective. It uses HTML and CSS with system
fonts and includes a guide to publishing student project sites under students’
own GitHub accounts. The [project page builder](public/publish/builder/index.html)
uses a small browser script to customize and preview the starter locally. The
[starter page](public/publish/starter/index.html)
works as a single downloadable HTML file with its styles included.

## Preview

From the repository root:

```sh
python3 -m http.server 8080 --bind 127.0.0.1 --directory public
```

Open `http://127.0.0.1:8080`. Check narrow and wide widths and keyboard
navigation, including the skip link. Use Tab and Shift+Tab across the home
page, guide and starter. Activate the guide step links and expandable example,
then check that the code example can scroll while focused. Use the starter’s
**Try the project** link in a browser opened on the downloaded file.

Repeat the [screen reader, zoom, mobile and print checks](tests/accessibility.md)
after changing guide content or typography.

In the builder, edit the sample, try clearing an optional section, and
download `index.html`. Open the download offline and verify that it matches
the preview and retains the starter license comment. Try text containing
`<` and `&` to check that the preview displays it literally.

Run `python3 scripts/check_site.py` to check document language, local assets,
links and fragments under the Pages project path. Run
`python3 -B -m unittest discover -s tests -v` for the regression fixtures. The
checker also verifies the `index.html` download and requires inline data URLs
for HTML assets in the starter. Starter CSS can use data URLs and same-page
fragments. Keep stylesheet rules in the file. After changing the starter,
download it from the guide and open it offline in a browser.
Use regular files in `public/`. The check rejects symbolic links before
the Pages action prepares the site artifact.

## Check builder downloads in Chromium

Run the optional browser check from the repository root with Python 3 and
a temporary virtual environment. Only the test needs Playwright.

```sh
venv=$(mktemp -d)
python3 -m venv "$venv"
"$venv/bin/python" -m pip install playwright
"$venv/bin/python" -m playwright install --only-shell chromium
"$venv/bin/python" tests/browser_builder.py -v
```

The test serves a temporary copy under `/website/` on loopback. It loads
the sample, switches offline, then fills in fictional Unicode text and
multiline paragraphs. With neither, either and both optional fields set,
it checks the visible sections and **Try the project** link, downloads
`index.html` and compares its rendered text with the preview in a fresh
offline browser context. The server and temporary site close automatically.
Remove the temporary virtual environment when finished.

## Publish

The public site is deployed to [GitHub Pages](https://scoifa.github.io/website/).
A maintainer selects **GitHub Actions** under **Settings → Pages** once.
The [Website workflow](.github/workflows/pages.yml) checks pull requests and
publishes `public/` from `main`. The `github-pages` environment allows
deployments from the `main` branch. Keep asset and page links relative so
the site works under `/website/` and in local previews.

After a change lands, check the Website run in **Actions**, open the live
home page and publishing guide, and check that the stylesheet loads. If
a deployment breaks, revert the source commit on `main` and verify the
replacement deployment. If Pages is unavailable, the source and preview
command remain usable from a clone.

Run `python3 -B scripts/smoke_site.py` to check the deployed home page,
Start here, Community, Docs, Infrastructure, publishing guide, builder,
starter download and share image without credentials. Pass
`--base-url http://127.0.0.1:8080/` against the local preview. To also
exercise the Pages prefix, serve a directory containing a copy of `public`
named `website` and pass `--base-url http://127.0.0.1:8080/website/`.
The check expects production canonical URLs even on local copies.

See [GitHub’s Pages workflow documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)
for the repository settings and required permissions.

## Preview with Caddy

To preview through Caddy instead, run these from the repository root with
Caddy installed:

```sh
caddy validate --config Caddyfile.example --adapter caddyfile
caddy run --config Caddyfile.example --adapter caddyfile
```

## Contribute

Read the [community guidelines](https://github.com/scoifa/.github) before
opening an issue or pull request. See the [website identity guide](art/identity.md)
for the wordmark, accessible colors and share card source.

## License

[MIT](LICENSE).
