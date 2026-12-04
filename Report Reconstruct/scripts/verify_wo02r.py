"""Verify full PDF table contents, restored source features, and write isolation."""
from collections import Counter
import csv
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "report"
AUDIT = ROOT / "audit"
BUILD = AUDIT / "wo02r-build"

def check(condition, message):
    if not condition:
        raise ValueError(message)

def read(path):
    return path.read_text(encoding="utf-8-sig")

def rows_from(text):
    return [line.split() for line in text.splitlines() if re.match(r"\s*S[12]-\d{3}\s", line)]

def verify_course(text):
    source = [line.split("&") for line in read(REPORT / "course_results_table.tex").splitlines()
              if re.match(r"S[12]-\d{3}\s", line)]
    expected = [[cell.strip().removesuffix(r"\\").strip() for cell in row] for row in source]
    extracted = rows_from(text)
    check(len(expected) == len(extracted) == 50, "Course table missing case rows")
    for emitted, requested in zip(extracted, expected):
        check(emitted == requested and len(emitted) == 13, f"Course table row differs: {requested[0]}")

def verify_matched(text):
    with (ROOT / "data/processed/four_method_matched.csv").open(encoding="utf-8", newline="") as file:
        source = {(r["repeat"], r["case_id"], r["method"]): r for r in csv.DictReader(file)}
    extracted = rows_from(text)
    check(len(extracted) == 100 and len(source) == 400, "Matched quartet coverage")
    order = [(repeat, f"S{bank}-{case:03}") for repeat in ("1", "2")
             for bank in ("1", "2") for case in range(1, 26)]
    methods = ("V1", "J51", "R10.0", "V2")
    for emitted, (repeat, case) in zip(extracted, order):
        check(len(emitted) == 15 and emitted[0] == case, f"Matched case misaligned: {repeat} {case}")
        for i, method in enumerate(methods):
            row = source[(repeat, case, method)]
            check(row["evaluator_status"] == "PASS" and row["delay_ok"] == row["runtime_ok"] == "Y",
                  f"Unexpected compliance: {repeat} {case} {method}")
            check(emitted[1:3] == [row["delay_target"], row["runtime_limit_ms"]], "Case limits differ")
            area, delay, time = (D(v.replace(",", "")) for v in emitted[3 + i*3:6 + i*3])
            check((area, delay, time) == tuple(D(row[key]) for key in ("area", "delay", "runtime_ms")),
                  f"Changed numerical data: {repeat} {case} {method}")

def main(*, known_bib_warnings=()):
    pdf_text = read(BUILD / "main.txt").rstrip("\n\f")
    pages = pdf_text.split("\f")
    headings = ("Complete Course Benchmark Results", "Four-Method Matched Case Tables",
                "Course Baseline Distribution Supplement")
    location = [next(i for i, page in enumerate(pages, 1) if heading in page) for heading in headings]
    verify_course("\n".join(pages[location[0]-1:location[1]-1]))
    verify_matched("\n".join(pages[location[1]-1:location[2]-1]))
    main_tex = read(REPORT / "main.tex")
    includes = "\n".join([main_tex] + [read(REPORT / name) for name in ("evaluation.tex", "baseline_discussion.tex", "baseline_supplement.tex")])
    art = re.findall(r"\\includegraphics(?:\[[^\]]+\])?\{([^}]+\.pdf)\}", includes)
    check(len(art) == 17 and len(set(art)) == 17, "Expected 13 inherited plus 4 additive figures")
    for name in art:
        folder = "reference/original_report/figures" if name.startswith("phase_c_") else "figures/baseline_comparison"
        for extension in (".pdf", ".svg", ".png"):
            check((ROOT / folder / Path(name).with_suffix(extension)).is_file(), f"Missing {name} {extension}")
    for environment, expected in (("proposition", 3), ("proof", 3), ("algorithmic", 4)):
        check(main_tex.count(r"\begin{" + environment + "}") == expected, f"Lost {environment}")
    check("available in the authorized local edition" not in includes and "IfFileExists" not in includes,
          "Partial manuscript fallback")
    log = (BUILD / "main.log").read_text(encoding="utf-8", errors="replace")
    bib_log = "\n".join(line for line in read(BUILD / "main.blg").splitlines()
                        if line not in known_bib_warnings)
    check(not re.search(r"undefined references|(?:Reference|Citation).*undefined|multiply.defined|Overfull \\[hv]box|^!",
                        log, re.I | re.M), "TeX log reports unresolved output issues")
    check(not re.search(r"^Warning--|There (?:was|were) .+ error message", bib_log, re.I | re.M),
          "Bibliography diagnostics")
    check(all(page.strip() for page in pages), "Empty PDF page")
    findings = dict(pages=len(pages), appendix_starts=dict(zip(headings, location)),
                    references_start=next(i for i,p in enumerate(pages,1)
                                          if re.search(r"(?m)(?:^| {5,})References[ \t]*$", p)),
                    proof_count=3, algorithm_count=4, inherited_figures=13, baseline_figures=4,
                    course_rows=50, four_method_rows=100, matched_observations=400,
                    warnings=[line for line in log.splitlines() if "Warning:" in line],
                    pdf_sha256=hashlib.sha256((REPORT / "main.pdf").read_bytes()).hexdigest())
    (AUDIT / "WO02R_BUILD_CHECK.json").write_text(json.dumps(findings, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(findings))

def scope():
    from protect_scope import scan
    old = json.loads((AUDIT / "wo02r-reconciliation/protected-before.json").read_bytes())
    new = scan()
    delta = dict(added=sorted(new.keys()-old.keys()), removed=sorted(old.keys()-new.keys()),
                 changed=sorted(k for k in new.keys() & old.keys() if new[k] != old[k]))
    parts = {kind: {key: [n for n in paths if n.startswith(".git/") == git]
                    for key, paths in delta.items()}
             for kind, git in (("project", False), ("original_git_metadata", True))}
    result = dict(before=len(old), after=len(new), **parts)
    (AUDIT / "WO02R_PROTECTED_SCOPE.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    check(not any(parts["project"].values()), "Protected project files changed")
    print(f"Protected project files agree. Original Git metadata differences: "
          f"{sum(len(paths) for paths in parts['original_git_metadata'].values())}.")

if __name__ == "__main__":
    scope() if sys.argv[1:] == ["--scope"] else main()
