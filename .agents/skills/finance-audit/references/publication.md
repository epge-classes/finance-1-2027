# Repository and publication checks

Use `check_site.py` to inspect working-tree files against tracked paths. It checks local HTML dependencies and anchors, generated figures, citation pairs, deck titles, obvious unfinished content, local OJS includes, CSV references and suspicious filenames. Treat flags as leads. An untracked draft is different from a missing published asset. Inspect both source and generated HTML for the affected lecture.

## Content and exposure

- Compare syllabus, Topics, assignment instructions, landing rows and the introductory deck. Check dates, weights, links, titles, editions and repeated rules against the authoritative files. Distinguish placeholders from released lectures.
- Verify citation keys, bibliographic fields and claims against primary sources. A publisher blocking automated access does not show a link is dead. Check metadata for local paths and identifying details without reproducing them.
- Inspect the actual Pages upload path and trigger. A linked index and a public deployment have different scopes. Check for accidental inclusion of drafts, data, private files or credentials. Review third-party notices and redistribution terms. A filename scan cannot certify the absence of sensitive content.
- Trace shared dependencies including theme, bibliography, configuration, data and library files. Check affected decks even if their own source did not change. Timestamps alone cannot establish whether renders are current.

## Independent verification

For a full review, when feasible, copy the necessary source, data and assets to an isolated temporary project. Check the code for network access and writes before running it. Use the course environment and record the actual Quarto version. Follow [Render and verify](../../finance-slides/references/render.md) only in the temporary copy. Compare generated HTML and figures with the originals, accounting for generated IDs and timestamps. Check the actual text, embedded data, image payloads and dependency paths.

Serve the copy on loopback HTTP. Check the normal slide view and print view. Block remote requests to test offline operation. Wait for MathJax and widgets. Inspect console errors, broken images, slide overflow, fragment steps, input ranges, cross-deck links, print margins and landing breakpoints. Check whether a warning affects the rendered content before classifying it as a defect.

For deployment checks, compare the live pages with the intended publication files. Record whether local changes or a pending deployment explain any difference. Report exactly which pages and runtime states were exercised. Static HTML alone cannot verify JavaScript, equations, layout, print output or live publication.
