---
title: "Why Do Some Root-of-Unity Polytopes Fail to Decompose? Non-Normal Cyclotomic Polytopes for Odd m Divisible by 3 or 385"
description: "An accessible introduction to why cyclotomic polytopes fail to be normal for every odd m with at least three distinct primes divisible by 3 or 385, starting at m = 105."
author: "Michaël Perreault"
date: "2026-12-20"
format: "article"
mainfont: "Latin Modern Roman"
mainfontoptions: "SmallCapsFont=Latin Modern Roman Caps"
sansfont: "Latin Modern Sans"
monofont: "Latin Modern Mono"
greekfont: "cmunrm.otf"
greekfontoptions: "BoldFont=cmunbx.otf,ItalicFont=cmunti.otf,BoldItalicFont=cmunbi.otf"
toc: false
header_footer_policy: "all"
footer: "© 2026 Michaël Perreault · CC BY 4.0"
pageof: true
date_footer: "YYYY-MM-DD"
header_title: "Why do some root-of-unity polytopes fail to decompose?"
---

**Abstract.** This companion introduction explains the main ideas and geometric meaning of *Non-normal cyclotomic polytopes for odd m with at least three distinct primes and 3 | m or 385 | m*. We describe how roots of unity form a high-dimensional lattice polytope $C_m$, why $m = 105 = 3 \times 5 \times 7$ was the first case left open by Beck and Hoşten [BH06], and how a single boundary-face circuit obstruction combined with box-model extension and tensor lifting proves that $C_m$ is not normal for every odd $m$ with at least three distinct prime factors divisible by $3$ or by $385$. The Lean 4 formalization certifies $C_{105}$ only, while the general theorem rests on paper proofs and exact rational checks.

**Keywords.** Cyclotomic polytopes; integer decomposition property; normal polytopes; roots of unity; box model; Lean 4.

*Version 1.1, 2026-12-20. Concept DOI: https://doi.org/10.5281/zenodo.24940663. This text is licensed under CC BY 4.0.*

# What is a cyclotomic polytope? {#sec.what}

Take the complex numbers whose $m$-th power is $1$, known as the $m$-th roots of unity, and place them inside the natural grid of integer combinations they generate. The solid shape stretched tightly around these points is called the *cyclotomic polytope* $C_m$. For years it was known that $C_m$ behaves cleanly whenever $m$ has at most two odd prime factors, while the very first case with three odd primes, $m = 105 = 3 \times 5 \times 7$, remained open. Our research paper proves that $C_m$ fails a fundamental whole-number packing property called *normality* at $m = 105$ and for every odd $m$ with at least three distinct prime factors that is divisible by $3$ or by $385 = 5 \times 7 \times 11$.

Every whole number $m$ defines $m$ evenly spaced points around the unit circle in the complex plane, called the $m$-th roots of unity. When we add and subtract these points with whole-number weights, we get a regular grid of points called the *cyclotomic lattice*. In high dimensions, each independent combination of roots gives its own coordinate direction; for $m = 105$, this grid lives in $48$-dimensional space.

Inside that grid, the *cyclotomic polytope* $C_m$ is the convex hull of the $m$-th roots of unity: imagine stretching a tight rubber skin around all $m$ root points in that $48$-dimensional space. Beck and Hoşten [BH06] proved an important baseline fact about this shape: the only grid points inside or on the boundary of $C_m$ are the $m$ corner roots themselves plus the center point at zero.

# What does it mean for a polytope to be normal? {#sec.normal}

Now stretch the shape $C_m$ by a whole-number factor $k$ (for instance, blow it up to $13$ times its original size) and pick a grid point inside the enlarged shape $k\,C_m$.

A polytope is called *normal* (also known as having the *integer decomposition property* [BG09]) if every grid point inside the $k$-times enlarged shape can always be written as a sum of $k$ grid points from the original unstretched shape. Since the grid points of $C_m$ are just the roots of unity and zero, normality asks a simple question: can every grid point inside $k\,C_m$ be built by adding at most $k$ roots of unity?

\begin{figure}[H]
\centering
\includegraphics[width=0.90\linewidth]{figures/fig1_normality.pdf}
\caption{Normality for $C_3$ versus the non-normal boundary-face trap of Lemma E.}
\end{figure}

Beck and Hoşten [BH06] proved that the answer is *yes* whenever $m$ has at most two odd prime factors (as illustrated for $C_3$ in Figure 1a). They also noted that $m = 105$ is the first case their results do not settle, and remarked that if $C_{105}$ turned out to be normal, it would provide a counterexample to Parker's Conjecture 1 (stated in [BH06, p. 2]).

# What our paper proves at $m = 105$ {#sec.c105}

