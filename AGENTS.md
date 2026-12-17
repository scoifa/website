# Website repository

- The site lives under `public/` and uses HTML and CSS with a client-side script for the project page builder. The GitHub Pages workflow publishes that directory under `/website/`.
- Run `python3 scripts/check_site.py` and preview changes with `python3 -m http.server 8080 --bind 127.0.0.1 --directory public`. Verify keyboard navigation, responsive layout, console errors and any new interaction in a clean browser.
- Keep paths relative, design accessible text and controls, and retain the starter’s ability to run as one file. Use the heydamir Unslop skill for visual review when available.
- Publish only verified service availability. Keep credentials and student information out of site files and Git history.
- Make focused local commits. Push an approved feature branch only with the founder’s authorization.
