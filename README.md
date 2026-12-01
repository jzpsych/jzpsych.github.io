# johannes-zimmermann.net

Static personal website served by GitHub Pages from the `main` branch.

- `index.html`, `style.css`: home page and layout.
- `data/publications.json`: publication data (one record per entry).
- `templates/publications.html` and `build.py`: generate `publications.html`.

To update the list: `python3 update_data.py path/to/publikationen.json` copies the publication database into `data/publications.json`; then run `python3 build.py` and commit both files. Manuscripts under review appear only when a preprint link is available. Abstracts are shown folded under each entry; the search field filters authors, titles and abstracts.
