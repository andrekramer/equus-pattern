import Equus.ExtendedGeometry

/-!
# Can a count reveal the old hand?

Give one red count to one copy of the record and one blue count to another.
The two red probabilities recover both original supports. Each copy
receives just one count.
-/

namespace Equus.Support
noncomputable section

variable (x y : Support)

/-- The gap is positive even for the empty record, where it is one. -/
theorem count_gap :
    (x.count true).prob - (x.count false).prob = 1 / (x.total + 1) := by
  rw [prob_count, prob_count, ← sub_div]
  simp [bit]

/-- Recover the total, red and blue supports directly from two readouts. -/
theorem recover_counts :
    let p := (x.count true).prob
    let q := (x.count false).prob
    1 / (p - q) - 1 = x.total ∧ q / (p - q) = x.red ∧ (1 - p) / (p - q) = x.blue := by
  have h : 0 < x.total + 1 := by linarith [x.total_nonneg]
  dsimp only
  rw [count_gap, prob_count, prob_count]
  simp only [bit, if_true, Bool.false_eq_true, if_false, add_zero]
  refine ⟨?_, ?_, ?_⟩ <;> field_simp <;> unfold total <;> ring

/-- Two records give the same answers on both trials iff they are equal. -/
theorem two_count_iff :
    (x.count true).prob = (y.count true).prob ∧
    (x.count false).prob = (y.count false).prob ↔ x = y := by
  constructor
  · rintro ⟨hr, hb⟩
    have hx := x.recover_counts
    dsimp only at hx
    rw [hr, hb] at hx
    exact Support.ext (hx.2.1.symm.trans y.recover_counts.2.1)
      (hx.2.2.symm.trans y.recover_counts.2.2)
  · rintro rfl
    exact ⟨rfl, rfl⟩

/-- Test an intervention on arbitrary old hands. Each colour is tried
separately and the only observation is the resulting probability. -/
def PassesCounts (f : Support → Support) : Prop :=
  ∀ x y b, ((f x).count b).prob = ((f y).count b).prob

variable {f : Support → Support}

theorem PassesCounts.same_state (h : PassesCounts f) (x y : Support) : f x = f y :=
  (two_count_iff _ _).mp ⟨h x y true, h x y false⟩

/-- A fixed reseed passes just as clearing does. These exhaust the
possibilities when this pair of supports is the entire state. -/
theorem passesCounts_iff :
    PassesCounts f ↔ ∃ seed : Support, ∀ x, f x = seed := by
  constructor
  · exact fun h => ⟨f empty, fun x => h.same_state x empty⟩
  · rintro ⟨seed, h⟩ x y b
    rw [h x, h y]

/-- Any intervention preserving the origin, in particular a linear one,
has to clear the record to pass the test. -/
theorem passesCounts_iff_clear (h0 : f empty = empty) :
    PassesCounts f ↔ ∀ x, f x = empty :=
  ⟨fun h x => (h.same_state x empty).trans h0, fun h => passesCounts_iff.mpr ⟨empty, h⟩⟩

/-- Any common finite continuation gives the same observation at any exit.
The observation can include the decision to stop. The step must use only
the supplied state and input. -/
theorem PassesCounts.same_future {I O : Type*} (h : PassesCounts f) (x y : Support)
    (step : Support → I → Support) (readout : Support → O) (inputs : List I) :
    readout (inputs.foldl step (f x)) = readout (inputs.foldl step (f y)) := by
  rw [h.same_state x y]

/-! ## Reopening a hand at half -/

/-- Forget the balance and keep the entire total. -/
def reopen : Support :=
  let h := div_nonneg x.total_nonneg (by norm_num : (0 : ℝ) ≤ 2)
  ⟨x.total / 2, x.total / 2, h, h⟩

theorem total_reopen : x.reopen.total = x.total := by
  simp [total, reopen, add_halves]

theorem prob_reopen : x.reopen.prob = 1 / 2 := by
  rcases x.total_nonneg.eq_or_lt with h | h
  · rw [prob, total_reopen, if_pos h.symm]
  rw [prob_of_pos _ (by rw [total_reopen]; exact h), total_reopen]
  change x.total / 2 / x.total = 1 / 2
  field_simp

/-- On reopened hands just the red trial can distinguish any two totals. -/
theorem reopen_red_iff :
    (x.reopen.count true).prob = (y.reopen.count true).prob ↔ x.total = y.total := by
  have hx : 0 < x.total + 1 := by linarith [x.total_nonneg]
  have hy : 0 < y.total + 1 := by linarith [y.total_nonneg]
  rw [prob_count, prob_count, total_reopen, total_reopen, div_eq_div_iff hx.ne' hy.ne']
  simp only [reopen, bit, if_true]
  constructor
  · intro e
    linarith
  · intro e
    rw [e]

theorem reopen_fails : ¬PassesCounts reopen := by
  intro h
  have e := (reopen_red_iff empty (empty.count true)).mp (h _ _ true)
  rw [total_count] at e
  linarith

/-- On nonempty hands with the same displayed probability, no finite
sequence of common boosts and positive rescalings separates the readouts.
Taking a zero boost or a unit scale includes either operation alone. -/
theorem same_prob_after_boosts (hx : 0 < x.total) (hy : 0 < y.total)
    (h : x.prob = y.prob) (steps : List (ℝ × {d : ℝ // 0 < d})) :
    let step := fun (w : Support) (s : ℝ × {d : ℝ // 0 < d}) => (w.boost s.1).scale s.2.property
    (steps.foldl step x).prob = (steps.foldl step y).prob := by
  dsimp only
  induction steps generalizing x y with
  | nil => exact h
  | cons s tail ih =>
    rw [List.foldl_cons, List.foldl_cons]
    apply ih
    · rw [total_scale]
      exact mul_pos s.2.property (x.boost_nonempty hx _)
    · rw [total_scale]
      exact mul_pos s.2.property (y.boost_nonempty hy _)
    · rw [prob_scale, prob_scale, prob_boost _ hx, prob_boost _ hy, h]

end
end Equus.Support

#print axioms Equus.Support.count_gap
#print axioms Equus.Support.recover_counts
#print axioms Equus.Support.two_count_iff
#print axioms Equus.Support.PassesCounts.same_state
#print axioms Equus.Support.passesCounts_iff
#print axioms Equus.Support.passesCounts_iff_clear
#print axioms Equus.Support.PassesCounts.same_future
#print axioms Equus.Support.total_reopen
#print axioms Equus.Support.prob_reopen
#print axioms Equus.Support.reopen_red_iff
#print axioms Equus.Support.reopen_fails
#print axioms Equus.Support.same_prob_after_boosts
