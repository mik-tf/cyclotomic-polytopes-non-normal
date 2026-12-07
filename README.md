# Non-normal cyclotomic polytopes for odd m with at least three distinct primes and 3 | m or 385 | m

Author: Michaël Perreault (Independent researcher, ORCID https://orcid.org/0009-0003-0017-7658)

Version 1.0.1, 2026-12-07.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24940663.svg)](https://doi.org/10.5281/zenodo.24940663)

The cyclotomic polytope C_m is the convex hull of the m-th roots of unity in Z[ζ_m] ⊗ R ≅ R^φ(m). Beck and Hoşten [BH06] studied the growth series of the cyclotomic lattices through it. We prove that C_m is not normal for every odd m with at least three distinct prime factors such that 3 divides m or 385 divides m. The smallest case is m = 105: an explicit point α in 13 C_105 of the lattice Z[ζ_105] is not a sum of 13 lattice points of C_105, and a Lean 4 theorem states that such a point exists. The proof turns a face with a single relation among its vertices into a failure of normality and grows a face at 3 × 5 × 7 to all odd m divisible by 3 with at least three distinct primes; a separate face settles the case 385 divides m. Every face in the argument is given by an exact rational functional. We conjecture that C_m is not normal for every odd m with at least three distinct prime factors.

Source: [paper.md](paper.md). Text and records: CC BY 4.0 ([LICENSE-paper.md](LICENSE-paper.md)). Code in `lean/` and `code/`: MIT ([LICENSE](LICENSE)).

Archive contents: `paper.md` and the PDF (`cyclotomic-polytopes-non-normal.pdf`); `intro/` (an optional beginner-friendly introductory text and its PDF under the same repository and DOI); `lean/` (the Lean 4 development for C_105, `AxiomCheck.lean`, the lakefile, the Mathlib pin and the toolchain pin); `code/` (the exact checkers, the face certificates and their data); `records/` (the output of the checks run once more on the shipped files); `PROVENANCE.md` (authorship and timeline).

## Re-run

See the Reproducibility section of the paper: the pinned Lean toolchain and Mathlib commit, the build and axiom-check commands in `lean/README.md`, and the programs and their data files in `code/`.

## Cite as

Perreault, M. Non-normal cyclotomic polytopes for odd m with at least three distinct primes and 3 | m or 385 | m, version 1.0.1. https://doi.org/10.5281/zenodo.24940663 (repository: https://github.com/mik-tf/cyclotomic-polytopes-non-normal). See [CITATION.cff](CITATION.cff).
