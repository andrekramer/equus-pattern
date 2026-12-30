import Equus.ExtendedGeometry
import Equus.FourEquations
import Mathlib.Data.Fin.VecNotation
import Mathlib.Tactic.FinCases

/-!
# Optimal control as a sequence of binary boosts

State 0 is red and state 1 is blue. With m steps left after this one, the two
positive backward weights act as likelihoods on the current passive row.
The evidence depends on the task and the horizon. It is supplied here.
-/

namespace Equus.Support.Control
noncomputable section
open Real FiniteHorizon

variable {P : Matrix (Fin 2) (Fin 2) ℝ} (hp : Stochastic P)

def row (s : Fin 2) : Support :=
  ⟨P s 0, P s 1, (hp s).1 0, (hp s).1 1⟩

theorem row_total (s : Fin 2) : (row hp s).total = 1 := by
  simpa [row, total, Fin.sum_univ_two] using (hp s).2

/-- Boost the row available at the current state, then read its probability. -/
def policy (c : Fin 2 → ℝ) : Policy (Fin 2) := fun m s =>
  let ℓ := log (Z P c m 0 / Z P c m 1)
  let p := ((row hp s).boost ℓ).prob
  ![p, 1 - p]

/-- The equality is pointwise, even for passive rows with a zero entry. -/
theorem policy_eq_doob (c : Fin 2 → ℝ) : policy hp c = doob P c := by
  funext m s
  have hs : 0 < (row hp s).total := by rw [row_total]; norm_num
  have red : (row hp s).prob = P s 0 := by
    rw [prob_of_pos _ hs, row_total, div_one]
    rfl
  have blue : 1 - (row hp s).prob = P s 1 := by
    have h := ((row hp s).recover).2
    rwa [row_total, one_mul] at h
  have den : Z P c (m+1) s = P s 0 * Z P c m 0 + P s 1 * Z P c m 1 := by
    rw [Z_succ, Fin.sum_univ_two]
  have step := (row hp s).posterior hs (Z_pos hp c m 0) (Z_pos hp c m 1)
  rw [blue, red, ← den] at step
  funext y
  fin_cases y
  · exact step
  · change 1 - ((row hp s).boost _).prob = P s 1 * Z P c m 1 / Z P c (m+1) s
    rw [step, sub_eq_iff_eq_add, add_comm, ← add_div, ← den, div_self (Z_pos hp c (m+1) s).ne']

/-- Under the positivity assumption of Four Equations, the boost policy
attains the minimum at every finite horizon, including zero. -/
theorem policy_optimal (pos : ∀ i j, 0 < P i j) (c : Fin 2 → ℝ) (n : ℕ) (s : Fin 2) :
    Valid n (policy hp c) ∧
    controlCost P c n s (policy hp c) = value P c n s ∧
    IsLeast (controlCost P c n s '' {K | Valid n K}) (controlCost P c n s (policy hp c)) := by
  rw [policy_eq_doob, doob_attains hp pos]
  exact ⟨doob_valid hp c n, rfl, (four_way hp pos c n s).2.2⟩

end
end Equus.Support.Control

#print axioms Equus.Support.Control.policy_eq_doob
#print axioms Equus.Support.Control.policy_optimal
