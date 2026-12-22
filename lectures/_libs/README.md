# Local libraries

Copies of the JavaScript libraries the decks use, so they work without an internet connection.

## MathJax

`mathjax/` holds MathJax 4.1.3 (Apache-2.0) from the npm package `mathjax`: `tex-chtml.js` and the components it loads on demand (`input/`, `output/`, `ui/`, `a11y/`, and `sre/` with only the English, base, euro and Nemeth speech data). `mathjax/fonts/mathjax-tex-font/` holds the CHTML files of `@mathjax/mathjax-tex-font` 4.1.3, the Computer Modern font the theme uses.

`_quarto.yml` sets the MathJax `url`, and `_theme/mathjax-font.html` sets the font path. To use another MathJax font, add its package under `mathjax/fonts/` first.

## OJS widgets

| File | Library | Source |
|---|---|---|
| `ojs/d3-7.8.5.min.js` | d3 7.8.5 | `cdn.jsdelivr.net/npm/d3@7.8.5/dist/d3.min.js` |
| `ojs/plot-0.6.11.umd.min.js` | Observable Plot 0.6.11 | `cdn.jsdelivr.net/npm/@observablehq/plot@0.6.11/dist/plot.umd.min.js` |
| `ojs/inputs-0.10.6.min.js` | Observable Inputs 0.10.6 | `cdn.jsdelivr.net/npm/@observablehq/inputs@0.10.6/dist/inputs.min.js` |
| `ojs/htl-0.3.1.min.js` | Hypertext Literal 0.3.1 | `cdn.jsdelivr.net/npm/htl@0.3.1/dist/htl.min.js` |

These are the versions Quarto 1.11 loads from the CDN. All four are ISC-licensed.

## Using them in a deck

Add this line anywhere in a deck that has `{ojs}` cells:

```
{{< include ../_libs/ojs-local.qmd >}}
```

It defines `d3`, `Plot`, `Inputs`, `htl`, `html` and `svg` from these files, replacing Quarto's built-ins.

Two more rules keep a deck offline:

- Don't use `ojs_define`. It makes Quarto add RequireJS and jQuery from a CDN. Pass data from Python as JSON instead, as Lecture 1 does with its `ojs_json` helper.
- Don't use other built-ins that load from a CDN, such as `_` (lodash), `aq`, `vl`, `Plotly` or `DuckDB`, unless you add them here first.
