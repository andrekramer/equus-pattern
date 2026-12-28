import Equus.Gibbs
import Equus.ForgettingBit
import Mathlib.Data.Fin.VecNotation
import Mathlib.Algebra.BigOperators.Fin
import Mathlib.Tactic.FinCases
import Mathlib.Tactic.NormNum

/-!
# Checks of the one-step Gibbs identity

Use the flash likelihoods from the urn, adding an impossible third colour.
Run with `lake env lean CheckGibbs.lean` after building Equus.Gibbs and
Equus.ForgettingBit. All calculations are exact.
-/

namespace Equus.Gibbs.Check
noncomputable section
open Real

def p : Fin 3 → ℝ := ![4/5, 1/5, 0]
def L : Fin 3 → ℝ := ![1/5, 4/5, 1]

lemma passive : p ∈ stdSimplex ℝ (Fin 3) := by
  constructor
  · intro i
    fin_cases i <;> norm_num [p]
  · rw [Fin.sum_univ_three]
    change (4 : ℝ)/5 + 1/5 + 0 = 1
    norm_num

-- The third colour stays impossible. Only the fair split of the first
-- two colours attains the minimum, minus the log probability of a flash.
example (q : Fin 3 → ℝ) (hq : q ∈ stdSimplex ℝ (Fin 3)) :
    objective p (fun i => -log (L i)) q = ↑(-log (8/25)) ↔ q = ![1/2,1/2,0] := by
  have hL : ∀ i, 0 < L i := by intro i; fin_cases i <;> norm_num [L]
  have hz : ∑ i, p i * L i = 8/25 := by
    rw [Fin.sum_univ_three]
    change (4 : ℝ)/5 * (1/5) + 1/5 * (4/5) + 0 * 1 = 8/25
    norm_num
  have post : (fun i => p i * L i / (8/25)) = ![1/2,1/2,0] := by
    funext i
    fin_cases i <;> norm_num [p, L]
  have eq := (bayes passive hL).2 q hq
  rw [hz, post] at eq
  exact eq

-- Assigning mass to the impossible colour costs infinity for every real cost vector.
example (c : Fin 3 → ℝ) : objective p c ![0,0,1] = ⊤ := by
  have bad : ¬ Supported ![0,0,1] p := by
    intro h
    exact one_ne_zero (h 2 rfl)
  rw [objective, kl_eq_top_iff.mpr bad, WithTop.add_top]

-- The controller can put all its mass on an available colour at finite cost.
example : kl ![1,0,0] p = ↑(log (5/4)) := by
  have supports : Supported ![1,0,0] p := by
    intro i
    fin_cases i <;> norm_num [p]
  rw [kl_eq_of_supported supports]
  rw [klSum, Fin.sum_univ_three]
  change (↑(1 * log (1 / (4/5)) + 0 * log (0 / (1/5)) + 0 * log (0/0)) : WithTop ℝ) =
    ↑(log (5/4))
  norm_num

-- Recover the binary expression used in the proof of the cost of forgetting one bit.
example (k r : ℝ) (hr : r ∈ Set.Ioo (0 : ℝ) 1) :
    kl ![k,1-k] ![r,1-r] = ↑(Equus.ForgettingBit.kl k r) := by
  have pos : ∀ i, 0 < (![r,1-r] : Fin 2 → ℝ) i := by
    intro i
    fin_cases i
    · exact hr.1
    · exact sub_pos.mpr hr.2
  rw [kl_eq_of_supported (supported_of_pos pos)]
  simp [klSum, Fin.sum_univ_two, Equus.ForgettingBit.kl]

end
end Equus.Gibbs.Check
