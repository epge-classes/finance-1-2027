# Finance I · FGV EPGE 2027

Raul Riva teaches this quarter-long, second-year PhD course in asset pricing. The public repository is `epge-classes/finance-1-2027`. Students read the syllabus on GitHub and use the [course website](https://epge-classes.github.io/finance-1-2027/) for lectures.

## Choose the workflow

- **[finance-slides](.agents/skills/finance-slides/SKILL.md)** covers writing, porting, editing and rendering Quarto revealjs decks, the landing page and publication. Follow the relevant sections for slide style, code, offline assets, preview and release. For a 2026 port, also use the [migration inventory and conversion table](MIGRATION_GUIDELINES.md).
- **[finance-audit](.agents/skills/finance-audit/SKILL.md)** covers an on-demand review of selected lectures or the whole course. Trace claims to sources, verify math and calculations, and check repository health. Report findings without editing unless fixes are requested. Audits run independently of commits and publishing.

If your tool does not discover a skill, open its linked `SKILL.md` directly. Paths in this guide start at the repository root. Keep the skill files under `.agents/skills/` as the single source. Claude Code follows relative links in `.claude/skills/`, and `CLAUDE.md` imports this guide.

## Where things live

- [README.md](README.md) is the syllabus. Preserve logistics, evaluation and policy unless explicitly asked to change them. The course has no exams or problem sets.
- [Proposal and peer review](Instructions_Research_Proposal.md) and [paper presentation](Instructions_Paper_Presentation.md) instructions govern the assignments. Link to them elsewhere so requirements stay consistent.
- [Topics.md](Topics.md) holds the tentative reading list. Keep the `### Lecture N: Title` headings and concise bullets. Preserve older entries. Use plain text and Markdown links in course documents.
- `lectures/` is both the Quarto project and the published site root. The landing page is `index.qmd`. Decks use `lectureNN/lectureNN.qmd` with two digits from 00 through 18. Shared resources live in `_quarto.yml`, `_theme/`, `_libs/` and `asset_pricing_references.bib`.
- Lecture 00 illustrates logistics, 01 empirical work, 02 Observable JavaScript widgets and 03 proofs. Lecture 03 reads five CSVs from `lectures/lecture01/data/`, and Lecture 04 reads four of them plus three of its own in `lectures/lecture04/data/`. Rebuild affected decks when changing shared inputs.

## Scientific integrity

- Never invent observations, estimates, papers or citation keys. Distinguish measured data from proxies, simulations and teaching examples. Give the actual series, units, dates and source. For a transcribed result, identify the paper and its table, figure or page.
- Render from local snapshots. Keep downloads separate. When refreshing data, work in a temporary location first. Document the provider, series identifier, vintage, transformations, missing-value rules and actual coverage. A month-end label can describe a partial month.
- State the assumptions needed for each result. Keep notation consistent across lectures. Distinguish gross from net returns, nominal from real quantities, and sample estimates from population restrictions. Match frequencies and date ranges before comparing series.
- When giving a numerical example, make the inputs explicit so students can reproduce the result. For simulated data, record the model and random seed.
- If a fact or source remains uncertain, mark it visibly in the draft and tell the instructor what is unresolved. Keep unfinished material out of releases. Strip local attachment paths and private metadata from bibliography exports.

## Working safely

- Preserve the instructor's edits. Inspect `git status` and relevant diffs before overwriting files. Keep changes focused. Retain the teaching voice, slide order and global styling unless the task calls for a change.
- Treat `../finance-1-2026` and `../../Econometrics_I/econometrics-fgv-2026` as read-only. Never edit, render or run Git operations that modify those repositories. Copy only needed teaching material into this project. Econometrics I shares our slide infrastructure.
- Never copy or commit student data, grades, graded proposals or reviews. Avoid `Evaluations/`, `*Graded/` and `student_grades.xlsx`. Lecture plans are private working notes. Never commit or force-add them.
- Commit and push only when requested. Group commits by topic. Keep rendered HTML and `*_files/` assets with their source. [GitHub Pages](.github/workflows/pages.yml) publishes the tracked lecture tree as supplied, including source and data. Even an unlisted deck can be publicly accessible.

## Python environment

Use the `econometrics_course` conda environment shared with Econometrics I. Recreate it if needed with `conda env create -f environment.yml`. Set the ignored `lectures/_environment.local` to one line, `QUARTO_PYTHON=<absolute path to the environment's Python executable>`. Find that path with `conda run -n econometrics_course python -c "import sys; print(sys.executable)"`.

Prefer conda-forge for new packages. Ask before upgrading or removing shared packages. After a dependency change, refresh `environment.yml` with `conda env export -n econometrics_course --no-builds`, preserving its header comment and dropping the machine-specific `prefix:` line.
