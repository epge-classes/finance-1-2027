# Figures and widgets

Use `lectures/lecture01/lecture01.qmd` as the reference for Python, plots and data sources. Use `lectures/lecture02/lecture02.qmd` for interactive charts.

## Python and data

- Keep cell options such as `#| echo` and `#| warning`. Read data relative to the deck folder. Seed simulations with `np.random.seed(...)`.
- Quarto reruns cells on every render. Use local snapshots exclusively. Keep data downloads in separate scripts and refresh snapshots only when requested. Enable `execute: cache: true` for a slow deck only on request.
- Record provider, series, units, sample period and transformations. Check sample alignment, return conventions and displayed calculations against the local inputs.
- Prefer SVG for new figures. Add descriptive alt text with `#| fig-alt:` on generated figures and `![Description](image.png)` on static images.

## Charts

- Start from Lecture 1's Matplotlib `rcParams`. Use Arial for all labels, including math via `mathtext.fontset: custom`. Draw a full box with inward ticks on all four sides.
- Give every chart a y-axis title. Use `Plot.frame()` and `y.label` in Observable Plot. Label lines directly in matching colors inside a clear corner of the plot. Skip Lecture 1's legacy `end_labels` helper, which places labels outside the axes.
- Place a plain paragraph below the plot, for example `Source: Ken French, through December 2025`. Include relevant citations there. The source-line filter styles it small and black. Omit grey captions and method notes.
- For staged charts, draw each step with the same axes and dimensions. Hide later lines with `alpha=0` and stack the figures in `::: {.r-stack}` with `.fragment` layers. See Lecture 1's “Stocks Beat Bills in the US, Not in Brazil” and “The Security Market Line Is Too Flat”.

## Offline widgets

Include `{{< include ../_libs/ojs-local.qmd >}}` in every deck with `{ojs}` cells. It supplies local d3, Plot, Inputs and HTML helpers. Add any other required libraries to `lectures/_libs/` before using built-ins that fetch from a CDN, including lodash, aq, vl, Plotly and DuckDB. See [local library notes](../../../../lectures/_libs/README.md).

For Python data, use Lecture 1's `ojs_json` pattern. Print JSON in a `<script type="application/json">` from a cell with `#| output: asis`. Avoid `ojs_define` and `IPython.display.HTML` because they pull in RequireJS and jQuery from a CDN.
