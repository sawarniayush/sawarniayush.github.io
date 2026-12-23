# Ayush Sawarni’s website

Edit the biography and research interests in `index.md` and the profile links in `_config.yml`. The homepage uses a local Jekyll layout in `_layouts/homepage.html`, styles in `assets/css/homepage.css`, and enhancements in `assets/js/homepage.js`. No remote theme is required.

Preview locally with `bundle exec jekyll serve` and open [the homepage](http://127.0.0.1:4000/).

## News

Add the latest item at the top of `_data/news.yml`. Each entry has a date and a short line of Markdown with optional links. Use `label` to highlight a paper release.

## Managing publications

Edit `publications.bib` to add, update, or remove publications. Pushes to `main` that change the bibliography or the generator trigger a GitHub Actions workflow that regenerates `_includes/publications.md`. Entries appear newest year first, in file order within each year.

Use `abstract` for a full abstract or `summary` for a shorter description. A short abstract links to the full version via `url` or `pdf`. Use `highlight` for awards and `author_note` for author-order notes. These display fields stay out of the copyable citation.

Regenerate the publication list locally after editing the bibliography.

```bash
python3 scripts/generate_publications.py
```

Check that the generated include matches the bibliography without writing to disk.

```bash
python3 scripts/generate_publications.py --check
```

## CV

Edit `scripts/Resume-AyushSawarni.tex`. To build the CV with pdfLaTeX and update the PDF linked from the homepage, run these commands from the repository root.

```bash
latexmk -pdf -outdir=_cv-build scripts/Resume-AyushSawarni.tex
cp _cv-build/Resume-AyushSawarni.pdf assets/files/
```

## Credits

The site originally used [Minimal Light](https://github.com/yaoyao-liu/minimal-light) ([CC0](LICENSE)). The [Latin Modern font license](assets/fonts/latin-modern/LICENSE.txt) accompanies the web fonts.
