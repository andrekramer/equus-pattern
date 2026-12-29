import Equus.ForgettingBit
import Mathlib.Analysis.SpecialFunctions.Log.Deriv

/-!
# Price curvature and prediction loss for a shared bit

The parameter s is log radius, so the log odds of the second label are 2s.
We take the scalar price as given and use natural logarithms throughout.
-/

namespace Equus.PriceCurvature
noncomputable section

open Real Set
open GeometricAllowance (gain original_gain)
open ForgettingBit (kl kl_pos price_eq_kl)

def price (s : ℝ) : ℝ := 3 * log (1 + exp (2 * s))

/-- Probability of the second label. -/
def prob (s : ℝ) : ℝ := exp (2 * s) / (1 + exp (2 * s))

theorem prob_mem (s : ℝ) : prob s ∈ Ioo (0 : ℝ) 1 := by
  unfold prob
  refine ⟨by positivity, (div_lt_one (by positivity)).mpr ?_⟩
  linarith

theorem prob_zero : prob 0 = 1 / 2 := by norm_num [prob]

theorem prob_deriv (s : ℝ) : HasDerivAt prob (2 * prob s * (1 - prob s)) s := by
  have d := ((hasDerivAt_id' s).const_mul 2).exp
  convert d.div (d.const_add 1) (by positivity) using 1
  unfold prob
  field_simp

theorem price_deriv (s : ℝ) : HasDerivAt price (6 * prob s) s := by
  have d := ((hasDerivAt_id' s).const_mul 2).exp.const_add 1
  convert (d.log (by positivity)).const_mul 3 using 1
  unfold prob
  ring

/-- The price curvature is twelve times the variance of the binary label. -/
theorem curvature (s : ℝ) :
    HasDerivAt (deriv price) (12 * prob s * (1 - prob s)) s := by
  rw [show deriv price = fun t => 6 * prob t from funext fun t => (price_deriv t).deriv]
  convert (prob_deriv s).const_mul 6 using 1
  ring

theorem curvature_eq_gain (s : ℝ) :
    deriv (deriv price) s = 12 * gain 0 (prob s) ^ 2 := by
  have hp := prob_mem s
  rw [(curvature s).deriv, original_gain, sq_sqrt (mul_pos hp.1 (sub_pos.mpr hp.2)).le]
  ring

theorem curvature_pos (s : ℝ) : 0 < deriv (deriv price) s := by
  have hp := prob_mem s
  rw [(curvature s).deriv]
  exact mul_pos (mul_pos (by norm_num) hp.1) (sub_pos.mpr hp.2)

private theorem log_prob (s : ℝ) : log (prob s) = 2 * s - log (1 + exp (2 * s)) := by
  rw [prob, log_div (exp_pos _).ne' (by positivity), log_exp]

private theorem log_complement (s : ℝ) : log (1 - prob s) = -log (1 + exp (2 * s)) := by
  have hc : 1 - prob s = 1 / (1 + exp (2 * s)) := by
    unfold prob
    field_simp
    ring
  rw [hc, one_div, log_inv]

theorem log_odds (s : ℝ) : log (prob s) - log (1 - prob s) = 2 * s := by
  rw [log_prob, log_complement]
  ring

theorem prob_injective : Function.Injective prob := by
  intro s t e
  have h := log_odds s
  rw [e, log_odds] at h
  linarith

/-- The second derivative reaches its maximum of three only at even odds. -/
theorem curvature_maximum (s : ℝ) :
    deriv (deriv price) s ≤ 3 ∧ (deriv (deriv price) s = 3 ↔ s = 0) := by
  rw [(curvature s).deriv]
  refine ⟨by nlinarith [sq_nonneg (prob s - 1 / 2)], ?_⟩
  constructor
  · intro h
    apply prob_injective
    rw [prob_zero]
    by_contra ne
    nlinarith [sq_pos_of_ne_zero (sub_ne_zero.mpr ne)]
  · rintro rfl
    rw [prob_zero]
    norm_num

/-- Expected log loss for an interior forecast q when the second label
occurs with probability p. -/
def logLoss (p q : ℝ) : ℝ := -(p * log q + (1 - p) * log (1 - q))

theorem excess_logLoss {p q : ℝ} (hp : p ∈ Ioo (0 : ℝ) 1) (hq : q ∈ Ioo (0 : ℝ) 1) :
    logLoss p q - logLoss p p = kl p q := by
  rw [kl, log_div hp.1.ne' hq.1.ne',
    log_div (sub_pos.mpr hp.2).ne' (sub_pos.mpr hq.2).ne']
  unfold logLoss
  ring

theorem logLoss_formula (p t : ℝ) : logLoss p (prob t) = price t / 3 - 2 * p * t := by
  rw [logLoss, log_prob, log_complement, price]
  ring

/-- The price at s+h minus the value of the tangent at s evaluated at s+h. -/
def gap (s h : ℝ) : ℝ := price (s + h) - price s - h * deriv price s

theorem gap_eq_loss (s h : ℝ) :
    gap s h / 3 = logLoss (prob s) (prob (s + h)) - logLoss (prob s) (prob s) := by
  rw [gap, (price_deriv s).deriv, logLoss_formula, logLoss_formula]
  ring

/-- The data come from s and the forecast comes from s+h. The identity
holds for finite moves of either sign. -/
theorem gap_eq_kl (s h : ℝ) : gap s h = 3 * kl (prob s) (prob (s + h)) := by
  have e := gap_eq_loss s h
  rw [excess_logLoss (prob_mem s) (prob_mem (s + h))] at e
  linarith

theorem gap_zero (s : ℝ) : gap s 0 = 0 := by simp [gap]

theorem gap_pos (s : ℝ) {h : ℝ} (ne : h ≠ 0) : 0 < gap s h := by
  have diff : prob s ≠ prob (s + h) := by
    intro eq
    exact ne (by linarith [prob_injective eq])
  rw [gap_eq_kl]
  exact mul_pos (by norm_num) (kl_pos (Ioo_subset_Icc_self (prob_mem s)) (prob_mem _) diff)

/-- From even odds, one third of the gap is exactly the price of forgetting
the fair cue that selects between two complementary targets. -/
theorem fair_gap (h : ℝ) : gap 0 h / 3 = -log (2 * gain 0 (prob h)) := by
  rw [gap_eq_kl, prob_zero, zero_add, price_eq_kl (prob_mem h)]
  ring

/-- Starting from even odds, the excess log loss is half the log ratio of
the initial to the final price curvature. -/
theorem fair_gap_curvature (h : ℝ) :
    gap 0 h / 3 = log (deriv (deriv price) 0 / deriv (deriv price) h) / 2 := by
  rw [fair_gap, (curvature_maximum 0).2.mpr rfl, curvature_eq_gain,
    show 3 / (12 * gain 0 (prob h) ^ 2) = ((2 * gain 0 (prob h)) ^ 2)⁻¹ by
      rw [← one_div, mul_pow]
      ring,
    log_inv, log_pow]
  norm_num
  ring

end
end Equus.PriceCurvature

#print axioms Equus.PriceCurvature.price_deriv
#print axioms Equus.PriceCurvature.curvature
#print axioms Equus.PriceCurvature.curvature_eq_gain
#print axioms Equus.PriceCurvature.curvature_pos
#print axioms Equus.PriceCurvature.curvature_maximum
#print axioms Equus.PriceCurvature.gap_eq_loss
#print axioms Equus.PriceCurvature.gap_eq_kl
#print axioms Equus.PriceCurvature.gap_pos
#print axioms Equus.PriceCurvature.fair_gap
#print axioms Equus.PriceCurvature.fair_gap_curvature
