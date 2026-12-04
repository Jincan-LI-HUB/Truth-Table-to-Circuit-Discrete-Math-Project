# WO-03 build audit

The complete ACM source compiled with latexmk, pdfTeX 1.40.28 in TeX Live 2025 and acmart 2.16. Both named candidates and report/main.pdf are byte-identical with SHA-256 179733fcca9f1bb2671236299ff192e289ad5ee6081d4d856e90457dce3be7a5. They contain 24 US Letter pages.

The final logs contain no undefined reference or citation, duplicate definitions, overfull box, or compilation failure. Nonblocking messages cover unavailable shell escape, the microtype footnote patch, ACM spacing around the Appendix C caption layout and underfull lines in narrow material. BibTeX labels the workbook undated and warns about unavailable author/date fields. The verifier allowlists only those specific workbook warnings. The page review found no clipping or overlap at those locations.

A clean build from a source-only staging directory within the reconstruction workspace succeeded. Its layout-extracted text and all 24 150-dpi page PNG payloads matched the publication build exactly. Its PDF container bytes differed (SHA-256 b8429279346c756e9f5d95c543e5e579345a554d49ef55c9be72822b942de8d2). The manifest binds the published edition and previews to the exact distribution copy.

[Build and release instructions](../release/README.md) and [machine-readable results](WO03_VALIDATION.json).
