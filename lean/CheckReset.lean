import Equus.NoDriftIffZeroKL

/-!
# Can a zero-cost hand still remember?

Run `lake env lean CheckReset.lean` after `lake build Equus.NoDriftIffZeroKL`.
-/

namespace Equus.Chevron.ResetCheck
noncomputable section
open Support

/-- Empty is identifiable despite displaying half before the trials. -/
theorem empty_trials :
    empty.prob = 1/2 ∧ (empty.count true).prob = 1 ∧ (empty.count false).prob = 0 := by
  refine ⟨prob_empty, ?_⟩
  norm_num [prob_count, bit, total, empty]

/-- A single red trial can miss a difference. Blue reveals it. -/
theorem one_trial_misses :
    let x : Support := ⟨0, 1, le_rfl, by norm_num⟩
    let y : Support := ⟨1, 2, by norm_num, by norm_num⟩
    (x.count true).prob = 1/2 ∧ (y.count true).prob = 1/2 ∧
    (x.count false).prob = 0 ∧ (y.count false).prob = 1/4 := by
  norm_num [prob_count, total, bit]

/-- An old red hand of total two and an old blue hand of total two hundred.
Reopening removes the original lean. Both issue the optimal row today. -/
theorem zero_today_different_tomorrow :
    let x : Support := ⟨2, 0, by norm_num, le_rfl⟩
    let y : Support := ⟨0, 200, le_rfl, by norm_num⟩
    x.reopen.quietExcess 1 = 0 ∧ y.reopen.quietExcess 1 = 0 ∧
    (x.reopen.count true).prob = 2/3 ∧ (y.reopen.count true).prob = 101/201 ∧
    (x.reopen.count true).prob ≠ (y.reopen.count true).prob := by
  intro x y
  refine ⟨zero_excess_not_reset.1 x 1, zero_excess_not_reset.1 y 1, ?_⟩
  norm_num [prob_count, bit, reopen, total, x, y]

/-- Both interventions forget the past. They respond differently to new input. -/
theorem clear_and_reseed :
    let seed : Support := ⟨1, 1, by norm_num, by norm_num⟩
    PassesCounts (fun _ => empty) ∧ PassesCounts (fun _ => seed) ∧
    (empty.count true).prob = 1 ∧ (seed.count true).prob = 2/3 := by
  intro seed
  refine ⟨passesCounts_iff.mpr ⟨empty, fun _ => rfl⟩, passesCounts_iff.mpr ⟨seed, fun _ => rfl⟩,
    empty_trials.2.1, ?_⟩
  norm_num [prob_count, bit, total, seed]

/-- Clearing the hand alone leaves a separate stored bit. Both copies show
half until the same next step reads that bit and counts its colour. -/
theorem retained_bit :
    let clearHand := fun s : Support × Bool => (empty, s.2)
    let next := fun s : Support × Bool => (s.1.count s.2).prob
    let a := clearHand (empty, true)
    let b := clearHand (empty, false)
    a.1 = b.1 ∧ a.1.prob = b.1.prob ∧ next a = 1 ∧ next b = 0 :=
  ⟨rfl, rfl, empty_trials.2⟩

open FiniteHorizon

/-- In a one-step problem starting at state zero, replace the other row
by a deterministic one. No cost is incurred at the initial state. -/
theorem unused_row {R : Policy (Fin 2)} (hr : Valid 1 R) (pos : Positive 1 R) :
    let K : Policy (Fin 2) := fun m i => if i = 0 then R m i else ![0, 1]
    K 0 1 ≠ R 0 1 ∧ stepKL K R 0 (0 : Fin 1) = 0 := by
  intro K
  have hk : Valid 1 K := by
    intro m hm i
    unfold K
    split_ifs
    · exact hr m hm i
    · norm_num [stdSimplex, Fin.sum_univ_two, Fin.forall_fin_two]
  constructor
  · intro he
    have hn := (pos 0 (by decide) 1 0).ne'
    exact hn (by rw [← he]; simp [K])
  · apply (stepKL_spec hk hr pos 0 0).2.mpr
    rintro i ⟨w, _, rfl⟩
    simp [K]

end
end Equus.Chevron.ResetCheck

#print axioms Equus.Chevron.ResetCheck.empty_trials
#print axioms Equus.Chevron.ResetCheck.one_trial_misses
#print axioms Equus.Chevron.ResetCheck.zero_today_different_tomorrow
#print axioms Equus.Chevron.ResetCheck.clear_and_reseed
#print axioms Equus.Chevron.ResetCheck.retained_bit
#print axioms Equus.Chevron.ResetCheck.unused_row
