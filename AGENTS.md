# AGENTS.md

Entry point for coding agents working in this repo.

## What this is

Materials for **Finance I, FGV EPGE, 2027**, taught by Raul Riva. It is a quarter-long second-year PhD course in Asset Pricing, hosted in the public repo `epge-classes/finance-1-2027`.

- Lecture slides are **Quarto → revealjs** decks, published with GitHub Pages at <https://epge-classes.github.io/finance-1-2027/>.
- The slide infrastructure (theme, config, landing page, Pages workflow) is copied from Econometrics I 2026 (`../../Econometrics_I/econometrics-fgv-2026`). Keep the two in step when it makes sense, but never write to that repo.
- Last year's course is in `../finance-1-2026` (Quarto → Beamer). **Read it, never write to it:** no edits, no renders, no git commands that change it. Copy anything you need first.
- To port a 2026 lecture, follow **[MIGRATION_GUIDELINES.md](MIGRATION_GUIDELINES.md)**.
- There are no exams and no problem sets. Evaluation is a research proposal, a peer review and a paper presentation. `README.md` is the syllabus.

## Layout

```
README.md                 syllabus, the student-facing course page on GitHub
Topics.md                 tentative topics and reading list, one "### Lecture N: Title" per lecture
Instructions_Research_Proposal.md   authoritative assignment rules (proposal + peer review)
Instructions_Paper_Presentation.md  authoritative assignment rules (presentation)
environment.yml           pinned conda env used to render (shared with Econometrics I)
LICENSE                   CC BY 4.0
.github/workflows/pages.yml   publishes lectures/ to GitHub Pages
lectures/                 Quarto project; its contents become the site root
  _quarto.yml             shared revealjs config (every deck inherits it)
  _environment.local      QUARTO_PYTHON → the conda env (gitignored, machine-specific)
  _theme/
    custom.scss           slide theme (colors, .thm, .signlist, .gotobtn, list spacing, ...)
    landing.scss          landing-page theme (layout, header, lecture list)
    landing-hero.html     landing page only: script that draws the animated header (Rio's skyline)
    title-slide.html      title-slide template (title / presenter / affil / talkdate / venue)
    source-line.lua       filter: a paragraph starting "Source:" gets class .source (small, black)
    fonts.html            Google Fonts <link>: Arimo (Arial fallback) + Fira Mono
    mathjax-font.html     forces the Computer Modern MathJax font and points it at _libs (slides only)
    macros.html           shared math macros: \E \Var \Cov \Corr \Pr \R \N \plim \iid \symbf
  _libs/                  local copies of MathJax and the OJS libraries, so decks work offline (see its README.md)
    mathjax/              MathJax 4.1.3 + the mathjax-tex font; _quarto.yml loads it instead of the CDN
    ojs/                  d3, Plot, Inputs, htl, as loaded by Quarto 1.11
    ojs-local.qmd         include this in any deck with {ojs} cells
  asset_pricing_references.bib   citation source for every deck
  index.qmd               landing page (plain HTML): links + one row per lecture
  lectureNN/lectureNN.qmd one deck per folder, zero-padded 00..18
  lectureNN/PLAN.md       optional plan for building a deck: gitignored, never committed
```

## Python environment

The decks run Python through the conda env **`econometrics_course`**, the same one used by Econometrics I.

- `lectures/_environment.local` sets `QUARTO_PYTHON` to that env's interpreter, so Quarto uses it whatever shell env is active. It's gitignored because the path is machine-specific. If it's missing, recreate it with one line: `QUARTO_PYTHON=<path to env>/bin/python`.
- `environment.yml` is the pinned snapshot of that env. Recreate the env with `conda env create -f environment.yml`.
- **Installing a new package:** install it into `econometrics_course` with conda (prefer conda-forge over pip). Then refresh `environment.yml` with `conda env export -n econometrics_course --no-builds`, keep its header comment, drop the `prefix:` line and commit. The env is shared with Econometrics I, so never upgrade or remove packages without asking.
- Decks with code cells add `jupyter: python3` to their front matter.

## Render

Run from `lectures/`. The rendered output (`*.html` plus the `*_files/` folder) **is committed**, because Pages publishes those files as they are.

```bash
rm -rf lecture03/lecture03_files && quarto render lecture03/lecture03.qmd   # one deck
rm -rf index_files && quarto render index.qmd                               # landing page
```

- **Always delete a page's `_files/` folder before re-rendering.** Quarto never removes superseded `quarto-<hash>.css` files, so they pile up in git.
- **After changing anything in `_theme/` or `_quarto.yml`**, clean and re-render every deck and the landing page (`rm -rf */*_files index_files && quarto render`).
- **Code re-runs on every render.** There's no `freeze`, and caches (`_freeze/`, `.jupyter_cache/`) are gitignored and never committed. A slow deck may opt into `execute: cache: true` in its own front matter, but only when the user asks.
- **Preview over HTTP:** `python3 -m http.server 8765 --directory lectures` (also the `lectures` entry in `.claude/launch.json`). Opening files through `file://` breaks their assets in some viewers.

## Publish

