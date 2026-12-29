# Landing page and publication

## Landing page

Keep `lectures/index.qmd` as plain HTML with links to the GitHub repository, syllabus, topics and both assignment instructions. Avoid inline math because Quarto adds a remote polyfill.

The hero shows noisy price paths averaging into Rio's skyline. Keep it equation-free. It plays once in under three seconds, then holds the final frame. Reduced motion shows only that frame. The animation settings are in `lectures/_theme/landing-hero.html` and layout is in `lectures/_theme/landing.scss`. Keep the 860 px breakpoint synchronized. After hero changes, inspect the final frame at widths 320, 390, 640, 860, 861, 1024 and 1280 px. Hidden tabs can throttle playback.

## Release a lecture

Only when requested, replace the lecture's `[coming soon]{.soon}` in `lectures/index.qmd` with the link span in its opening comment. Update both paths and match the title to the deck. The stylesheet computes the latest highlight and released count from the rows. Use `?print-pdf` for the PDF link so students can print to PDF in their browser.

Follow [Render and verify](render.md) for the deck and landing page. Check both links, the highlighted row and the count. Resolve all `.todo` boxes before publication.

## Publish when authorized

GitHub Pages serves the rendered `lectures/` directory through GitHub Actions. A push to `main` touching that directory or `.github/workflows/pages.yml` publishes it. The workflow also supports manual dispatch. Keep Pages set to GitHub Actions.

Commit only when requested, grouping the affected sources and rendered HTML and `*_files/` together. Push only with explicit authorization. After `git push origin main`, allow time for the new Pages run to appear. If the latest run predates the push, list runs again.

```sh
gh run list --repo epge-classes/finance-1-2027 --workflow pages.yml --branch main --limit 1
gh run watch RUN_ID --repo epge-classes/finance-1-2027 --exit-status
```

Substitute the displayed run ID. Confirm the published page responds and displays the requested changes at `https://epge-classes.github.io/finance-1-2027/` or the corresponding deck path, such as `lecture03/lecture03.html`.
