# Migration Guidelines: 2026 Beamer → 2027 revealjs

Use [AGENTS.md](AGENTS.md) for repository rules and [finance-slides](.agents/skills/finance-slides/SKILL.md) for deck structure, style and the build workflow. This guide maps the 2026 sources to this year's decks. Paths in the first column are relative to `../finance-1-2026/`. Targets are relative to `lectures/`.

The table inventories the old course. Copy only material actually used in the new deck. Read the original QMD and rendered PDF in place. Never edit or render in the 2026 tree. The 2027 order differs from 2026 in one place: the consumption block (2026 Lectures 5 to 10) comes right after Lecture 3 as Lectures 4 to 9, and the beta representation (2026 Lecture 4) follows it as Lecture 10.

## Sources

| 2026 source | 2027 target | Assets and notes |
|---|---|---|
| `lecture00/lecture0.qmd` | `lecture00/` | `Buzz_Student.png`. Update dates, links (2026 → 2027) and "first time teaching" text |
| `lecture01/lecture01.qmd` | `lecture01/` | Python cells (21); `data/`, `DP_Returns.png`, `salient_days.png` |
| `lecture02/lecture02.qmd` | `lecture02/` | Raw LaTeX (5) |
| `lecture03/lecture03.qmd` | `lecture03/` | Raw LaTeX (10), `mydef`/theorem environments; `chat_gpt_cone.png` |
| `lecture04/lecture04.qmd` | `lecture10/` | Raw LaTeX (7), `mydef`/`prop` environments, one `\pause` |
| `lecture05/lecture05.qmd` | `lecture04/` | Raw LaTeX (10); 4 PNGs |
| `lecture06/lecture06.qmd` | `lecture05/` | 16 PNGs |
| `lecture07/lecture07.qmd` | `lecture06/` | 10 PNGs |
| `lecture08/lecture08.qmd` | `lecture07/` | 13 PNGs |
| `lecture09/lecture09.qmd` | `lecture08/` | Raw LaTeX (5); 4 PNGs (the PDFs in that folder are background reading, not slide assets) |
| `lecture10/lecture10.qmd` | `lecture09/` | Raw LaTeX (4) |
| `lecture11/lecture11.qmd` | `lecture11/` | Python cells; raw LaTeX tables (5); `IWM_vs_SPY_data.csv`, 8 PNGs |
| `lecture12/lecture12.qmd` | `lecture12/` | Python cells; raw LaTeX tables (10); 6 PNGs |
| `lecture13/lecture13.qmd` | `lecture13/` | Raw LaTeX tables (8) |
| `lecture14/lecture14.qmd` | `lecture14/` | Python cells (14); `Factor-List.xlsx`, 6 PNGs |
| `lecture15/lecture15.qmd` | `lecture15/` | Python cell; `Single_vs_Double_Selection.png` |
| `lecture16/lecture16.qmd` | `lecture16/` | Python cell; 4 PNGs |
| `lecture17/lecture17.qmd` | `lecture17/` | Python cells (13); `LW_monthly.csv`; `mydef` environments |
| `lecture18/lecture18.qmd` | `lecture18/` | Python cells (4); reads lecture 17's data, so fix that path |

## Port the lecture

1. Compare the source with the PDF before editing. Note the section order, proofs, figures and worked examples. Skip build products, caches and conflicted copies.
2. Follow the skill's [deck structure](.agents/skills/finance-slides/SKILL.md#deck-structure). Convert the constructs below. Update old dates, links and references to first-time teaching. Preserve notation, exercises and voice.
3. For Python, preserve relevant cell options and replace `pyprojroot` paths with paths relative to the new deck. Follow [Figures and widgets](.agents/skills/finance-slides/references/figures.md). If a port requires a new package in the shared environment, ask before installing it.
4. [Render and preview](.agents/skills/finance-slides/references/render.md). Compare the visible slides, including fragments, with the old PDF and source. Identify any deliberate omissions, additions or changes of sample. Flag facts still needing confirmation. Release only when requested.

### Data to check during migration

- Lecture 11 can download during a render if a CSV is missing. Separate the download from the render.
- Lecture 14 contains hard-coded results. Trace each array to its paper and table. The QMD does not read `Factor-List.xlsx`.
- Lectures 17 and 18 share `LW_monthly.csv`. Keep one copy and preserve the import options in both decks.

## Find leftover Beamer commands

Revealjs output **silently discards** ```` ```{=latex} ```` blocks and reports no error. The 2026 decks have about 70, mostly `table`/`tabular` blocks (lectures 11–13), theorem/definition environments and `\vspace`. Convert every one. From the repository root, substitute the lecture number and review any matches for leftover Beamer commands.

```sh
grep -nE '\{=latex\}|\\begin\{(mydef|prop|theorem|table|tabular|itemize|columns)\}|\\(pause|vspace|footnotesize|scriptsize|onslide|only)([^[:alpha:]]|$)' lectures/lectureNN/lectureNN.qmd
```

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
