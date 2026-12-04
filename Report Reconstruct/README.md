# Course report reconstruction checkpoints

## WO-02 mathematical and ACM review

- [ACM manuscript source](report/main.tex)
- [Mathematical preservation matrix](audit/MATHEMATICAL_PRESERVATION_MATRIX.md)
- [Public review audit and access limits](audit/WO02_PUBLIC_REVIEW.md)
- [Source assembly](scripts/assemble_wo02.py)

The public edition compiles from this repository's Report Reconstruct/report directory with latexmk -pdf main.tex. It uses the original repository's mathematical figures by relative path. The authorized local edition supplies the baseline-only evidence, extended audit and benchmark tables.

## WO-01 methods checkpoint

- [WO-01 public review audit](audit/PUBLIC_REVIEW_AUDIT.md)
- [Data reconstruction](scripts/reconstruct.py)
- [Exploratory analysis](scripts/explore.py)
- [Python dependencies](scripts/requirements.txt)
