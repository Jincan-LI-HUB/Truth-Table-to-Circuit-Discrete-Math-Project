"""Rebuild all course comparisons and the preliminary LaTeX table from archived inputs."""
import csv
from decimal import Decimal, getcontext
import hashlib
import json
from pathlib import Path
import re
from statistics import median

from openpyxl import load_workbook

getcontext().prec = 36
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
REPO = RAW / "repository"
ARCH = REPO / "Final_Submission_by_Zeyun_DU"
MATCHED = ARCH / "integration/data/matched"
OUT = ROOT / "data/processed"
METRICS = ("area", "delay", "runtime_ms", "adp")
BANKS = ("stage1", "stage2")
NAMES = tuple(f"case_{n:03d}.txt" for n in range(1, 26))
KEYS = [(bank, name) for bank in BANKS for name in NAMES]
METHODS = {"Z1": "V1", "J51": "J51", "R10.0": "R10.0", "Integrated Final": "V2"}
COURSE = ("V1", "V2")
D = Decimal
NA = "NA"

def require(condition, message):
    if not condition:
        raise ValueError(message)

def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))

def save_csv(name, rows):
    with (OUT / f"{name}.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

def read_json(path):
    return json.loads(path.read_bytes())

def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

def key_fields(bank, name):
    return dict(stage=int(bank[-1]), case_id=f"S{bank[-1]}-{name[5:8]}", filename=name)

def nonnegative(value, integral=False):
    parsed = D(str(value))
    require(parsed.is_finite() and parsed >= 0 and
            (not integral or parsed == parsed.to_integral_value()), f"Invalid metric: {value}")
    return int(parsed) if integral else parsed

def values(area, delay, runtime_ms):
    area = nonnegative(area, integral=True)
    delay = nonnegative(delay, integral=True)
    return dict(area=area, delay=delay, runtime_ms=nonnegative(runtime_ms), adp=area * delay)

def ratio(value, baseline):
    return D(value) / baseline if baseline else NA

def comparison(value, baseline):
    return "improvement" if value < baseline else "regression" if value > baseline else "tie"

def base_rows():
    workbook = load_workbook(RAW / "UFUG2106-2027-Final Project Baseline.xlsx",
                             read_only=True, data_only=False)
    try:
        require(len(workbook.worksheets) == 1, "Unexpected baseline sheet count")
        sheet = workbook.active
        rows = list(sheet.values)
        require(rows[0][0] == "stage 1" and rows[0][5] == "stage 2", "Invalid bank headers")
        require(rows[1][:9] == ("Case", "Area", "Delay", "ADP(Area*Delay)", "Runtime (ms)",
                                "Area", "Delay", "ADP", "Runtime (ms)"), "Invalid metric headers")
        baseline = {}
        for row_number, row in enumerate(rows[2:], start=3):
            if not any(cell is not None for cell in row):
                continue
            require(len(row) >= 9 and all(cell is None for cell in row[9:]),
                    f"Unexpected baseline fields at row {row_number}")
            filename, *metrics = row[:9]
            require(filename in NAMES, f"Unknown baseline case: {filename}")
            for bank, start, columns in zip(BANKS, (0, 4), ("B:E", "F:I")):
                area, delay, workbook_adp, runtime = metrics[start:start+4]
                key = bank, filename
                require(key not in baseline, f"Duplicate baseline key: {key}")
                data = values(area, delay, runtime)
                require(data["adp"] == nonnegative(workbook_adp, integral=True),
                        f"Baseline ADP mismatch: {key}")
                baseline[key] = {**key_fields(*key), **data, "workbook_sheet": sheet.title,
                                 "workbook_row": row_number, "workbook_metric_columns": columns}
        require(set(baseline) == set(KEYS), "Baseline key coverage")
        return baseline
    finally:
        workbook.close()

def verify_inputs(environment):
    expected = {f"{bank}/{name}" for bank, name in KEYS}
    require(set(environment["input_sha256"]) == expected, "Input hash coverage")
    available = {path.relative_to(REPO / "data").as_posix()
                 for bank in BANKS for path in (REPO / "data" / bank).glob("*.txt")}
    require(available == expected, "Public input file coverage")
    require(sha(REPO / "evaluator") == environment["evaluator_sha256"], "Evaluator hash mismatch")
    require(set(environment["source_sha256"]) == set(METHODS), "Missing method provenance")
    upstream = read_json(ARCH / "PROVENANCE.json")
    upstream_hashes = {row["path"]: row["sha256"] for row in upstream["imported_files"]}
    source_rows = []
    for method, hashes in environment["source_sha256"].items():
        require(hashes, f"Empty source record for {method}")
        for name, digest in hashes.items():
            require(sha(REPO / name) == digest, f"Source mismatch: {name}")
            if method == "Integrated Final":
                require(upstream_hashes[name.removeprefix("Final_Submission_by_Zeyun_DU/")] == digest,
                        f"Pinned source hash mismatch: {name}")
            source_rows.append(dict(method=METHODS[method], archive_method=method, source=name, sha256=digest))
    require(sha(ARCH / "src/synth.cpp") == upstream_hashes["src/synth.cpp"] ==
            next(iter(environment["source_sha256"]["Z1"].values())), "Z1 source identity mismatch")
    metadata = {}
    for bank, name in KEYS:
        source = f"{bank}/{name}"
        path = REPO / "data" / source
        digest = sha(path)
        require(digest == environment["input_sha256"][source], f"Public input hash mismatch: {source}")
        rows = path.read_bytes().splitlines()
        n, m = int(rows[0]), int(rows[1])
        assignments = 1 << n
        truth = rows[2].split()
        require(len(truth) == assignments and
                all(len(word) == m and not word.translate(None, b"01") for word in truth),
                f"Truth table dimensions/content: {source}")
        tail = [int(token) for line in rows[7:] for token in line.split()]
        require(len(tail) <= 2 and all(value >= 0 for value in tail), f"Invalid limits: {source}")
        limit, ram = (tail + [0, 0])[:2]
        target = int(rows[6])
        require(target > 0, f"Invalid target: {source}")
        metadata[(bank, name)] = {
            **key_fields(bank, name), "delay_target": target, "runtime_limit_ms": limit,
            "ram_limit_kib": ram, "assignments": assignments, "inputs": n, "outputs": m,
            "public_input_sha256": digest,
        }
    return metadata, source_rows

def matched_rows(metadata, environment):
    expected_order = [(repeat, bank, method) for repeat in (1, 2)
                      for bank in (BANKS if repeat == 1 else reversed(BANKS))
                      for method in (METHODS if repeat == 1 else reversed(METHODS))]
    actual_order = [(row["repeat"], row["bank"], row["method"]) for row in environment["run_order"]]
    require(bool(environment["finished_utc"]) and actual_order == expected_order, "Matched run order")
    raw = read_csv(ARCH / "integration/data/matched_case_metrics.csv")
    canonical = {(int(row["repeat"]), row["bank"], row["case"], row["method"]): row for row in raw}
    expected = {(r, b, c, m) for r, b, m in expected_order for c in NAMES}
    require(len(raw) == len(canonical) and set(canonical) == expected, "Matched CSV coverage")
    matched = {}
    for run in environment["run_order"]:
        repeat, bank, method = run["repeat"], run["bank"], run["method"]
        report = run["report"]
        official = read_csv(MATCHED / report)
        require(len(official) == 25 and {row["case"] for row in official} == set(NAMES), report)
        require(run["evaluator_exit_code"] == 0 and all(row["status"] == "PASS" for row in official), report)
        independent = {}
        if method == "Integrated Final":
            path = MATCHED / "independent" / (Path(report).stem + ".json")
            evidence = read_json(path)
            require(evidence["independent"] and evidence["all_rows_checked"], f"Incomplete replay: {path}")
            cases = evidence["cases"]
            independent = {row["case"]: row for row in cases}
            require(len(cases) == 25 and set(independent) == set(NAMES), f"Replay coverage: {path}")
        for row in official:
            name = row["case"]
            record = canonical[(repeat, bank, name, method)]
            meta = metadata[(bank, name)]
            for field in ("status", "area", "delay", "runtime_ms"):
                require(row[field] == record[field], f"{report} {name} {field}")
            for source, field in (("target", "delay_target"), ("time_limit_ms", "runtime_limit_ms"),
                                  ("ram_limit_kib", "ram_limit_kib"), ("assignments", "assignments")):
                require(int(record[source]) == meta[field], f"Input metadata mismatch: {record}")
            data = values(record["area"], record["delay"], record["runtime_ms"])
            delay_ok = data["delay"] <= meta["delay_target"]
            runtime_ok = meta["runtime_limit_ms"] == 0 or data["runtime_ms"] <= meta["runtime_limit_ms"]
            require(delay_ok == (row["target_met"] == "yes") == bool(int(record["target_met"]))
                    and int(record["delay_slack"]) == meta["delay_target"] - data["delay"], record)
            replay = name in independent
            require(int(record["independent_replay"]) == int(replay), f"Replay provenance: {record}")
            if replay:
                item = independent[name]
                expected_replay = (data["area"], data["delay"], meta["delay_target"], delay_ok,
                                   meta["assignments"], meta["inputs"], meta["outputs"], True)
                require(tuple(item[f] for f in ("area", "delay", "target", "target_met",
                                                "assignments", "n", "m", "valid")) == expected_replay,
                        f"Replay mismatch: {item}")
            normalized = dict(repeat=repeat, method=METHODS[method], archive_method=method,
                              **meta, **data, evaluator_status=row["status"],
                              functional_correctness="P", correctness_evidence=
                              "evaluator PASS + archived exhaustive replay" if replay else "evaluator PASS",
                              delay_ok="Y" if delay_ok else "N", runtime_ok="Y" if runtime_ok else "N",
                              independent_replay="PASS" if replay else "NA",
                              delay_slack=int(record["delay_slack"]), evaluator_report=report,
                              replay_record=f"independent/{Path(report).stem}.json" if replay else NA)
            matched[(repeat, bank, name, METHODS[method])] = normalized
    return matched

def quantile(values, probability):
    if not values:
        return NA
    index = D(len(values) - 1) * D(probability)
    low = int(index)
    high = min(low+1, len(values)-1)
    return values[low] + (values[high] - values[low]) * (index - low)

def distribution(values):
    ordered = sorted(v for v in values if v != NA)
    positive = [v for v in ordered if v > 0]
    return dict(n_ratio=len(ordered), n_positive_geomean=len(positive),
                geomean=(sum(v.ln() for v in positive) / len(positive)).exp() if positive else NA,
                minimum=ordered[0] if ordered else NA, q1=quantile(ordered, ".25"),
                median=median(ordered) if ordered else NA, q3=quantile(ordered, ".75"),
                p90=quantile(ordered, ".90"), maximum=ordered[-1] if ordered else NA)

def per_case(baseline, matched):
    return [
        {**row, **{f"baseline_{m}": baseline[(bank, name)][m] for m in METRICS},
         **{f"ratio_{m}": ratio(row[m], baseline[(bank, name)][m]) for m in METRICS},
         **{f"outcome_{m}": comparison(row[m], baseline[(bank, name)][m]) for m in METRICS},
         "area_saved": baseline[(bank, name)]["area"] - row["area"]}
        for (repeat, bank, name, method), row in sorted(matched.items()) if method in COURSE
    ]

def grouped(rows, methods):
    for repeat in (1, 2):
        for method in methods:
            group = [row for row in rows if row["repeat"] == repeat and row["method"] == method]
            for stage in (1, 2, "overall"):
                yield repeat, method, stage, [row for row in group if stage in (row["stage"], "overall")]

def aggregates(comparisons):
    rows = []
    for repeat, method, stage, group in grouped(comparisons, COURSE):
        for metric in METRICS:
            base_sum = sum(row[f"baseline_{metric}"] for row in group)
            method_sum = sum(row[metric] for row in group)
            counts = [sum(row[f"outcome_{metric}"] == outcome for row in group)
                      for outcome in ("improvement", "tie", "regression")]
            fields = distribution([row[f"ratio_{metric}"] for row in group])
            rows.append(dict(repeat=repeat, method=method, stage=stage, metric=metric, n=len(group),
                             baseline_sum=base_sum, method_sum=method_sum,
                             ratio_of_sums=ratio(method_sum, base_sum), **fields,
                             improvement=counts[0], tie=counts[1], regression=counts[2],
                             denominator_zero=sum(row[f"baseline_{metric}"] == 0 for row in group),
                             numerator_zero=sum(row[metric] == 0 for row in group)))
    return rows

def summaries(matched):
    results = []
    for repeat, method, stage, group in grouped(list(matched.values()), METHODS.values()):
        budget = [D(row["runtime_ms"]) / row["runtime_limit_ms"] for row in group if row["runtime_limit_ms"]]
        results.append(dict(repeat=repeat, method=method, stage=stage, n=len(group),
                            evaluator_pass=sum(row["evaluator_status"] == "PASS" for row in group),
                            correctness_pass=sum(row["functional_correctness"] == "P" for row in group),
                            delay_met=sum(row["delay_ok"] == "Y" for row in group),
                            runtime_met=sum(row["runtime_ok"] == "Y" for row in group),
                            unlimited_runtime=sum(row["runtime_limit_ms"] == 0 for row in group),
                            independent_replay_pass=sum(row["independent_replay"] == "PASS" for row in group),
                            independent_replay_available=sum(row["independent_replay"] != NA for row in group),
                            **{f"sum_{m}": sum(row[m] for row in group) for m in METRICS},
                            median_runtime_ms=median(row["runtime_ms"] for row in group),
                            min_slack=min(row["delay_slack"] for row in group),
                            median_slack=median(row["delay_slack"] for row in group),
                            positive_limit_n=len(budget), max_fraction_runtime_limit=max(budget) if budget else NA))
    return results

def stability(matched, comparisons):
    indexed = {(r, b, c, m): row for (r, b, c, m), row in matched.items()}
    course = {(row["repeat"], row["case_id"], row["method"]): row for row in comparisons}
    details = []
    for bank, name in KEYS:
        for method in METHODS.values():
            first, second = (indexed[(repeat, bank, name, method)] for repeat in (1, 2))
            for metric in METRICS:
                initial, later = first[metric], second[metric]
                sign_changed = NA
                if method in COURSE:
                    sign_changed = int(course[(1, first["case_id"], method)][f"outcome_{metric}"] !=
                                       course[(2, first["case_id"], method)][f"outcome_{metric}"])
                details.append(dict(**key_fields(bank, name), method=method, metric=metric,
                                    repeat1=initial, repeat2=later, delta=later-initial,
                                    ratio_repeat2_over_repeat1=ratio(later, initial),
                                    baseline_outcome_changed=sign_changed))
    results = []
    for method in METHODS.values():
        for stage in (1, 2, "overall"):
            for metric in METRICS:
                group = [r for r in details if r["method"] == method and r["metric"] == metric and
                         stage in (r["stage"], "overall")]
                r1, r2 = (sum(row[f"repeat{rep}"] for row in group) for rep in (1, 2))
                results.append(dict(method=method, stage=stage, metric=metric, n=len(group),
                                    repeat1_sum=r1, repeat2_sum=r2, sum_ratio_r2_over_r1=ratio(r2, r1),
                                    equal_cases=sum(r["delta"] == 0 for r in group),
                                    max_abs_delta=max(abs(r["delta"]) for r in group),
                                    baseline_outcomes_changed=sum(r["baseline_outcome_changed"] for r in group)
                                    if method in COURSE else NA,
                                    **distribution([r["ratio_repeat2_over_repeat1"] for r in group])))
    return details, results

def table_rows(baseline, matched):
    table = []
    for bank, name in KEYS:
        base = baseline[(bank, name)]
        first = matched[(1, bank, name, "V1")]
        table_row = {**key_fields(bank, name),
                     "repeat": 1, "delay_target": first["delay_target"],
                     "runtime_limit_ms": first["runtime_limit_ms"],
                     **{f"baseline_{m}": base[m] for m in METRICS}}
        for method in COURSE:
            row = matched[(1, bank, name, method)]
            fields = METRICS + ("evaluator_status", "functional_correctness", "correctness_evidence",
                                "delay_ok", "runtime_ok", "independent_replay")
            table_row.update({f"{method}_{f}": row[f] for f in fields})
            table_row.update({f"{method}_ratio_{m}": ratio(row[m], base[m]) for m in METRICS})
        table.append(table_row)
    return table

def write_latex(table):
    lines = [
        r"% Generated by scripts/reconstruct.py from matched repeat 1. Requires booktabs.",
        r"% Include this fragment inside the course template document. CSV carries full precision.",
        r"% Two 25-row floats use the course template's grouped columns.",
    ]
    for stage in (1, 2):
        lines += [
            r"\begin{table*}[p]",
            rf"\caption{{Stage {stage} public cases, matched repeat 1. "
            r"Triples are area, delay and runtime (ms). C is evaluator-supported correctness. "
            r"D? and T? indicate delay and runtime compliance. Ratios use the course baseline.}",
            rf"\label{{tab:course-results-s{stage}}}",
            r"\centering\small\setlength{\tabcolsep}{2.7pt}",
            r"\begin{tabular}{lcccccccccccc}",
            r"\toprule",
            r" & Limits & Course baseline & \multicolumn{5}{c}{V1} & \multicolumn{5}{c}{V2}\\",
            r"\cmidrule(lr){4-8}\cmidrule(lr){9-13}",
            r"Case & $D^*/L$ & $A/D/T$ & $A/D/T$ & C & D? & T? & vs.\ baseline & "
            r"$A/D/T$ & C & D? & T? & vs.\ baseline\\",
            r"\midrule",
        ]
        for row in table:
            if row["stage"] != stage:
                continue
            raw = lambda prefix: "/".join(str(row[f"{prefix}_{m}"]) for m in METRICS[:3])
            cells = [row["case_id"], f"{row['delay_target']}/{row['runtime_limit_ms']}", raw("baseline")]
            for method in COURSE:
                ratios = [row[f"{method}_ratio_{m}"] for m in METRICS[:3]]
                cells.extend([raw(method), row[f"{method}_functional_correctness"],
                              row[f"{method}_delay_ok"], row[f"{method}_runtime_ok"],
                              "/".join(x if x == NA else f"{x:.3f}" for x in ratios)])
            lines.append(" & ".join(cells) + r"\\")
        lines += [r"\bottomrule", r"\end{tabular}", r"\end{table*}", ""]
    (ROOT / "report/course_results_table.tex").write_text("\n".join(lines), encoding="utf-8")

def main():
    baseline = base_rows()
    environment = read_json(MATCHED / "environment.json")
    metadata, source_rows = verify_inputs(environment)
    matched = matched_rows(metadata, environment)
    normalized = []
    for key in KEYS:
        row = baseline[key]
        meta = metadata[key]
        normalized.append({**row, "public_input_sha256": meta["public_input_sha256"],
                           "delay_target": meta["delay_target"], "runtime_limit_ms": meta["runtime_limit_ms"],
                           "delay_within_numeric_target": int(row["delay"] <= meta["delay_target"]),
                           "runtime_within_numeric_limit": int(meta["runtime_limit_ms"] == 0 or
                                                                row["runtime_ms"] <= meta["runtime_limit_ms"]),
                           "evaluator_status": NA, "functional_correctness": NA, "independent_replay": NA})
    comparisons = per_case(baseline, matched)
    table = table_rows(baseline, matched)
    repeat_cases, repeat_summary = stability(matched, comparisons)
    outputs = {
        "baseline_normalized": normalized,
        "baseline_totals": [dict(stage=stage, n=len(group), **{m: sum(row[m] for row in group) for m in METRICS})
                            for stage in (1, 2, "overall")
                            for group in [[row for row in normalized if stage in (row["stage"], "overall")]]],
        "public_input_metadata": list(metadata.values()), "matched_source_identities": source_rows,
        "four_method_matched": [matched[key] for key in sorted(matched)],
        "casewise_comparison": comparisons, "aggregate_metrics": aggregates(comparisons),
        "compliance_counts": summaries(matched), "course_results_table": table,
        "repeat_casewise": repeat_cases, "repeat_stability": repeat_summary,
    }
    for name, rows in outputs.items():
        save_csv(name, rows)
    write_latex(table)
    print("Verified 50 workbook observations, 50 input hashes, "
          "400 evaluator observations and 100 archived V2 exhaustive replay records.")
    for row in outputs["baseline_totals"]:
        print(row)

if __name__ == "__main__":
    main()
