"""Inspect working-tree sources and publication files without rendering or fetching."""

import argparse
import os
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit

from bs4 import BeautifulSoup

ROOT = Path("lectures")
DECK = "lecture[0-9][0-9]/lecture[0-9][0-9].qmd"
issues = set()


def flag(path, message):
    issues.add(f"{path} — {message}")


def check_source(path, tracked, keys):
    source = path.read_text(encoding="utf-8")
    prose = re.sub(r"^ *(`{3,})\{(?:python|ojs)\}.*?^ *\1[ \t]*$", "", source, flags=re.M | re.S)
    cites = set(re.findall(r"(?<!\w)@(?!(?:eq|fig|tbl|sec|lst|thm)-)([\w-]+)", prose))
    if cites - keys:
        flag(path, f"review missing bibliography keys {sorted(cites - keys)}")
    if re.search(r"\{=latex\}|\\(pause|vspace|begin\{(mydef|prop|theorem|columns|itemize|table|tabular)\})|\{\.todo\}|TODO:", source):
        flag(path, "review unfinished material or Beamer commands")
    if "```{ojs}" in source and "../_libs/ojs-local.qmd" not in source:
        flag(path, "missing local OJS include")
    # Only infer the paths for the two known load() helpers. Literal read_csv
    # paths are relative to the deck, including references to sibling lectures.
    for function, name in re.findall(r"""\b(load|read_csv)\(\s*["']([^"'\n]+\.csv)["']""", source):
        folder = path.parent
        if function == "load" and folder.name in {"lecture01", "lecture03"}:
            folder = ROOT / "lecture01/data"
        data = Path(os.path.normpath(folder / name))
        if data not in tracked or not data.is_file():
            flag(path, f"check CSV dependency {name}")
    title = re.search(r'^title: ["\']?Lecture \d+: (.*?)[\'"]?$', source, re.M)
    return title.group(1) if title else None, cites


def check_page(path, tracked, figures, titles):
    if not path.is_file():
        flag(path, "missing render")
        return
    if path not in tracked:
        flag(path, "render is untracked")
    html = path.read_text(encoding="utf-8")
    doc = BeautifulSoup(html, "html.parser")
    if "cdn.jsdelivr" in html or doc.select_one(".todo"):
        flag(path, "CDN reference or visible TODO")
    cites = {key for el in doc.select("[data-cites]") for key in el["data-cites"].split()}
    refs = {el["id"][4:] for el in doc.select('.csl-entry[id^="ref-"]')}
    if cites != refs:
        flag(path, f"citation mismatch {sorted(cites ^ refs)}")
    title = " ".join(doc.title.get_text().split()) if doc.title else ""
    if path in titles and titles[path] and titles[path] not in title:
        flag(path, "source title differs from render")
    if path == ROOT / "index.html":
        for link in doc.select(".links a[href]"):
            target = ROOT / urlsplit(link["href"]).path
            row = link.find_parent("li")
            if target in titles and titles[target] and row and row.select_one(".ttl"):
                if titles[target] != " ".join(row.select_one(".ttl").get_text().split()):
                    flag(path, f"landing title differs from {target}")
    for el in doc.select("[src],[data-src],[href]"):
        for attr in ("src", "data-src", "href"):
            raw = el.get(attr)
            if not raw:
                continue
            url = urlsplit(raw)
            if url.scheme or url.netloc:
                if (el.name != "a" and url.scheme != "data"
                        and url.hostname not in ("fonts.googleapis.com", "fonts.gstatic.com")):
                    flag(path, f"review external resource host {url.hostname}")
                continue
            target = (path.parent / unquote(url.path)).resolve() if url.path else path.resolve()
            if not target.is_relative_to(Path.cwd()):
                flag(path, "local target outside repository")
                continue
            dest = target.relative_to(Path.cwd())
            if dest not in tracked or not dest.is_file() or not dest.is_relative_to(ROOT):
                flag(path, f"missing or unpublished target {raw}")
            elif url.fragment and dest.suffix == ".html":
                anchor = unquote(url.fragment.lstrip("/"))
                target_doc = doc if dest == path else BeautifulSoup(dest.read_text(encoding="utf-8"), "html.parser")
                if anchor and not target_doc.find(id=anchor):
                    flag(path, f"missing anchor {raw}")
            if el.name == "img":
                figures.add(dest)
    print(path, len(doc.select("img")), "images,", len(cites), "distinct citations")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lectures", nargs="*", type=int, help="lecture numbers, default all")
    args = parser.parse_args()
    if not ROOT.is_dir():
        parser.error("run from the repository root")
    paths = subprocess.check_output(["git", "ls-files", "-z"], text=True)
    tracked = {Path(p) for p in paths.split("\0") if p}
    sources = set(ROOT.glob(DECK)) | {p for p in tracked if p.match(DECK)}
    if args.lectures:
        sources = {ROOT / f"lecture{n:02}/lecture{n:02}.qmd" for n in args.lectures}
    else:
        for p in sorted(tracked):
            if re.search(r"(?i)(conflicted copy|/plan[^/]*\.md$|_environment\.local$|evaluations/|graded/|student_grades|\.quarto_ipynb)", str(p)):
                flag(p, "review private or temporary file")
            if not p.exists():
                flag(p, "tracked file missing")
    keys = set()
    for bib in ROOT.glob("*.bib"):
        content = bib.read_text(encoding="utf-8")
        keys.update(re.findall(r"@\w+\s*\{\s*([^,\s]+)\s*,", content))
        lines = [i for i, line in enumerate(content.splitlines(), 1)
                 if re.search(r"/Users/|/home/|[A-Za-z]:\\Users\\", line)]
        if lines:
            flag(bib, f"review local metadata on lines {lines}")
    titles = {}
    for src in sorted(sources):
        if not src.is_file():
            flag(src, "missing source")
            continue
        if src not in tracked:
            flag(src, "source is untracked")
        titles[src.with_suffix(".html")], cites = check_source(src, tracked, keys)
        render = src.with_suffix(".html")
        if render.is_file():
            rendered = set(re.findall(r'id="ref-([^"]+)"', render.read_text(encoding="utf-8")))
            if cites != rendered:
                flag(render, f"review source/render citation differences {sorted(cites ^ rendered)}")
    pages = set(titles)
    if not args.lectures:
        pages.add(ROOT / "index.html")
    figures = set()
    for page in sorted(pages):
        check_page(page, tracked, figures, titles)
    folders = {s.parent for s in sources}
    for p in tracked:
        if "figure-revealjs" in p.parts and p.parent.parent.parent in folders and p not in figures:
            flag(p, "unreferenced generated figure")
    if issues:
        raise SystemExit("\n".join(sorted(issues)))
    print("Static checks passed. Verify content, runtime and print separately.")


if __name__ == "__main__":
    main()
