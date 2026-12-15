import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Topology.Instances.Real.Lemmas
import Mathlib.Tactic.Linarith

/-!
# When a single coordinate forces opposition

Imagine that a learner stores one real number. Each kind of signal can
grow continuously from silence. An arbitrary reader must identify the kind
at every positive intensity, and recognise silence separately. Only the
encoding has to be continuous. No accuracy on the intensity is required.

The reader is a specification of the downstream task. No preference,
polarity, semantic opposition or particular training algorithm is assumed.
-/

namespace OppositeCodes

variable {Label : Type} {read : ℝ → Label} {z : ℝ} {a b c : Label}

/-- A pathway in the stored coordinate, parameterised by signal intensity. -/
structure Signal (read : ℝ → Label) (z : ℝ) (a : Label) where
  code : ℝ → ℝ
  at_zero : code 0 = z
  cont : ContinuousOn code (Set.Ici 0)
  active : ∀ x : ℝ, 0 < x → read (code x) = a
  distinct : a ≠ read z

private theorem away (p : Signal read z a) {x : ℝ} (hx : 0 < x) :
    p.code x ≠ z := by
  intro h
  exact p.distinct ((p.active x hx).symm.trans (congrArg read h))

/-- If q travels from silence to a value beyond a positive p signal, it
must cross that signal. This would give a single record two labels. -/
private theorem no_crossing (p : Signal read z a) (q : Signal read z b)
    (hab : a ≠ b) {x y : ℝ} (hx : 0 < x) (hy : 0 < y)
    (between : (z ≤ p.code x ∧ p.code x ≤ q.code y) ∨
               (q.code y ≤ p.code x ∧ p.code x ≤ z)) : False := by
  have hq : ContinuousOn q.code (Set.Icc 0 y) :=
    q.cont.mono (fun _ h => h.1)
  have hit : p.code x ∈ q.code '' Set.Icc 0 y := by
    rcases between with h | h
    · apply intermediate_value_Icc hy.le hq
      rw [q.at_zero]
      exact h
    · apply intermediate_value_Icc' hy.le hq
      rw [q.at_zero]
      exact h
  obtain ⟨u, hu, same⟩ := hit
  have pos : 0 < u := by
    refine lt_of_le_of_ne hu.1 ?_
    intro h
    subst u
    exact away p hx (same.symm.trans q.at_zero)
  apply hab
  rw [← p.active x hx, ← q.active u pos, same]

/-- Every pair of positive signals must lie on opposite sides of silence. -/
theorem opposite (p : Signal read z a) (q : Signal read z b) (hab : a ≠ b)
    {x y : ℝ} (hx : 0 < x) (hy : 0 < y) :
    (p.code x < z ∧ z < q.code y) ∨ (q.code y < z ∧ z < p.code x) := by
  rcases lt_or_gt_of_ne (away p hx) with hp | hp <;>
    rcases lt_or_gt_of_ne (away q hy) with hq | hq
  · rcases le_total (p.code x) (q.code y) with h | h
    · exact (no_crossing q p (Ne.symm hab) hy hx (.inr ⟨h, hq.le⟩)).elim
    · exact (no_crossing p q hab hx hy (.inr ⟨h, hp.le⟩)).elim
  · exact .inl ⟨hp, hq⟩
  · exact .inr ⟨hq, hp⟩
  · rcases le_total (p.code x) (q.code y) with h | h
    · exact (no_crossing p q hab hx hy (.inl ⟨hp.le, h⟩)).elim
    · exact (no_crossing q p (Ne.symm hab) hy hx (.inl ⟨hq.le, h⟩)).elim

/-- The third path may be a third feature or a joint activation (t,t).
Only these three paths out of silence need to exist for impossibility. -/
theorem no_third (p : Signal read z a) (q : Signal read z b)
    (r : Signal read z c) (hab : a ≠ b) (hac : a ≠ c) (hbc : b ≠ c) : False := by
  have h := opposite p q hab (x := 1) (y := 1) zero_lt_one zero_lt_one
  have i := opposite p r hac (x := 1) (y := 1) zero_lt_one zero_lt_one
  have j := opposite q r hbc (x := 1) (y := 1) zero_lt_one zero_lt_one
  rcases h with h | h <;> rcases i with i | i <;> rcases j with j | j <;> linarith

/-- Sufficiency. For nonnegative exclusive inputs, one continuous difference
even preserves both intensities, using two rectified readouts. -/
theorem exclusive (x y : ℝ) (hx : 0 ≤ x) (hy : 0 ≤ y) (only : x = 0 ∨ y = 0) :
    max (x-y) 0 = x ∧ max (-(x-y)) 0 = y := by
  rcases only with rfl | rfl
  · simp [max_eq_right (neg_nonpos.mpr hy), max_eq_left hy]
  · simp [max_eq_left hx, max_eq_right (neg_nonpos.mpr hx)]

end OppositeCodes
