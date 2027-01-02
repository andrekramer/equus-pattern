import Equus.ChevronTaxonomy

/-!
# Which edits keep both slots possible?

Interior means both weights are strictly positive. The empty hand displays
half by convention, so the probability alone cannot test this condition.
All finite products below use exact reals and fixed, known factors.
-/

namespace Equus.Support
noncomputable section
open Real Set

variable (x : Support) {a b t p : ℝ}

def Interior : Prop := 0 < x.red ∧ 0 < x.blue

theorem interior_iff_mu_pos : x.Interior ↔ 0 < x.mu := by
  have pos {r : ℝ} (h : 0 ≤ r) : 0 < r ↔ r ≠ 0 :=
    ⟨fun hr => hr.ne', fun hn => lt_of_le_of_ne h hn.symm⟩
  rw [pos (show 0 ≤ x.mu from Real.sqrt_nonneg _), Ne, mu_zero_iff, not_or, Interior,
    pos x.red_nonneg, pos x.blue_nonneg]

theorem interior_iff_prob : x.Interior ↔ 0 < x.total ∧ x.prob ∈ Ioo (0 : ℝ) 1 := by
  constructor
  · rintro ⟨hr, hb⟩
    exact ⟨add_pos hr hb, x.prob_interior hr hb⟩
  · rintro ⟨hs, hr, hb⟩
    exact ⟨(mul_pos hs hr).trans_eq x.recover.1,
      (mul_pos hs (sub_pos.mpr hb)).trans_eq x.recover.2⟩

/-- An assent cannot restore a missing slot. A hard zero removes it. -/
theorem assent_interior_iff (ha : 0 ≤ a) (hb : 0 ≤ b) :
    (x.assent ha hb).Interior ↔ x.Interior ∧ 0 < a ∧ 0 < b := by
  have pos {r s : ℝ} (hr : 0 ≤ r) : 0 < r * s ↔ 0 < r ∧ 0 < s := by
    rcases hr.eq_or_lt with h | h
    · simp [← h]
    · rw [mul_pos_iff_of_pos_left h, and_iff_right h]
  simp only [Interior, assent, pos ha, pos hb]
  tauto

theorem boost_interior_iff (ℓ : ℝ) : (x.boost ℓ).Interior ↔ x.Interior := by
  rw [boost_as_assent, assent_interior_iff]
  simp [exp_pos]

theorem scale_interior_iff (ha : 0 < a) : (x.scale ha).Interior ↔ x.Interior := by
  rw [scale_as_assent, assent_interior_iff]
  simp [ha]

/-- A count fills its own slot and leaves the opposite weight unchanged. -/
theorem count_interior_iff (k : Bool) :
    (x.count k).Interior ↔ 0 < (if k then x.blue else x.red) := by
  have hr : 0 < x.red + 1 := by linarith [x.red_nonneg]
  have hb : 0 < x.blue + 1 := by linarith [x.blue_nonneg]
  cases k <;> simp [Interior, count, bit, hr, hb]

theorem count_interior (hx : x.Interior) (k : Bool) : (x.count k).Interior := by
  exact ⟨add_pos_of_pos_of_nonneg hx.1 (by cases k <;> norm_num [bit]),
    add_pos_of_pos_of_nonneg hx.2 (by cases k <;> norm_num [bit])⟩

theorem project_interior_iff (hp : p ∈ Icc (0 : ℝ) 1) :
    (x.project hp).Interior ↔ 0 < x.total ∧ p ∈ Ioo (0 : ℝ) 1 := by
  rw [interior_iff_prob, total_project]
  exact and_congr_right fun hs => by rw [prob_project _ hs]

theorem reopen_interior_iff : x.reopen.Interior ↔ 0 < x.total := by
  rw [interior_iff_prob, total_reopen, prob_reopen]
  norm_num [mem_Ioo]

