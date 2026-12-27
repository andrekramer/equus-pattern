import Equus.GeometricAllowance
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Mathlib.Analysis.SpecialFunctions.Log.Deriv

/-!
# The binary R-rule in the Fisher–Rao metric

Use the unsoftened gain and the existing angle update. The coordinate is in
the open first quadrant when taking derivatives. The target can be certain.
-/

namespace Equus.RRule
noncomputable section

open Real Set
open GeometricAllowance (forecast gain original_gain update)

variable {θ a : ℝ}

theorem blue (θ : ℝ) : 1 - forecast θ = sin θ ^ 2 := by
  unfold forecast
  linarith [cos_sq_add_sin_sq θ]

theorem interior (hθ : θ ∈ Ioo 0 (π / 2)) : forecast θ ∈ Ioo (0 : ℝ) 1 := by
  have hc : 0 < cos θ := cos_pos_of_mem_Ioo ⟨by linarith [hθ.1, pi_pos], hθ.2⟩
  have hs := sin_pos_of_pos_of_lt_pi hθ.1 (by linarith [hθ.2, pi_pos])
  refine ⟨pow_pos hc 2, sub_pos.mp ?_⟩
  rw [blue]
  exact pow_pos hs 2

/-- On the closed quadrant, square roots recover the hand itself. -/
theorem coordinates (hθ : θ ∈ Icc 0 (π / 2)) :
    √(forecast θ) = cos θ ∧ √(1 - forecast θ) = sin θ := by
  have hc := cos_nonneg_of_mem_Icc (x := θ) ⟨by linarith [hθ.1, pi_pos], hθ.2⟩
  have hs := sin_nonneg_of_nonneg_of_le_pi hθ.1 (by linarith [hθ.2, pi_pos])
  rw [blue, forecast, sqrt_sq hc, sqrt_sq hs]
  exact ⟨rfl, rfl⟩

theorem forecast_deriv (hθ : θ ∈ Ioo 0 (π / 2)) :
    HasDerivAt forecast (-2 * gain 0 (forecast θ)) θ := by
  obtain ⟨hc, hs⟩ := coordinates (Ioo_subset_Icc_self hθ)
  rw [original_gain, sqrt_mul (interior hθ).1.le, hc, hs]
  convert (hasDerivAt_cos θ).pow 2 using 1
  norm_num
  ring

/-- Expected square of the log-probability derivative, with respect to angle. -/
def fisher (θ : ℝ) : ℝ :=
  forecast θ * deriv (fun x => log (forecast x)) θ ^ 2 +
  (1 - forecast θ) * deriv (fun x => log (1 - forecast x)) θ ^ 2

theorem fisher_formula (hθ : θ ∈ Ioo 0 (π / 2)) :
    fisher θ = (deriv forecast θ) ^ 2 / (forecast θ * (1 - forecast θ)) := by
  have hp := (interior hθ).1
  have hq := sub_pos.mpr (interior hθ).2
  have d := forecast_deriv hθ
  rw [fisher, (d.log hp.ne').deriv, ((d.const_sub 1).log hq.ne').deriv, d.deriv]
  field_simp
  ring

/-- The squared Fisher line element is 4 dθ². -/
theorem fisher_eq_four (hθ : θ ∈ Ioo 0 (π / 2)) : fisher θ = 4 := by
  have hp := interior hθ
  have pos := mul_pos hp.1 (sub_pos.mpr hp.2)
  rw [fisher_formula hθ, (forecast_deriv hθ).deriv, mul_pow, original_gain,
    sq_sqrt pos.le, div_eq_iff pos.ne']
  ring

/-- Absolute change per unit of Fisher–Rao arc length. -/
theorem fisher_gain (hθ : θ ∈ Ioo 0 (π / 2)) :
    |deriv forecast θ / √(fisher θ)| = gain 0 (forecast θ) := by
  have four : √(4 : ℝ) = 2 := by
    rw [show (4 : ℝ) = 2 ^ 2 by norm_num, sqrt_sq (by norm_num)]
  rw [fisher_eq_four hθ, four, (forecast_deriv hθ).deriv,
    show -2 * gain 0 (forecast θ) / 2 = -gain 0 (forecast θ) by ring,
    abs_neg, original_gain, abs_of_nonneg (sqrt_nonneg _)]

/-- Half the squared distance between the two square-root probability vectors. -/
def hellingerSq (a θ : ℝ) : ℝ :=
  ((√(forecast θ) - √(forecast a)) ^ 2 +
   (√(1 - forecast θ) - √(1 - forecast a)) ^ 2) / 2

theorem hellinger_formula (hθ : θ ∈ Icc 0 (π / 2)) (ha : a ∈ Icc 0 (π / 2)) :
    hellingerSq a θ = 1 - cos (θ - a) := by
  rw [hellingerSq, (coordinates hθ).1, (coordinates hθ).2,
    (coordinates ha).1, (coordinates ha).2, cos_sub]
  nlinarith [cos_sq_add_sin_sq θ, cos_sq_add_sin_sq a]

theorem hellinger_deriv (hθ : θ ∈ Ioo 0 (π / 2)) (ha : a ∈ Icc 0 (π / 2)) :
    HasDerivAt (hellingerSq a) (sin (θ - a)) θ := by
  have d : HasDerivAt (fun x => 1 - cos (x - a)) (sin (θ - a)) θ := by
    simpa using (((hasDerivAt_id' θ).sub_const a).cos.const_sub 1)
  apply d.congr_of_eventuallyEq
  filter_upwards [Ioo_mem_nhds hθ.1 hθ.2] with x hx
  exact hellinger_formula (Ioo_subset_Icc_self hx) ha

/-- In one coordinate the inverse metric divides the derivative by Fisher information. -/
def naturalGradient (loss : ℝ → ℝ) (θ : ℝ) : ℝ := deriv loss θ / fisher θ

theorem negative_gradient (hθ : θ ∈ Ioo 0 (π / 2)) (ha : a ∈ Icc 0 (π / 2)) :
    -naturalGradient (hellingerSq a) θ = sin (a - θ) / 4 := by
  rw [naturalGradient, (hellinger_deriv hθ ha).deriv, fisher_eq_four hθ,
    ← neg_sub θ a, sin_neg]
  ring

/-- Exact identity for one coordinate step, with a state-dependent step size. -/
theorem natural_step (hθ : θ ∈ Ioo 0 (π / 2)) (ha : a ∈ Icc 0 (π / 2)) (η : ℝ) :
    update 0 η θ a =
      θ + (4 * η * gain 0 (forecast θ)) * (-naturalGradient (hellingerSq a) θ) := by
  rw [negative_gradient hθ ha, update]
  ring

end
end Equus.RRule

#print axioms Equus.RRule.forecast_deriv
#print axioms Equus.RRule.fisher_formula
#print axioms Equus.RRule.fisher_eq_four
#print axioms Equus.RRule.fisher_gain
#print axioms Equus.RRule.hellinger_formula
#print axioms Equus.RRule.hellinger_deriv
#print axioms Equus.RRule.negative_gradient
#print axioms Equus.RRule.natural_step
