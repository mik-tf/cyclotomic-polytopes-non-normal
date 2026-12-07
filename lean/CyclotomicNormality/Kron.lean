import CyclotomicNormality.Bridge

/-! The lattice points of C_105 are 0 and the 105 roots (Beck-Hosten Cor. 9), proved here
without Kronecker's theorem: a lattice point `x` of C_105 is an algebraic integer of `Q(ζ_105)`
all of whose conjugates have absolute value at most 1; if `x ≠ 0` its norm is a nonzero integer, so
every conjugate has absolute value exactly 1. Then `σ x` is a point of the unit circle in the
convex hull of the `σ(ζ)^k`, hence an extreme point of that hull, hence one of the `σ(ζ)^k`. -/
open Polynomial
namespace CyclotomicNormality

abbrev KK := CyclotomicField 105 ℚ

instance : NeZero ((105 : ℕ) : ℚ) := ⟨by norm_num⟩

instance isCycKK : IsCyclotomicExtension {105} ℚ KK := CyclotomicField.isCyclotomicExtension 105 ℚ

instance nfKK : NumberField KK := IsCyclotomicExtension.numberField {105} ℚ KK

noncomputable def zt : KK := IsCyclotomicExtension.zeta 105 ℚ KK
theorem zt_prim : IsPrimitiveRoot zt 105 := IsCyclotomicExtension.zeta_spec 105 ℚ KK

/-- the element of `Q(ζ_105)` with coordinates `p` in the power basis -/
noncomputable def ev (p : Fin 48 → ℤ) : KK := ∑ i, (p i : KK) * zt ^ (i : ℕ)

theorem ev_sub (p q : Fin 48 → ℤ) : ev (p - q) = ev p - ev q := by
  unfold ev
  rw [← Finset.sum_sub_distrib]
  refine Finset.sum_congr rfl fun i _ => ?_
  simp [sub_mul]

theorem ev_root (k : Fin 105) : ev (root k) = zt ^ (k : ℕ) := by
  unfold ev root
  rw [Fin.sum_univ_eq_sum_range (fun i => (rootN k i : KK) * zt ^ i) 48]
  exact rootSum zt (phi_eval_zero zt zt_prim) k k.2

theorem lin_indep : LinearIndependent ℚ (fun i : Fin 48 => zt ^ (i : ℕ)) := by
  have hdim : (zt_prim.powerBasis ℚ).dim = 48 := by
    rw [← PowerBasis.finrank, IsCyclotomicExtension.Rat.finrank KK (k := 105)]
    decide +kernel
  have h := (zt_prim.powerBasis ℚ).basis.linearIndependent.comp (Fin.cast hdim.symm)
    (Fin.cast_injective _)
  convert h using 1
  funext i
  simp

theorem ev_eq_zero (p : Fin 48 → ℤ) (h : ev p = 0) : p = 0 := by
  have li := Fintype.linearIndependent_iff.1 lin_indep (fun i => (p i : ℚ)) (by
    rw [← h]
    unfold ev
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [Rat.smul_def]
    simp)
  funext i
  have := li i
  simpa using this

theorem ev_inj (p q : Fin 48 → ℤ) (h : ev p = ev q) : p = q := by
  have := ev_eq_zero (p - q) (by rw [ev_sub, h, sub_self])
  exact sub_eq_zero.1 this

/-- evaluation of real coordinates at `w`, as an `R`-linear map to `C` -/
noncomputable def Lw (w : ℂ) : (Fin 48 → ℝ) →ₗ[ℝ] ℂ where
  toFun v := ∑ i, (v i : ℂ) * w ^ (i : ℕ)
  map_add' a b := by simp [add_mul, Finset.sum_add_distrib]
  map_smul' c v := by
    simp [Finset.mul_sum, mul_assoc]

theorem Lw_apply (w : ℂ) (v : Fin 48 → ℝ) : Lw w v = ∑ i, (v i : ℂ) * w ^ (i : ℕ) := rfl

theorem Lw_ev (σ : KK →ₐ[ℚ] ℂ) (p : Fin 48 → ℤ) : Lw (σ zt) (cast48 p) = σ (ev p) := by
  unfold ev
  rw [map_sum, Lw_apply]
  refine Finset.sum_congr rfl fun i _ => ?_
  simp [cast48]

theorem norm_wk (σ : KK →ₐ[ℚ] ℂ) (k : ℕ) : ‖(σ zt) ^ k‖ = 1 := by
  have : (σ zt) ^ 105 = 1 := by rw [← map_pow, zt_prim.pow_eq_one, map_one]
  rw [norm_pow, Complex.norm_eq_one_of_pow_eq_one this (by norm_num), one_pow]

/-- the image of `C105` under `Lw` -/
theorem Lw_C105 (σ : KK →ₐ[ℚ] ℂ) :
    Lw (σ zt) '' C105 = convexHull ℝ (Set.range fun k : Fin 105 => (σ zt) ^ (k : ℕ)) := by
  unfold C105
  rw [LinearMap.image_convexHull]
  congr 1
  ext z
  constructor
  · rintro ⟨_, ⟨k, rfl⟩, rfl⟩
    refine ⟨k, ?_⟩
    show σ zt ^ (k : ℕ) = Lw (σ zt) (cast48 (root k))
    rw [Lw_ev, ev_root, map_pow]
  · rintro ⟨k, rfl⟩
    refine ⟨_, ⟨k, rfl⟩, ?_⟩
    show Lw (σ zt) (cast48 (root k)) = σ zt ^ (k : ℕ)
    rw [Lw_ev, ev_root, map_pow]

