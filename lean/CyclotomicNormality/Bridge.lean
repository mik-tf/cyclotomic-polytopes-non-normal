import CyclotomicNormality.Facts
import Mathlib

/-! Bridge from the coordinate model (power basis of Z[x]/Phi_105) to a ring containing a
primitive 105th root of unity: the root table evaluates to `ζ^k`. -/
open Polynomial
namespace CyclotomicNormality

/-- list of coefficients to a polynomial -/
noncomputable def tp (l : List ℤ) : ℤ[X] := ∑ i ∈ Finset.range l.length, monomial i (l.getD i 0)

theorem coeff_tp (l : List ℤ) (m : ℕ) : (tp l).coeff m = l.getD m 0 := by
  unfold tp
  simp only [Polynomial.finsetSum_coeff, coeff_monomial, Finsupp.single_apply]
  rw [Finset.sum_ite_eq']
  split_ifs with h
  · rfl
  · rw [Finset.mem_range, not_lt] at h
    simp [List.getD_eq_getElem?_getD, List.getElem?_eq_none h]

theorem getD_map_range (f : ℕ → ℤ) (N n : ℕ) :
    ((List.range N).map f).getD n 0 = if n < N then f n else 0 := by
  by_cases h : n < N
  · simp [List.getD_eq_getElem?_getD, h]
  · simp [List.getD_eq_getElem?_getD, h]

theorem lmul_length (xs ys : List ℤ) : (lmul xs ys).length = xs.length + ys.length - 1 := by
  simp [lmul]

theorem tp_lmul (xs ys : List ℤ) (hx : 0 < xs.length) (hy : 0 < ys.length) :
    tp (lmul xs ys) = tp xs * tp ys := by
  ext n
  rw [coeff_tp, coeff_mul, Finset.Nat.sum_antidiagonal_eq_sum_range_succ
    (fun i j => (tp xs).coeff i * (tp ys).coeff j) n]
  simp only [coeff_tp]
  unfold lmul
  rw [getD_map_range]
  split_ifs with hn
  · rfl
  · symm
    apply Finset.sum_eq_zero
    intro i hi
    by_cases h1 : i < xs.length
    · have h2 : ys.length ≤ n - i := by omega
      rw [List.getD_eq_getElem?_getD (l := ys), List.getElem?_eq_none h2]
      simp
    · rw [List.getD_eq_getElem?_getD (l := xs), List.getElem?_eq_none (by omega)]
      simp

theorem tp_xm (n : ℕ) (hn : 0 < n) : tp (xm n) = X ^ n - 1 := by
  ext m
  rw [coeff_tp, coeff_sub, coeff_X_pow, coeff_one]
  obtain ⟨n, rfl⟩ : ∃ n', n = n' + 1 := ⟨n - 1, by omega⟩
  unfold xm
  rcases m with _ | m
  · simp
  · simp only [Nat.add_one_sub_one, List.getD_cons_succ]
    by_cases h : m < n
    · rw [List.getD_append _ _ _ _ (by simpa using h)]
      simp [h.ne]
    · rw [List.getD_append_right _ _ _ _ (by simpa using h)]
      simp only [List.length_replicate]
      rcases Nat.eq_or_lt_of_le (not_lt.1 h) with e | e
      · subst e; simp
      · have : m - n ≠ 0 := by omega
        have h3 : m + 1 ≠ n + 1 := by omega
        simp [List.getD_eq_getElem?_getD, this]
        omega


theorem phi_len : phiCoef.length = 49 := sizes.1

/-- `Phi_105(ζ) = 0` for a primitive 105th root of unity, from the Moebius identity. -/
theorem phi_eval_zero {F : Type*} [CommRing F] [IsDomain F] (ζ : F) (hζ : IsPrimitiveRoot ζ 105) :
    ∑ i ∈ Finset.range 49, (phi i : F) * ζ ^ i = 0 := by
  have hpos : 0 < phiCoef.length := by rw [phi_len]; norm_num
  have h1 := congrArg tp phi_is_cyclotomic
  have p1 : ∀ n, 0 < n → 0 < (xm n).length := fun n _ => by simp [xm]
  have l2 : ∀ a b : List ℤ, 0 < a.length → 0 < b.length → 0 < (lmul a b).length := by
    intro a b ha hb; rw [lmul_length]; omega
  have hx35 := p1 35 (by norm_num)
  have hx21 := p1 21 (by norm_num)
  have hx15 := p1 15 (by norm_num)
  have hx1 := p1 1 (by norm_num)
  have hx105 := p1 105 (by norm_num)
  have hx5 := p1 5 (by norm_num)
  have hx7 := p1 7 (by norm_num)
  have hx3 := p1 3 (by norm_num)
  rw [tp_lmul _ _ hpos (l2 _ _ (l2 _ _ (l2 _ _ hx35 hx21) hx15) hx1),
    tp_lmul _ _ (l2 _ _ (l2 _ _ hx35 hx21) hx15) hx1,
    tp_lmul _ _ (l2 _ _ hx35 hx21) hx15, tp_lmul _ _ hx35 hx21,
    tp_lmul _ _ (l2 _ _ (l2 _ _ hx105 hx5) hx7) hx3,
    tp_lmul _ _ (l2 _ _ hx105 hx5) hx7, tp_lmul _ _ hx105 hx5,
    tp_xm 35 (by norm_num), tp_xm 21 (by norm_num), tp_xm 15 (by norm_num), tp_xm 1 (by norm_num),
    tp_xm 105 (by norm_num), tp_xm 5 (by norm_num), tp_xm 7 (by norm_num), tp_xm 3 (by norm_num)] at h1
  have h2 := congrArg (Polynomial.aeval ζ) h1
  simp only [map_mul, map_sub, map_pow, aeval_X, map_one] at h2
  have e105 : ζ ^ 105 = 1 := hζ.pow_eq_one
  rw [e105, sub_self, zero_mul, zero_mul, zero_mul] at h2
  have n35 : ζ ^ 35 - 1 ≠ 0 := sub_ne_zero.2 (hζ.pow_ne_one_of_pos_of_lt (by norm_num) (by norm_num))
  have n21 : ζ ^ 21 - 1 ≠ 0 := sub_ne_zero.2 (hζ.pow_ne_one_of_pos_of_lt (by norm_num) (by norm_num))
  have n15 : ζ ^ 15 - 1 ≠ 0 := sub_ne_zero.2 (hζ.pow_ne_one_of_pos_of_lt (by norm_num) (by norm_num))
  have n1 : ζ ^ 1 - 1 ≠ 0 := sub_ne_zero.2 (hζ.pow_ne_one_of_pos_of_lt (by norm_num) (by norm_num))
  have h3 : Polynomial.aeval ζ (tp phiCoef) = 0 := by
    rcases mul_eq_zero.1 h2 with h | h
    · exact h
    · exfalso
      rcases mul_eq_zero.1 h with h | h
      · rcases mul_eq_zero.1 h with h | h
        · rcases mul_eq_zero.1 h with h | h
          · exact n35 h
          · exact n21 h
        · exact n15 h
      · exact n1 h
  rw [← h3]
  simp [tp, phi_len, map_sum, aeval_monomial, phi]

theorem phi48 : phi 48 = 1 := by decide +kernel

theorem rootN_zero_eq (i : ℕ) (hi : i < 48) : rootN 0 i = if i = 0 then 1 else 0 := by
  have := root_zero ⟨i, hi⟩
  simpa using this

theorem rootN_succ_eq (k : ℕ) (hk : k < 104) (i : ℕ) (hi : i < 48) :
    rootN (k + 1) i = (if i = 0 then 0 else rootN k (i - 1)) - rootN k 47 * phi i := by
  have := root_succ ⟨k, hk⟩ ⟨i, hi⟩
  simpa using this

/-- the root table evaluates to the powers of `ζ` -/
theorem rootSum {F : Type*} [CommRing F] (ζ : F)
    (hΦ : ∑ i ∈ Finset.range 49, (phi i : F) * ζ ^ i = 0) :
    ∀ k, k < 105 → ∑ i ∈ Finset.range 48, (rootN k i : F) * ζ ^ i = ζ ^ k := by
  intro k
  induction k with
  | zero =>
    intro _
    have h : ∀ i ∈ Finset.range 48, (rootN 0 i : F) * ζ ^ i = if i = 0 then 1 else 0 := by
      intro i hi
      rw [rootN_zero_eq i (Finset.mem_range.1 hi)]
      split_ifs with h
      · simp [h]
      · simp
    rw [Finset.sum_congr rfl h]
    simp
  | succ k ih =>
    intro hk
    have ih := ih (by omega)
    have hphi : ∑ i ∈ Finset.range 48, (phi i : F) * ζ ^ i = - ζ ^ 48 := by
      rw [Finset.sum_range_succ, phi48] at hΦ
      simp at hΦ
      linear_combination hΦ
    have h : ∀ i ∈ Finset.range 48, (rootN (k + 1) i : F) * ζ ^ i =
        (if i = 0 then 0 else (rootN k (i - 1) : F)) * ζ ^ i - (rootN k 47 : F) * ((phi i : F) * ζ ^ i) := by
      intro i hi
      rw [rootN_succ_eq k (by omega) i (Finset.mem_range.1 hi)]
      push_cast
      split_ifs <;> ring
    rw [Finset.sum_congr rfl h, Finset.sum_sub_distrib, ← Finset.mul_sum, hphi]
    have hs : ∑ i ∈ Finset.range 48, (if i = 0 then 0 else (rootN k (i - 1) : F)) * ζ ^ i
        = ∑ i ∈ Finset.range 47, (rootN k i : F) * ζ ^ (i + 1) := by
      rw [Finset.sum_range_succ']
      simp
    rw [hs]
    have hS : ζ * ∑ i ∈ Finset.range 48, (rootN k i : F) * ζ ^ i =
        ∑ i ∈ Finset.range 47, (rootN k i : F) * ζ ^ (i + 1) + (rootN k 47 : F) * ζ ^ 48 := by
      rw [Finset.mul_sum, Finset.sum_range_succ]
      congr 1
      · exact Finset.sum_congr rfl fun i _ => by ring
      · ring
    have hz : ζ ^ (k + 1) = ζ * ∑ i ∈ Finset.range 48, (rootN k i : F) * ζ ^ i := by rw [ih]; ring
    rw [hz, hS]
    ring

end CyclotomicNormality
