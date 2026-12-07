# Language and Data Intelligence website

Static site for the LDI group, Department of Informatics, King's College London.

- **Update members:** edit `people.json`, then run `python3 build.py` (no dependencies). Each section is sorted by surname automatically; for a multi-word surname, set `surname`. Commit the regenerated HTML.
- **Add a photo:** save a square JPEG as `img/people/<photo>.jpg`, where `<photo>` is that person's `photo` value in `people.json`, and rebuild. Without one, initials are shown.
- **Update publications:** run `python3 fetch_publications.py` (King's Pure) and `python3 fetch_scholar.py` (Google Scholar; slow on purpose), both need `curl`, then `python3 build.py`. To hide an entry or correct a venue, edit the tables in `publications.py`.
- **Update text:** edit `build.py`, not the generated HTML.
- **Publish:** GitHub Pages, from the root of the `main` branch.
