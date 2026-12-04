"""Apply the reviewed WO-03 corrections after assembling the Gate 2R source."""
from pathlib import Path

REPORT = Path(__file__).resolve().parents[1] / "report"


def block(text, first, after, replacement):
    begin = text.index(first)
    end = text.index(after, begin + len(first))
    return text[:begin] + replacement.rstrip() + "\n\n" + text[end:]


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Expected one WO-03 source anchor: {old}")
    return text.replace(old, new)


def main():
    manuscript = REPORT / "main.tex"
    text = manuscript.read_text(encoding="utf-8")
    text = block(text, "V1 already combines", r"\begin{table}", r"""V1 combines complemented BDDs, sampled influence, seeded order search, weighted physical mapping and associative balancing \cite{stage1submitted}. It ranks complete networks by lateness to the stated target, then by area and delay. V2 retains this decision-mapping line and schedules the imported J51 BDD and cover constructors, with typed rebalancing, area recovery, and algebraic and polarity remapping. From R10.0 it inherits the four-leaf truth-function cut mapper and bounded SOP-polish settings. The integrated controller calls this polish once on its incumbent. Its scheduling, compact-candidate tracking and output-root mixing govern how complete and partial candidates compete. Cross-output factoring, cofactor-based timing cuts and critical-path recovery expand the choices within that integration. CompactChoice can retain a cheaper stated-target-feasible network while the main incumbent seeks another unit of slack. The final rescue uses the stated target and runs only on a late incumbent. The integration record credits Codex with assistance implementing timing rescue and verifying the release \cite{stage2trial,stage2integration,integrationaudit}.""")
    text = block(text, "Clock checks occur at explicit boundaries.", r"\subsection{The imported J51 portfolio}", r"""The optional BDD construction checks the clock every 8192 recursive calls, and the SOP library checks every 32 eligible roots. Balancing, candidate finalization and writing can continue past a nominal cutoff. With a positive Linux memory cap, the optional-search admission check reads resident pages from \nolinkurl{/proc/self/statm}, converts them to KiB and rounds the estimate of additional allocation up to KiB. It approximates the rule
\begin{equation}
M_{\mathrm{current}}+\widehat M_{\mathrm{extra}}
\lesssim 0.75M_{\mathrm{limit}}.
\label{eq:memoryadmission}
\end{equation}
The implementation requires the sum to be strictly below \texttt{limit - limit/4}, using integer division. A failed RSS read, insufficient estimated headroom or certain caught allocation failures set a sticky stop flag for optional search. With no positive cap, the RSS probe is bypassed. Optional search preserves a complete incumbent when one exists. If the initial mapping cannot complete, the bounded-suffix streaming constructor provides a fallback that avoids holding a complete speculative DAG in memory. The admission estimate cannot bound a later allocation peak, and checkpoint spacing leaves room for work between clock checks. Neither peak memory nor wall-clock time is strictly bounded by these checks.""")
    disclosure = (REPORT.parent / "release/CONTRIBUTIONS_FOR_CONFIRMATION.md").read_text(encoding="utf-8")
    candidate = disclosure.split("<!-- wording begins -->\n", 1)[1].split("<!-- wording ends -->", 1)[0].strip()
    text = block(text, "Zeyun Du authored Z1", r"\section{Conclusion and Reproducibility}",
                 candidate.removesuffix(".") + r" \cite{stage2trial,stage2integration,integrationaudit}.")
    text = block(text, "The following tables report matched repeat", r"\begingroup", r"""The tables report matched repeat~1 and identify each case by stage. \(A\) is weighted area, \(D\) is circuit delay, and \(T\) is synthesis runtime in milliseconds. \(D^*\) is the case-specific delay target, denoted \(\Delta\) in the text. \(L\) is the runtime limit in milliseconds. C is evaluator-supported correctness, with P marking correctness supported by an evaluator PASS. D? records delay-target compliance, T? records runtime-limit compliance, and Y means the condition is satisfied. Each ratio triple is ordered \(A/D/T\), with each metric divided separately by its course baseline value for that case. Baseline delay and runtime compliance can be checked against the input limits using the recorded numbers. The workbook supplies no evaluator correctness, independent replay or execution-environment evidence.""")
    manuscript.write_text(text, encoding="utf-8", newline="\r\n")

    evaluation = REPORT / "evaluation.tex"
    text = evaluation.read_text(encoding="utf-8")
    text = replace_once(text, "The course workbook provides an external baseline aligned by bank and case.",
                        r"The Course Baseline is the instructor-provided benchmark workbook, aligned by bank and case \cite{coursebaseline}.")
    evaluation.write_text(text, encoding="utf-8", newline="\r\n")

    bibliography = REPORT / "references.bib"
    text = bibliography.read_text(encoding="utf-8")
    if "@misc{coursebaseline," not in text:
        text = text.rstrip() + "\n\n" + r"""@misc{coursebaseline,
  title = {{UFUG2106-2027-Final Project Baseline.xlsx}},
  key = {UFUG2106 Course Baseline},
  howpublished = {Instructor-provided UFUG2106 benchmark workbook},
  note = {Course-distributed spreadsheet}
}
"""
        bibliography.write_text(text, encoding="utf-8", newline="\r\n")


if __name__ == "__main__":
    main()
