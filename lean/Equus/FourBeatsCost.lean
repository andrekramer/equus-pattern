import Equus.ForgettingBit
import Equus.CHSH

/-!
# What is the sign of the first gesture worth?

Use the direct readings after a common nod as the two target probabilities
in the one-step control problem. This choice of task is an assumption.
A controller that sees only the passive readings cannot tell the two cases
apart, even if given the entire silent continuation.
-/

namespace Equus.ForgettingBit
noncomputable section

open Real Set
open GeometricAllowance (gain original_gain)
open FourBeats (firstCue silentTrace silent_agreement common_nod)
open FourBeats.CHSH (nodReading)

/-- The two target rows are complementary. Their red probabilities multiply to 1/8. -/
theorem nod_targets :
    nodReading 1 ∈ Ioo (0 : ℝ) 1 ∧ nodReading (-1) = 1 - nodReading 1 ∧
    nodReading 1 * (1 - nodReading 1) = 1 / 8 := by
  have high : nodReading 1 = (2 + 1 * √2) / 4 := (common_nod 1 (by norm_num)).2
  have low : nodReading (-1) = (2 + (-1) * √2) / 4 := (common_nod (-1) (by norm_num)).2
  rw [high, low]
  refine ⟨⟨by linarith [one_lt_sqrt_two], by linarith [sqrt_two_lt_three_halves]⟩,
    by ring, ?_⟩
  nlinarith [sq_sqrt (show (0 : ℝ) ≤ 2 by norm_num)]

theorem nod_price : -log (2 * gain 0 (nodReading 1)) = log 2 / 2 := by
  rw [original_gain, nod_targets.2.2, log_mul two_ne_zero (by positivity),
    log_sqrt (by norm_num), show (1 : ℝ) / 8 = (2 ^ 3 : ℝ)⁻¹ by norm_num,
    log_inv, log_pow]
  norm_num
  ring

/-- A Boolean record achieves zero excess. The minimum excess for a controller
that sees only the silent trace is (log 2) / 2 nats. -/
theorem nod_wink :
    IsLeast (excesses true false (nodReading 1) (nodReading (-1))) 0 ∧
    IsLeast (excesses (silentTrace 1 (firstCue 1)) (silentTrace 1 (firstCue (-1)))
      (nodReading 1) (nodReading (-1))) (log 2 / 2) := by
  rw [nod_targets.2.1, silent_agreement, ← nod_price]
  exact ⟨retained_minimum (by decide) nod_targets.1, forgotten_minimum _ nod_targets.1⟩

end
end Equus.ForgettingBit

#print axioms Equus.ForgettingBit.nod_targets
#print axioms Equus.ForgettingBit.nod_price
#print axioms Equus.ForgettingBit.nod_wink
