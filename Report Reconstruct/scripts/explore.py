"""Quantify area concentration, area-delay trade-offs and matched architecture comparisons."""
from collections import Counter
from decimal import Decimal as D
from statistics import median

from reconstruct import METRICS, NA, OUT, comparison, ratio, read_csv, save_csv

STAGES = (1, 2, "overall")

def concentration(group):
    savings = sorted(group, key=lambda row: (-int(row["area_saved"]), row["case_id"]))
    gross = sum(max(int(row["area_saved"]), 0) for row in savings)
    penalty = -sum(min(int(row["area_saved"]), 0) for row in savings)
    cumulative = 0
    ranks = []
    for position, row in enumerate(savings, start=1):
        saved = int(row["area_saved"])
        cumulative += max(saved, 0)
        ranks.append(dict(case_id=row["case_id"], rank=position, area_saved=saved,
                          cumulative_gross=cumulative, cumulative_gross_share=ratio(cumulative, gross)))
    summary = dict(n=len(group), gross=gross, penalty=penalty, net=gross-penalty,
                   top1_gross_share=ranks[0]["cumulative_gross_share"],
                   top3_gross_share=ranks[2]["cumulative_gross_share"],
                   top5_gross_share=ranks[4]["cumulative_gross_share"],
                   top3_cases=" ".join(row["case_id"] for row in ranks[:3]),
                   positive_cases=sum(int(row["area_saved"]) > 0 for row in group))
    return ranks, summary

def main():
    raw = read_csv(OUT / "casewise_comparison.csv")
    four = read_csv(OUT / "four_method_matched.csv")
    concentration_cases = []
    concentration_summaries = []
    quadrant_rows = []
    paired_rows = []
    for repeat in ("1", "2"):
        for method in ("V1", "V2"):
            for stage in STAGES:
                group = [row for row in raw if row["repeat"] == repeat and row["method"] == method
                         and stage in (int(row["stage"]), "overall")]
                identifiers = dict(repeat=repeat, method=method, stage=stage)
                ranks, summary = concentration(group)
                concentration_cases.extend({**identifiers, **row} for row in ranks)
                concentration_summaries.append({**identifiers, **summary})
                counts = Counter((row["outcome_area"], row["outcome_delay"]) for row in group)
                for area in ("improvement", "tie", "regression"):
                    for delay in ("improvement", "tie", "regression"):
                        quadrant_rows.append(dict(**identifiers, area_outcome=area, delay_outcome=delay,
                                                  n=counts[(area, delay)]))
        matching = {(row["case_id"], row["method"]): row for row in four if row["repeat"] == repeat}
        final_rows = [row for (case, method), row in matching.items() if method == "V2"]
        for comparator in ("V1", "J51", "R10.0"):
            for stage in STAGES:
                selected = [row for row in final_rows if stage in (int(row["stage"]), "overall")]
                for metric in METRICS:
                    pairs = [(D(row[metric]), D(matching[(row["case_id"], comparator)][metric]))
                             for row in selected]
                    outcomes = Counter(comparison(v, b) for v, b in pairs)
                    ratios = [v/b for v, b in pairs if b]
                    paired_rows.append(dict(repeat=repeat, comparator=comparator, stage=stage,
                                            metric=metric, n=len(pairs), ratio_n=len(ratios),
                                            ratio_of_sums=ratio(sum(v for v, _ in pairs), sum(b for _, b in pairs)),
                                            median_ratio=median(ratios) if ratios else NA,
                                            **{x: outcomes[x] for x in ("improvement", "tie", "regression")}))
    for name, rows in (("area_concentration_casewise", concentration_cases),
                       ("area_concentration_summary", concentration_summaries),
                       ("area_delay_quadrants", quadrant_rows), ("matched_v2_pairs", paired_rows)):
        save_csv(name, rows)
    print("Computed area concentration, area-delay quadrants, and matched V2 pairs for both repeats.")

if __name__ == "__main__":
    main()
