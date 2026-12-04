# Reproducing the comprehensive review edition

Open [the full ACM report](report/main.pdf), [the LaTeX source](report/main.tex) or [the Review Gate 2R report](audit/WO02R_COMPLETION_REPORT.md). The working manuscript has three appendices and all 17 figures. The [publication manifest](audit/WO02R_PUBLICATION_MANIFEST.md) documents the files and scope.

## Compile and check

Use TeX Live with acmart, latexmk, pdfLaTeX and BibTeX. From report/, run `latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex`. The published source is complete and its relative figure and fragment paths are within Report Reconstruct. The workspace PowerShell runner `./scripts/build_wo02r.ps1` regenerates the report statistics and case tables before building, and saves logs and PDF previews inside the reconstruction directory. Its assembly script reads the preserved local snapshots when available and falls back to the frozen Git commits in a checkout with complete history.

Use `python -B scripts/verify_wo02r.py` after the PowerShell build. It verifies the rendered rows, restored figure and proof counts, and final log. Python version pins are in [scripts/requirements.txt](scripts/requirements.txt). The archived inputs and run IDs remain separate from the processed benchmark dataset and locally verified release ZIP. Confirming the official Canvas upload requires a separate course record.

## Regenerate figures

The published processed case records are sufficient for plots and report tables. From Report Reconstruct, run:

```powershell
python -B scripts/plot_candidates.py
python -B scripts/plot_wo02r_savings.py
python -B reference/original_report/build_phase_c_figures.py --out audit/wo02r-regenerated --only framework architecture budgets cones sop_cut critical cofactors bidecomposition systems contributions resources tradeoffs ablations
```

The original figure script reads the matched 400-observation integration data, separate direct-memory records and controlled historical inputs under reference/. Rendering the original figures to an audit output preserves the reviewed assets. The baseline figure recipes read the author-generated CSV evidence in data/processed/ and the unchanged canonical palette. Rebuilding the earlier baseline preprocessing directly from the instructor workbook requires the authorized local copy.

The public edition includes the full author-generated review artifacts. Raw course files with uncertain redistribution permission remain in the authorized local workspace. See [source identity](audit/WO02R_SOURCE_IDENTITY.md), [claim evidence](audit/WO02R_CLAIM_EVIDENCE.md), and the [build audit](audit/WO02R_BUILD_AUDIT.md).
