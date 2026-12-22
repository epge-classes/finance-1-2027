# Migration Guidelines: 2026 Beamer → 2027 revealjs

How to port a lecture from `../finance-1-2026` (read-only) into this repo's Quarto revealjs setup. Read [AGENTS.md](AGENTS.md) first for the layout, environment, render and publish workflows. The finished reference migration is Econometrics I's `../../Econometrics_I/econometrics-fgv-2026/lectures/lecture00/lecture00.qmd`, until this repo's own lecture 00 is done.

## Sources

| 2026 source | 2027 target | Assets and notes |
|---|---|---|
| `lecture00/lecture0.qmd` | `lecture00/` | `Buzz_Student.png`. Update dates, links (2026 → 2027) and "first time teaching" text |
| `lecture01/lecture01.qmd` | `lecture01/` | Python cells (21); `data/`, `DP_Returns.png`, `salient_days.png` |
| `lecture02/lecture02.qmd` | `lecture02/` | Raw LaTeX (5) |
| `lecture03/lecture03.qmd` | `lecture03/` | Raw LaTeX (10), `mydef`/theorem environments; `chat_gpt_cone.png` |
| `lecture04/lecture04.qmd` | `lecture04/` | Raw LaTeX (7), `mydef`/`prop` environments, one `\pause` |
| `lecture05/lecture05.qmd` | `lecture05/` | Raw LaTeX (10); 4 PNGs |
| `lecture06/lecture06.qmd` | `lecture06/` | 16 PNGs |
| `lecture07/lecture07.qmd` | `lecture07/` | 10 PNGs |
| `lecture08/lecture08.qmd` | `lecture08/` | 13 PNGs |
| `lecture09/lecture09.qmd` | `lecture09/` | Raw LaTeX (5); 4 PNGs (the PDFs in that folder are background reading, not slide assets) |
| `lecture10/lecture10.qmd` | `lecture10/` | Raw LaTeX (4) |
| `lecture11/lecture11.qmd` | `lecture11/` | Python cells; raw LaTeX tables (5); `IWM_vs_SPY_data.csv`, 8 PNGs |
| `lecture12/lecture12.qmd` | `lecture12/` | Python cells; raw LaTeX tables (10); 6 PNGs |
| `lecture13/lecture13.qmd` | `lecture13/` | Raw LaTeX tables (8) |
| `lecture14/lecture14.qmd` | `lecture14/` | Python cells (14); `Factor-List.xlsx`, 6 PNGs |
| `lecture15/lecture15.qmd` | `lecture15/` | Python cell; `Single_vs_Double_Selection.png` |
| `lecture16/lecture16.qmd` | `lecture16/` | Python cell; 4 PNGs |
| `lecture17/lecture17.qmd` | `lecture17/` | Python cells (13); `LW_monthly.csv`; `mydef` environments |
| `lecture18/lecture18.qmd` | `lecture18/` | Python cells (4); reads lecture 17's data, so fix that path |

Each 2026 folder also holds the rendered PDF. Use it to see the intended look, and never render inside the 2026 folder. Skip build leftovers (`*_files/`, `*.quarto_ipynb*`, `.aux`, `.nav`, `.toc`, `.log`, `__pycache__`, conflicted copies).

## Steps

1. **Create the deck.** Write `lectures/lectureNN/lectureNN.qmd` (lecture 0 becomes `lecture00.qmd`) and delete that folder's `.gitkeep`. Copy the data and image files the deck uses into the same folder.
2. **Replace the front matter** with just this (everything else comes from `lectures/_quarto.yml`):
   ```yaml
   ---
   title: "Lecture 12: The Death of CAPM?"
   talkdate: "March 2027"
   bibliography: ../asset_pricing_references.bib   # only if the deck cites
   jupyter: python3                                # only if the deck has code cells
   ---
   ```
   Drop `date:`, `callout-appearance:` and anything Beamer-specific.
3. **Convert every Beamer/LaTeX construct** using the table below. Pay most attention to raw-LaTeX blocks.
4. **Refresh the content for 2027:** dates, the repo URL (`finance-1-2026` → `finance-1-2027`) and anything that says "first time teaching". Mark anything you can't confirm as `[...]{.todo}` and list it for the user. Keep the instructor's voice and jokes. Drop trailing semicolons on bullets. Don't rewrite content beyond that unless asked.
5. **Render and verify** (see the checklist at the end).
6. **Release on the landing page** only when the user says so (see AGENTS.md). Commit only when asked.

## Raw LaTeX gets dropped silently

