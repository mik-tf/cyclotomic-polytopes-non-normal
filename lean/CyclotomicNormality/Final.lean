import CyclotomicNormality.Main
import CyclotomicNormality.Kron

open scoped Pointwise
namespace CyclotomicNormality

/-- C_105 is not normal: unconditional (the lattice-point description is proved in `Kron.lean`). -/
theorem C105_not_normal_unconditional :
    ∃ α : Fin 48 → ℤ, cast48 α ∈ (13 : ℝ) • C105 ∧
      ¬ ∃ p : Fin 13 → Fin 48 → ℤ, (∀ j, cast48 (p j) ∈ C105) ∧ ∑ j, p j = α :=
  C105_not_normal latticePoints_are_roots

end CyclotomicNormality
