import Equus.InteriorClosure

/-!
# Exact order and support checks

Run `lake env lean CheckChevronTaxonomy.lean` after `lake build Equus.InteriorClosure`.
-/

namespace Equus.Chevron.TaxonomyCheck
noncomputable section
open Real Set Support

def balanced : Support := ⟨1, 1, zero_le_one, zero_le_one⟩

/-- A fourfold odds boost and reopening give the same total here, but
the final vote depends on the order. -/
theorem boost_or_reopen :
    let a := balanced.reopen.boost (log 4)
    let b := (balanced.boost (log 4)).reopen
    a.total = 5/2 ∧ b.total = 5/2 ∧ a.prob = 4/5 ∧ b.prob = 1/2 := by
  have h : exp (log 4 / 2) = 2 := by
    rw [show (4 : ℝ) = 2 ^ 2 by norm_num, log_pow]
    norm_num [exp_log]
  norm_num [reopen, boost, exp_neg, h, total, balanced, prob]

/-- Force red and mask blue both display certainty. A blue count probes
how much support was transferred or discarded. -/
theorem force_or_mask :
    let force := balanced.project (p := 1) ⟨zero_le_one, le_rfl⟩
    let mask := balanced.assent (a := 1) (b := 0) zero_le_one le_rfl
    force.prob = 1 ∧ mask.prob = 1 ∧ force.total = 2 ∧ mask.total = 1 ∧
    (force.count false).prob = 2/3 ∧ (mask.count false).prob = 1/2 := by
  norm_num [project, mix, assent, balanced, total, prob, count, bit]

/-- A count and a half-discount do not commute. -/
theorem count_or_discount :
    let half := fun y : Support => y.scale (r := 1/2) (by norm_num)
    ((half balanced).count true).prob = 3/4 ∧ (half (balanced.count true)).prob = 2/3 := by
  norm_num [balanced, scale, count, bit, prob, total]

/-- The mask is irreversible under positive multipliers. Softening
halfway towards a balanced hand makes both weights positive again. -/
theorem after_mask (steps : List BoostScale) :
    let mask := balanced.assent (a := 1) (b := 0) zero_le_one le_rfl
    (mask.run steps).blue = 0 ∧ ¬(mask.run steps).Interior ∧
      (mask.soften half_mem).Interior ∧ (mask.soften half_mem).prob = 3/4 := by
  intro mask
  have h : ¬0 < (mask.run steps).blue := by
    rw [(mask.run_support steps).2]
    norm_num [mask, assent]
  refine ⟨le_antisymm (le_of_not_gt h) (mask.run steps).blue_nonneg, fun hi => h hi.2, ?_⟩
  norm_num [Interior, soften, mix, mask, assent, balanced, total, prob]

/-- Opposite log ratios cancel. The two half-discounts still leave a
quarter of the old total. Undoing the full sequence recovers both weights. -/
theorem opposite_boosts (x : Support) (ℓ : ℝ) :
    let steps : List BoostScale := [(ℓ, ⟨1/2, by norm_num⟩), (-ℓ, ⟨1/2, by norm_num⟩)]
    (x.run steps).prob = x.prob ∧ (x.run steps).total = x.total / 4 ∧
      (x.run steps).undo steps = x := by
  intro steps
  refine ⟨?_, ?_, x.undo_run steps⟩
  · rw [run_eq, prob_scale]
    simp [steps, boost_zero]
  · rw [run_eq, total_scale]
    simp [steps, boost_zero]
    ring

/-- Empty stays empty, even though its conventional readout is half. -/
theorem empty_stays_empty (steps : List BoostScale) :
    empty.run steps = empty ∧ (empty.run steps).prob = 1/2 ∧ ¬(empty.run steps).Interior := by
  have e : empty.run steps = empty := by
    rw [run_eq]
    ext <;> simp [scale, boost, empty]
  rw [e, prob_empty]
  simp [Interior, empty]

end
end Equus.Chevron.TaxonomyCheck

#print axioms Equus.Chevron.TaxonomyCheck.boost_or_reopen
#print axioms Equus.Chevron.TaxonomyCheck.force_or_mask
#print axioms Equus.Chevron.TaxonomyCheck.count_or_discount
#print axioms Equus.Chevron.TaxonomyCheck.after_mask
#print axioms Equus.Chevron.TaxonomyCheck.opposite_boosts
#print axioms Equus.Chevron.TaxonomyCheck.empty_stays_empty