theorem ev_integral (p : Fin 48 → ℤ) : IsIntegral ℤ (ev p) := by
  unfold ev
  refine IsIntegral.sum _ fun i _ => ?_
  refine IsIntegral.mul ?_ ((zt_prim.isIntegral (by norm_num)).pow _)
  exact isIntegral_algebraMap (x := p i)

theorem norm_le_one (σ : KK →ₐ[ℚ] ℂ) (p : Fin 48 → ℤ) (hp : cast48 p ∈ C105) : ‖σ (ev p)‖ ≤ 1 := by
  have h1 : σ (ev p) ∈ Lw (σ zt) '' C105 := ⟨_, hp, Lw_ev σ p⟩
  rw [Lw_C105] at h1
  have h2 : convexHull ℝ (Set.range fun k : Fin 105 => (σ zt) ^ (k : ℕ)) ⊆ Metric.closedBall 0 1 := by
    apply convexHull_min _ (convex_closedBall _ _)
    rintro _ ⟨k, rfl⟩
    rw [mem_closedBall_zero_iff, norm_wk]
  simpa using h2 h1

theorem norm_prod_ge_one (x : KK) (hx : IsIntegral ℤ x) (h0 : x ≠ 0) :
    1 ≤ ∏ τ : KK →ₐ[ℚ] ℂ, ‖τ x‖ := by
  obtain ⟨xO, hxO⟩ : ∃ xO : NumberField.RingOfIntegers KK, (xO : KK) = x := ⟨⟨x, hx⟩, rfl⟩
  have hO : xO ≠ 0 := fun h => h0 (by rw [← hxO, h]; rfl)
  have h1 : (1 : ℤ) ≤ |Algebra.norm ℤ xO| :=
    Int.one_le_abs (Algebra.norm_ne_zero_iff.mpr hO)
  have h2 : (1 : ℝ) ≤ |(Algebra.norm ℚ x : ℝ)| := by
    have := Algebra.coe_norm_int (K := KK) xO
    rw [hxO] at this
    have h3 : (1 : ℝ) ≤ |((Algebra.norm ℤ xO : ℤ) : ℝ)| := by
      rw [← Int.cast_abs]; exact_mod_cast h1
    have h4 : ((Algebra.norm ℤ xO : ℤ) : ℝ) = (Algebra.norm ℚ x : ℝ) := by
      rw [← this]; norm_cast
    rwa [h4] at h3
  have h5 := congrArg norm (Algebra.norm_eq_prod_embeddings ℚ ℂ x)
  rw [norm_prod] at h5
  rw [← h5]
  rw [eq_ratCast, Complex.norm_ratCast]
  exact h2

theorem latticePoints_are_roots : LatticePointsAreRoots := by
  classical
  intro p hp
  by_cases h0 : ev p = 0
  · exact Or.inl (ev_eq_zero p h0)
  · right
    obtain ⟨σ0⟩ : Nonempty (KK →ₐ[ℚ] ℂ) := ⟨IsAlgClosed.lift⟩
    have hle := fun σ => norm_le_one σ p hp
    have hprod := norm_prod_ge_one (ev p) (ev_integral p) h0
    have h1 : ‖σ0 (ev p)‖ = 1 := by
      by_contra hne
      have hlt : ‖σ0 (ev p)‖ < 1 := lt_of_le_of_ne (hle σ0) hne
      rw [← Finset.mul_prod_erase Finset.univ (fun τ : KK →ₐ[ℚ] ℂ => ‖τ (ev p)‖) (Finset.mem_univ σ0)] at hprod
      have h2 : ∏ τ ∈ Finset.univ.erase σ0, ‖τ (ev p)‖ ≤ 1 :=
        Finset.prod_le_one₀ (fun _ _ => norm_nonneg _) (fun τ _ => hle τ)
      have h3 : 0 ≤ ∏ τ ∈ Finset.univ.erase σ0, ‖τ (ev p)‖ :=
        Finset.prod_nonneg fun _ _ => norm_nonneg _
      nlinarith [norm_nonneg (σ0 (ev p))]
    have hmem : σ0 (ev p) ∈ convexHull ℝ (Set.range fun k : Fin 105 => (σ0 zt) ^ (k : ℕ)) := by
      rw [← Lw_C105]; exact ⟨_, hp, Lw_ev σ0 p⟩
    have hext : σ0 (ev p) ∈ Set.extremePoints ℝ (Metric.closedBall (0 : ℂ) 1) :=
      StrictConvexSpace.sphere_subset_extremePoints_closedBall 0 1 (by simpa using h1)
    have hsub : convexHull ℝ (Set.range fun k : Fin 105 => (σ0 zt) ^ (k : ℕ)) ⊆ Metric.closedBall 0 1 := by
      apply convexHull_min _ (convex_closedBall _ _)
      rintro _ ⟨k, rfl⟩
      rw [mem_closedBall_zero_iff, norm_wk]
    have hext2 := inter_extremePoints_subset_extremePoints_of_subset hsub ⟨hmem, hext⟩
    obtain ⟨j, hj⟩ := extremePoints_convexHull_subset hext2
    refine ⟨j, ev_inj _ _ ?_⟩
    rw [ev_root]
    apply σ0.injective
    rw [map_pow]
    exact hj.symm

end CyclotomicNormality
