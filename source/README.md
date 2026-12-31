# Portfolio source

Run `python source/build.py` from the repository root with Python 3.10 or newer. The checked-in HTML is served directly by GitHub Pages. Preview from the root with `python -m http.server 8192 --bind 127.0.0.1`. Use the HTTP URL so that links beginning with a slash resolve correctly.

## Editing

- Edit the two UTF-8 text files in this folder. The FEATURED tuple in build.py sets the homepage, next-project order and sitemap. Other entries retain their bilingual URLs with noindex and stay out of the gallery. A blank line separates entries.
- The first line has five fields separated by ` / `. Give the slug, category key, English status, Chinese status and tools.
- Each of the next five lines has English and Chinese text separated by `|`. These hold the title, short description, question, approach and limitations.
- Add a cover in `assets/covers/<slug>.webp` with an 8:5 aspect ratio. Cobbl has a separate map preview.
- The generator also owns About, CV, navigation, paired language URLs and the sitemap. Keep the generated pages in the same commit as the source. Remove stale directories in both editions if a slug is retired.
- The airflow comparison uses counts from layout D in the 7.5 m domain. The four other examples use illustrative data in `assets/exhibit.js`. The home page sculpture is rendered in `assets/sculpture.js` with a static fallback.
- The Cobbl detail page uses three synthesized WAV files from the demo manifest. Use an HTTP server supporting byte ranges to test seeking. The sound map under `cobbl-shanghai/` is a separate deployment and is never written by this generator.

## Checks

Check both home pages, filters, search, list view, language switching, project links, the five sliders, the live map link and one-page CV printing in both languages. Check that the text and links still work without JavaScript. Verify the working tree after rebuilding to catch unintended generated changes.

## Project index

The catalog reader validates the two files together before generation. Use lowercase letters, numbers and single internal hyphens for slugs. Errors include the filename and entry number. The builder skips writes when text is unchanged. Run `python -B -m unittest discover -s source` to check the catalog and generated links.

Both editions search English and Chinese titles, summaries, status and tools. The parameters `topic`, `view` and `q` retain the current selection. Try `/zh/?topic=sound&view=list&q=JUCE#work`, open Humloom, switch language, then use the back link. It should return to the same card with one visible result. Escape closes search while preserving the category. Clearing an empty result restores all projects in the current view.
