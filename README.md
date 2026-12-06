# Language and Data Intelligence website

Static site for the LDI group, Department of Informatics, King's College London.

- **Update members:** edit `people.json`, then run `python3 build.py` (no dependencies). Each section is sorted by surname automatically; for a multi-word surname, set `surname`. Commit the regenerated HTML.
- **Add a photo:** save a square JPEG as `img/people/<photo>.jpg`, where `<photo>` is that person's `photo` value in `people.json`, and rebuild. Without one, initials are shown.
- **Update text:** edit `build.py`, not the generated HTML.
- **Publish:** GitHub Pages, from the root of the `main` branch.
