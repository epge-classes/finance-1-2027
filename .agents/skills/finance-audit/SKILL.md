---
name: finance-audit
description: Audit Finance I lectures or the whole course on request. Verify asset-pricing arguments, empirical claims, data provenance, and published slide integrity. Use for a focused review, a reproducibility check, or a comprehensive audit.
---

# Finance I audit

Read [AGENTS.md](../../../AGENTS.md) and use the requested scope. Inspect the current files and note relevant local changes with `git --no-optional-locks status --short`. For a full audit, cover the available decks, landing page, shared resources, course documents and publication workflow. For a focused audit, follow dependencies that affect the selected claims.

Keep the review read-only. Use temporary storage outside the course for any downloads or isolated builds. Leave the working tree, earlier courses, environments and published site alone. Report in the conversation unless the user requests a file.

## Checks

For a quick health check, run the first command from the repository root. For a course audit, run both and follow the reviews below. These scripts read local files without downloading or rendering.

```sh
conda run -n econometrics_course python -B .agents/skills/finance-audit/scripts/check_site.py
conda run -n econometrics_course python -B .agents/skills/finance-audit/scripts/reproduce.py
```

- Append lecture numbers to limit scope, e.g. `check_site.py 2 3` or `reproduce.py 3`. The static check covers all existing decks by default.
- The numerical script recomputes selected estimates for Lectures 1 and 3. It compares the rendered two-state payoff table in 2 and annual excess-return table in 3 against independent calculations at displayed precision. Compare the other outputs yourself. For new material, derive checks from the actual definitions and inputs.
- For theory and interpretation, use [mathematical review](references/reasoning.md). Inspect the actual proof, claims, examples, and controls. A successful calculation establishes only the result under its assumptions.
- For empirical claims, use [source tracing](references/provenance.md). In a full audit, trace every input and compare with upstream evidence where accessible. For a local-only request, limit evidence to available snapshots. Compare independent estimates with displayed results, including captions, sample dates, units and rounding.
- For repository health, use [publication checks](references/publication.md). A quick pass covers sources, linked files, citations and publication scope. Reserve isolated rebuilds and browser tests for a full audit or specific concerns.

## Report

Lead with the most consequential findings. For each, identify the lecture, slide heading, file and line, the observed claim, the evidence, why it matters, and a concrete correction. Distinguish errors from interpretation risks, editorial suggestions and unresolved questions.

Give sample dates, counts, units, assumptions and reproducible commands for numerical results. Link primary sources and identify the vintage used. State which checks passed, which were incomplete, and what evidence would resolve any gap. Avoid exposing private metadata. Never infer that untested material passed.
