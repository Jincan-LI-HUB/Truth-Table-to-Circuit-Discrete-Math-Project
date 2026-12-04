"""Assemble the ACM source from the verified original and WO-02 editorial fragments."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "report"
ORIGINAL = ROOT / "reference/original_report"
if not ORIGINAL.is_dir():
    ORIGINAL = ROOT.parent / "Stage 2 Formal Report"

def read(path):
    return path.read_text(encoding="utf-8-sig")

def swap(text, before, after):
    if text.count(before) != 1:
        raise ValueError(f"Expected exactly one source match for: {before[:90]}")
    return text.replace(before, after, 1)

def slice_between(text, begin, end):
    left = text.index(begin)
    return text[left:text.index(end, left + len(begin))].strip()

def replace_between(text, begin, end, after):
    old = slice_between(text, begin, end)
    return swap(text, old, after.rstrip())

PREAMBLE = r"""
\documentclass[sigconf,nonacm]{acmart}
\usepackage{mathtools}
\usepackage{booktabs,tabularx,array}
\usepackage{siunitx}
\usepackage{algorithm,algpseudocode}
\settopmatter{printacmref=false,printfolios=true}
\setcopyright{none}
\setlength{\emergencystretch}{2em}
\raggedbottom
\setcounter{dbltopnumber}{3}
\renewcommand{\dbltopfraction}{.84}
\renewcommand{\textfraction}{.12}
\setlength{\dbltextfloatsep}{11pt plus 2pt minus 2pt}
\setlength{\textfloatsep}{11pt plus 2pt minus 2pt}
\sisetup{group-separator={,},group-minimum-digits=4}
\theoremstyle{plain}
\newtheorem{proposition}{Proposition}
\newcommand{\F}{\textsc{Integrated Final}}
\newcommand{\rank}{\operatorname{rank}}
\newcommand{\clip}[1]{[#1]_+}
\graphicspath{{../reference/original_report/figures/}{../figures/baseline_comparison/}{../../Stage 2 Formal Report/figures/}}
\IfFileExists{../reference/palette/palette.tex}{\input{../reference/palette/palette.tex}}{}
\IfFileExists{benchmark_statistics.tex}{\input{benchmark_statistics.tex}}{%
  \newcommand{\CourseAbstract}{The course-baseline comparison is available in the authorized local edition.}%
}
\title{Truth Table to Circuit: Resource-Aware Multi-Output Synthesis and Timing Recovery}
\author{Jincan Li}
\author{Zeyun Du}
\affiliation{\institution{The Hong Kong University of Science and Technology (Guangzhou)}\city{Guangzhou}\country{China}}
\renewcommand{\shortauthors}{Li and Du}
\begin{document}
\begin{abstract}
How can a solver explore equivalent Boolean networks under finite compute budgets and still find a small, timing-feasible multi-output circuit? Our approach separates exact Boolean construction from physical gate selection. It ranks completed mapped networks, accounts for the marginal area of shared output cones, and uses cut and cofactor identities to repair late paths. Compared with the submitted Stage 1 solver (V1), Integrated Final (V2) reduces summed area by about 22.6\% in both matched repeats while also reducing total synthesis time. \CourseAbstract{} All V2 circuits met their case-specific targets in both public repeats, with independent exhaustive replay for all 100 observations. A generated circuit misses a demonstrably feasible target by one delay unit. The measurements characterize the complete solvers at their chosen budgets.
\end{abstract}
\keywords{Boolean synthesis, binary decision diagrams, shared gate DAGs, cut resynthesis, critical paths, resource-aware search}
\maketitle
"""

CORRECTNESS = r"""
\section{Correctness, Complexity and Theoretical Limits}
\label{sec:limits}
Every completed construction denotes the original truth-table column by Shannon induction or an exact factor or cover identity. Legal gate mapping preserves that function and keeps fanins earlier than their consumers. An output swap picks an already equivalent cone in the common acyclic union. A local replacement passes the full cut-signature check under Proposition~\ref{prop:signature}, and grouped cofactors reconstruct every bound assignment by Eq.~\eqref{eq:group}. Connecting all consumers to the new root preserves the downstream functions. Pruning preserves reachability from the selected roots and serialization remaps the surviving gate IDs in topological order. Candidate validity checks, root correspondence and correct ID remapping are implementation invariants in this argument. The timing-boundary proposition applies when its boundary is fixed and the starting graph is feasible. A complete metric recomputation is used when those premises do not apply.

The input requires \(\Omega(m2^n)\) bit work. A support-\(s\) ordered decision tree can require \(O(2^s)\) nodes before reduction. Given a mapped network, cost, reachability and arrival propagation take \(O(V+E+m)\). A mixer sweep costs \(O(m\log m+\sum_j K_j)\) after import, while exact union search would in general consider up to \(2^m\) vectors. At a \(k\)-leaf cut, exhaustive cube enumeration and maximality tests cost \(O(k3^k2^k)\), in addition to frontier traversal and cover selection. A proposed decomposition on support \(s\) uses \(O(2^s)\) truth-table work before recursive synthesis, and the pairwise interaction scan takes \(O(s^2 2^s)\). The total work depends on completed candidates, supports, frontiers and available time. Local equivalence and timing lemmas give no guarantee of global area optimality or of finding a feasible circuit whenever one exists. Cooperative checks limit intended work. An indivisible pass, fallback or final write can still run past a checkpoint. The evaluator and independent replay establish the observed public results separately.
"""

V1V2 = r"""
\subsection{From one mapping family to a synthesis portfolio}
V1 already combines complemented BDDs, sampled influence, seeded order search, multiple weighted physical realizations and associative balancing \cite{stage1submitted}. Its controller ranks complete networks by lateness to the stated target, area and delay. V2 retains the decision-mapping line within a broader controller. It schedules J51 constructions and evaluates both complete networks and mixed output roots. It further expands the candidate space with R10.0's bounded SOP cut rewriting, cross-output factors and timing-oriented decomposition. A compact candidate can preserve a cheaper stated-target-feasible network while the main incumbent pursues an extra unit of slack. The final rescue works at the stated target and opens only on a late incumbent. These are distinct choices about what to explore, how to score the candidates, and when to pay for repair.

\begin{table}[t]
\caption{Source-grounded V1 and V2 controller comparison.}
\label{tab:methods}
\small
\begin{tabularx}{\columnwidth}{@{}>{\raggedright\arraybackslash}p{.18\columnwidth}*{2}{>{\raggedright\arraybackslash}X}@{}}
\toprule
Decision & V1 (Z1) & V2 (Integrated Final)\\
\midrule
Generate & Orders, weighted maps, and balancing & BDD line and imported J51 constructors and mapped refinements\\
Compare & Completed full networks at \(\Delta\) & Full networks and mixed roots at \(\delta\), with a compact choice tracked at \(\Delta\)\\
Refine & Mapper-local alternatives and balancing & Bounded SOP cuts and shared factors, then guarded critical cuts and stated-target rescue\\
Schedule & \(\min(1500,0.60L)\) ms for \(L>0\) & Separate BDD and J51 windows, then guarded refinement windows\\
\bottomrule
\end{tabularx}
\end{table}
"""

def math_body(original):
    body = slice_between(original, r"\section{Problem formulation", r"\setcounter{dbltopnumber}")
    for old, new in {
        "Problem formulation and research motivation": "Introduction and Problem Formulation",
        "Mathematical foundations of Boolean synthesis": "Mathematical Foundations",
        "Resource-aware integrated architecture": "Resource-Aware Synthesis Architecture",
        "Shared-DAG structural optimization": "Shared-DAG Structural Optimization",
        "Timing-constrained functional decomposition": "Timing-Constrained Functional Decomposition",
    }.items():
        body = swap(body, r"\section{" + old + "}", r"\section{" + new + "}")
    body = body.replace("IEEEproof", "proof").replace("{figures/", "{")
    body = replace_between(body, "Z1, Zeyun Du's submitted", r"\begin{figure}", r"""
This objective is the design criterion for the solver. The course grading function is undisclosed. Internally, area charges each reachable gate once. The evaluator charges every gate that the program emits. Final reachability pruning drops gates outside the selected cones and topological renumbering emits the survivors, so the two definitions agree on a serialized, pruned candidate.

Three difficulties shape the search. A Boolean function can admit several decision representations, and even one representation can map to physically different circuits. Across outputs, shared gate cost is a union cost, so the area of replacing a cone depends on what the other roots keep alive. Finally, time and memory bound the candidate set the solver actually explores. We first derive the mapping choices, then show how to choose and rewrite shared cones without losing equivalence, and how to allocate part of the search to circuit feasibility.
""")
    body = swap(body, "The distinction in Fig.~\\ref{fig:framework} first appears when a Boolean decision graph is lowered to physical gates.",
                "A Boolean function is a map on assignments, an ordered decision diagram represents that map by cofactors, and an emitted gate DAG realizes it with priced gates. Figure~\\ref{fig:framework} separates these layers. The gap between a decision representation and its physical cost motivates generating multiple candidates and measuring them after mapping.")
    body = swap(body, "The planned team delivery is pinned", "The candidate team release is pinned")
    body = swap(body, r"\subsection{Incumbents, feasibility and the timing reserve}",
                V1V2.strip() + "\n\n" + r"\subsection{Incumbents, feasibility and the timing reserve}")
    body = replace_between(body, "Table parsing and fallback also consume elapsed time.", r"\subsection{The imported J51 portfolio}", r"""
Table parsing and fallback also consume elapsed time. Within the BDD window, node-count screening uses at most 35\% of its remaining time at entry. Up to four distinct non-natural orders from the screened pool join influence-based alternatives. Physical probes share two thirds of the next remainder, with further weights tried as time allows. Local weighted scoring trades newly reachable area against arrival. The completed-network rank governs promotion. This protects time for several candidate families while giving up opportunities discarded by the screen. Budget constants are heuristic operating choices; no isolated comparison establishes their optimality.
""")
    body = swap(body, "Mapped ranking makes the surviving network a baseline for structural search. The next two mechanisms change either which output roots are selected or how one root function is realized.",
                "Whole-network ranking leaves the question of which parts of two legal graphs can coexist more cheaply. A root switch changes the union of reachable gates. The exact area update below makes such switches measurable under a bounded search. Cut resynthesis then generates equivalent cones that the existing networks could not supply.")
    body = swap(body, r"\begin{proposition}[Functional substitution at a cut]",
                r"\begin{proposition}[Functional substitution at a cut]" + "\n" + r"\label{prop:signature}")
    body = swap(body, r"\subsection{Required times and critical cuts}",
                r"\subsection{Required times and critical cuts}" + "\n"
                "The signature certifies a local function. Timing instead depends on where the output is used and how early its inputs arrive. A fixed-boundary repair changes the internal paths first. Rebuilding a late output from its Boolean function can change the boundary and explores a different set of realizations.")
    body = swap(body, r"The conditions below establish exact decompositions on a proposed split.",
                r"The conditions below establish exact decompositions on a proposed split. Boolean bi-decomposition uses exclusive blocks and shared variables to constrain the candidate factors \cite{lee2008}.")
    body = swap(body, "For support at most ten it can try more near-balanced block masks while still late.",
                r"For support at most ten it can try more near-balanced block masks while still late. With positive \(L\), the rescue window is at most \(\min(160,0.78L-e)\) ms for elapsed time \(e\); otherwise it is 160\,ms. The controller requires more than 2\,ms and fewer than 16,000 incumbent gates.")
    choices = r"""V(z)=\bigcup_{j=1}^m C_j^{z_j},\quad
 A(z)=\sum_{v\in V(z)}a(v),\quad
 D(z)=\max_j t(r_j^{z_j})."""
    body = swap(body, choices, r"""\begin{aligned}
 V(z)&=\bigcup_{j=1}^m C_j^{z_j},\\
 A(z)&=\sum_{v\in V(z)}a(v),&
 D(z)&=\max_j t(r_j^{z_j}).
 \end{aligned}""")
    body = swap(body, r"""\rank_{\delta}(G)=\bigl(\clip{D(G)-\delta}, A(G), D(G)\bigr),
 \qquad [x]_+=\max(0,x).""", r"""\rank_{\delta}(G)=\bigl(\clip{D(G)-\delta}, A(G), D(G)\bigr).""")
    body = swap(body, r"The first coordinate reduces lateness to \(\delta\).",
                r"Here \([x]_+=\max(0,x)\). The first coordinate reduces lateness to \(\delta\).")
    body = swap(body, r"\(M_s(x,y)\oplus M_s(x,0)\oplus M_s(0,y)\oplus M_s(0,0)=0\) for every \(x,y\).",
                r"""\[
M_s(x,y)\oplus M_s(x,0)\oplus M_s(0,y)\oplus M_s(0,0)=0
\]
for every \(x,y\).""")
    # Display the long interaction identity on two lines in an ACM column.
    body = swap(body, r"M_s(x,y)\oplus M_s(x,0)\oplus M_s(0,y)\oplus M_s(0,0)=0",
                r"\begin{aligned}M_s(x,y)\oplus M_s(x,0)&\\[-1ex] {}\oplus M_s(0,y)\oplus M_s(0,0)&=0.\end{aligned}")
    descriptions = {
        "framework": "Three levels connect function equality, physical candidate evaluation and bounded search.",
        "architecture": "The portfolio feeds completed candidates to a common scorer. A sequential strip shows the gated sequence from initial mapping to final rescue.",
        "cones": "A shared AND remains live after a root switch. The joint-switch panel shows costs of five, seven, seven and four across four root states.",
        "sop_cut": "Three cut realizations share a live output. The direct SOP uses fewer total area units than the original with the same root arrival.",
        "critical": "Reassociation moves the late input to the last AND. Arrival falls from five to three while gate count stays fixed.",
        "cofactors": "Three identical cofactor rows form one class. The fourth alone activates the selector.",
        "bidecomposition": "Three truth matrices show an AND one-rectangle, an OR zero-rectangle and XOR parity.",
    }
    for label, description in descriptions.items():
        marker = r"\label{fig:" + label + "}"
        body = swap(body, marker, r"\Description{" + description + "}" + "\n" + marker)
    return body

def experiment(original):
    historical = slice_between(original, r"\subsection{What the independent ablations", r"\subsection{What the matched comparison can explain")
    historical = replace_between(historical, "The early Stage~2 investigations", "R8.6 tested", "")
    historical = historical.replace("{figures/", "{").replace("What the independent ablations identify",
                                                               "Controlled Historical Ablations")
    historical = replace_between(historical, r"\begin{figure*}", "R8.6 tested", "")
    historical = replace_between(historical, "R10.1 varied the last-pass policy", "Integrated Final inherits", r"""
R10.1 tested last-pass policies around frozen R10.0 on 100 matched case--repeat observations per variant. Relative to R10.0, disabling the pass saved synthesis time (median ratio 0.942) but cost 1,587 area units per 50 cases, averaging the two repeats. Capping coverage at 40 or 80 roots cost 1,008 or 602 units per 50 cases for median runtime ratios of 0.987 and 0.988. The 45-ms policy cost 241 units and had a median time ratio of 1.009. The study retained the default under this workload \cite{stage2trial}.
""")
    return read(REPORT / "evaluation.tex").replace("% INSERT_HISTORICAL", historical)

BACKMATTER = r"""
\section{Individual Contributions, Teamwork and AI Disclosure}
Zeyun Du authored Z1, coordinated team integration and validation, and set the public area and timing objectives. Jincan Li developed J51 and led the independent Stage 2 investigation through R10.0, including the cut mapper adapted for the team release. The team integration brought the J51 mapping library and the inherited cut resynthesis into a different controller. The students chose the hypotheses and comparison criteria, reviewed the evidence and selected the frozen variants. The upstream record credits Codex with assistance on timing-rescue implementation and release verification. Generative AI also assisted with implementation, experiment tooling, mathematical exposition and writing, including the reconstruction of this report \cite{stage2trial,stage2integration,integrationaudit}.

\section{Conclusion and Reproducibility}
Exact Boolean constructions make alternative networks available. Measuring their shared physical DAGs makes the cost of a local change meaningful. A bounded controller can then allocate work to candidate diversity, local resynthesis and targeted timing recovery, while retaining a complete incumbent. The public evidence supports this strategy at the measured operating points. The generated witness shows that limited search can still miss a feasible circuit.

The pinned V2 source begins at \nolinkurl{src/synth_stage2.cpp}, with attribution in \nolinkurl{src/round51/ORIGIN.md}. The archive identifies the matched implementation hashes, evaluator, input hashes and repeat protocol \cite{integrationaudit,stage2integration}. The local review package preserves the archived observations, preprocessing and figure scripts, compiled manuscript, and verification instructions. The reconstructed release archive was reconciled by payload with the pin. The actual Canvas-uploaded package and hidden-case outcomes remain unverified.

\bibliographystyle{ACM-Reference-Format}
\bibliography{references}

\clearpage
\onecolumn
\appendix
\section{Complete Public Benchmark Results}
\label{sec:appendix}
\IfFileExists{course_results_table.tex}{%
The tables report matched repeat~1. Each method is compared with the same stage-specific course baseline. Ratios below one indicate a lower measured value. Functional status and limit compliance refer to the evaluated solvers. Baseline correctness is undocumented. The two-repeat four-method evidence is archived separately.
\begingroup
\renewcommand{\arraystretch}{.88}
\renewenvironment{table*}[1][]{%
  \par\noindent\begin{minipage}{\textwidth}\captionsetup{type=table}%
}{\end{minipage}\par\medskip}
\input{course_results_table.tex}
\endgroup
}{The case tables are available in the authorized local edition.}
\end{document}
"""

def main():
    original = read(ORIGINAL / "main.tex")
    manuscript = "\n\n".join((PREAMBLE.strip(), math_body(original), CORRECTNESS.strip(),
                              experiment(original).strip(), BACKMATTER.strip())) + "\n"
    (REPORT / "main.tex").write_text(manuscript, encoding="utf-8")
    bib = read(ORIGINAL / "references.bib")
    bib = swap(bib, "pages = {59--98}, year = {1949}", "pages = {59--98}, year = {1949},\n"
               "  doi = {10.1002/j.1538-7305.1949.tb03624.x}")
    bib = swap(bib, "publisher = {Kluwer Academic Publishers}, year = {1984}",
               "publisher = {Kluwer Academic Publishers}, address = {Boston, MA}, year = {1984},\n"
               "  doi = {10.1007/978-1-4613-2821-6}")
    bib = swap(bib, "pages = {532--535}, year = {2006}", "publisher = {ACM}, address = {New York, NY},\n"
               "  pages = {532--535}, year = {2006}")
    bib += r"""
@inproceedings{lee2008,
  author = {Ruei-Rung Lee and Jie-Hong R. Jiang and Wei-Lun Hung},
  title = {Bi-Decomposing Large Boolean Functions via Interpolation and Satisfiability Solving},
  booktitle = {Proceedings of the 45th Design Automation Conference},
  publisher = {ACM}, address = {New York, NY},
  year = {2008}, pages = {636--641},
  url = {https://alcom.ee.ntu.edu.tw/assets/publications/dac08-bd.pdf}
}
"""
    (REPORT / "references.bib").write_text(bib, encoding="utf-8")

if __name__ == "__main__":
    main()
