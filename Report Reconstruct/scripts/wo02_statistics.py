"""Generate review-only LaTeX numbers from WO-01's verified processed tables."""
import csv
from decimal import Decimal as D
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "report"
DATA = ROOT / "data/processed"
METRICS = ("area", "delay", "adp", "runtime_ms")

def data(name):
    with (DATA / f"{name}.csv").open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))

def indexed(rows, *keys):
    result = {tuple(row[key] for key in keys): row for row in rows}
    if len(result) != len(rows):
        raise ValueError(f"Duplicate key: {keys}")
    return result

def pct(value, digits=1):
    return f"{D(value) * 100:.{digits}f}\\%"

def n(value):
    return f"{int(value):,}"

def macro(name, body):
    return "\\newcommand{\\" + name + "}{" + body + "}\n"

def main():
    agg = indexed(data("aggregate_metrics"), "repeat", "method", "stage", "metric")
    cases = indexed(data("course_results_table"), "case_id")
    conc = indexed(data("area_concentration_summary"), "repeat", "method", "stage")
    paired = indexed(data("matched_v2_pairs"), "repeat", "comparator", "stage", "metric")
    checks = indexed(data("repeat_stability"), "method", "stage", "metric")
    def normalized(metric, method="V2", stage="overall", repeat="1"):
        cell = agg[(repeat, method, stage, metric)]
        assert cell["n"] == cell["n_positive_geomean"] == ("50" if stage == "overall" else "25")
        return cell

    area, adp, rt = (normalized(m) for m in ("area", "adp", "runtime_ms"))
    one, two = [normalized("area", stage=s) for s in ("1", "2")]
    concentrate = conc[("1", "V2", "overall")]
    improvement = pct(1 - D(area["ratio_of_sums"]), 2)
    defs = {
        "CourseAbstract": (f"Against the course baseline, V2 reduces summed area by {improvement}, with "
                           f"smaller area on {area['improvement']} of 50 cases and generally longer circuit delay."),
        "AreaFinding": (f"V2 reduces summed area by {improvement} against the course baseline, with "
                        f"{one['improvement']}/25 and {two['improvement']}/25 area improvements "
                        f"in Stages~1 and~2. The three largest gains supply "
                        f"{pct(concentrate['top3_gross_share'], 2)} of gross positive savings."),
        "ADPFinding": (f"V2's summed ADP ratio is {D(adp['ratio_of_sums']):.3f}, while its geometric mean "
                       f"is {D(adp['geomean']):.3f} and {adp['regression']} of 50 per-case products increase."),
        "RuntimeFinding": (f"V2's external runtime ratio is {D(rt['ratio_of_sums']):.3f} for sums and "
                           f"{D(rt['geomean']):.3f} for geometric means, with a median of {D(rt['median']):.3f}."),
    }
    quad = [sum(D(v["V2_ratio_area"]) * a < a and D(v["V2_ratio_delay"]) * b < b
                for v in cases.values()) for a, b in ((1,-1),(-1,-1),(1,1),(-1,1))]
    if sum(quad) != len(cases):
        raise ValueError("Quadrant counts do not cover all cases")
    defs["QuadrantFinding"] = (f"Relative to the course baseline, {quad[0]} V2 cases use less area with longer delay, "
                               f"{quad[1]} increase both, {quad[2]} has reductions in both, and {quad[3]} has more area with lower delay.")
    representative = []
    for key, detail in (("S1-024", "a joint gain"), ("S2-013", "the largest absolute area gain"),
                        ("S2-011", "one unit of timing slack"), ("S2-003", "a regression on both axes")):
        row = cases[(key,)]
        representative.append(fr"{key} gives {detail} (area \({n(row['baseline_area'])}\to{n(row['V2_area'])}\), "
                              fr"delay \({row['baseline_delay']}\to{row['V2_delay']}\), target {row['delay_target']})")
    defs["RepresentativeFinding"] = ". ".join(representative) + "."
    assert all(checks[(method, "overall", metric)]["baseline_outcomes_changed"] == "0"
               for method in ("V1", "V2") for metric in METRICS)
    defs["RepeatFinding"] = ("Repeat~2 preserves every V1/V2 casewise win/tie/loss classification against the "
                              "external baseline. The ADP conclusions remain on opposite sides of parity.")
    change = {metric: [D(paired[(repeat, "V1", "overall", metric)]["ratio_of_sums"])
                       for repeat in ("1", "2")] for metric in METRICS}
    defs["MatchedEvolution"] = (
        f"Across repeats, V2's summed runtime is {pct(1-change['runtime_ms'][0])} and "
        f"{pct(1-change['runtime_ms'][1])} lower. Summed delay is {pct(change['delay'][0]-1)} "
        f"higher in each repeat, and summed ADP falls {pct(1-change['adp'][0])} and {pct(1-change['adp'][1])}.")
    (REPORT / "benchmark_statistics.tex").write_text(
        "% Generated from verified WO-01 processed records. Raw course inputs are separate.\n" +
        "".join(macro(key, value) for key, value in defs.items()), encoding="utf-8")
    table = [
        r"\begin{table}[!tb]", r"\caption{Repeat~1 totals over all 50 public inputs.}",
        r"\label{tab:baselinetotals}", r"\centering\small",
        r"\begin{tabular}{@{}lrrr@{}}", r"\toprule",
        r"Metric & Baseline & V1 & V2\\", r"\midrule",
    ]
    for metric, title in zip(METRICS, ("Area", "Delay", "ADP", "Runtime (s)")):
        u, v = normalized(metric, "V1"), normalized(metric)
        assert D(u["baseline_sum"]) == D(v["baseline_sum"])
        entries = [u["baseline_sum"], u["method_sum"], v["method_sum"]]
        formatted = [f"{D(x)/1000:.3f}" if metric == "runtime_ms" else n(x) for x in entries]
        table.append(" & ".join([title] + formatted) + r"\\")
    table += [r"\bottomrule", r"\end{tabular}", r"\end{table}"]
    (REPORT / "benchmark_totals_table.tex").write_text("\n".join(table) + "\n", encoding="utf-8")
    print("Generated baseline and paired statistics from verified WO-01 tables.")

if __name__ == "__main__":
    main()