Pushing to `main` publishes. Any push that touches `lectures/**` runs `.github/workflows/pages.yml`, which uploads `lectures/` as the site. The runner doesn't install Quarto or Python; it ships what you committed.

1. Render as above, then commit the source and the rendered output together.
2. `git push origin main`
3. Check it: `gh run list --repo epge-classes/finance-1-2027 --limit 1`, then `gh run watch <id> --exit-status`, then `curl -sI` the page URL.

Page URLs follow the folders: `…/finance-1-2027/lecture03/lecture03.html`. Links to a specific slide work (`#/slide-id`).

**Releasing a lecture:** in `lectures/index.qmd`, replace that row's `[coming soon]{.soon}` with the Slides/PDF link span given in the comment at the top of the file, and fix the folder names. Make the row title match the deck title. The highlighted latest row and the "N of 19 released" count are computed in `landing.scss` from the rows, so there is nothing else to edit. Then re-render `index.qmd` and publish. The PDF link is the deck URL plus `?print-pdf`; students use the browser's Print → Save as PDF, and nobody produces PDF files.

Pages must be set to "GitHub Actions" mode (Settings → Pages → Source). Don't switch it to branch mode.

## Offline decks

Decks must work with no internet connection, so every library comes from `lectures/_libs/`. The only remaining remote request is Google Fonts (Arimo), which matters only where Arial is missing.

- **Math:** `_quarto.yml` loads MathJax from `../_libs/mathjax/tex-chtml.js`, and `mathjax-font.html` points its fonts there. Only the `mathjax-tex` font is stored; switching fonts means adding that font package first.
- **Landing-page math:** the page has none and loads no MathJax. Don't add `$…$` math to `index.qmd`: Quarto then adds a polyfill from a CDN.
- **OJS widgets:** add `{{< include ../_libs/ojs-local.qmd >}}` to the deck. It replaces Quarto's CDN copies of `d3`, `Plot`, `Inputs` and `html`.
- **No `ojs_define`**, and no Jupyter HTML display output (`IPython.display.HTML`): either makes Quarto add RequireJS and jQuery from a CDN. Hand data to OJS as a `<script type="application/json">` printed from a cell with `output: asis` (see `ojs_json` in Lecture 1).
- Built-ins such as `_` (lodash), `aq`, `vl`, `Plotly` or `DuckDB` still load from a CDN; store them in `_libs/` before using them.
- **Check:** after rendering, `grep -c cdn.jsdelivr lectureNN/lectureNN.html` should print 0, and the browser's resource list should show no other host than Google Fonts.

## Slide writing (pedagogy)

These rules come from the 2026 course and still apply.

- Slides are NOT lecture notes. They should be minimal but not sterile, with one core teaching point per slide. Fewer words is better, and a sparse slide is often the right slide.
- Avoid paragraphs; a one-line setup, transition or punchline is fine. Default to 3–6 short bullets. Use 7–9 only on agenda, takeaway, reference or logistics slides.
- Prefer equations over prose when they carry the idea. One main display block is the default; two are fine on derivation or comparison slides.
- Split derivations across slides, one logical step per slide. Never build walls of math.
- **Notation:** never introduce new notation when existing notation covers it. If following a paper, match its notation exactly. Keep notation consistent across slides and lectures.
- **Voice:** keep the local tone (rhetorical questions, exercises, direct phrasing, occasional humor). Don't inject jokes where there are none nearby.
- **Flow patterns:** `# Section {visibility="uncounted"}` dividers, `## Intro` / `## Flight Plan` / `## Our Agenda` openers, `# Part I` … sections, standout question slides, `## Takeaways` / `## Taking Stock` closers, and a final `## References` slide.
- **Closers recap, they don't point ahead:** a Takeaways / Taking Stock slide restates what the lecture showed, as plain bullets. No "Lecture N" pointers there or at the end of bullets elsewhere.

## Citations

- Never hallucinate papers or citations. Prefer entries already in `lectures/asset_pricing_references.bib`. If a paper is missing, leave `TODO: add bib entry for <paper>` and don't invent a bibkey.
- In decks, use Pandoc citations (`@Key`, `[@Key1; @Key2]`). Each citing deck sets `bibliography: ../asset_pricing_references.bib` and ends with `## References {.scrollable visibility="uncounted"}` containing `::: {#refs}` + `:::`.
- In Markdown files (`Topics.md`, `README.md`, instructions), use Markdown links and plain text instead of citations.

## Style contract

