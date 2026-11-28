# Final report (I665E)

`final_report.tex` is the report's LaTeX source (A4, pdfLaTeX or Tectonic). Its figures and result tables are generated
from the stored results only:

```
uv run --no-project --with matplotlib --with numpy python report/figs/report/make_report_figures.py   # fig_*.pdf, tables.tex
uv run --no-project --with matplotlib --with numpy python report/figs/plot_perp_rule.py               # the scoring-rule schematic
```

Rebuilt PDFs differ from the committed ones only in their embedded creation date; `tables.tex` is reproduced byte for byte.

The qualitative examples (house and scene images) come from the SPG and SketchyScene datasets and are not in this
repository; without them the report still compiles and shows a labelled box in their place. The submitted PDF, which
includes them, was sent to the course separately.
