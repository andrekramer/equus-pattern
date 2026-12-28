import Equus.FinitePaths
import Mathlib.Data.Matrix.Mul

/-!
# Backward propagation and the Doob transform

The time index counts down. Z P c n x is the expected terminal weight
when starting at x with n moves left. The Doob row with index m uses the
values for m and m+1 moves left. This construction only needs stochastic
rows. Strict positivity will be used for finite real KL sums.
-/

namespace Equus.FiniteHorizon
noncomputable section
open Real Equus.Gibbs
open scoped Matrix

variable {S : Type*} {P : Matrix S S ℝ}

/-- The passive transition matrix is used at every time. -/
def passive (P : Matrix S S ℝ) : Policy S := fun _ x y => P x y

theorem passive_positive (hp : ∀ x y, 0 < P x y) (n : ℕ) : Positive n (passive P) :=
  fun _ _ => hp

variable [Fintype S]

def Stochastic (P : Matrix S S ℝ) : Prop := ∀ x, P x ∈ stdSimplex ℝ S

theorem passive_valid (hp : Stochastic P) (n : ℕ) : Valid n (passive P) :=
  fun _ _ => hp

variable [DecidableEq S]

/-- Matrix propagation equals a sum over paths, for any terminal function.
This algebraic identity does not need stochasticity. -/
theorem matrix_paths (P : Matrix S S ℝ) (f : S → ℝ) (n : ℕ) (x : S) :
    ((P ^ n) *ᵥ f) x = ∑ w : Path S n, law n (passive P) x w * f (endpoint x w) := by
  induction n generalizing x with
  | zero => simp
  | succ n ih =>
    rw [pow_succ', ← Matrix.mulVec_mulVec, sum_paths]
    simp only [law_prepend, endpoint_prepend, mul_assoc, ← Finset.mul_sum, ← ih]
    rfl

/-- The partition function obtained by backward propagation. -/
def Z (P : Matrix S S ℝ) (c : S → ℝ) (n : ℕ) (x : S) : ℝ :=
  ((P ^ n) *ᵥ (fun y => exp (-c y))) x

theorem Z_eq_partition (P : Matrix S S ℝ) (c : S → ℝ) (n : ℕ) (x : S) :
    Z P c n x = partition (law n (passive P) x) (fun w => c (endpoint x w)) :=
  matrix_paths P (fun y => exp (-c y)) n x

theorem Z_pos (hp : Stochastic P) (c : S → ℝ) (n : ℕ) (x : S) : 0 < Z P c n x := by
  rw [Z_eq_partition]
  exact partition_pos (law_mem (passive_valid hp n) x) _

theorem Z_succ (P : Matrix S S ℝ) (c : S → ℝ) (n : ℕ) (x : S) :
    Z P c (n+1) x = ∑ y, P x y * Z P c n y := by
  rw [Z, pow_succ', ← Matrix.mulVec_mulVec]
  rfl

/-- A Markov policy using the state and the number of moves remaining. -/
def doob (P : Matrix S S ℝ) (c : S → ℝ) : Policy S :=
  fun m x y => P x y * Z P c m y / Z P c (m+1) x

theorem doob_valid (hp : Stochastic P) (c : S → ℝ) (n : ℕ) : Valid n (doob P c) := by
  intro m _ x
  have den := Z_pos hp c (m+1) x
  refine ⟨fun y => div_nonneg (mul_nonneg ((hp x).1 y) (Z_pos hp c m y).le) den.le, ?_⟩
  unfold doob
  rw [← Finset.sum_div, ← Z_succ]
  exact div_self den.ne'

theorem doob_positive (hp : Stochastic P) (pos : ∀ x y, 0 < P x y)
    (c : S → ℝ) (n : ℕ) : Positive n (doob P c) :=
  fun m _ x y => div_pos (mul_pos (pos x y) (Z_pos hp c m y)) (Z_pos hp c (m+1) x)

/-- The intermediate factors Z cancel along each path. -/
theorem doob_weight (hp : Stochastic P) (c : S → ℝ) (n : ℕ) (x : S) (w : Path S n) :
    law n (doob P c) x w =
      law n (passive P) x w * exp (-c (endpoint x w)) / Z P c n x := by
  induction n generalizing x with
  | zero => simp [Z, exp_ne_zero]
  | succ n ih =>
    obtain ⟨⟨y, v⟩, hw⟩ := (Fin.consEquiv (fun _ : Fin (n+1) => S)).surjective w
    change prepend y v = w at hw
    subst w
    rw [law_prepend, law_prepend, endpoint_prepend, ih y v]
    have middle := (Z_pos hp c n y).ne'
    have start := (Z_pos hp c (n+1) x).ne'
    unfold doob passive
    field_simp

/-- The Markov construction generates the Gibbs tilt of the full path law. -/
theorem doob_law (hp : Stochastic P) (c : S → ℝ) (n : ℕ) (x : S) :
    law n (doob P c) x =
      tilt (law n (passive P) x) (fun w => c (endpoint x w)) := by
  funext w
  rw [doob_weight hp, Z_eq_partition, tilt]

/-- For a positive likelihood, the normaliser is the evidence. -/
theorem evidence (P : Matrix S S ℝ) {L : S → ℝ} (hL : ∀ y, 0 < L y) (n : ℕ) (x : S) :
    Z P (fun y => -log (L y)) n x = ((P ^ n) *ᵥ L) x := by
  have undo : (fun y => exp (- -log (L y))) = L := by
    funext y
    rw [neg_neg, exp_log (hL y)]
  rw [Z, undo]

/-- Conditioning on the terminal observation gives a posterior on whole paths. -/
theorem posterior (hp : Stochastic P) {L : S → ℝ} (hL : ∀ y, 0 < L y)
    (n : ℕ) (x : S) (w : Path S n) :
    law n (doob P (fun y => -log (L y))) x w =
      law n (passive P) x w * L (endpoint x w) / ((P ^ n) *ᵥ L) x := by
  rw [doob_weight hp, evidence P hL, neg_neg, exp_log (hL _)]

end
end Equus.FiniteHorizon

#print axioms Equus.FiniteHorizon.matrix_paths
#print axioms Equus.FiniteHorizon.doob_valid
#print axioms Equus.FiniteHorizon.doob_law
#print axioms Equus.FiniteHorizon.posterior
