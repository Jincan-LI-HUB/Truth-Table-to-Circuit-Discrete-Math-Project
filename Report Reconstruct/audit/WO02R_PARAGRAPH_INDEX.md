# IEEE paragraph and block inventory against WO-02

This is a lexical matching aid for the editorial reconciliation, including all local WO-02 LaTeX fragments. A match score cannot establish substantive preservation. Display equations, floats and algorithms also appear as separate blocks.

| IEEE lines | Section | Block beginning | Closest WO-02 source | Lexical match | Source labels / art |
|---|---|---|---|---:|---|
| 1–20 | Front matter | \documentclass[journal,10pt]{IEEEtran} \usepackage[T1]{fontenc} \usepackage[utf8]{inputenc} \usepackage{newtxtex | main.tex:1 | 0.30 |  |
| 22–29 | Front matter | \begin{document} \maketitle \begin{abstract} How can a solver explore equivalent Boolean networks within finite  | main.tex:1 | 0.20 |  |
| 31–32 | Problem formulation and research motivation | \section{Problem formulation and research motivation} How can we explore equivalent Boolean networks under finit | main.tex:38 | 0.98 |  |
| 34–43 | Problem formulation and research motivation | For output roots \(S\), let \(V(S)\) be the set of reachable gates. With gate area \(a(v)\) and delay \(d(v)\),  | main.tex:41 | 1.00 | eq:timing |
| 45–45 | Problem formulation and research motivation | Z1, Zeyun Du's submitted Stage 1 solver, supplied a weighted BDD mapping line \cite{stage1submitted}. J51, Jinca | main.tex:473 | 0.13 |  |
| 47–47 | Problem formulation and research motivation | The central trade-off is which equivalent networks to examine. Sharing an intermediate can remove gates while pu | main.tex:186 | 0.13 |  |
| 49–53 | Problem formulation and research motivation | \begin{figure}[!t] \centering\includegraphics[width=\columnwidth]{figures/phase_c_framework.pdf} \caption{Concep | main.tex:57 | 0.86 | figures/phase_c_framework.pdf, fig:framework |
| 55–63 | Mathematical foundations of Boolean synthesis | \section{Mathematical foundations of Boolean synthesis} The distinction in Fig.~\ref{fig:framework} first appear | main.tex:64 | 0.83 | eq:shannon |
| 65–65 | Decision representations and physical mappings | A generic Shannon node maps to two AND gates, one OR gate and an inverter before simplification, with physical p | main.tex:74 | 1.00 |  |
| 67–68 | Decision representations and physical mappings | \paragraph{Equal decision size can hide different physical costs} Under order \(x,y\), both \(x\land y\) and \(x | main.tex:76 | 1.00 |  |
| 70–71 | Sharing and the unit of optimization | \subsection{Sharing and the unit of optimization} Physical hashing uses an operator and its fanin identities to  | main.tex:79 | 1.00 |  |
| 73–79 | Support as a search signal | \subsection{Support as a search signal} Write \(f_j\) for output \(j\). Pairing table rows across variable \(i\) | main.tex:82 | 1.00 |  |
| 81–83 | Resource-aware integrated architecture | \section{Resource-aware integrated architecture} \label{sec:controller} The planned team delivery is pinned to u | main.tex:90 | 0.95 | sec:controller |
| 85–89 | Resource-aware integrated architecture | \begin{figure*}[!t] \centering\includegraphics[width=\textwidth]{figures/phase_c_architecture.pdf} \caption{Inte | main.tex:94 | 0.81 | figures/phase_c_architecture.pdf, fig:architecture |
| 91–113 | Resource-aware integrated architecture | \begin{algorithm}[!t] \caption{Integrated controller on completed networks} \label{alg:main} \footnotesize \begi | main.tex:101 | 1.00 | alg:main |
| 115–116 | Incumbents, feasibility and the timing reserve | \subsection{Incumbents, feasibility and the timing reserve} The natural-order plain mapping completes a physical | main.tex:144 | 1.00 |  |
| 118–124 | Incumbents, feasibility and the timing reserve | For the positive integer target \(\Delta\), the solver uses \(\delta=\max(1,\Delta-1)\). Hence \(\mathcal F_\del | main.tex:147 | 0.97 | eq:rank |
| 126–127 | Order screening and cooperative scheduling | \subsection{Order screening and cooperative scheduling} Under a finite budget, spending another mapping on one o | main.tex:154 | 1.00 |  |
| 129–129 | Order screening and cooperative scheduling | For a positive time limit \(L\) in milliseconds, the main window is \(B=\min(3300,0.45L)\), measured from proces | main.tex:157 | 0.59 |  |
| 131–131 | Order screening and cooperative scheduling | After initial probes, the solver ranks orders from a seeded pool by BDD node count. Screening is allotted at mos | main.tex:157 | 0.28 |  |
| 133–137 | Order screening and cooperative scheduling | \begin{figure*}[!t] \centering\includegraphics[width=\textwidth]{figures/phase_c_budgets.pdf} \caption{Condition | main.tex:94 | 0.30 | figures/phase_c_budgets.pdf, fig:budget |
| 139–139 | Order screening and cooperative scheduling | Clock checks occur at explicit boundaries. For example, optional BDD construction checks every 8192 recursive ca | main.tex:55 | 0.10 |  |
| 141–142 | The imported J51 portfolio | \subsection{The imported J51 portfolio} The controller calls the J51 construction library with an ordered list o | main.tex:160 | 1.00 |  |
| 144–155 | Shared-DAG structural optimization | \section{Shared-DAG structural optimization} \label{sec:mix} Mapped ranking makes the surviving network a baseli | main.tex:163 | 0.80 | sec:mix, eq:choices |
| 157–163 | The output-selection problem | Let \(U_j=\bigcup_{i\ne j}C_i^{z_i}\) and let \(w(X)=\sum_{v\in X}a(v)\). Replacing the current root at \(j\) by | main.tex:178 | 1.00 | eq:marginal |
| 165–166 | Live references and greedy moves | \subsection{Live references and greedy moves} A gate's reference count is the number of selected output pins tha | main.tex:186 | 1.00 |  |
| 168–173 | Live references and greedy moves | \begin{proposition} On an acyclic union DAG, propagating reference increments only at \(0\to1\) transitions and  | main.tex:189 | 1.00 |  |
| 175–179 | Live references and greedy moves | \begin{figure*}[!t] \centering\includegraphics[width=\textwidth]{figures/phase_c_cones.pdf} \caption{Left, dropp | main.tex:196 | 0.83 | figures/phase_c_cones.pdf, fig:cones |
| 181–204 | Live references and greedy moves | \begin{algorithm}[!t] \caption{Greedy output-cone mixing} \label{alg:mix} \footnotesize \begin{algorithmic}[1] \ | main.tex:203 | 1.00 | alg:mix |
| 206–206 | Live references and greedy moves | The sweep follows output order and may stop at its deadline. The multiset handles duplicate arrivals and support | main.tex:228 | 1.00 |  |
| 208–214 | Live references and greedy moves | \paragraph{Two individually rejected switches} Figure~\ref{fig:cones} shows the four states of a mixer that begi | main.tex:230 | 1.00 |  |
| 216–218 | Four-leaf cut functions and exact substitution | \subsection{Four-leaf cut functions and exact substitution} \label{sec:cuts} Output switches choose between know | main.tex:238 | 1.00 | sec:cuts |
| 220–225 | Four-leaf cut functions and exact substitution | Treat the leaves as independent formal variables. If \(f_r^C\) is the induced function, the source uses \begin{e | main.tex:242 | 1.00 | eq:mask |
| 227–232 | Four-leaf cut functions and exact substitution | \begin{proposition}[Functional substitution at a cut] Let the cut leaves be strict predecessors of \(r\). An acy | main.tex:249 | 0.99 |  |
| 234–235 | Cover generation and area admission | \subsection{Cover generation and area admission} A cube is a word in \(\{0,1,*\}^k\). Its \(k\)-bit position mas | main.tex:257 | 1.00 |  |
| 237–237 | Cover generation and area admission | Starting from the uncovered on-set, the library greedily chooses a maximal implicant using newly covered assignm | main.tex:260 | 1.00 |  |
| 239–239 | Cover generation and area admission | The local test compares the replacement's cone cost, stopped at the mapped frontier, with the old root's estimat | main.tex:262 | 1.00 |  |
| 241–248 | Cover generation and area admission | \paragraph{Worked cut with a live shared term} The three DAGs in Fig.~\ref{fig:sop_cut} preserve the same root f | main.tex:264 | 1.00 |  |
| 250–254 | Cover generation and area admission | \begin{figure*}[!t] \centering\includegraphics[width=\textwidth]{figures/phase_c_sop_cut.pdf} \caption{Construct | main.tex:273 | 0.82 | figures/phase_c_sop_cut.pdf, fig:sop_cut |
| 256–256 | Cover generation and area admission | Set the working target to 7. For the direct SOP, both ANDs arrive at 5 and the OR at 7. For the inverted cover t | main.tex:280 | 1.00 |  |
| 258–279 | Cover generation and area admission | \begin{algorithm}[!t] \caption{Inherited SOP polish on the integrated incumbent} \label{alg:sop} \footnotesize \ | main.tex:282 | 1.00 | alg:sop |
| 281–281 | Cover generation and area admission | Integrated Final uses the inherited \texttt{sop}/\texttt{priority\_topq} call once, with the library cap 1500 an | main.tex:305 | 1.00 |  |
| 283–292 | Timing-constrained functional decomposition | \section{Timing-constrained functional decomposition} \label{sec:recovery} \subsection{Required times and critic | main.tex:307 | 0.85 | sec:recovery, eq:required |
| 294–299 | Required times and critical cuts | \begin{proposition}[Timing at replacement boundaries] Let the original acyclic network meet target \(\tau\). Sup | main.tex:319 | 1.00 |  |
| 301–301 | Required times and critical cuts | The integrated critical-cut search tests rebuilt arrivals against requirements on the original DAG. When a root  | main.tex:326 | 1.00 |  |
| 303–307 | Required times and critical cuts | \begin{figure}[!t] \centering\includegraphics[width=\columnwidth]{figures/phase_c_critical.pdf} \caption{Constru | main.tex:328 | 0.81 | figures/phase_c_critical.pdf, fig:critical |
| 309–309 | Required times and critical cuts | In Fig.~\ref{fig:critical}, the original chain has arrivals \(3,4,5\) and required times \(2,3,4\) at target 4.  | main.tex:335 | 1.00 |  |
| 311–317 | Shared factors and grouped Shannon reconstruction | \subsection{Shared factors and grouped Shannon reconstruction} Partition an output's support into bound variable | main.tex:337 | 1.00 | eq:group |
| 319–319 | Shared factors and grouped Shannon reconstruction | In Fig.~\ref{fig:cofactors}, \(ab=00,01,10\) leave residual \(c\), and \(ab=11\) leaves \(c\lor d\). Grouping yi | main.tex:345 | 1.00 |  |
| 321–325 | Shared factors and grouped Shannon reconstruction | \begin{figure}[!t] \centering\includegraphics[width=\columnwidth]{figures/phase_c_cofactors.pdf} \caption{Constr | main.tex:347 | 0.85 | figures/phase_c_cofactors.pdf, fig:cofactors |
| 327–327 | Shared factors and grouped Shannon reconstruction | The area-oriented \texttt{SharedFactors} pass proposes blocks from pairwise output-support intersections, priori | main.tex:354 | 1.00 |  |
| 329–342 | Bidecomposition of a late output | \subsection{Bidecomposition of a late output} For a candidate split, partition the support into exclusive variab | main.tex:356 | 0.95 | figures/phase_c_bidecomposition.pdf, fig:bidecomposition |
| 344–344 | Bidecomposition of a late output | For a small shared-variable example, let \(f(x,y,s)=x\oplus y\oplus s\), with \(s\) shared. The anchored XOR fac | main.tex:375 | 1.00 |  |
| 346–347 | Rescuing a late output under the original target | \subsection{Rescuing a late output under the original target} A distinct final step opens only if the incumbent  | main.tex:377 | 0.88 |  |
| 349–372 | Rescuing a late output under the original target | \begin{algorithm}[!t] \caption{Timing repair and stated-target rescue} \label{alg:repair} \footnotesize \begin{a | main.tex:380 | 1.00 | alg:repair |
| 374–374 | Rescuing a late output under the original target | The first repair window is capped at 100\,ms and clipped by \(0.72L-e\) when \(L>0\); a cheaper compact choice r | main.tex:405 | 1.00 |  |
| 376–381 | Rescuing a late output under the original target | \setcounter{dbltopnumber}{2} \setcounter{dblbotnumber}{1} \section{Experimental evaluation and ablation studies} | evaluation.tex:1 | 0.36 | sec:evidence |
| 383–394 | Protocol | \begin{table}[!t] \caption{Two matched repeats, each with 50 cases per solver. All rows are 50/50 evaluator PASS | benchmark_totals_table.tex:1 | 0.31 | tab:matched |
| 396–397 | Whole-system operating points | \subsection{Whole-system operating points} In both repeats, J51, R10.0 and \F{} each use less summed synthesis t | evaluation.tex:23 | 0.25 |  |
| 399–403 | Whole-system operating points | \begin{figure*}[!tb] \centering\includegraphics[width=\textwidth]{figures/phase_c_systems.pdf} \caption{Matched  | evaluation.tex:26 | 0.44 | figures/phase_c_systems.pdf, fig:systems |
| 405–405 | Whole-system operating points | Relative to Z1, \F{} saves 254,637 and 254,277 area units (22.6\% in each repeat), with 36 and 35 casewise wins. | evaluation.tex:20 | 0.14 |  |
| 407–411 | Whole-system operating points | \begin{figure*}[!tb] \centering\includegraphics[width=\textwidth]{figures/phase_c_contributions.pdf} \caption{Ab | evaluation.tex:26 | 0.29 | figures/phase_c_contributions.pdf, fig:contributions |
| 413–414 | The absolute savings are concentrated | \subsection{The absolute savings are concentrated} Let \(s_i=A_i(\mathrm{R10.0})-A_i(\mathrm{Integrated\ Final}) | main.tex:178 | 0.12 |  |
| 416–416 | The absolute savings are concentrated | In repeat 2 the same three cases contribute the same \(89{,}530\) units, now \(60.79\%\) of gross savings \(147{ | main.tex:55 | 0.12 |  |
| 418–419 | Circuit delay, runtime and memory | \subsection{Circuit delay, runtime and memory} All matched circuits met their targets. In both repeats, \F{} eli | evaluation.tex:33 | 0.31 |  |
| 421–425 | Circuit delay, runtime and memory | \begin{figure*}[!tb] \centering\includegraphics[width=\textwidth]{figures/phase_c_resources.pdf} \caption{Resour | evaluation.tex:26 | 0.29 | figures/phase_c_resources.pdf, fig:resources |
| 427–427 | Circuit delay, runtime and memory | \F{} uses 32.350 and 32.243 seconds in total versus R10.0's 14.736 and 15.047 seconds. Per-case median runtime r | evaluation.tex:33 | 0.20 |  |
| 429–429 | Circuit delay, runtime and memory | J51 had the lowest summed runtime in the completed matched repeats, but Stage~2 case 016 reached 97.92\% and 96. | evaluation.tex:26 | 0.14 |  |
| 431–435 | Circuit delay, runtime and memory | \begin{figure*}[!tb] \centering\includegraphics[width=\textwidth]{figures/phase_c_tradeoffs.pdf} \caption{Area-- | baseline_discussion.tex:16 | 0.32 | figures/phase_c_tradeoffs.pdf, fig:tradeoffs |
| 437–437 | Circuit delay, runtime and memory | The largest area win, Stage~2/005, goes from \(102{,}889\) to \(60{,}744\) at delay \(68\) in both circuits. Sta | evaluation.tex:23 | 0.11 |  |
| 439–440 | Stress evidence and a remaining timing miss | \subsection{Stress evidence and a remaining timing miss} The upstream freeze record lists 168/168 targets on the | evaluation.tex:40 | 0.36 |  |
| 442–448 | What the independent ablations identify | \subsection{What the independent ablations identify} \label{sec:history} \begin{figure*}[!tb] \centering\include | baseline_discussion.tex:16 | 0.23 | sec:history, figures/phase_c_ablations.pdf, fig:ablations |
| 450–450 | What the independent ablations identify | The early Stage~2 investigations separated search feasibility from optimization strength. R7's selected Stage~2  | main.tex:375 | 0.13 |  |
| 452–458 | What the independent ablations identify | R8.6 tested two bounded cut searches against a common incumbent. One factor \(q\) gave the SOP branch additional | main.tex:453 | 1.00 |  |
| 460–460 | What the independent ablations identify | R9.1 asked where to spend a final, small search window. Against its frozen control, the signature-indexed librar | main.tex:461 | 1.00 |  |
| 462–462 | What the independent ablations identify | R10.1 varied the last-pass policy around R10.0's operating point. Each variant was compared on 100 matched case- | main.tex:464 | 0.36 |  |
| 464–464 | What the independent ablations identify | Integrated Final inherits the exact cut mapper and guarded SOP settings and uses them once on its own incumbent. | main.tex:466 | 1.00 |  |
| 466–467 | What the matched comparison can explain | \subsection{What the matched comparison can explain} Architecture changes introduce new attainable circuits thro | evaluation.tex:37 | 0.21 |  |
| 469–471 | Limitations, contributions and conclusion | \section{Limitations, contributions and conclusion} The proofs establish functional equivalence of the construct | main.tex:473 | 0.47 |  |
| 473–473 | Limitations, contributions and conclusion | Integrated Final uses exact construction and bounded search to make area decisions on the shared output-reachabl | evaluation.tex:23 | 0.14 |  |
| 475–476 | Source and reproduction | \section*{Source and reproduction} The team archive contains the entry point \nolinkurl{src/synth_stage2.cpp}, t | main.tex:90 | 0.23 |  |
| 478–480 | Source and reproduction | \balance \bibliographystyle{IEEEtran} \bibliography{references} | main.tex:481 | 0.46 |  |
| 482–489 | Source and reproduction | \clearpage \onecolumn \raggedbottom \appendices \section{Released-case matched results} \label{sec:appendix} \Ph | main.tex:447 | 0.17 | sec:appendix |
