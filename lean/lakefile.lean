import Lake
open Lake DSL

package cyclotomic_normality where
  leanOptions := #[⟨`autoImplicit, false⟩]

-- Mathlib pin v4.36.0 (fc4f59e5).
require mathlib from git "https://github.com/leanprover-community/mathlib4" @ "v4.36.0"

@[default_target] lean_lib CyclotomicNormality where
  roots := #[`CyclotomicNormality.Data, `CyclotomicNormality.Defs, `CyclotomicNormality.Facts, `CyclotomicNormality.Main, `CyclotomicNormality.Bridge, `CyclotomicNormality.Kron, `CyclotomicNormality.Final]
