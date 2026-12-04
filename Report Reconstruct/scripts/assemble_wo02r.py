"""Build the comprehensive ACM source from the two frozen manuscript checkpoints."""
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "report"
IEEE = "4e3fd485081f7a3dd4a23a54cbd5aa52db7d9587"
PRIOR = "b8ef6672018e60b6b54c4ecf245f2151a8fbbfd5"

def checkpoint(copy, revision, source):
    if copy.is_file():
        return copy.read_text(encoding="utf-8-sig")
    return subprocess.check_output(["git", "show", f"{revision}:{source}"],
                                   cwd=ROOT.parent).decode("utf-8-sig")

def section(text, start, end):
    begin = text.index(start)
    return text[begin:text.index(end, begin + len(start))].strip()

def replace(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Expected one match: {old[:100]}")
    return text.replace(old, new, 1)

def substitute(text, first, last, new):
    return replace(text, section(text, first, last), new.strip())

def inherited(text):
    descriptions = {
        "budget": "Two alternative main search schedules precede separately recomputed SOP, factor, repair and rescue windows.",
        "contributions": "Ranked signed area gains, the cumulative share of gross positive savings, and stage-level net savings compare Integrated Final with R10.0.",
        "resources": "Paired runtime and direct process peak RSS ratios appear beside per-case shares of the positive runtime limit.",
        "tradeoffs": "R10.0 is the reference in both panels. The first shows absolute area and delay changes and the second replaces absolute area by relative area.",
        "ablations": "Panels show the R8.6 SOP quota and reclamation factorial, the R9.1 frequency and magnitude contrast, and the R10.1 policy trade-off.",
    }
    text = text.replace("{figures/phase_c_", "{phase_c_")
    for label, explanation in descriptions.items():
        marker = r"\label{fig:" + label + "}"
        if marker in text:
            text = replace(text, marker, r"\Description{" + explanation + "}\n" + marker)
    return text

ABSTRACT = r"""
\begin{abstract}
How can a synthesis program explore functionally equivalent multi-output circuits under finite time and memory while reducing shared area and preserving timing? We separate the Boolean representation from its gate DAG and use exact live-cone accounting to compare complete and mixed-output candidates. Bounded truth-function cuts generate both smaller and faster physical alternatives. Required arrivals guide timing-oriented cuts, while cofactor and bidecomposition identities allow a late output to be rebuilt with a different structure. In two matched repeats on 50 public cases, Integrated Final reduces summed area by about 22.6\% versus the submitted Stage~1 solver and 14.4\% versus the independent R10.0 research solver, using 2.14--2.20 times R10.0's summed synthesis time. \CourseAbstract{} All public circuits produced by Integrated Final meet their delay targets, and the archive records 100 exhaustive independent replays. A generated case still misses a demonstrably feasible target. The evidence characterizes the complete solvers at their chosen budgets.
\end{abstract}
"""
MEMORY = r"""
With a positive Linux memory cap, the admission check reads resident pages from \nolinkurl{/proc/self/statm}, converts them to KiB, and rounds estimated extra bytes up to KiB. Its approximate rule is
\begin{equation}
M_{\mathrm{current}}+\widehat M_{\mathrm{extra}}
\lesssim 0.75M_{\mathrm{limit}}.
\label{eq:memoryadmission}
\end{equation}
The code uses a strict comparison against \texttt{limit - limit/4}, with integer rounding. A failed read, an estimated allocation that exhausts the headroom, or certain caught allocation failures can latch optional search off. With no positive cap, the RSS probe is bypassed. The estimate cannot account for later allocation peaks or for a lengthy operation between checks. Its purpose is to avoid admitting speculative state when resources are already tight, leaving space for completing and serializing a valid incumbent. A clock checkpoint serves the analogous purpose for time. The bounded-suffix streaming fallback avoids keeping a complete speculative DAG in memory when the first mapping cannot be completed.
"""
RESERVE = r"""
Assuming both feasible sets are nonempty, minimizing over their inclusion gives
\begin{equation}
\min_{G\in\mathcal F_\Delta} A(G)
\le \min_{G\in\mathcal F_\delta} A(G).
\label{eq:reservecost}
\end{equation}
The reserve can therefore exclude the least-area solution at the stated target. These are theoretical sets containing all legal realizations of \(F\). The solver ranks only the candidates it completes. Even if the minima over both theoretical sets coincide, the search may find a cheap stated-target circuit before finding any comparable reserved-target circuit. CompactChoice keeps a designated stated-target-feasible candidate when memory permits. Critical repair then tests whether some of its path delay can be removed. Mixing can keep its cheaper output cones when they coexist with faster incumbent cones and improve the complete-network rank. Both operations create alternatives within finite windows. They cannot recover every small circuit the stricter target excludes.
"""
MIX = r"""
To derive the update, write each old or new union as the disjoint union of \(U_j\) and the part of its proposed cone outside \(U_j\). The cost \(w(U_j)\) cancels. This cancellation explains why changing a root can have a different payoff after another root moves. It also explains why an exact row-wise gate count cannot turn the whole problem into independent decisions. The live-reference invariant supplies exact costs for the moves the search actually visits.
"""
INTERACTION = r"""
For a fixed shared assignment, take two variables \(i\in X\) and \(j\in Y\), fixing all other variables. Write the corresponding \(2\times2\) slice as \(T\). An AND of one row factor and one column factor satisfies
\(T_{00}T_{11}=T_{10}T_{01}\), since both sides multiply the same four factor values. For OR, the corresponding two diagonal disjunctions both combine all four factor values. For XOR, each factor value occurs twice in the four-entry XOR, which must be zero. These are necessary slice conditions for variables on opposite exclusive sides. One violated slice rules out that separation for the chosen operator, so the implementation adds an edge between \(i\) and \(j\) in that operator's interaction graph.

For each proposed shared set \(S\) of at most three variables, remove its vertices from the graph. Every remaining connected component must stay on one side because each edge enforces co-location. The solver orders components by size and assigns each to the smaller current block. It favors smaller shared sets and more balanced candidates before constructing the factors. This operation proposes a split and can miss a different grouping with better physical timing. The solver constructs the projection or anchored factors and compares their composition with \emph{every} original row, including degenerate slices, before recursive synthesis. Thus the interaction graph screens the partition, while the subsequent row test verifies its exact reconstruction.
"""
CONCLUSION = r"""
\section{Conclusion and Reproducibility}
The central design question was how to search for a smaller legal circuit when function equality, physical cost and time constrain different choices. Shannon and cofactor identities let a solver change the implementation while keeping the function fixed. Gate sharing then makes the cost of a cone depend on the other live roots. Exact union accounting answers the local cost question, while the joint-switch example identifies why a greedy sweep cannot answer the global one. Keeping the full candidate comparison alongside mixing preserves an additional path to profitable joint changes.

The controller turns these distinctions into a resource policy. It completes an incumbent, allocates time between decision and physical candidate families, and spends remaining time selectively on exact area and timing alternatives. Reserve, compact choice and conditional recovery address different gaps between a small circuit and a feasible one. The matched results explain why the team selected Integrated Final over a faster independent solver at the measured operating points. The external baseline and the aggregation reversal show that that decision should be interpreted in terms of both the magnitude and frequency of gains. The generated witness sets a concrete limit on the search's coverage.

The team archive contains \nolinkurl{src/synth_stage2.cpp}, the imported modules and attribution in \nolinkurl{src/round51/ORIGIN.md}. The archived evaluator inputs, matched case records, replay results and standalone RSS series identify the evidence \cite{integrationaudit,stage2integration}. The original \nolinkurl{build_casewise.py}, \nolinkurl{build_phase_c_figures.py} and \nolinkurl{verify.py} reproduce or check the original evidence presentations. The reconstruction preserves their recipes and supplies processed data, an additional figure generator and a build runbook. The reconstructed release ZIP was verified by payload against the upstream pin. The actual Canvas upload and hidden-case outcomes remain unverified.
"""
APPENDICES = r"""
\clearpage
\onecolumn
\appendix
\section{Complete Course Benchmark Results}
\label{sec:appendix}
The following tables report matched repeat~1 with a separate stage label on every case. Each ratio divides the matched version's measurement by the same course case's external baseline. C, D? and T? refer to evaluator-supported correctness, timing-target compliance and runtime-limit compliance. Baseline correctness and measurement conditions are undocumented.
\begingroup
\renewenvironment{table*}[1][]{%
  \par\noindent\begin{minipage}{\textwidth}\captionsetup{type=table}%
}{\end{minipage}\par\clearpage}
\input{course_results_table.tex}
\endgroup

\section{Four-Method Matched Case Tables}
\label{sec:matchedappendix}
These are the original project's completed two-repeat matched runs. Each repeat/stage group contains 25 distinct cases. All four solvers received evaluator PASS and met both recorded targets and positive input runtime limits on each case. The separate independent replay evidence covers Integrated Final. Tables retain the original measurement grouping, and the accompanying CSV preserves each method's full recorded precision and status.
\input{wo02r_matched_casewise.tex}

\clearpage
\section{Course Baseline Distribution Supplement}
\label{sec:baselinesupp}
\input{baseline_supplement.tex}
\end{document}
"""

def main():
    prior = checkpoint(ROOT / "reference/wo02_acm/main.tex", PRIOR, "Report Reconstruct/report/main.tex")
    original = checkpoint(ROOT / "reference/original_report/main.tex", IEEE, "Stage 2 Formal Report/main.tex")
    prior = prior.replace("\r\n", "\n")
    original = original.replace("\r\n", "\n")
    preamble = section(prior, r"\documentclass", r"\begin{abstract}")
    preamble = substitute(preamble, r"\IfFileExists{../reference/palette", r"\title",
                          r"""\input{../reference/palette/palette.tex}
\input{benchmark_statistics.tex}
\usepackage{longtable}
\input{wo02r_matched_overview.tex}""")
    body = section(prior, r"\section{Introduction", r"\section{Experimental Evaluation")
    body = replace(body, r"The circuit objective is to minimize \(A\) over \(\mathcal F_\Delta\).",
                   r"""The circuit objective is to minimize \(A\) over \(\mathcal F_\Delta\). A shared intermediate saves area when several outputs use it, but it can also place several critical paths downstream of one late signal. A local delay repair can add gates or spend time that could otherwise expose a less expensive mapping.""")
    implication = "Mux polarity, affine structure, or a factored cover can therefore change the physical graph even with the same order."
    body = replace(body, implication, r"""The dual inclusion \(f_1\Rightarrow f_0\) gives \(f_1\lor(\neg x_i\land f_0)\). To compare a mapped alternative the solver prices only newly live gates and combines that quantity with weighted arrival as a local proxy. A candidate with a cheap isolated cone can still lose after hashing alternatives into a shared DAG. Mux polarity, affine structure and factored covers therefore matter even when the variable order stays fixed.""")
    body = replace(body, r"\subsection{Incumbents, feasibility and the timing reserve}", r"""
A larger search allotment can finish more alternatives from a family already available in V1. Importing a cover or allowing an equivalent output switch can also make new physical networks attainable under the same time allotment. The archive does not isolate these effects. The integration instead uses node-count screening because constructing every physical variant is expensive, then protects time for several distinct candidate families. Complete-network admission makes these heterogeneous alternatives comparable in the same area and arrival units.

\subsection{Incumbents, feasibility and the timing reserve}""".strip())
    budget = section(original, r"\subsection{Order screening and cooperative scheduling}", r"\subsection{The imported J51 portfolio}")
    budget = inherited(budget)
    budget += "\n\n" + MEMORY.strip()
    body = substitute(body, r"\subsection{Order screening and cooperative scheduling}", r"\subsection{The imported J51 portfolio}", budget)
    body = replace(body, r"and stated-target rescue runs only on late incumbents.",
                   r"and stated-target rescue runs only on late incumbents." + "\n\n" + RESERVE.strip())
    old = "Any gates in both alternatives cancel."
    body = replace(body, old, MIX.strip() + "\n\n" + old)
    body = replace(body, r"Cut equality certifies function, while timing and area need separate accounting.",
                   r"""A cut mask is computed from the old frontier. SOP and inverted SOP realize that mask by exact cover construction, and the Shannon alternative does so by Shannon expansion. The implementation does not independently evaluate the replacement DAG's truth mask for every candidate. Correctness follows from the constructions and the substitution proposition. Structural validity, timed arrivals, and reachable area are checked on the complete rebuilt graph and address different properties.""")
    body = substitute(body, "For a two-variable slice", "For a small shared-variable example", INTERACTION)
    timing = "Shared fanout imposes the smallest of the downstream requirements."
    body = replace(body, timing, timing + r""" At a node reachable from an output, a one-unit reduction in arrival improves that node's slack by one under the same downstream graph. It improves the output maximum only if every remaining maximum-delay path is also shortened or falls below the previous maximum. The controller therefore uses backward requirements to target the rebuild and remeasures the complete circuit to evaluate its actual effect.""")
    body = replace(body, r"A local replacement passes the full cut-signature check under Proposition~\ref{prop:signature}, and grouped cofactors reconstruct every bound assignment by Eq.~\eqref{eq:group}.",
                   r"""Local cut candidates are built to realize the old mask by exact cover or Shannon construction. Proposition~\ref{prop:signature} transfers this equality through the unchanged boundary. Grouped cofactors reconstruct each bound assignment by Eq.~\eqref{eq:group}, and the bidecomposition routine separately checks composed factor values on all rows before recursion.""")
    body = replace(body, "Candidate validity checks, root correspondence and correct ID remapping are implementation invariants in this argument.",
                   "Structural validity, root correspondence and correct ID remapping are implementation invariants in this argument. A graph metric measures structure, area and critical delay. It is not an exhaustive equivalence test. Exhaustive functional evidence comes separately from the evaluator and archived replay.")
    prior_eval = section(prior, r"\section{Experimental Evaluation", r"\section{Individual Contributions")
    protocol = section(prior_eval, r"\section{Experimental Evaluation", r"\subsection{Course Baseline Comparison}")
    protocol += "\n\nThe archive also records cold builds and 22 upstream tests. The historical three-method 300-observation archive and the upstream package's separate public repeats and stress families retain their own run identities " + r"\cite{integrationaudit,stage2integration}."
    base = section(prior_eval, r"\subsection{Course Baseline Comparison}", r"\subsection{Stage 1-to-Stage 2 Improvement}")
    base = substitute(base + "\n%END", r"\IfFileExists{benchmark_statistics.tex}", "%END", r"\input{baseline_discussion.tex}").replace("\n%END", "")
    evolution = section(prior_eval, r"\subsection{Stage 1-to-Stage 2 Improvement}", r"\subsection{Whole-System Trade-offs}")
    evolution = replace(evolution, r"\IfFileExists{benchmark_statistics.tex}{\MatchedEvolution}{}", r"\MatchedEvolution{}")
    overview = r"""
\begin{table*}[!tb]
\caption{Matched evaluation by method and repeat. The area and delay columns sum across the 50 public circuits. Runtime is summed in seconds. Check counts are evaluator PASS, target met and positive runtime-limit met. Max \(t/L\) is the largest per-case fraction of the time limit.}
\label{tab:matched}
\centering
\begin{tabular}{@{}clrrrrrrr@{}}
\toprule
Repeat & Method & Area & Delay & Runtime (s) & PASS & Target met & Time met & Max \(t/L\) \\
\midrule
\MatchedOverviewRows
\bottomrule
\end{tabular}
\end{table*}
"""
    system = inherited(section(original, r"\subsection{Whole-system operating points}", r"\subsection{Stress evidence"))
    system = replace(system, "Whole-system operating points", "Whole-System Operating Points")
    system = system.replace(r"\caption{Matched repeat 1.", r"\Description{Area and summed runtime operating points appear alongside a cumulative distribution of per-case target slack.}" + "\n" + r"\caption{Matched repeat 1.", 1)
    history = inherited(section(original, r"\subsection{What the independent ablations identify}", r"\section{Limitations, contributions"))
    history = replace(history, r"\subsection{What the independent ablations identify}", r"\subsection{Controlled Historical Ablations}")
    history = replace(history, "R8.6 tested two bounded cut searches", r"""
The R7.1 guard also exposed what budget protection can cost. The trial log records Stage~1 case~020 at area 777 and delay 32 under the guarded path, versus 766 and 30 on the corresponding legacy path. Protecting execution feasibility can suppress a useful alternative. Later, the archived generated-family totals of the three frozen R8.7 policies tied even though the public bank retained the extra-SOP advantage. These are different runs and input distributions. Together they motivate protecting a complete incumbent and testing both coverage and transfer, rather than selecting a policy from one aggregate \cite{stage2trial}.

R8.6 tested two bounded cut searches""".strip())
    stress = inherited(section(original, r"\subsection{Stress evidence and a remaining timing miss}", r"\subsection{What the independent ablations"))
    stress += "\n\nThe public suite establishes observed feasibility for its released inputs. The generated witness shows that correct construction and guarded timing search do not imply that the search will find every feasible realization. Hidden-case results remain unverified."
    roles = section(prior, r"\section{Individual Contributions", r"\section{Conclusion and Reproducibility}")
    bibliography = r"""\bibliographystyle{ACM-Reference-Format}
\bibliography{references}"""
    evaluation = "\n\n".join([protocol, base, evolution, overview.strip(), system, history, stress]) + "\n"
    (REPORT / "evaluation.tex").write_text("\n".join(line.rstrip() for line in evaluation.splitlines()) + "\n", encoding="utf-8")
    content = "\n\n".join([preamble.strip(), ABSTRACT.strip(), r"\keywords{Boolean synthesis, binary decision diagrams, shared gate DAGs, cut resynthesis, critical paths, resource-aware search}", r"\maketitle",
                           body, r"\input{evaluation.tex}", roles, CONCLUSION.strip(), bibliography, APPENDICES.strip()])
    (REPORT / "main.tex").write_text("\n".join(line.rstrip() for line in content.splitlines()) + "\n", encoding="utf-8")
    print("Assembled the complete ACM manuscript and three appendices.")

if __name__ == "__main__":
    main()
