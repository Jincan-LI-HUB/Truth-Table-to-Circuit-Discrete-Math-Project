# WO-02R build and visual inspection audit

The final full manuscript uses acmart 2.16 (2025-08-27), pdfTeX and BibTeX from TeX Live 2025, and latexmk 4.87. Run [build_wo02r.ps1](../scripts/build_wo02r.ps1) to regenerate the statistics and both classes of tables, assemble the source and build. A complete checkout with the published inputs can also compile from report/ with latexmk -pdf main.tex. Build artifacts are isolated under audit/wo02r-build. Shell escape is disabled.

| Final PDF segment | Pages |
|---|---:|
| Main text | 1–16 |
| References | 17 |
| Appendix A, course results, Stage 1 and Stage 2 | 18–19 |
| Appendix B, four-method results, two repeats and two banks | 20–23 |
| Appendix C, normalized distributions and ECDF | 24–25 |
| Total | **25** |

All 25 pages were rendered at 120 dpi. The visual review used 4-up inspection sheets to check figure and table placement, mathematical displays and captions. The final rebuild changed pages 7, 10 and 14–17 at the inspection scale. Those changed pages were opened and reviewed again; the remaining 19 pages agreed pixel-for-pixel with their inspected thumbnails. The B4 PNG and first matched appendix table were also inspected individually at native preview size. Plots and dense case tables have full-width placement where necessary. Separate appendix pages make repeat and stage boundaries visible. Some whitespace remains around those boundaries and on the references page.

The completed PDF contains all 13 original figure assets plus four baseline figures. The extraction check verified the 50 external comparison rows, 100 matched case rows, all 400 underlying method-case results, and the shared case limits. Both standalone correctness and limit evidence remain in the processed CSV. Three local proofs and four algorithm listings remain in the source.

The final log has no unresolved references or citations, BibTeX warnings, overfull boxes or blank pages. The benign microtype footnote-patch warning and epstopdf shell-escape notice remain. Some bibliography passages have underfull lines. The final manuscript is the comprehensive review version and uses no page-count target.

[Build check and PDF SHA-256](WO02R_BUILD_CHECK.json) · [Compiled report](../report/main.pdf)
