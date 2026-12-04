# UFUG2106 Stage 2 final review candidates

- [Research edition](UFUG2106_Stage2_Report_Research.pdf)
- [Course-submission candidate](UFUG2106_Stage2_Report_Submission_Candidate.pdf)
- [Complete LaTeX source and fragments](../report/)
- [Page previews](../review/page_previews/) and [contact sheets](../review/contact_sheets/)
- [Contributions and AI disclosure for team confirmation](CONTRIBUTIONS_FOR_CONFIRMATION.md)
- [Final review audits](../audit/WO03_COMPLETION_REPORT.md) and [SHA-256 manifest](../audit/WO03_SHA256.json)

Both PDFs are byte-identical exports of the same complete ACM manuscript. The available course instructions require the report and its 50-case results and leave the status of separate supplements unclear. The two review labels therefore share a self-contained document. Pages 1–17 contain the research narrative and references, pages 18–19 contain Appendix A (50 course results), pages 20–23 contain Appendix B (100 matched four-method rows), and page 24 contains Appendix C (distributions and ECDF).

Both PDFs have SHA-256 **179733fcca9f1bb2671236299ff192e289ad5ee6081d4d856e90457dce3be7a5**.

## Compile and render

From the Report Reconstruct directory, run the following with PowerShell 7, TeX Live with ACM acmart and its packages, latexmk, and Poppler. The renderer requires Python and Pillow. The published source already includes the generated fragments and vector figures.

~~~powershell
pwsh -NoProfile -File scripts/build_wo03.ps1
python -B scripts/render_wo03_review.py
~~~

The build writes to audit/wo03-build and report/main.pdf. The renderer produces the named releases and both review indices. For local evidence reassembly, the build supports the -Reassemble switch using the existing WO-02R assembly inputs. On other clean builds, compare extracted text and page rasters. The PDF container hash can differ even when the rendered content is identical. The manifest identifies the exact published files.

The canonical [Gate 2R checkpoint](https://github.com/Jincan-LI-HUB/Truth-Table-to-Circuit-Discrete-Math-Project/tree/bf7fc13381358e135a3b0bee1258fde7cb8a6137/Report%20Reconstruct) remains available in Git history.
