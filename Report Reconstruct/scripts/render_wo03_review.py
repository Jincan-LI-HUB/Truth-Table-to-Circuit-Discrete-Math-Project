"""Package the common PDF, render every page, and index the PNG review set."""
import hashlib
import json
from pathlib import Path
import re
import subprocess

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT / "release"
REVIEW = ROOT / "review"
BUILD = ROOT / "audit" / "wo03-build"
STEM = "UFUG2106_Stage2_Report"
EDITIONS = (f"{STEM}_Research.pdf", f"{STEM}_Submission_Candidate.pdf")


def write(path, text):
    path.write_text(text, encoding="utf-8", newline="\n")


def main():
    pdf = ROOT / "report" / "main.pdf"
    data = pdf.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    RELEASE.mkdir(exist_ok=True)
    for name in EDITIONS:
        (RELEASE / name).write_bytes(data)
    pages = (BUILD / "main.txt").read_text(encoding="utf-8").rstrip("\f\n").split("\f")
    headings = ("Complete Course Benchmark Results", "Four-Method Matched Case Tables",
                "Course Baseline Distribution Supplement")
    starts = [next(i for i, t in enumerate(pages, 1) if heading in t) for heading in headings]
    references = next(i for i, page in enumerate(pages, 1)
                      if re.search(r"(?m)(?:^| {5,})References[ \t]*$", page))
    composition = {"Main narrative and references": (1, starts[0]-1),
                   "Appendix A: complete course results": (starts[0], starts[1]-1),
                   "Appendix B: complete four-method matched results": (starts[1], starts[2]-1),
                   "Appendix C: baseline distributions": (starts[2], len(pages))}
    directories = [REVIEW / kind for kind in ("page_previews", "contact_sheets")]
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
    page_dir, sheet_dir = directories
    subprocess.run(["pdftoppm", "-r", "150", "-png", str(pdf), str(page_dir / "page")], check=True)
    paths = [page_dir / f"page-{i:02}.png" for i in range(1, len(pages)+1)]
    if set(page_dir.glob("page-*.png")) != set(paths):
        raise ValueError("Preview set differs from the PDF page count")

    intro = f"The two [release candidates](../../release/README.md) share this {len(pages)}-page PDF.\n\n"
    intro += f"PDF SHA-256: \u0060{digest}\u0060\n\n"
    index = "# Individual page previews\n\n" + intro + "Each page is rendered at 150 dpi.\n\n"
    for name, (start, end) in composition.items():
        index += f"## {name}\n\n"
        index += "".join(f"- [Page {i}]({paths[i-1].name})\n" for i in range(start, end+1)) + "\n"
    write(page_dir / "README.md", index.rstrip() + "\n")

    index = "# Contact sheets\n\n" + intro + "Panels read left to right and top to bottom.\n\n"
    sheets = []
    for offset in range(0, len(paths), 4):
        batch = paths[offset:offset+4]
        sheet = Image.new("RGB", (1650, 2140), "white")
        draw = ImageDraw.Draw(sheet)
        for number, path in enumerate(batch):
            with Image.open(path) as page:
                page.thumbnail((785, 1018), Image.Resampling.LANCZOS)
                x = 22 + (number % 2)*825
                y = 18 + (number // 2)*1070
                draw.text((x, y), f"Page {offset+number+1}", fill="#222222")
                draw.rectangle((x-1, y+17, x+page.width, y+18+page.height), outline="#cccccc")
                sheet.paste(page, (x, y+18))
        start, end = offset+1, offset+len(batch)
        name = f"pages-{start:02}-{end:02}.png"
        sheet.save(sheet_dir / name, optimize=True)
        sheets.append(name)
        index += f"- [Pages {start}–{end}]({name})\n"
    if {path.name for path in sheet_dir.glob("pages-*.png")} != set(sheets):
        raise ValueError("Contact sheet set differs from the PDF page count")
    write(sheet_dir / "README.md", index)
    write(REVIEW / "preview_manifest.json", json.dumps({
        "pdf_sha256": digest, "pages": len(pages), "references_start_page": references,
        "composition": composition, "preview_dpi": 150, "editions": EDITIONS,
        "page_previews": [path.name for path in paths], "contact_sheets": sheets,
    }, indent=2) + "\n")
    print(digest, composition, f"references start on page {references}")


if __name__ == "__main__":
    main()