We prove that $C_{105}$ is **not** normal, closing that potential route to a counterexample to Parker's Conjecture 1.

Specifically, we exhibit an explicit grid point inside the $13$-times enlarged polytope $13\,C_{105}$ that **cannot** be written as a sum of $13$ grid points from $C_{105}$.

How can you be sure no hidden sum of $13$ roots works in $48$-dimensional space? The proof isolates one flat boundary face of $C_{105}$ containing $49$ of the $105$ roots, pinned down by a single exact scoring rule (a linear functional whose maximum value is $1$ on those $49$ roots and strictly less on all other roots). Because the grid point sits on the enlarged face at height $13$, any valid sum of $13$ grid points from $C_{105}$ would have to use only those $49$ boundary roots.

Among those $49$ roots, there is only a single basic whole-number balancing relation, and it contains both a $+2$ and a $-2$ alongside twenty-six $\pm 1$ entries. Taking half of the twenty-six odd-entry roots creates a genuine grid point of height $13$ on the face, yet the $+2$ and $-2$ entries trap any alternative recipe along the relation line $n(t) = c + t\,a$ so tightly (Figure 1b) that no whole-number combination can match it.

For $m = 105$, this entire argument has been checked in two independent ways:

1. **Exact rational arithmetic in code:** two independent Python verification programs and a PARI/GP script verify the face, the rank, the unique relation, and the non-decomposable point with zero floating-point arithmetic.
2. **A machine-checked Lean 4 proof:** the formal proof in Lean 4 [dMU21] with Mathlib [Mathlib20] checks the cyclotomic polynomial, the root reduction table, the fact that the only grid points of $C_{105}$ are the roots and zero, and the final unconditional theorem that a non-decomposable grid point exists in $13\,C_{105}$, using only Lean's standard axioms and no unproven placeholders.

The Lean 4 formalization certifies the single instance $C_{105}$ only; the general theorem for the infinite families relies on the paper's proofs of Lemmas E, X, XX, and T combined with exact rational checks of the base faces.

# The $3 \times 5 \times 7$ box model {#sec.box}

The same geometric mechanism extends far beyond the single facet at $m = 105$. Whenever $m$ is a product of three distinct primes $p \times q \times r$, the Chinese remainder theorem arranges the $m$ roots of unity into a three-dimensional grid (a *box*) of size $p \times q \times r$. In this picture, every linear functional on the cyclotomic space becomes a three-dimensional table of numbers whose sum along every grid line is zero, and every linear relation among the roots is built from full lines of ones.

Inside the $3 \times 5 \times 7$ box of $C_{105}$, we construct a smaller $30$-vertex base face $B$ designed specifically to grow. Its unique primitive balancing relation meets every slice of the box and carries twenty-eight $\pm 1$ entries together with a single $+2$ at cell $(1, 1, 5)$ and a single $-2$ at cell $(2, 1, 1)$, producing a non-decomposable lattice point at height $h = 14$ (Figure 2).

\begin{figure}[H]
\centering
\includegraphics[width=0.92\linewidth]{figures/fig2_box105.pdf}
\caption{The $3 \times 5 \times 7$ box model of base face $B$ inside $C_{105}$: the $30$ tight vertices colored by their exact relation coefficients, with the $+2$ cell at $(1,1,5)$ and $-2$ cell at $(2,1,1)$ pinning $t = 0$.}
\end{figure}

Reading the three slices of Figure 2 shows the Lemma E trap directly inside the $3 \times 5 \times 7$ box. The $14$ green $+1$ cells and $14$ navy $-1$ cells receive half-integer weights $\frac{1}{2}$, summing to the grid point $\alpha$ at height $14$, while the two highlighted even entries sit at weight $0$: the amber $+2$ cell at $(1, 1, 5)$ in Slice $i = 1$ blocks every negative shift $t < 0$, and the crimson $-2$ cell at $(2, 1, 1)$ in Slice $i = 2$ blocks every positive shift $t > 0$. Crucially, every row and column slice carries the same nonzero slice class, which is the structural property that lets us splice additional slices onto the box without breaking the uniqueness of the relation.

# Growing one face into an infinite family {#sec.family}

Starting from the $30$-vertex base face $B$ in Figure 2, our paper proves two general lifting lemmas that carry non-normality across infinitely many cyclotomic polytopes without ever needing a new computer search:

- **Box-extension lemmas (Lemma X and Lemma XX):** by attaching matching two-slice extension patterns along the second and third axes of the box, the $3 \times 5 \times 7$ face grows to a non-normal face of the box $3 \times q \times r$ for *every* pair of odd primes $q \ge 5$ and $r \ge 7$.
- **Tensor lifting (Lemma T):** once the three smallest-prime axes form a non-normal face, tensoring with simple functionals on any additional prime factors preserves that exact face inside $C_m$ for every odd multiple $m$ sharing the same smallest prime.

