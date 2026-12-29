# Render and verify

Run commands from the repository root. Choose the matching scope below and substitute the lecture number. Quarto leaves obsolete CSS files behind, so remove the affected generated folders first. Review pending edits before cleaning. For an isolated rebuild, copy the current sources, local interpreter setting, inputs and assets to a temporary project without generated folders. Run Quarto there and leave the originals alone.

- After changing `lectures/_theme/` or `lectures/_quarto.yml`, render the full project.
- For a shared input, search for all consumers and render each affected page. For example, Lecture 3 reads Lecture 1 snapshots. Rebuild citing decks after bibliography changes and widget users after changes to shared OJS code.

```sh
# One deck
rm -rf lectures/lecture03/lecture03_files
sleep 15
(cd lectures && quarto render lecture03/lecture03.qmd)
```

```sh
# Landing page
rm -rf lectures/index_files
sleep 15
(cd lectures && quarto render index.qmd)
```

```sh
# Entire project
rm -rf lectures/lecture*/lecture*_files lectures/index_files
sleep 15
(cd lectures && quarto render)
```

The pause gives Dropbox time to finish deleting the old output. Remove conflicted copies only from affected generated folders and rendered HTML. For example, for Lecture 3 use

```sh
find lectures/lecture03/lecture03_files -type f -name '*conflicted copy*' -delete
find lectures/lecture03 -maxdepth 1 -type f -name 'lecture03*conflicted copy*.html' -delete
```

Verify all referenced figures exist. If Dropbox restored stale assets or a figure is missing, wait briefly and cleanly render that deck again.

## Preview

Serve the project with `python3 -m http.server 8765 --bind 127.0.0.1 --directory lectures`. Open `http://127.0.0.1:8765/lecture03/lecture03.html` in a normal tab. Local file URLs can break assets and iframes ignore `#/slide-id` links.

Hard-reload after rendering. A query string refreshes only the HTML. When cell order changes, figure filenames can be reused. Refresh cached images before reloading with this browser console expression.

```js
await Promise.all([...document.images].map(img => fetch(img.src, {cache: "reload"})))
```

## Deck checks

- At 1280×720, visit each affected slide and advance through its fragments. Wait for math and widgets to settle. Check the visible content against the slide bounds on both axes, including labels, tables and equations. Hidden slides give unreliable measurements. Check intentional scrolling on the References slide separately.
- Check assumptions, derivation steps, numerical examples and units. Verify that the interpretation matches the result and that any displayed sample matches its source line.
- Check math, macros, citation keys and reference entries. Confirm pauses reveal in order, links and go-to buttons work, and widgets respond. Inspect `?print-pdf` for one slide per page with all fragments visible.
- Check that `rg -n 'cdn\.jsdelivr' lectures/lecture03/lecture03.html` finds no matches and the browser loads only local resources apart from Google Fonts. Exercise widgets and math while checking requests.
- For migrations, compare against the 2026 PDF and check for leftover Beamer markup using the [migration guide](../../../../MIGRATION_GUIDELINES.md).

MathJax loads from `lectures/_libs/mathjax/tex-chtml.js`. The font path in `lectures/_theme/mathjax-font.html` assumes decks sit one folder below `lectures/`. After upgrading Quarto, verify the local Computer Modern font and math rendering. The known `math.js` error about reading `Config` is harmless when math renders correctly. Install the corresponding local package before switching fonts.
