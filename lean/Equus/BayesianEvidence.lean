import Equus.RRuleGeometry
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Inverse

/-!
# What evidence makes the R-rule agree with Bayes to first order?

Use the same small parameter for the turn and the fraction of the log
likelihood ratio supplied to Bayes. The prior and the signal are held fixed.
Agreement means equality at zero and a forecast difference of o(t).
-/

namespace Equus.RRule
noncomputable section

open Real Set
open scoped Topology Asymptotics
open GeometricAllowance (forecast gain original_gain update)

variable {θ a ℓ : ℝ}

/-- Tempered Bayes for red against blue. The log likelihood ratio is ℓ. -/
def bayes (p ℓ t : ℝ) : ℝ := p * exp (t * ℓ) / (p * exp (t * ℓ) + (1 - p))

theorem bayes_zero (p ℓ : ℝ) : bayes p ℓ 0 = p := by
  simp [bayes]

/-- At unit evidence this is the ordinary posterior for positive likelihoods. -/
theorem bayes_one (p : ℝ) {r b : ℝ} (hr : 0 < r) (hb : 0 < b) :
    bayes p (log (r / b)) 1 = p * r / (p * r + (1 - p) * b) := by
  rw [bayes, one_mul, exp_log (div_pos hr hb)]
  field_simp

