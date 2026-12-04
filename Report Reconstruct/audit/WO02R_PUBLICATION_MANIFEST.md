# WO-02R publication manifest

The complete author-generated review edition belongs on report/course-submission-reconstruction. It advances WO-02 at b8ef6672018e60b6b54c4ecf245f2151a8fbbfd5 by one ordinary commit. The original main baseline is 4e3fd485081f7a3dd4a23a54cbd5aa52db7d9587. No merge to main is part of this checkpoint.

| Included | Location |
|---|---|
| Complete ACM source, rendered PDF, bibliography, and all direct or nested LaTeX inputs | report/ plus the canonical palette under reference/palette/ |
| All inherited and baseline figures as vector PDF, SVG and PNG | reference/original_report/figures/ and figures/baseline_comparison/ |
| Team-derived numerical review evidence, cases, aggregates, distribution data and figure inputs | data/processed/, original-plot dependencies under reference/ |
| Source assembly, table generators, baseline plotting, original plotting recipes, reproducibility instructions | scripts/, reference/original_report/, README.md |
| Paragraph index, reconciliation, mathematical preservation, finding resolutions, claims, source and build verification, completion | audit/WO02R_* |

Instructor-owned raw files with uncertain redistribution status stay local, including the original baseline XLSX and direct workbook-normalized export, course template/handout copies, released raw inputs, and evaluator binaries. The full manuscript, interpretation, figures, complete case tables and team-authored derived records are included. Raw source and release audit packages, machine-specific paths and temporary build files stay local.

The staged commit uses an explicit allowlist under Report Reconstruct. The [file digest register](WO02R_PUBLICATION_FILES.json) records SHA-256 and size before publication. The publication verifier retrieves each listed file and the digest register using the immutable remote commit URL and compares the bytes. The resulting remote-verification receipt is retained locally outside the verified commit, so it can name and verify that commit without a self-reference.
