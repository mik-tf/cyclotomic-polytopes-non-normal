# Provenance of "Non-normal cyclotomic polytopes for odd m with at least three distinct primes and 3 | m or 385 | m"

The timeline from the first draft to the checked result, each step with its date and commit. Authorship and SHA-256 checksums follow. Paths in the cites are relative to the folder of the article (`paper.md`, `code/`, `lean/`, `records/`, `intro/`).

## Timeline

| Date | Step | Commit |
|---|---|---|
| 2026-11-29 | First draft of the article (`paper.md`). | 4540765 |
| 2026-11-29 | Main theorem for 3 \| m or 385 \| m, Lemma XX, base face B, 385 face, unconditional Lean proof for C_105, exact-checks table, conjecture from 455. | bde8129 |
| 2026-11-29 | First independent referee round (verdict REVISE, no blocker); findings applied the same day, including citation and prior-work results. | e0b935a, 8ded925, 6710048 |
| 2026-11-29 | Every verified table row lists two independent checks. | ee0335d, 45ac390 |
| 2026-12-01 | Second referee round: fixes, second programs (`code/second/`, `code/second-system/`), text round. | 135c097, e2e072c, 7bae71a |
| 2026-12-02 | Program outputs and Lean build records of the 2 December build; referee rounds 5 to 9 with fixes. | 7d78dc7, 214ba5b, 5965795, a2f25e1, 2f462b8 |
| 2026-12-02 | Public names (`code/`, `lean/` with library `CyclotomicNormality`, section anchors `sec.*`), script-relative paths. | 60f61dc, afd4a08, b712f43 |
| 2026-12-02 | Build records of tree `b712f43` (`records/build-2026-12-02/RECORD.txt` and `records/build-2026-12-02/lean/RECORD.txt`). | 9cf3318, c12d754 |
| 2026-12-02 | Referee round 10 (`ACCEPT`, `CONVERGING: yes`), round 11 to 19 refinements, release metadata files (`README.md`, `CITATION.cff`, `.zenodo.json`), and writing review fixes. | c12d754..1242949 |
| 2026-12-07 | Pre-release verification rerun, fresh arXiv news check, bundled `intro/` text with 3 vector figures, unified Latin Modern typography, split Section 5 tables, machine-readable `code/certificates/c385_face.json`, clean LaTeX Appendix A (0 overfull boxes, 0 orphan pages), recorded Python 3.12.3 + package versions (`records/build-2026-12-07/`), and updated referee/gate records. | release prep |
| 2026-12-07 | Public release v1.0 archived on Zenodo and concept DOI 10.5281/zenodo.24940663 stamped into paper, bundled intro, CITATION.cff, README.md, and rebuilt PDFs (v1.0.1). | v1.0.1 |

## What was computed, and where it is recorded

- **Lean 4 formal proof (`records/build-2026-12-02/lean/`):** built on 2 December 2026 with Lean 4 v4.36.0 (`lean/lean-toolchain`), Lake 5.0.0, and Mathlib pinned in `lean/lakefile.lean` and `lean/lake-manifest.json`. All 7 modules built in 7 minutes 49 seconds (11.1 GB peak RSS), zero `sorry`, and `AxiomCheck.lean` reported only `propext`, `Classical.choice`, and `Quot.sound` (`records/build-2026-12-02/lean/RECORD.txt`, `build.log`, `axioms.out`). Zero `.lean` source edits occurred after that build.
- **Full Python exact verification (`records/build-2026-12-07/`):** re-run on 7 December 2026 under Python 3.12.3 (`numpy` 1.26.4, `sympy` 1.12, `mpmath` 1.2.1). `code/second/check2.py` passed 268/268 comparisons (87 facet, 118 base face B, 63 face 385) against `paper.md` Appendix A and `code/certificates/c385_face.json`; `code/second/compare_inputs.py` passed 13/13 comparisons (0 different); `code/g2/verify.py`, `code/g3/ver.py`, `code/g4/r4.py`, and `code/indep/v1.py` through `v4.py` all passed.
- **Prior-work searches:** arXiv API, GitHub code search, Mathlib, and the Lean Zulip archive on 30 November 2026; Semantic Scholar citer search on 1 December 2026; fresh arXiv API re-check on 7 December 2026 (0 new hits beyond [BH06]). Sources not opened are named in Section 10.

## SHA-256 Checksums

### 7 December 2026 verification record (`records/build-2026-12-07/`)

