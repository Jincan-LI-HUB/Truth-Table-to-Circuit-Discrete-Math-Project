"""Check WO-03 source scope, final tables, and the frozen experimental evidence."""
from collections import Counter
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import protect_scope
import verify_deliverables as metrics
import verify_wo02r as pdf_checks
from publish_wo02r import PREFIX, git

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "audit"
LOCAL = AUDIT / "wo03-build"
PARENT = "bf7fc13381358e135a3b0bee1258fde7cb8a6137"
EDITORIAL = {
    "report/main.tex", "report/evaluation.tex", "report/references.bib",
    "report/baseline_supplement.tex", "report/main.pdf",
    "scripts/plot_candidates.py", "scripts/plot_wo02r_savings.py", "scripts/verify_wo02r.py",
} | {f"figures/baseline_comparison/{name}.{ext}" for name in
     ("B2_casewise_ecdf", "B4_savings_concentration") for ext in ("pdf", "svg", "png")}


def verify_frozen():
    accepted = json.loads((AUDIT / "WO02R_PUBLICATION_FILES.json").read_bytes())["files"]
    tracked = set(git("ls-tree", "-r", "--name-only", PARENT).splitlines())
    approved_differences = EDITORIAL | {"README.md"}
    unchanged = []
    for name, details in accepted.items():
        assert PREFIX + name in tracked, f"Missing checkpoint object: {name}"
        if name in approved_differences:
            continue
        payload = (ROOT / name).read_bytes()
        assert hashlib.sha256(payload).hexdigest() == details["sha256"], f"Frozen artifact changed: {name}"
        unchanged.append(name)
    return {"checkpoint": PARENT, "unaltered_files_checked": len(unchanged),
            "unchanged_data_files": sum(n.startswith("data/processed/") for n in unchanged),
            "frozen_pdf_sha256": accepted["report/main.pdf"]["sha256"]}


def sign(value):
    return (value > 0) - (value < 0)


def recompute():
    baseline = metrics.independent_baselines()
    totals = metrics.verify_baselines(baseline)
    comparison, aggregates = metrics.verify_metrics(baseline)
    replay = metrics.verify_archive()
    imports, _ = metrics.verify_artifacts()
    rows = metrics.read_csv(metrics.OUT / "casewise_comparison.csv")
    matched = metrics.read_csv(metrics.OUT / "four_method_matched.csv")
    from math import exp, fsum, log
    results = {}
    for repeat in ("1", "2"):
        external = [r for r in rows if r["repeat"] == repeat and r["method"] == "V2"]
        area = [int(r["baseline_area"]) - int(r["area"]) for r in external]
        gross = sum(x for x in area if x > 0)
        net = sum(area)
        top = sum(sorted(area, reverse=True)[:3])
        quadrant = Counter((sign(D(r["ratio_area"])-1), sign(D(r["ratio_delay"])-1)) for r in external)
        adp = [D(r["area"])*D(r["delay"]) for r in external]
        base_adp = [D(r["baseline_area"])*D(r["baseline_delay"]) for r in external]
        adp_geo = exp(fsum(log(float(a/b)) for a, b in zip(adp, base_adp)) / len(external))
        bank_sums = {bank: {method: {metric: str(sum(D(r[metric]) for r in matched
                                      if r["repeat"] == repeat and r["method"] == method
                                      and (bank == "overall" or r["stage"] == bank)))
                                    for metric in ("area", "delay", "runtime_ms")}
                           for method in ("V1", "V2", "J51", "R10.0")}
                     for bank in ("1", "2", "overall")}
        sums = bank_sums["overall"]
        v1, v2, r10 = [sums[m] for m in ("V1", "V2", "R10.0")]
        results[repeat] = {
            "external_v2_area_reduction_pct": float(100*D(net)/sum(D(r["baseline_area"]) for r in external)),
            "external_v2_area_wins": sum(x > 0 for x in area), "gross_area_savings": gross,
            "net_area_savings": net, "area_regressions_units": gross-net, "top3_gross_share_pct": float(100*D(top)/gross),
            "area_delay_signed_quadrants": {f"{a:+d},{b:+d}": n for (a, b), n in sorted(quadrant.items())},
            "adp_sum_ratio": float(sum(adp)/sum(base_adp)), "adp_geomean": adp_geo,
            "v2_vs_v1_area_reduction_pct": float(100*(1-D(v2["area"])/D(v1["area"]))),
            "v2_vs_r10_area_reduction_pct": float(100*(1-D(v2["area"])/D(r10["area"]))),
            "v2_vs_r10_runtime_ratio": float(D(v2["runtime_ms"])/D(r10["runtime_ms"])),
            "matched_sums": bank_sums,
        }
        assert len(external) == 50 and quadrant[(-1, 1)] == 38
        assert results[repeat]["external_v2_area_wins"] == 39
        assert round(results[repeat]["v2_vs_v1_area_reduction_pct"], 1) == 22.6
        assert round(results[repeat]["v2_vs_r10_area_reduction_pct"], 1) == 14.4
    primary = results["1"]
    assert round(primary["external_v2_area_reduction_pct"], 2) == 23.53
    assert round(primary["top3_gross_share_pct"], 2) == 59.24
    assert round(primary["adp_sum_ratio"], 3) == .863 and round(primary["adp_geomean"], 3) == 1.065
    return {"baseline_stage_totals": totals, "casewise_rows": comparison, "aggregate_rows": aggregates,
            "confirmed_independent_replays": replay, "input_identities_rechecked": imports,
            "repeat_summaries": results}


def main():
    pdf_checks.BUILD = LOCAL
    pdf_checks.AUDIT = LOCAL
    pdf_checks.main(known_bib_warnings={
        "Warning--empty author in coursebaseline", "Warning--empty year in coursebaseline",
        "Warning--using n.d. in coursebaseline",
    })
    scope_initial = json.loads((LOCAL / "protected-before.json").read_bytes())
    scope_now = protect_scope.scan()
    assert scope_initial == scope_now, "Protected workspace disagrees with initial inventory"
    historical = ROOT / "reference/original_report/verify.py"
    run = subprocess.run([sys.executable, "-B", str(historical)], cwd=historical.parent,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
    (LOCAL / "historical.log").write_bytes(run.stdout)
    if run.returncode:
        raise RuntimeError(run.stdout.decode(errors="replace"))
    result = {"content": verify_frozen(), "numerical": recompute(),
              "protected_entries": len(scope_now),
              "protected_regular_files": sum("sha256" in item for item in scope_now.values()),
              "historical_replay": run.stdout.decode().splitlines(),
              "build": json.loads((LOCAL / "WO02R_BUILD_CHECK.json").read_bytes())}
    (AUDIT / "WO03_VALIDATION.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("WO-03 content, numerical, historical evidence, PDF and protected scope checks passed.")


if __name__ == "__main__":
    main()
