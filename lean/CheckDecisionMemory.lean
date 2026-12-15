import Equus

/-!
# Small checks of the decision and response results

Run with lake env lean CheckDecisionMemory.lean after lake build.
All numerical checks use exact real arithmetic.
-/

open DecisionMemory

-- Same two beliefs, different entry thresholds.
example : loss (1/5 - 7/20) (1/2 - 7/20) = 3/20 := by
  norm_num [loss, abs_of_nonpos, abs_of_nonneg]

example : loss (1/5 - 13/20) (1/2 - 13/20) = 0 := by
  norm_num [loss, abs_of_nonpos, abs_of_nonneg]

-- One scalar record, two exclusive inputs, different signs.
example : ¬ BadPair (neuron 0 1 (-1)) (3/10) := by
  rw [neuron_iff (by norm_num)]
  norm_num

-- The learner with the larger possible movement should skip the update.
example : labelArea 0 39 < labelArea 0 21 ∧
    Equus.TwoQuestions.gain (1/(3+21)) (7/16) < 0 ∧
    0 < Equus.TwoQuestions.gain (1/(3+39)) (7/16) :=
  larger_area_can_hurt _ (.inl rfl)

#print axioms TriangleValue.turn
#print axioms TriangleValue.triangle_area
#print axioms TriangleValue.r_weight
#print axioms OppositeCodes.opposite
#print axioms OppositeCodes.no_third
#print axioms OppositeCodes.exclusive
#print axioms Equus.TwoQuestions.four_coordinates
#print axioms Equus.TwoQuestions.two_coordinates
#print axioms Equus.TwoQuestions.opposite_choices
#print axioms DecisionMemory.rank_cost
#print axioms DecisionMemory.supplement_cost
#print axioms DecisionMemory.observation_cost
#print axioms DecisionMemory.lossless_opposition
#print axioms DecisionMemory.two_listeners
#print axioms DecisionMemory.two_listener_ceiling
#print axioms DecisionMemory.constant_exact
#print axioms DecisionMemory.one_listener
#print axioms DecisionMemory.clip_sharp
#print axioms DecisionMemory.signed_exact
#print axioms DecisionMemory.neuron_iff
#print axioms DecisionMemory.response_dimensions
#print axioms DecisionMemory.label_area
#print axioms DecisionMemory.assessed_gain
#print axioms DecisionMemory.larger_area_can_hurt
