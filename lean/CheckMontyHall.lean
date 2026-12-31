import Equus.MontyHall

/-!
# Checks for the two hosts and the forecast selection rule

The learner estimates the scores in Python. These calculations use the exact
game law and fixed complementary forecasts, independent of the learning rate.
-/

namespace Equus.MontyHall.Check
noncomputable section
open NestedRecords GatePrice

example : value erased touch (posterior true) (lose 0) (lose 1) = 1/6 :=
  first_touch_price true

example : value erased touch (posterior false) (lose 0) (lose 1) = 0 :=
  first_touch_price false

/-- Give probability p to winning with the first mark and 1-p to the other. -/
def squared (p : ℝ) (d : Door) (h : History) : ℝ :=
  let forecast := if d = h.1 then p else 1-p
  let won := 1 - lose d h
  (forecast - won)^2

/-- Score a uniformly chosen closed door, with no action selection bias. -/
def brier (knows : Bool) (p : ℝ) : ℝ :=
  avg (posterior knows) (fun h => (squared p 0 h + squared p 1 h) / 2)

theorem forecast_cost (p : ℝ) :
    brier true p = 2/9 + (p - 1/3)^2 ∧ brier false p = 1/4 + (p - 1/2)^2 := by
  constructor <;>
    norm_num (config := { decide := true }) [brier, avg, squared, lose, posterior,
      view_mass, joint, opens, Fintype.sum_prod_type, Fin.sum_univ_succ] <;> ring

/-- In these two games the gain over a fixed half splits into the square
of the decision value and a penalty for the forecast used on each group. -/
theorem gain_and_memory (knows : Bool) (p : ℝ) :
    let v := value erased touch (posterior knows) (lose 0) (lose 1)
    brier knows (1/2) - brier knows p = v^2 - (p - (1/2 - v))^2 := by
  dsimp only
  rw [first_touch_price]
  cases knows
  · rw [(forecast_cost _).2, (forecast_cost _).2]
    norm_num
  · rw [(forecast_cost _).1, (forecast_cost _).1]
    norm_num
    ring

/-- Both pairs give the higher forecast to the same action. The 0.02
hurdle keeps only the first pair even with exact forecast scores. -/
theorem same_choice_different_selection :
    (1:ℝ)/3 < 1 - 1/3 ∧ (1:ℝ)/5 < 1 - 1/5 ∧
    brier true (1/2) - brier true (1/3) = 1/36 ∧
    brier true (1/2) - brier true (1/5) = 1/100 ∧
    (1:ℝ)/100 < 1/50 ∧ (1:ℝ)/50 < 1/36 := by
  norm_num [(forecast_cost _).1]

end
end Equus.MontyHall.Check

#print axioms Equus.MontyHall.Check.forecast_cost
#print axioms Equus.MontyHall.Check.gain_and_memory
#print axioms Equus.MontyHall.Check.same_choice_different_selection