- **Colors:** structure `$slate` `#2D3E50` (the Beamer "slateblue"), accent/links `$FGVBlue` `#0072BC`, alerts `#EB811B`, good `#2E7D32`, bad `#C62828`. `$slate` is defined in **both** `custom.scss` and `landing.scss`, so keep them in sync.
- **Fonts:** Arial for text, with Arimo loading only where Arial is missing; Fira Mono for code; Computer Modern for math. Arial has only regular and bold, so weight 600 renders bold.
- **Slides:** 1280×720, no transitions. Slide text is terse, with no trailing semicolons on bullets.
- **Uncounted slides:** every "Questions?" standout slide and every "References" slide carries `visibility="uncounted"`, so they don't inflate the slide count (e.g. `## &nbsp; {.standout background-color="var(--slate)" visibility="uncounted"}`, `## References {visibility="uncounted"}`).
- **Figures (matplotlib):** MATLAB style. Arial for all text, math labels included (`mathtext.fontset: custom` with Arial); a full box (all four spines); ticks pointing inward on all four sides. Lecture 1's `rcParams` block is the reference. Every chart has a y-axis title. Label lines with colored text inside the plot area, in an empty corner, not past its right edge. Observable Plot charts get `Plot.frame()` and a `y.label` to match; the theme centers them.
- **Data sources:** a plain-text line below the figure, `Source: Ken French, through …`, with any citations in it. `_theme/source-line.lua` styles it small and black, citation links included; nothing to add by hand. No small grey caption notes (`{.subcap}`), and no method notes such as "shaded: ±1.96/√T".
- **Build-ups:** to reveal a line on a chart step by step, draw every step's figure with hidden lines at `alpha=0` (same axes and size) and stack them in `::: {.r-stack}` with `.fragment` layers (Lecture 1, slides 6 and 32).
- **Exercises:** a problem posed to students on a slide reads `[Exercise: …]{.alert}`, so the whole prompt is bold orange.
- **Landing page:** links to the repo, the syllabus, Topics.md and the two instruction files on GitHub; none of those get their own page.
- **Landing-page header:** Rio's skyline emerging as the average of noisy price paths. No equations. It plays once on load, in under 3 seconds, then stays still; with reduced motion only the final frame is drawn. Everything is in `landing-hero.html` (settings at the top), with the layout in `landing.scss` (`.hero`). The 860 px breakpoint, where the title moves above the drawing, is set in both files. After changing it, check 320, 390, 640, 860, 861, 1024 and 1280 px. A hidden browser pane throttles the animation, so wait for the last frame before judging it.
- **`[text]{.todo}`** renders as a loud "TODO:" box for facts still to confirm. Never publish a deck that still has one.

## File-specific rules

- **`Topics.md`:** keep the `### Lecture N: Title` format with concise reading bullets. Don't silently restyle older entries.
- **`README.md`:** course-facing logistics. Don't change logistics, evaluation or policy unless asked.
- **Instruction files:** authoritative. Elsewhere, point back to them instead of restating their rules.

## Gotchas

- **Google Fonts rejects the whole CSS URL (HTTP 400)** if you request a weight a family doesn't have. Arimo has no 300. Test a changed URL with `curl`.
- **Font names containing a digit** (e.g. "Source Sans 3") must be written `unquote("\"Name\"")` in SCSS. Quarto's Sass strips the quotes, and the browser then drops the whole declaration.
- **No `url(#id)` in a theme `.scss`.** Quarto reads it as a file to copy and the render fails. Rules that use an SVG filter or clip path go in an HTML include.
- **`mathjax-font.html` depends on Quarto internals** (tested on Quarto 1.10.18 and 1.11.10). After upgrading Quarto, check that math still renders and still loads from `_libs/` (the font path depends on decks sitting one folder below `lectures/`). The console error "Cannot read properties of undefined (reading 'Config')" from `math.js` is a known side effect and harmless.
- **The local preview server lets the browser cache pages.** After a re-render, add a query string (`lecture01.html?v=2`) or hard-reload, or you may check a stale page. A query string refreshes only the HTML: figures are named by cell order (`cell-25-output-1.svg`), so after adding a slide a cached image can show up on the wrong slide. Refetch them too, e.g. `fetch(img.src, {cache: "reload"})` for every image, then reload.
- **Reveal.js ignores `#/slide-id` inside an iframe.** It works in a normal tab.
- **The repo lives in Dropbox, which leaves `* (… conflicted copy …)*` files.** This happens most often right after `rm -rf …_files` and an immediate re-render, and Dropbox can also restore stale figures from the deleted folder. So wait ~15 s after the `rm -rf` before rendering. Always delete conflicted copies (`find . -name "*conflicted copy*" -not -path "./.git/*" -delete`), and never rename, keep or commit them. Afterwards, check that every figure the HTML references exists. If one is missing, wait a few seconds and re-render that deck.
- **Spacing across `. . .` pauses is already fixed** in `custom.scss` ("Stitch lists split by . . ."). Don't add per-slide spacing hacks.

## Guardrails

- Commit and push only when the user asks. Group commits by topic.
- **Never commit lecture plans** (`lectures/lectureNN/PLAN.md` or any other plan file). They are working notes, and `.gitignore` covers `PLAN*.md` and `plan*.md` under `lectures/`. Never force-add one (`git add -f`).
- The repo is **public**. Never commit grades, graded proposals or reviews, or any student data. The 2026 folder holds such files (`Evaluations/`, `*Graded/`, `student_grades.xlsx`): never copy them.
- Preserve the user's own edits. Check `git status` and diffs before overwriting anything.
- Prefer minimal, surgical edits. Don't reorder slides, rewrite content or restyle globally unless asked.
