import Equus.ExtendedGeometry
import Mathlib.Analysis.Normed.Algebra.MatrixExponential
import Mathlib.Analysis.SpecialFunctions.Exponential
import Mathlib.LinearAlgebra.Matrix.Notation

/-!
# The support plane in a real matrix model of Cl(1,1)

The generator B is diagonal in these coordinates. The boost is a matrix
exponential acting by left multiplication, with half the log likelihood
ratio in the exponent. The two null directions carry the two supports.
-/

namespace Equus.Support.Plane
noncomputable section
open Real

abbrev Mat := Matrix (Fin 2) (Fin 2) ℝ

def γ₀ : Mat := !![0, 1; 1, 0]
def γ₁ : Mat := !![0, 1; -1, 0]
def B : Mat := γ₁ * γ₀

theorem clifford : γ₀ ^ 2 = 1 ∧ γ₁ ^ 2 = -1 ∧ γ₀ * γ₁ = -(γ₁ * γ₀) ∧ B ^ 2 = 1 := by
  refine ⟨?_, ?_, ?_, ?_⟩ <;> ext i j <;> fin_cases i <;> fin_cases j <;>
    norm_num [γ₀, γ₁, B, sq, Matrix.mul_apply, Fin.sum_univ_two, Matrix.one_apply]

def vector (x : Support) : Mat := x.total • γ₀ + x.balance • γ₁

theorem entries (x : Support) :
    vector x = !![0, 2 * x.red; 2 * x.blue, 0] := by
  ext i j
  fin_cases i <;> fin_cases j <;> simp [vector, γ₀, γ₁, total, balance] <;> ring

theorem injective : Function.Injective vector := by
  intro x y h
  rw [entries, entries] at h
  have h₁ := congrArg (fun m : Mat => m 0 1) h
  have h₂ := congrArg (fun m : Mat => m 1 0) h
  simp at h₁ h₂
  exact Support.ext h₁ h₂

theorem vector_sq (x : Support) : vector x ^ 2 = x.mu ^ 2 • (1 : Mat) := by
  rw [entries, mu_sq, interval_eq]
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [sq, Matrix.mul_apply, Fin.sum_univ_two] <;> ring

theorem null_directions :
    (γ₀ + γ₁) ^ 2 = 0 ∧ (γ₀ - γ₁) ^ 2 = 0 ∧
    B * (γ₀ + γ₁) = γ₀ + γ₁ ∧ B * (γ₀ - γ₁) = -(γ₀ - γ₁) := by
  refine ⟨?_, ?_, ?_, ?_⟩ <;> ext i j <;> fin_cases i <;> fin_cases j <;>
    norm_num [γ₀, γ₁, B, sq, Matrix.mul_apply, Fin.sum_univ_two]

theorem vector_count (x : Support) (b : Bool) :
    vector (x.count b) = vector x + (if b then γ₀ + γ₁ else γ₀ - γ₁) := by
  rw [vector, total_count, balance_count, vector, add_smul, add_smul, one_smul, add_add_add_comm]
  cases b <;> norm_num [bit, sub_eq_add_neg]

theorem vector_scale (x : Support) {r : ℝ} (hr : 0 < r) :
    vector (x.scale hr) = r • vector x := by
  rw [vector, total_scale, balance_scale, vector, smul_add, mul_smul, mul_smul]

private theorem diagonal_exp (h : ℝ) :
    NormedSpace.exp (h • B) = Matrix.diagonal ![exp h, exp (-h)] := by
  have hd : h • B = Matrix.diagonal ![h, -h] := by
    ext i j
    fin_cases i <;> fin_cases j <;>
      simp [B, γ₀, γ₁]
  rw [hd, Matrix.exp_diagonal]
  congr 1
  funext i
  rw [Pi.coe_exp, ← Real.exp_eq_exp_ℝ]
  fin_cases i <;> rfl

theorem exponential (h : ℝ) :
    NormedSpace.exp (h • B) = cosh h • (1 : Mat) + sinh h • B := by
  rw [diagonal_exp]
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [B, γ₀, γ₁, cosh_eq, sinh_eq] <;> ring

/-- The matrix and count updates agree on the entire record, including scale. -/
theorem vector_boost (x : Support) (ℓ : ℝ) :
    vector (x.boost ℓ) = NormedSpace.exp ((ℓ/2) • B) * vector x := by
  rw [diagonal_exp, entries, entries]
  ext i j
  fin_cases i <;> fin_cases j <;> simp [boost, Matrix.diagonal_mul] <;> ring

end
end Equus.Support.Plane

#print axioms Equus.Support.Plane.clifford
#print axioms Equus.Support.Plane.injective
#print axioms Equus.Support.Plane.vector_sq
#print axioms Equus.Support.Plane.null_directions
#print axioms Equus.Support.Plane.vector_count
#print axioms Equus.Support.Plane.vector_scale
#print axioms Equus.Support.Plane.exponential
#print axioms Equus.Support.Plane.vector_boost
