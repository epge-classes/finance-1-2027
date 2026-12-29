---
name: finance-slides
description: Create, revise, migrate or render FGV EPGE Finance I 2027 Quarto revealjs lectures, their shared theme and course landing page. Use for slide writing, Beamer conversion, figures, widgets, layout fixes and requested releases.
---

# Finance I slides

Work from the repository root. Follow [AGENTS.md](../../../AGENTS.md) for the Python environment and repository rules. Check existing edits and preserve the instructor's wording, notation and sequence unless the task calls for changes.

- **New lecture** — consult [Topics.md](../../../Topics.md) and a nearby deck. Use `lectures/lectureNN/lectureNN.qmd` with two digits from 00 to 18. Remove the folder's placeholder `.gitkeep` when adding a deck.
- **Migration** — use the [source inventory and conversion table](../../../MIGRATION_GUIDELINES.md). Read the 2026 source and PDF in `../finance-1-2026` without modifying or rendering there. Copy only the needed assets and data. Convert every Beamer construct, especially raw LaTeX that revealjs silently drops. Update dates, course links and first-time teaching references. Keep the voice and jokes.
- **Revision** — edit the affected slides in place. Check links to their slide IDs when renaming headings. Use `lectures/_theme/custom.scss` for existing classes and `lectures/_theme/macros.html` for shared math notation.
- **Figures or interactive cells** — follow [Figures and widgets](references/figures.md).
- **Rendering and preview** — follow [Render and verify](references/render.md) for affected pages.
- **Landing page or requested release** — follow [Landing and publication](references/landing.md). A finished deck stays local unless the user asks to release or publish it.

## Deck structure

Inherit the layout from `lectures/_quarto.yml`. Set `title` and `talkdate`. Include the bibliography when citing papers. Add `jupyter: python3` for Python cells. OJS-only decks use the local include without Jupyter. Drop Beamer options, `date` and `callout-appearance` when migrating.

```yaml
---
title: "Lecture 12: The Death of CAPM?"
talkdate: "March 2027"
bibliography: ../asset_pricing_references.bib
jupyter: python3
---
```

Open with `## Intro`, `## Flight Plan` or `## Our Agenda`. Use `# Section {visibility="uncounted"}` for a divider with no body. Put the teaching content on `##` slides. End with `## Takeaways` or `## Taking Stock` and plain bullets recapping the results. Keep lecture pointers out of bullet endings.

## Teaching and layout

- Give each slide one teaching point. A short question, transition or punchline can stand alone. Use 3–6 short bullets without trailing semicolons. Reserve 7–9 for agenda, recap, reference or logistics slides.
- Let equations carry the argument. Use one display, or two for a derivation or comparison. Split derivations at logical steps. Reuse course notation and match the paper's notation when presenting its results.
- Use `[Exercise: …]{.alert}` for the whole prompt. Separate list chunks with `. . .` for pauses. The theme handles spacing. Use `::: {.fragment}` for other reveals.
- At 1280×720, trim words first, then split crowded slides. Use `{.tightmath}` on a heading for dense math or `::: {.eqfit}` around one wide equation. If needed, use a heading class from `.sc96` down to `.sc84` as a last resort.
- Use `[text]{.todo}` for facts awaiting confirmation and report them. Resolve all such boxes before publication.

For a question break, use the uncounted standout pattern.

```markdown
## &nbsp; {.standout background-color="var(--slate)" visibility="uncounted"}

::: {.standout-body}
Questions?
:::
```

## Citations

Use verified keys from `lectures/asset_pricing_references.bib` with Pandoc syntax `@Key` or `[@Key1; @Key2]`. For a missing paper, leave `TODO: add bib entry for <paper>` and flag it. End each citing deck with this uncounted slide.

```markdown
## References {.scrollable visibility="uncounted"}

::: {#refs}
:::
```

## Shared theme

Keep the existing 1280×720 layout without transitions. Use Arial with Arimo fallback for text, Fira Mono for code and Computer Modern for math. Arial weight 600 renders bold. Use slate `#2D3E50` for structure, FGV blue `#0072BC` for links and accents, orange `#EB811B` for alerts, green `#2E7D32` and red `#C62828` for good and bad. Keep `$slate` in sync across `custom.scss` and `landing.scss`.

If changing fonts, test the Google Fonts CSS URL with `curl` because one invalid weight rejects the request. Arimo has no 300. In Sass, keep quotes around names containing digits with `unquote("\"Name\"")`. Put SVG filter or clip rules using `url(#id)` in an HTML include because Quarto treats them as file paths in SCSS.