/-- On an interior hand the only way a mix can reach a boundary is a
complete move to one of the two endpoints. -/
theorem mix_interior_iff (hx : x.Interior) (ht : t ∈ Icc (0 : ℝ) 1)
    (hp : p ∈ Icc (0 : ℝ) 1) :
    (x.mix ht hp).Interior ↔ t < 1 ∨ p ∈ Ioo (0 : ℝ) 1 := by
  rcases ht.2.eq_or_lt with h | h
  · subst t
    have hs := (x.interior_iff_prob.mp hx).1
    simpa only [lt_self_iff_false, false_or, and_iff_right hs, project] using
      x.project_interior_iff hp
  · have h₀ := sub_pos.mpr h
    refine iff_of_true ?_ (.inl h)
    exact ⟨add_pos_of_pos_of_nonneg (mul_pos h₀ hx.1)
      (mul_nonneg ht.1 (mul_nonneg hp.1 x.total_nonneg)),
      add_pos_of_pos_of_nonneg (mul_pos h₀ hx.2)
        (mul_nonneg ht.1 (mul_nonneg (sub_nonneg.mpr hp.2) x.total_nonneg))⟩

/-- A positive amount of softening even restores a missing slot, as long
as at least one slot was occupied. -/
theorem soften_interior_iff (ht : t ∈ Ioc (0 : ℝ) 1) :
    (x.soften (Ioc_subset_Icc_self ht)).Interior ↔ 0 < x.total := by
  constructor
  · intro h
    exact (interior_iff_prob _ |>.mp h).1.trans_eq (x.soften_coordinates _).1
  · intro hs
    have h₀ := sub_nonneg.mpr ht.2
    exact ⟨add_pos_of_nonneg_of_pos (mul_nonneg h₀ x.red_nonneg)
      (mul_pos ht.1 (mul_pos (by norm_num) hs)),
      add_pos_of_nonneg_of_pos (mul_nonneg h₀ x.blue_nonneg)
        (mul_pos ht.1 (mul_pos (by norm_num) hs))⟩

/-! ## Finite sequences of boosts and positive common scales -/