Together, these two steps prove that $C_m$ is not normal for every odd $m$ divisible by $3$ that has at least three distinct prime factors. A separate exact $52$-vertex face at $385 = 5 \times 7 \times 11$ (checked in exact rational arithmetic by two independent programs, with rank $51$ and height $h = 24$) settles every odd multiple of $385$ by the same tensor step, as summarized in Figure 3.

\begin{figure}[H]
\centering
\includegraphics[width=0.92\linewidth]{figures/fig3_proof_growth.pdf}
\caption{Proof architecture of the Main Theorem: two verified base certificates ($105$ and $385$) extend via Lemma XX and Lemma T to all odd $m$ with at least three distinct prime factors divisible by $3$ or $385$.}
\end{figure}

Following the two horizontal tracks in Figure 3 explains why just two finite computer checks settle two infinite families. On the top track, Lemma XX stretches the $3 \times 5 \times 7$ base face $B$ in pairs of slices to every triple $3 \times q \times r$ with odd primes $5 \le q < r$, and Lemma T then tensors with any remaining odd prime factors (which all exceed $3$) to cover every odd multiple of $3$ with at least three distinct primes. On the middle track, because Lemma T requires the smallest prime factor to stay inside the base triple, odd numbers coprime to $3$ need a base face with smallest prime $5$; the exact $5 \times 7 \times 11$ face at $385$ provides that anchor, leaving the dashed crimson band at the bottom as the exact frontier of open odd cases.

# What remains open {#sec.open}

Our main theorem settles every odd $m$ with at least three distinct prime factors when $3$ divides $m$ or $385$ divides $m$. Two natural questions remain open in the paper:

- **Remaining odd numbers:** odd numbers with at least three distinct prime factors, smallest prime at least $5$, and not divisible by $385$. The smallest open case is $455 = 5 \times 7 \times 13$, followed by $595 = 5 \times 7 \times 17$ and $715 = 5 \times 11 \times 13$. We conjecture that every such odd $m$ also has a non-normal face.
- **Even numbers:** when $m$ is even, $C_m$ is centrally symmetric (every root comes paired with its negative), so our one-sided boundary faces do not automatically survive. Our paper does not decide the even case.

Thus the paper settles the non-normality of $C_m$ for every odd $m$ with at least three distinct prime factors when $3 \mid m$ or $385 \mid m$, while leaving the remaining odd $m$ (smallest prime at least $5$ with $385 \nmid m$) and all even $m$ undecided.

# Acknowledgements {#sec.ack .unnumbered}

We are grateful to Matthias Beck and Serkan Hoşten, whose study of cyclotomic polytopes in *Cyclotomic polytopes and growth series of cyclotomic lattices* [BH06] is the starting point of this work.

# Use of AI {#sec.ai .unnumbered}

Gemini (Google) was used in December 2026, under the author's direction, for drafting, figures and checks.

# Read the research paper {#sec.read .unnumbered}

This introductory text accompanies *Non-normal cyclotomic polytopes for odd m with at least three distinct primes and 3 | m or 385 | m*, by Michaël Perreault, stored in the same repository (`paper.md` and `cyclotomic-polytopes-non-normal.pdf`) under the paper's archive record ([doi:10.5281/zenodo.24940663](https://doi.org/10.5281/zenodo.24940663)).

# References {#sec.refs .unnumbered}

[BG09] W. Bruns, J. Gubeladze, *Polytopes, Rings, and K-Theory*, Springer Monographs in Mathematics, Springer, New York, 2009. [doi:10.1007/b105283](https://doi.org/10.1007/b105283)

[BH06] M. Beck, S. Hoşten, "Cyclotomic polytopes and growth series of cyclotomic lattices", Math. Res. Lett. 13 (2006), no. 4, 607-622. [doi:10.48550/arXiv.math/0508136](https://doi.org/10.48550/arXiv.math/0508136)

[dMU21] L. de Moura, S. Ullrich, "The Lean 4 theorem prover and programming language", in: Automated Deduction, CADE 28, Lecture Notes in Computer Science 12699, Springer, 2021, 625-635. [doi:10.1007/978-3-030-79876-5_37](https://doi.org/10.1007/978-3-030-79876-5_37)

[Mathlib20] The mathlib Community, "The Lean mathematical library", in: Proceedings of the 9th ACM SIGPLAN International Conference on Certified Programs and Proofs (CPP 2020), ACM, 2020, 367-381. [doi:10.1145/3372885.3373824](https://doi.org/10.1145/3372885.3373824)