| Artifact | SHA-256 |
|---|---|
| `paper.md` | `affcc3b8b92214dfdee9434f5977f7756034589538f5f72be5e51cc24b7243d4` |
| Appendix A (`paper.md`, heading to EOF) | `89356a974183d09322c0c572b42b77b9480cf011609a73b581c15b2924d38ec3` |
| `intro/intro.md` | `ad455ff503a8abe50220aa24727e5d299fe36e99aecafba7f68791b1a90986dc` |
| `code/certificates/c385_face.json` | `ce608d0e0c88e4178f8d7549df17f4b89dfb1662ebbbaa72da3aa5bd4c38fda1` |
| `code/second/check2.py` | `4e28e35bbe6f8122e4326782ddc29ccc6268607d6a256856fe36a416f45ef8d0` |
| `code/second/compare_inputs.py` | `44950b44452a71203b458b2cf77053287e2a58e5388291a0584a96cf3b808f2f` |
| `code/g2/verify.py` | `f66935e5d20b98b8b36a290f52adf5d6de1bbc44a4adb38f56c372d8e9929e19` |
| `code/g3/ver.py` | `254e4ada4fed2a478192ae21a2202d5e6d9be006e4982894ddf70af9aa170dec` |
| `code/g4/r4.py` | `4d542bb4b35150c20ff382f8b17d9e4595141e7e493a326c070e74aa5cfe37da` |
| `records/build-2026-12-07/check2_facet.out` | `6b195fda03051ad5abd1a5efb3775fe83c0709f6f8435b1984b7e6d5d91c434a` |
| `records/build-2026-12-07/check2_B.out` | `70918e910372bfb820a7c83b35c11c33053b92e1001376d560943c3a7269e052` |
| `records/build-2026-12-07/check2_385.out` | `8128f1a08cdda78ef7916aadf50887996ef07ef7bdb85487a4f05085a5c8832a` |
| `records/build-2026-12-07/compare_inputs.out` | `d79df51fdbf82a626be62e659cbd41e146327e05ae3ea1d0663f249c072c47e0` |
| `records/build-2026-12-07/verify_385.out` | `50619608fd83d48fbe5ebe81ff077f4059d32a17673a5cba0bf615719455193d` |
| `records/build-2026-12-07/r4_B.out` | `395ac9f3135ec27cf49f254aabcc48f8e91b4b58d1df918bde76e18b4a5d90f7` |
| `records/build-2026-12-07/ver_385.out` | `c2799007af7724975f0b36253cf96ef89555424d286a714ade12803fa8e77d94` |
| `records/build-2026-12-07/indep_v1.out` | `86dbff0a03a7ce2b442b9a50210e8787d15b923d1bdf66deadca79fc26e780ff` |
| `records/build-2026-12-07/indep_v2.out` | `f9ad8b55b659cb71327fc7e5cf227c0b1ab78b35406b0b5380bbaf5fd33a9e38` |
| `records/build-2026-12-07/indep_v3.out` | `6b088ffdc58f07c1752e0bf602e493cead254e7583bc47da01740e3a5b43729e` |
| `records/build-2026-12-07/indep_v4.out` | `621cd248ba1e97512b1b4417b7b38c6a09886024c37804c618597db4c6aa14d8` |

### 2 December 2026 Lean 4 and baseline build record (`records/build-2026-12-02/`)

| Artifact | SHA-256 |
|---|---|
| `records/build-2026-12-02/lean/axioms.out` | `b9365ac7c52bdbd8fe129ff2cbe4c4d90e1b035de0956e44478713c5ab1eaf04` |
| `records/build-2026-12-02/check2_facet.out` | `feeaa8d8ac18ae5c6a45b662f5a0448c20a5b93929640a4806e850b8b500b197` |
| `records/build-2026-12-02/check2_B.out` | `f29a7b09a0a05edf21a2e5fec605b5f9d43edd8652bf4d17df05ecc2a161dd15` |
| `records/build-2026-12-02/check2_385.out` | `dd34bccd22b47b20f1d2d02c440ba1f8fc1590122c66f949b184a2dcd93b91b9` |
| `records/build-2026-12-02/verify_385.out` | `50619608fd83d48fbe5ebe81ff077f4059d32a17673a5cba0bf615719455193d` |
| `records/build-2026-12-02/compare_inputs.out` | `edb6d550b4b3176acc467909ef02331645db39372bf2fb2395222f6043aa4409` |
| `records/build-2026-12-02/r4_B.out` | `2a5ace1e62468fa2a72bc4a2665913c5ac69d30be87fbf685cb887e18dc00eab` |

## Authorship

The author is Michaël Perreault, sole author (`paper.md`). The starting point is the work of Matthias Beck and Serkan Hoşten on cyclotomic polytopes, thanked in the Acknowledgements; that is a thanks, not a co-authorship claim.

AI use is disclosed truthfully in each document's `Use of AI` section:

- In `paper.md`: Claude (Anthropic) was used in November and December 2026 for exploratory computation, derivations, Lean proof, verification scripts, literature search, and initial drafting, and Gemini (Google) was used in December 2026 for verification reruns, editing, typesetting, and review, all under the author's direction.
- In `intro/intro.md`: Gemini (Google) was used in December 2026, under the author's direction, for drafting, figures, and checks.

AI is never an author. The publish go is the author's.

## Facts no committed file gives

- Any co-author or credited source of the idea other than Beck and Hoşten: the tree names none.
- The commit ids in the Timeline above are those of the working history; the public repository will start from one root commit, so these working ids will not resolve there.
- Independent referee review, writing review, and publication gate cover the full release tree prior to the author's publish go.

The author's affiliation and ORCID are in `README.md` and `CITATION.cff`. The author approved the repository name on 2026-12-02.
