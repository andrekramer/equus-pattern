import Equus.ReversibleRRule

/-!
# Exact checks for the reversible R-rule

Run lake env lean CheckReversibleRRule.lean after building the library.
The examples use exact real equalities, including a rational counterexample.
-/

namespace Equus.RRule.Reversible.Check
noncomputable section
open Real Set

/-- The 55% sensor. All 924 balanced orders return to 80% red, for
every positive turn count. The same holds for any number of pairs. -/
theorem sensor (k : ℕ) {n : ℕ} (hn : 0 < n) {es : List ℝ}
    (order : es.Perm (List.replicate k (log (11 / 9)) ++
      List.replicate k (-log (11 / 9)))) :
    replay n (4 / 5) es = 4 / 5 := by
  apply paired (by norm_num : (4 / 5 : ℝ) ∈ Ioo 0 1) hn
    (xs := List.replicate k (log (11 / 9)))
  · intro r hr
    have h := (List.mem_replicate.mp hr).2
    rw [h, Fits, abs_of_pos (log_pos (by norm_num : (1 : ℝ) < 11 / 9))]
    linarith [log_le_sub_one_of_pos (by norm_num : (0 : ℝ) < 11 / 9),
      Nat.one_le_cast (α := ℝ) |>.mpr hn]
  · rw [List.map_replicate]
    exact order

/-- Opposite reports return the original probability even if the first
move crosses half. -/
theorem crosses_half :
    report 1 (2 / 5) 1 = 50 / 77 ∧ report 1 (report 1 (2 / 5) 1) (-1) = 2 / 5 := by
  exact ⟨by norm_num [report, turn], reverse_report (by norm_num) (by decide) (by norm_num [Fits])⟩

/-- Each signal is in range, but half a unit twice and minus one unit
once leave a small blue preference. The original log evidence sums to zero. -/
theorem mixed :
    let es : List ℝ := [1 / 2, 1 / 2, -1]
    (∀ r ∈ es, Fits 1 r) ∧ es.sum = 0 ∧ bayes (1 / 2) es.sum 1 = 1 / 2 ∧
      replay 1 (1 / 2) es = 59049 / 119074 ∧ replay 1 (1 / 2) es < 1 / 2 := by
  dsimp only
  constructor
  · intro r hr
    simp only [List.mem_cons, List.not_mem_nil, or_false] at hr
    rcases hr with rfl | rfl | rfl <;> norm_num [Fits]
  · norm_num [replay, report, turn, bayes]

/-- Changing the resolution between a report and its opposite is
another way of losing the inverse, despite zero net evidence. -/
theorem unequal_turn_counts :
    report 2 (report 1 (1 / 2) 1) (-1) > 1 / 2 := by
  norm_num [report, turn, Function.iterate_succ_apply']

end
end Equus.RRule.Reversible.Check

#print axioms Equus.RRule.Reversible.Check.sensor
#print axioms Equus.RRule.Reversible.Check.crosses_half
#print axioms Equus.RRule.Reversible.Check.mixed
#print axioms Equus.RRule.Reversible.Check.unequal_turn_counts
