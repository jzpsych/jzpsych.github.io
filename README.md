# johannes-zimmermann.net

Static personal website served by GitHub Pages from the `main` branch.

- `index.html`, `style.css`: home page and layout.
- `data/publications.json`: publication data (one record per entry).
- `templates/publications.html` and `build.py`: generate `publications.html`.

After changing `data/publications.json`, run `python3 build.py` and commit the regenerated `publications.html`.