/-- Each pair contains a full log likelihood ratio and a strictly positive
scale, as in same_prob_after_boosts. -/
abbrev BoostScale := ℝ × {d : ℝ // 0 < d}

def run (steps : List BoostScale) : Support :=
  steps.foldl (fun y s => (y.boost s.1).scale s.2.property) x

theorem product_pos (steps : List BoostScale) : 0 < (steps.map (fun s => s.2.val)).prod := by
  apply List.prod_pos
  intro a ha
  obtain ⟨s, _, rfl⟩ := List.mem_map.mp ha
  exact s.2.property

/-- One boost by the sum and one scale by the product suffice. -/
theorem run_eq (steps : List BoostScale) :
    x.run steps = (x.boost (steps.map Prod.fst).sum).scale (product_pos steps) := by
  induction steps generalizing x with
  | nil =>
    change x = (x.boost 0).scale zero_lt_one
    rw [boost_zero, scale_one]
  | cons s rest ih =>
    change ((x.boost s.1).scale s.2.property).run rest = _
    rw [ih, scale_boost_comm, boost_add, scale_mul]
    simp only [List.map_cons, List.sum_cons, List.prod_cons]

theorem run_perm {xs ys : List BoostScale} (h : xs.Perm ys) : x.run xs = x.run ys := by
  rw [run_eq, run_eq, (h.map Prod.fst).sum_eq]
  ext <;> simp only [scale, (h.map (fun s => s.2.val)).prod_eq]

/-- Each individual slot is occupied at the end iff it was occupied at
the beginning. This includes records on the boundary. -/
theorem run_support (steps : List BoostScale) :
    (0 < (x.run steps).red ↔ 0 < x.red) ∧ (0 < (x.run steps).blue ↔ 0 < x.blue) := by
  rw [run_eq]
  simp only [scale, boost, mul_pos_iff_of_pos_left (product_pos steps),
    mul_pos_iff_of_pos_left (exp_pos _), and_self]

theorem run_interior_iff (steps : List BoostScale) :
    (x.run steps).Interior ↔ x.Interior :=
  and_congr (x.run_support steps).1 (x.run_support steps).2

/-- The inverse uses the negative sum and the reciprocal product. -/
def undo (steps : List BoostScale) : Support :=
  (x.boost (-(steps.map Prod.fst).sum)).scale (inv_pos.mpr (product_pos steps))

theorem undo_run (steps : List BoostScale) : (x.run steps).undo steps = x := by
  rw [run_eq, undo, scale_boost_comm, boost_add, add_neg_cancel, boost_zero, scale_mul]
  ext <;> simp [scale, (product_pos steps).ne']

theorem run_undo (steps : List BoostScale) : (x.undo steps).run steps = x := by
  rw [run_eq, undo, scale_boost_comm, boost_add, neg_add_cancel, boost_zero, scale_mul]
  ext <;> simp [scale, (product_pos steps).ne']

/-! ## Strict positivity gives no uniform margin -/

/-- Any other positive pair can be reached by one finite boost and scale.
Use the two coordinate ratios as the gains in the assent factorisation. -/
theorem reach_interior (hx : x.Interior) {y : Support} (hy : y.Interior) :
    ∃ (ℓ d : ℝ) (hd : 0 < d), (x.boost ℓ).scale hd = y := by
  have ha := div_pos hy.1 hx.1
  have hb := div_pos hy.2 hx.2
  refine ⟨_, _, _, (x.assent_factor ha hb).symm.trans ?_⟩
  exact Support.ext (div_mul_cancel₀ _ hx.1.ne') (div_mul_cancel₀ _ hx.2.ne')

theorem boost_to_prob (hx : x.Interior) (hp : p ∈ Ioo (0 : ℝ) 1) :
    ∃ ℓ : ℝ, (x.boost ℓ).prob = p := by
  let y : Support := ⟨p, 1 - p, hp.1.le, sub_nonneg.mpr hp.2.le⟩
  obtain ⟨ℓ, d, hd, h⟩ := x.reach_interior hx (y := y) ⟨hp.1, sub_pos.mpr hp.2⟩
  refine ⟨ℓ, ?_⟩
  rw [← prob_scale _ hd, h]
  simp [prob, total, y]

/-- The reachable probabilities are exactly the open unit interval. -/
theorem boost_prob_range (hx : x.Interior) :
    Set.range (fun ℓ : ℝ => (x.boost ℓ).prob) = Ioo (0 : ℝ) 1 := by
  ext p
  constructor
  · rintro ⟨ℓ, rfl⟩
    exact ((x.boost ℓ).interior_iff_prob.mp ((x.boost_interior_iff ℓ).mpr hx)).2
  · exact x.boost_to_prob hx

/-- Each endpoint can be approached as closely as requested from a fixed
interior hand. The witnesses are finite real log likelihood ratios. -/
theorem no_uniform_margin (hx : x.Interior) {ε : ℝ} (hε : 0 < ε) :
    (∃ ℓ : ℝ, (x.boost ℓ).prob ∈ Ioo 0 ε) ∧
    (∃ ℓ : ℝ, (x.boost ℓ).prob ∈ Ioo (1 - ε) 1) := by
  obtain ⟨δ, hδ, h⟩ := exists_between (lt_min hε zero_lt_one)
  obtain ⟨he, ho⟩ := lt_min_iff.mp h
  obtain ⟨a, ha⟩ := x.boost_to_prob hx (p := δ) ⟨hδ, ho⟩
  obtain ⟨b, hb⟩ := x.boost_to_prob hx (p := 1 - δ) ⟨sub_pos.mpr ho, sub_lt_self _ hδ⟩
  exact ⟨⟨a, by rw [ha]; exact ⟨hδ, he⟩⟩,
    ⟨b, by rw [hb]; exact ⟨sub_lt_sub_left he _, sub_lt_self _ hδ⟩⟩⟩

end
end Equus.Support

#print axioms Equus.Support.interior_iff_mu_pos
#print axioms Equus.Support.interior_iff_prob
#print axioms Equus.Support.assent_interior_iff
#print axioms Equus.Support.boost_interior_iff
#print axioms Equus.Support.scale_interior_iff
#print axioms Equus.Support.count_interior_iff
#print axioms Equus.Support.count_interior
#print axioms Equus.Support.project_interior_iff
#print axioms Equus.Support.reopen_interior_iff
#print axioms Equus.Support.mix_interior_iff
#print axioms Equus.Support.soften_interior_iff
#print axioms Equus.Support.product_pos
#print axioms Equus.Support.run_eq
#print axioms Equus.Support.run_perm
#print axioms Equus.Support.run_support
#print axioms Equus.Support.run_interior_iff
#print axioms Equus.Support.undo_run
#print axioms Equus.Support.run_undo
#print axioms Equus.Support.reach_interior
#print axioms Equus.Support.boost_to_prob
#print axioms Equus.Support.boost_prob_range
#print axioms Equus.Support.no_uniform_margin
