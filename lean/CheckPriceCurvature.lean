import Equus.PriceCurvature
import Equus.TwoDrawUrn

/-!
# Checking the price gap against the other Equus results

Run `lake env lean CheckPriceCurvature.lean` after building the library.
-/

namespace Equus.PriceCurvature.Check
noncomputable section
open Real Equus.TwoDrawUrn

-- The second label has probability p. Use the same finite KL as in the path proof.
example (s h : ℝ) :
    price (s + h) - price s - h * deriv price s =
      3 * Gibbs.klSum ![1 - prob s, prob s] ![1 - prob (s + h), prob (s + h)] := by
  change gap s h = _
  rw [gap_eq_kl]
  simp [Gibbs.klSum, Fin.sum_univ_two, ForgettingBit.kl, add_comm]

-- If both cues leave the same record, the gap divided by three is the
-- least excess cost attainable by a controller using that record.
example {R : Type*} (a : R) (h : ℝ) :
    IsLeast (ForgettingBit.excesses a a (prob h) (1 - prob h)) (gap 0 h / 3) := by
  rw [fair_gap]
  exact ForgettingBit.forgotten_minimum a (prob_mem h)

theorem four_to_one : prob (log 2) = 4 / 5 := by
  rw [prob, two_mul, exp_add, exp_log (by norm_num)]
  norm_num

example : deriv (deriv price) (log 2) = 48 / 25 := by
  rw [(curvature _).deriv, four_to_one]
  norm_num

-- Identify the second label with red. The urn stores red in the first slot.
theorem urn_gap :
    gap 0 (log 2) / 3 =
      policyCost fair (fun _ => fair) - policyCost urn (fun _ => fair) := by
  rw [gap_eq_kl, zero_add, prob_zero, four_to_one, first_only fair_mem]
  norm_num [ForgettingBit.kl, Gibbs.klSum, Fin.sum_univ_two, fair, urn]

theorem forward : gap 0 (log 2) / 3 = log (5 / 4) := by
  rw [urn_gap, penalty]

example : round (10000 * (gap 0 (log 2) / 3)) = 2231 := by
  rw [urn_gap]
  exact penalty_rounded

-- Reverse the roles of the observations and the forecast.
example : gap (log 2) (-log 2) / 3 = 3 / 5 * log 2 - log (5 / 4) := by
  rw [← forward, gap, gap, add_neg_cancel, zero_add, (price_deriv (log 2)).deriv,
    (price_deriv 0).deriv, four_to_one, prob_zero]
  ring

end
end Equus.PriceCurvature.Check

#print axioms Equus.PriceCurvature.Check.urn_gap
