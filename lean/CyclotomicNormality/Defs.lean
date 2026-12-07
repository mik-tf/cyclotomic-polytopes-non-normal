import CyclotomicNormality.Data

/-! Definitions: the cyclotomic polytope C_105 in Z^48 (power basis of Z[x]/Phi_105).
`root k` is x^k mod Phi_105, as a coefficient vector. -/
namespace CyclotomicNormality

def phi (i : ℕ) : ℤ := phiCoef.getD i 0
/-- coordinate `i` of x^k mod Phi_105 (`k < 105`, `i < 48`). -/
def rootN (k i : ℕ) : ℤ := (rootTab.getD k []).getD i 0
def root (k : Fin 105) (i : Fin 48) : ℤ := rootN k i

/-- twice the dual functional y -/
def Y (i : Fin 48) : ℤ := yL.getD i 0
def alpha (i : Fin 48) : ℤ := alphaL.getD i 0
def tight (t : Fin 49) : Fin 105 := ⟨tightL.getD t 0 % 105, Nat.mod_lt _ (by norm_num)⟩
def rel (t : Fin 49) : ℤ := relL.getD t 0
def dd (t : Fin 49) : ℤ := dL.getD t 0
def js : Fin 49 := ⟨jStar % 49, Nat.mod_lt _ (by norm_num)⟩
def P (t : Fin 49) (i : Fin 48) : ℤ := (pTab.getD t []).getD i 0
/-- the 48 x 49 matrix whose columns are the tight roots -/
def A (i : Fin 48) (t : Fin 49) : ℤ := root (tight t) i
def s1 : Fin 49 := ⟨t1 % 49, Nat.mod_lt _ (by norm_num)⟩
def s2 : Fin 49 := ⟨t2 % 49, Nat.mod_lt _ (by norm_num)⟩
def s3 : Fin 49 := ⟨t3 % 49, Nat.mod_lt _ (by norm_num)⟩

def dotY (v : Fin 48 → ℤ) : ℤ := ∑ i, Y i * v i

/-- The polytope C_105: convex hull of the 105 roots of unity, inside R^48 = Z[zeta_105] ⊗ R. -/
def rootR (k : Fin 105) : Fin 48 → ℝ := fun i => (root k i : ℝ)
def C105 : Set (Fin 48 → ℝ) := convexHull ℝ (Set.range rootR)
def cast48 (p : Fin 48 → ℤ) : Fin 48 → ℝ := fun i => (p i : ℝ)

/-- The lattice points of C_105 are 0 and the 105 roots (Beck-Hosten, Cor. 9). Proved in
Kron.lean as `latticePoints_are_roots`; the theorem `C105_not_normal` takes it as a
hypothesis, `C105_not_normal_unconditional` does not. -/
def LatticePointsAreRoots : Prop :=
  ∀ p : Fin 48 → ℤ, cast48 p ∈ C105 → p = 0 ∨ ∃ k : Fin 105, p = root k

end CyclotomicNormality
