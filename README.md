# Language and Data Intelligence website

Static site for the LDI group, Department of Informatics, King's College London.

- **Update members:** edit `people.json`, then run `python3 build.py` (no dependencies). Each section is sorted by surname automatically; for a multi-word surname, set `surname`. Commit the regenerated HTML.
- **Add a photo:** save a square JPEG as `img/people/<photo>.jpg`, where `<photo>` is that person's `photo` value in `people.json`, and rebuild. Without one, initials are shown.
- **Update publications:** run `python3 fetch_publications.py` (needs `curl`), then `python3 build.py`. It takes the primary members' publications since `FIRST_YEAR` (set in the script) from King's Pure; to hide an entry, add its title to `EXCLUDE` in the script.
- **Update text:** edit `build.py`, not the generated HTML.
- **Publish:** GitHub Pages, from the root of the `main` branch.