theorem bayes_deriv (p ℓ : ℝ) : HasDerivAt (bayes p ℓ) (p * (1 - p) * ℓ) 0 := by
  have d := ((hasDerivAt_id' (0 : ℝ)).mul_const ℓ).exp.const_mul p
  have nz : p * exp (0 * ℓ) + (1 - p) ≠ 0 := by simp
  convert d.div (d.add_const (1 - p)) nz using 1
  simp
  ring

/-- Replace just the sine discrepancy by a signed signal u. Setting
u = sin (a - θ) recovers the original forecast after the update. -/
def withSignal (θ u t : ℝ) : ℝ :=
  forecast (θ + t * gain 0 (forecast θ) * u)

theorem signal_deriv (hθ : θ ∈ Ioo 0 (π / 2)) (u : ℝ) :
    HasDerivAt (withSignal θ u) (forecast θ * (1 - forecast θ) * (-2 * u)) 0 := by
  let g := gain 0 (forecast θ)
  have d := (((hasDerivAt_id' (0 : ℝ)).mul_const g).mul_const u).const_add θ
  have df : HasDerivAt forecast (-2 * g) (θ + 0 * g * u) := by
    simpa [g] using forecast_deriv hθ
  have hp := interior hθ
  have hg : g ^ 2 = forecast θ * (1 - forecast θ) := by
    rw [show g = _ from original_gain _, sq_sqrt (mul_pos hp.1 (sub_pos.mpr hp.2)).le]
  convert df.comp 0 d using 1
  rw [← hg]
  ring

/-- The forecasts start together and the error divided by t tends to zero. -/
def FirstOrder (f g : ℝ → ℝ) : Prop :=
  f 0 = g 0 ∧ (fun t => f t - g t) =o[𝓝 0] (fun t => t)

private theorem firstOrder_iff {f g : ℝ → ℝ} {u v : ℝ} (h : f 0 = g 0)
    (df : HasDerivAt f u 0) (dg : HasDerivAt g v 0) : FirstOrder f g ↔ u = v := by
  have zero : HasDerivAt (fun t => f t - g t) 0 0 ↔
      (fun t => f t - g t) =o[𝓝 0] (fun t => t) := by
    rw [hasDerivAt_iff_isLittleO_nhds_zero]
    simp only [zero_add, h, sub_self, sub_zero, smul_zero]
  rw [FirstOrder, and_iff_right h, ← zero]
  constructor
  · intro e
    exact sub_eq_zero.mp ((df.sub dg).unique e)
  · rintro rfl
    simpa only [sub_self] using df.sub dg

/-- The unique fixed signed signal for an interior prior. -/
theorem signal_iff (hθ : θ ∈ Ioo 0 (π / 2)) (u ℓ : ℝ) :
    FirstOrder (withSignal θ u) (bayes (forecast θ) ℓ) ↔ u = -ℓ / 2 := by
  have hp := interior hθ
  have pos := mul_pos hp.1 (sub_pos.mpr hp.2)
  have start : withSignal θ u 0 = bayes (forecast θ) ℓ 0 := by
    simp [withSignal, bayes_zero]
  rw [firstOrder_iff start (signal_deriv hθ u) (bayes_deriv _ _), mul_right_inj' pos.ne']
  constructor <;> intro e <;> linarith

/-- Mean log likelihood of this observation under the current two weights. -/
def meanLogLikelihood (r b θ : ℝ) : ℝ :=
  forecast θ * log r + (1 - forecast θ) * log b

/-- The Bayesian tangent is natural gradient ascent on the mean log likelihood. -/
theorem evidence_gradient (hθ : θ ∈ Ioo 0 (π / 2)) {r b : ℝ} (hr : 0 < r) (hb : 0 < b) :
    naturalGradient (meanLogLikelihood r b) θ =
      gain 0 (forecast θ) * (-log (r / b) / 2) := by
  have d := forecast_deriv hθ
  have dll : HasDerivAt (meanLogLikelihood r b)
      ((-2 * gain 0 (forecast θ)) * log r + -(-2 * gain 0 (forecast θ)) * log b) θ :=
    (d.mul_const (log r)).add ((d.const_sub 1).mul_const (log b))
  rw [naturalGradient, dll.deriv, fisher_eq_four hθ, log_div hr.ne' hb.ne']
  ring

theorem bayesian_step (hθ : θ ∈ Ioo 0 (π / 2)) {r b : ℝ} (hr : 0 < r) (hb : 0 < b) :
    FirstOrder (fun t => forecast (θ + t * naturalGradient (meanLogLikelihood r b) θ))
      (bayes (forecast θ) (log (r / b))) := by
  simp only [evidence_gradient hθ hr hb, ← mul_assoc]
  exact (signal_iff hθ _ _).mpr rfl

/-- Match the existing R-rule without changing the update. -/
theorem update_iff (hθ : θ ∈ Ioo 0 (π / 2)) (a ℓ : ℝ) :
    FirstOrder (fun t => forecast (update 0 t θ a)) (bayes (forecast θ) ℓ) ↔
      sin (a - θ) = -ℓ / 2 :=
  signal_iff hθ (sin (a - θ)) ℓ

/-- With arbitrary real targets the only restriction is the amplitude of sine. -/
theorem unrestricted_iff (hθ : θ ∈ Ioo 0 (π / 2)) (ℓ : ℝ) :
    (∃ a, FirstOrder (fun t => forecast (update 0 t θ a)) (bayes (forecast θ) ℓ)) ↔
      |ℓ| ≤ 2 := by
  constructor
  · rintro ⟨a, h⟩
    rw [update_iff hθ] at h
    rw [abs_le]
    constructor <;> linarith [neg_one_le_sin (a - θ), sin_le_one (a - θ)]
  · intro h
    rw [abs_le] at h
    refine ⟨θ + arcsin (-ℓ / 2), ?_⟩
    rw [update_iff hθ, add_sub_cancel_left]
    exact sin_arcsin (by linarith [h.2]) (by linarith [h.1])

/-- The exact log likelihood ratios encodable by a first-quadrant target. -/
def evidenceRange (p : ℝ) : Set ℝ := Icc (-2 * √p) (2 * √(1 - p))

def target (θ ℓ : ℝ) : ℝ := θ + arcsin (-ℓ / 2)

/-- A concrete prior-dependent target. The range hypothesis prevents clipping. -/
theorem target_works (hθ : θ ∈ Ioo 0 (π / 2)) (hℓ : ℓ ∈ evidenceRange (forecast θ)) :
    target θ ℓ ∈ Icc 0 (π / 2) ∧
    FirstOrder (fun t => forecast (update 0 t θ (target θ ℓ))) (bayes (forecast θ) ℓ) := by
  obtain ⟨hc, hs⟩ := coordinates (Ioo_subset_Icc_self hθ)
  rw [evidenceRange, hc, hs] at hℓ
  have lo : sin (-θ) ≤ -ℓ / 2 := by
    rw [sin_neg]
    linarith [hℓ.2]
  have hi : -ℓ / 2 ≤ sin (π / 2 - θ) := by
    rw [sin_pi_div_two_sub]
    linarith [hℓ.1]
  have left := arcsin_le_arcsin lo
  have right := arcsin_le_arcsin hi
  rw [arcsin_sin (by linarith [hθ.2]) (by linarith [hθ.1, pi_pos])] at left
  rw [arcsin_sin (by linarith [hθ.2, pi_pos]) (by linarith [hθ.1])] at right
  unfold target
  refine ⟨⟨by linarith, by linarith⟩, ?_⟩
  rw [update_iff hθ, add_sub_cancel_left]
  exact sin_arcsin ((neg_one_le_sin _).trans lo) (hi.trans (sin_le_one _))

/-- Necessity of the range and uniqueness of the target on the closed quadrant. -/
theorem target_iff (hθ : θ ∈ Ioo 0 (π / 2)) (ha : a ∈ Icc 0 (π / 2)) (ℓ : ℝ) :
    FirstOrder (fun t => forecast (update 0 t θ a)) (bayes (forecast θ) ℓ) ↔
      ℓ ∈ evidenceRange (forecast θ) ∧ a = target θ ℓ := by
  constructor
  · intro h
    rw [update_iff hθ] at h
    have left : -(π / 2) ≤ a - θ := by linarith [ha.1, hθ.2]
    have right : a - θ ≤ π / 2 := by linarith [ha.2, hθ.1]
    have lo := sin_le_sin_of_le_of_le_pi_div_two
      (show -(π / 2) ≤ -θ by linarith [hθ.2]) right (by linarith [ha.1])
    have hi := sin_le_sin_of_le_of_le_pi_div_two left
      (show π / 2 - θ ≤ π / 2 by linarith [hθ.1]) (by linarith [ha.2])
    rw [sin_neg] at lo
    rw [sin_pi_div_two_sub] at hi
    obtain ⟨hc, hs⟩ := coordinates (Ioo_subset_Icc_self hθ)
    rw [evidenceRange, hc, hs, target, ← h, arcsin_sin left right]
    exact ⟨⟨by linarith, by linarith⟩, by ring⟩
  · rintro ⟨h, rfl⟩
    exact (target_works hθ h).2

theorem feasible_iff (hθ : θ ∈ Ioo 0 (π / 2)) (ℓ : ℝ) :
    (∃ a ∈ Icc 0 (π / 2),
      FirstOrder (fun t => forecast (update 0 t θ a)) (bayes (forecast θ) ℓ)) ↔
    ℓ ∈ evidenceRange (forecast θ) := by
  constructor
  · rintro ⟨a, ha, h⟩
    exact ((target_iff hθ ha ℓ).mp h).1
  · intro h
    exact ⟨target θ ℓ, target_works hθ h⟩

/-- Uninformative evidence has to aim at the current angle. -/
theorem neutral_iff (hθ : θ ∈ Ioo 0 (π / 2)) (ha : a ∈ Icc 0 (π / 2)) :
    FirstOrder (fun t => forecast (update 0 t θ a)) (bayes (forecast θ) 0) ↔ a = θ := by
  constructor
  · intro h
    simpa [target] using ((target_iff hθ ha 0).mp h).2
  · rintro rfl
    rw [update_iff hθ]
    simp

end
end Equus.RRule

#print axioms Equus.RRule.bayes_zero
#print axioms Equus.RRule.bayes_one
#print axioms Equus.RRule.bayes_deriv
#print axioms Equus.RRule.signal_deriv
#print axioms Equus.RRule.signal_iff
#print axioms Equus.RRule.evidence_gradient
#print axioms Equus.RRule.bayesian_step
#print axioms Equus.RRule.update_iff
#print axioms Equus.RRule.unrestricted_iff
#print axioms Equus.RRule.target_works
#print axioms Equus.RRule.target_iff
#print axioms Equus.RRule.feasible_iff
#print axioms Equus.RRule.neutral_iff
