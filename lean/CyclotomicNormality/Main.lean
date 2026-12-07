import CyclotomicNormality.Facts

namespace CyclotomicNormality
open Finset
open scoped Pointwise

/-- Lemma E: no nonnegative integer vector c on the 49 tight roots has sum_t c_t * root(t) = alpha. -/
theorem lemmaE (c : Fin 49 → ℤ) (hc : ∀ t, 0 ≤ c t) (h : ∀ i, ∑ t, A i t * c t = alpha i) : False := by
  set z : Fin 49 → ℤ := fun t => 2 * c t - dd t with hz
  have hzk : ∀ i, ∑ t, A i t * z t = 0 := by
    intro i
    have h1 : ∑ t, A i t * z t = 2 * ∑ t, A i t * c t - ∑ t, A i t * dd t := by
      simp only [hz, mul_sub, Finset.sum_sub_distrib, Finset.mul_sum]
      congr 1
      refine Finset.sum_congr rfl fun t _ => by ring
    rw [h1, A_dd, h i]; ring
  have key : ∀ t, scaleN * (z t - rel t * z js) = 0 := by
    intro t
    have e1 : ∑ i, P t i * (∑ s, A i s * z s) = 0 := by
      simp [hzk]
    have e2 : ∑ i, P t i * (∑ s, A i s * z s) = ∑ s, (∑ i, P t i * A i s) * z s := by
      simp only [Finset.mul_sum, Finset.sum_mul]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun s _ => Finset.sum_congr rfl fun i _ => by ring
    rw [e2] at e1
    simp only [PA, Finset.sum_mul] at e1
    have e3 : ∑ s, scaleN * ((if t = s then 1 else 0) - rel t * (if s = js then 1 else 0)) * z s
        = scaleN * (z t - rel t * z js) := by
      simp only [mul_assoc, ← Finset.mul_sum, sub_mul, Finset.sum_sub_distrib]
      congr 1
      simp [mul_assoc]
    rw [e3] at e1; exact e1
  have k' : ∀ t, 2 * c t = dd t + rel t * (2 * c js - dd js) := fun t => by
    have := key t
    rw [scaleN_val] at this
    simp only [hz] at this
    linarith
  obtain ⟨r1, d1, r2, d2, d3⟩ := pivots
  have a1 := k' s1
  have a2 := k' s2
  have a3 := k' s3
  have c1 := hc s1
  have c2 := hc s2
  generalize 2 * c js - dd js = s at a1 a2 a3
  rw [r1, d1] at a1
  rw [r2, d2] at a2
  have hs : s = 0 := by omega
  rw [hs, d3] at a3
  omega

/-- every point of C_105 satisfies 2y <= 2, i.e. y <= 1 -/
theorem C105_le (x : Fin 48 → ℝ) (hx : x ∈ C105) : ∑ i, (Y i : ℝ) * x i ≤ 2 := by
  have hlin : IsLinearMap ℝ (fun x : Fin 48 → ℝ => ∑ i, (Y i : ℝ) * x i) := by
    refine ⟨fun x y => ?_, fun c x => ?_⟩
    · simp [mul_add, Finset.sum_add_distrib]
    · simp [Finset.mul_sum, mul_left_comm]
  have hsub : C105 ⊆ {x | ∑ i, (Y i : ℝ) * x i ≤ 2} := by
    apply convexHull_min _ (convex_halfSpace_le hlin 2)
    rintro _ ⟨k, rfl⟩
    have h2 : ((dotY (root k) : ℤ) : ℝ) ≤ 2 := by exact_mod_cast facet_roots k
    simpa [dotY, rootR] using h2
  exact hsub hx

theorem dotY_sum (p : Fin 13 → Fin 48 → ℤ) : dotY (∑ j, p j) = ∑ j, dotY (p j) := by
  unfold dotY
  simp only [Finset.sum_apply, Finset.mul_sum]
  exact Finset.sum_comm

