import Equus.GatePrice
import Mathlib.Tactic.NormNum

/-!
# Exact checks for the price of a report

Run `lake env lean CheckGatePrice.lean` after building Equus.GatePrice.
-/

namespace Equus.GatePrice.Check
noncomputable section
open Equus.FiniteHorizon

-- Pass has weight 3/4. The two constant actions tie at 7/4.
-- Choosing separately costs 1, so even a random common action loses 3/4.
example : price ![3/4, 1/4] ![1, 4] ![2, 1] = 3/4 := by
  norm_num [price, avg, Fin.sum_univ_two, min_def]

-- A tie and an impossible report cannot make erasure costly.
example : price ![1/2, 1/2, 0] ![1, 2, 9] ![1, 3, 0] = 0 := by
  apply (price_nonneg_and_free_iff (by intro i; fin_cases i <;> norm_num) _ _).2.mpr
  left
  intro i
  fin_cases i <;> norm_num

-- Reopening is strictly cheaper after both reports.
example : price ![3/4, 1/4] ![2, 4] ![1, 3] = 0 := by
  norm_num [price, avg, Fin.sum_univ_two, min_def]

-- The first issued row can be deterministic and the next one fair.
-- This checks the countdown convention and the direction of KL.
example (q : ℝ) (hq : q ∈ Set.Ioo (0 : ℝ) 1) (x : Fin 2) :
    let k : ℕ → ℝ := fun m => if m = 0 then 1/2 else 1
    Gibbs.klSum (law 2 (script k) x) (law 2 (passive (target q)) x) =
      ForgettingBit.kl 1 q + ForgettingBit.kl (1/2) q := by
  intro k
  have hk : ∀ m < 2, k m ∈ Set.Icc (0 : ℝ) 1 := by
    intro m _
    unfold k
    split <;> norm_num
  rw [(replay_charge hq hk x).2, Fin.sum_univ_two]
  rfl

end
end Equus.GatePrice.Check
