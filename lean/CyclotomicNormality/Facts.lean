import CyclotomicNormality.Defs

/-! Decidable integer facts, checked by the kernel (`decide +kernel`: no `native_decide`). -/
namespace CyclotomicNormality

theorem sizes : phiCoef.length = 49 ∧ rootTab.length = 105 ∧ (∀ r ∈ rootTab, r.length = 48) := by
  decide +kernel

/-- the table starts at x^0 = 1 -/
theorem root_zero : ∀ i : Fin 48, rootN 0 i = if i.val = 0 then 1 else 0 := by decide +kernel

/-- the table is the recurrence x^(k+1) = x * x^k mod Phi_105 (shift, then subtract the top coefficient times Phi) -/
theorem root_succ : ∀ k : Fin 104, ∀ i : Fin 48,
    rootN (k.val + 1) i = (if i.val = 0 then 0 else rootN k (i.val - 1)) - rootN k 47 * phi i := by
  decide +kernel

/-- and x^105 = 1 -/
theorem root_wrap : ∀ i : Fin 48,
    (if i.val = 0 then 0 else rootN 104 (i.val - 1)) - rootN 104 47 * phi i = rootN 0 i := by
  decide +kernel

/-- polynomial product on coefficient lists -/
def lmul (xs ys : List ℤ) : List ℤ :=
  (List.range (xs.length + ys.length - 1)).map fun n => ∑ i ∈ Finset.range (n + 1), xs.getD i 0 * ys.getD (n - i) 0
def xm (n : ℕ) : List ℤ := (-1) :: (List.replicate (n - 1) 0 ++ [1])

/-- Phi_105 * (x^35-1)(x^21-1)(x^15-1)(x-1) = (x^105-1)(x^5-1)(x^7-1)(x^3-1): this is the Moebius formula,
so the coefficient list is Phi_105. -/
theorem phi_is_cyclotomic :
    lmul phiCoef (lmul (lmul (lmul (xm 35) (xm 21)) (xm 15)) (xm 1)) =
      lmul (lmul (lmul (xm 105) (xm 5)) (xm 7)) (xm 3) := by
  decide +kernel

theorem facet_roots : ∀ k : Fin 105, dotY (root k) ≤ 2 := by decide +kernel
theorem tight_of_two : ∀ k : Fin 105, dotY (root k) = 2 → ∃ t : Fin 49, tight t = k := by decide +kernel
theorem dotY_alpha : dotY alpha = 26 := by decide +kernel
theorem dd_sum : ∑ t, dd t = 26 := by decide +kernel
theorem dd_nonneg : ∀ t, 0 ≤ dd t := by decide +kernel
theorem A_dd : ∀ i : Fin 48, ∑ t, A i t * dd t = 2 * alpha i := by decide +kernel
theorem A_rel : ∀ i : Fin 48, ∑ t, A i t * rel t = 0 := by decide +kernel
theorem PA : ∀ t s : Fin 49, ∑ i, P t i * A i s =
    scaleN * ((if t = s then 1 else 0) - rel t * (if s = js then 1 else 0)) := by decide +kernel
theorem scaleN_val : scaleN = 2 := by decide +kernel
theorem rel_js : rel js = 1 := by decide +kernel
theorem pivots : rel s1 = 2 ∧ dd s1 = 0 ∧ rel s2 = -2 ∧ dd s2 = 0 ∧ dd s3 = 1 := by decide +kernel

end CyclotomicNormality