Revealjs output **silently discards** ```` ```{=latex} ```` blocks: there's no error, the content just disappears. The 2026 decks have about 70, mostly `table`/`tabular` blocks (lectures 11–13), theorem/definition environments and `\vspace`. Convert every one. After rendering, `grep -n '{=latex}' lectures/lectureNN/lectureNN.qmd` must return nothing.

## Construct map

| 2026 (Beamer / LaTeX) | 2027 (revealjs) |
|---|---|
| `\begin{mydef}[Name] … \end{mydef}`, `prop`, `theorem`, `block` | `::: {.thm}` containing `::: {.thmhead}` with `Definition (Name)` / `Proposition` / `Theorem`, followed by the body |
| Key message or "takeaway" block | `::: {.thm .takeaway}` (orange variant) |
| `\pause`, or itemize split by `\pause` | Markdown list with `. . .` between chunks |
| `\only` / `\onslide` | `::: {.fragment}` |
| `\alert{x}` | `[x]{.alert}` |
| An exercise for students | The whole bullet as `[Exercise: …]{.alert}` |
| `\textcolor{FGVBlue}{x}` | `[x]{.fgv}` |
| `\vspace{…}` | `::: {.gap}` + `:::`, or just delete it |
| `\small` / `\footnotesize` / `\scriptsize` | Class on the slide heading: `## Title {.sc92}` (scale from `.sc96` down to `.sc84`) |
| Crowded display math | `## Title {.tightmath}`; wrap one over-wide equation in `::: {.eqfit}` |
| `\begin{center}` | `::: {.center}` |
| Beamer `columns`, or Quarto `::: {.columns align=center}` | `:::: {.columns}` containing `::: {.column width="50%"}` blocks; `.polecol` adds a vertical rule |
| `## {.standout}` + `Questions?` | `## &nbsp; {.standout background-color="var(--slate)" visibility="uncounted"}` then `::: {.standout-body}` containing `Questions?` |
| `# Section` followed by body text | `# Section {visibility="uncounted"}` with nothing under it; move the text to a `##` slide |
| `{.noframenumbering .allowframebreaks}` references slide | `## References {.scrollable visibility="uncounted"}` with `::: {#refs}` + `:::` |
| `\[ … \]`, `equation`, `align*` | `$$ … $$`, `$$\begin{aligned} … \end{aligned}$$` (`cases`/`bmatrix` work inside MathJax as is) |
| `\E`, `\Var`, `\Cov`, … | Defined in `_theme/macros.html`. Add new macros there, not per deck. Check that every macro the 2026 deck uses exists |
| `table` / `tabular` / booktabs | Markdown pipe table (the theme gives it the booktabs look). For a big results table, a PNG of it is acceptable |
| `\label` / `\eqref` | Avoid, or use Quarto's `{#eq-name}` / `@eq-name` |
| `\emoji{…}` | A Unicode emoji character |
| `![](x.png){width=80%}` | Keep; add `fig-alt="…"`. Prefer SVG for new figures |

## Code cells

- **Keep the Python cells and their options** (`#| echo`, `#| warning`, …). Figures render as SVG (`fig-format: svg`).
- **Environment:** the conda env `econometrics_course`, selected through `lectures/_environment.local` (see AGENTS.md). If a deck needs a package the env lacks, ask before installing it, then refresh `environment.yml`.
- **Paths:** load data by relative path from the deck's folder (`pd.read_csv("LW_monthly.csv")`). Replace 2026 `pyprojroot` paths (they assumed the old repo root) with relative ones.
- **Network data:** `yfinance` and similar downloads re-run on every render and can break or drift. Prefer saving a CSV next to the deck with a small download script, as Econometrics I does in lecture 8, and ask the user which way to go.
- **Reproducible randomness:** keep or add `np.random.seed(...)` in any cell that simulates.
- **Figure style:** follow the figure rules in AGENTS.md's style contract (Arial everywhere, full box, inward ticks, a plain `Source:` line instead of grey captions). Copy Lecture 1's `rcParams` block.
- **Widgets:** follow AGENTS.md's "Offline decks" rules (`ojs-local.qmd`, no `ojs_define`).

## Fitting the slides

Revealjs text (29px root at 1280×720) takes more room than Beamer at 11–12pt, so a frame that fit in 2026 may overflow now. Fix it in this order:

1. Trim the words.
2. Split the slide.
3. Apply a `.scNN` class, going no smaller than `.sc84`.

## Verification checklist

Render cleanly (`rm -rf lectureNN/lectureNN_files && quarto render lectureNN/lectureNN.qmd` from `lectures/`), serve with `python3 -m http.server 8765 --directory lectures`, then check:

- [ ] **No overflow.** With the viewport at 1280×720, this returns `[]` in the browser console:
      `[...document.querySelectorAll('.reveal .slides section.slide')].filter(s => s.scrollHeight > s.clientHeight + 2).map(s => s.id)`
- [ ] **No raw LaTeX left.** `grep -nE '\{=latex\}|\\begin\{(mydef|prop|theorem|table|tabular|itemize|columns)\}|\\pause|\\vspace|\\footnotesize|\\scriptsize' lectureNN.qmd` is empty.
- [ ] **Math renders.** No red MathJax errors; the macros work.
- [ ] **Citations resolve.** No `?key` placeholders; the References slide lists every cited paper.
- [ ] **Pauses behave.** Each `. . .` reveals in order, and bullets stay evenly spaced across it.
- [ ] **Links work.** Go-to buttons, `#/slide-id` links and figures all load.
- [ ] **Print view works.** `lectureNN.html?print-pdf` shows one slide per page with every fragment visible.
- [ ] **No `.todo` boxes left**, unless the user knows about them.
- [ ] **Diff checked against the 2026 PDF.** No slide or result went missing.