/-- Core: 13 vectors, each 0 or a root, each with y <= 1, cannot sum to alpha. -/
theorem core (p : Fin 13 → Fin 48 → ℤ) (hp : ∀ j, p j = 0 ∨ ∃ k, p j = root k)
    (hle : ∀ j, dotY (p j) ≤ 2) (hs : ∑ j, p j = alpha) : False := by
  have hsum : ∑ j, dotY (p j) = 26 := by rw [← dotY_sum, hs]; exact dotY_alpha
  have heq : ∀ j, dotY (p j) = 2 := by
    have := (Finset.sum_eq_sum_iff_of_le (s := Finset.univ) (f := fun j => dotY (p j)) (g := fun _ => (2:ℤ))
      (fun j _ => hle j)).1 (by simp [hsum])
    exact fun j => this j (Finset.mem_univ j)
  have ht : ∀ j, ∃ t : Fin 49, p j = root (tight t) := by
    intro j
    rcases hp j with h0 | ⟨k, hk⟩
    · exfalso
      have := heq j; rw [h0] at this; simp [dotY] at this
    · have := heq j; rw [hk] at this
      obtain ⟨t, ht⟩ := tight_of_two k this
      exact ⟨t, by rw [hk, ht]⟩
  choose tj htj using ht
  refine lemmaE (fun t => ((Finset.univ.filter fun j => tj j = t).card : ℤ)) (fun t => by positivity) ?_
  intro i
  have h1 : alpha i = ∑ j, A i (tj j) := by
    rw [← hs]
    simp only [Finset.sum_apply, A]
    exact Finset.sum_congr rfl fun j _ => by rw [htj j]
  rw [h1, ← Finset.sum_fiberwise Finset.univ tj]
  refine Finset.sum_congr rfl fun t _ => ?_
  rw [Finset.sum_congr rfl (fun j hj => by rw [(Finset.mem_filter.1 hj).2] : ∀ j ∈ Finset.univ.filter (fun j => tj j = t), A i (tj j) = A i t)]
  simp [mul_comm]

/-- Unconditional: alpha is not a sum of 13 elements of {0} ∪ roots. -/
theorem not_sum_of_13_roots :
    ¬ ∃ p : Fin 13 → Fin 48 → ℤ, (∀ j, p j = 0 ∨ ∃ k, p j = root k) ∧ ∑ j, p j = alpha := by
  rintro ⟨p, hp, hs⟩
  refine core p hp (fun j => ?_) hs
  rcases hp j with h | ⟨k, hk⟩
  · rw [h]; simp [dotY]
  · rw [hk]; exact facet_roots k

/-- Unconditional: alpha lies in 13 * C_105. -/
theorem alpha_mem : cast48 alpha ∈ (13 : ℝ) • C105 := by
  refine Set.mem_smul_set.2 ⟨fun i => (alpha i : ℝ) / 13, ?_, ?_⟩
  · have hm : ∑ t, ((dd t : ℝ) / 26) • rootR (tight t) ∈ C105 := by
      refine (convex_convexHull ℝ (Set.range rootR)).sum_mem (fun t _ => ?_) ?_ (fun t _ => ?_)
      · have := dd_nonneg t
        have : (0:ℝ) ≤ dd t := by exact_mod_cast this
        positivity
      · have : (∑ t, (dd t : ℝ)) = 26 := by exact_mod_cast dd_sum
        rw [← Finset.sum_div, this]; norm_num
      · exact subset_convexHull ℝ _ ⟨_, rfl⟩
    convert hm using 1
    funext i
    have e : ((∑ t, A i t * dd t : ℤ) : ℝ) = 2 * (alpha i : ℝ) := by exact_mod_cast A_dd i
    push_cast at e
    simp only [Finset.sum_apply, Pi.smul_apply, smul_eq_mul, rootR, A] at *
    rw [show (∑ t, (dd t : ℝ) / 26 * (root (tight t) i : ℝ)) = (∑ t, (root (tight t) i : ℝ) * dd t) / 26 by
      rw [Finset.sum_div]; exact Finset.sum_congr rfl fun t _ => by ring]
    rw [e]; ring
  · funext i; simp [cast48]; ring

/-- C_105 is not normal, given the lattice-point description of Beck and Hosten (Cor. 9). -/
theorem C105_not_normal (H : LatticePointsAreRoots) :
    ∃ α : Fin 48 → ℤ, cast48 α ∈ (13 : ℝ) • C105 ∧
      ¬ ∃ p : Fin 13 → Fin 48 → ℤ, (∀ j, cast48 (p j) ∈ C105) ∧ ∑ j, p j = α := by
  refine ⟨alpha, alpha_mem, ?_⟩
  rintro ⟨p, hp, hs⟩
  refine core p (fun j => H _ (hp j)) (fun j => ?_) hs
  have h := C105_le _ (hp j)
  have : ((dotY (p j) : ℤ) : ℝ) ≤ 2 := by simpa [dotY, cast48] using h
  exact_mod_cast this

end CyclotomicNormality
