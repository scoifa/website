# SCOIFA website

A static introduction to [SCOIFA](https://github.com/scoifa), an independent
student-run open-source computing collective. It uses HTML and CSS with system
fonts. Service entries distinguish planned work from operational services.

## Preview

From the repository root:

```sh
python3 -m http.server 8080 --bind 127.0.0.1 --directory public
```

Open `http://127.0.0.1:8080`. Check narrow and wide widths, keyboard navigation
including the skip link, and the status and contribution links.

## Serve

Serve only the `public/` directory. It contains the complete site, and the
relative stylesheet URL also works when serving the site under a path prefix.

To preview through Caddy instead, run these from the repository root with
Caddy installed:

```sh
caddy validate --config Caddyfile.example --adapter caddyfile
caddy run --config Caddyfile.example --adapter caddyfile
```

For future NixOS hosting, package `public/` from a pinned revision and set the
Caddy file server root to that package's absolute path. Keep deployment and
listener settings in [infra](https://github.com/scoifa/infra).

## Contribute

Read the [community guidelines](https://github.com/scoifa/.github) before
opening an issue or pull request.

## License

[MIT](LICENSE).
