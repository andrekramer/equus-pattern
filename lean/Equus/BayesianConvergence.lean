import Equus.BayesianEvidence
import Mathlib.Analysis.SpecialFunctions.Trigonometric.ArctanDeriv
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Analysis.Complex.ExponentialBounds

/-!
# Repeated R-rule turns with one observation

Compare n matched turns of size 1/n with tempered Bayes at time one.
The finite bound requires a feasible first-quadrant target at each turn.
-/

namespace Equus.RRule
noncomputable section

open Real Set Filter
open scoped Topology
open GeometricAllowance (forecast gain original_gain update)

variable {θ ℓ t : ℝ} {n k : ℕ}

/-- The Bayesian angle. Its tangent is the square root of the blue-to-red odds. -/
def bayesAngle (θ ℓ t : ℝ) : ℝ :=
  arctan (tan θ * exp (t * (-ℓ / 2)))

theorem bayesAngle_zero (hθ : θ ∈ Ioo 0 (π / 2)) (ℓ : ℝ) :
    bayesAngle θ ℓ 0 = θ := by
  simpa [bayesAngle] using arctan_tan (by linarith [hθ.1, pi_pos] : -(π / 2) < θ) hθ.2

theorem forecast_bayesAngle (hθ : θ ∈ Ioo 0 (π / 2)) (ℓ t : ℝ) :
    forecast (bayesAngle θ ℓ t) = bayes (forecast θ) ℓ t := by
  have hc : 0 < cos θ := cos_pos_of_mem_Ioo ⟨by linarith [hθ.1, pi_pos], hθ.2⟩
  have he : exp (t * (-ℓ / 2)) ^ 2 = (exp (t * ℓ))⁻¹ := by
    rw [sq, ← exp_add, show t * (-ℓ / 2) + t * (-ℓ / 2) = -(t * ℓ) by ring, exp_neg]
  rw [bayes, blue, forecast, forecast, bayesAngle, cos_sq_arctan, mul_pow, he, tan_eq_sin_div_cos]
  field_simp

/-- The angular velocity of likelihood tempering. -/
def velocity (ℓ x : ℝ) : ℝ := -ℓ / 4 * sin (2 * x)

theorem bayesAngle_deriv (θ ℓ t : ℝ) :
    HasDerivAt (bayesAngle θ ℓ) (velocity ℓ (bayesAngle θ ℓ t)) t := by
  have h (z : ℝ) : sin (2 * arctan z) = 2 * z * (1 / (1 + z ^ 2)) := by
    rw [← cos_sq_arctan, sin_two_mul, sin_arctan, cos_arctan]
    ring
  convert ((((hasDerivAt_id' t).mul_const (-ℓ / 2)).exp.const_mul (tan θ)).arctan) using 1
  rw [velocity, bayesAngle, h]
  ring

theorem bayesAngle_accel (θ ℓ t : ℝ) :
    HasDerivAt (fun s => velocity ℓ (bayesAngle θ ℓ s))
      (ℓ ^ 2 / 16 * sin (4 * bayesAngle θ ℓ t)) t := by
  convert (((bayesAngle_deriv θ ℓ t).const_mul 2).sin.const_mul (-ℓ / 4)) using 1
  rw [show 4 * bayesAngle θ ℓ t = 2 * (2 * bayesAngle θ ℓ t) by ring, sin_two_mul, velocity]
  ring

/-- Cauchy's mean value theorem applied to the linear extrapolation to b and
the squared time remaining gives the second-order Taylor remainder. -/
private theorem linear_remainder {x v w : ℝ → ℝ} (dx : ∀ t, HasDerivAt x (v t) t)
    (dv : ∀ t, HasDerivAt v (w t) t) {a b : ℝ} (hab : a < b) :
    ∃ c ∈ Ioo a b, x b - (x a + (b - a) * v a) = (b - a) ^ 2 / 2 * w c := by
  have df (s : ℝ) : HasDerivAt (fun t => x t + (b - t) * v t) ((b - s) * w s) s := by
    convert (dx s).add (((hasDerivAt_id' s).const_sub b).mul (dv s)) using 1
    ring
  have dg (s : ℝ) : HasDerivAt (fun t => (b - t) ^ 2) (-2 * (b - s)) s := by
    convert ((hasDerivAt_id' s).const_sub b).pow 2 using 1
    norm_num
  obtain ⟨c, hc, eq⟩ := exists_ratio_hasDerivAt_eq_ratio_slope _ _ hab
    (fun t _ => (df t).continuousAt.continuousWithinAt) (fun t _ => df t) _ _
    (fun t _ => (dg t).continuousAt.continuousWithinAt) (fun t _ => dg t)
  refine ⟨c, hc, mul_right_cancel₀ (sub_ne_zero.mpr hc.2.ne') ?_⟩
  linear_combination eq / 2

/-- Recompute the matching target at every turn, using the original gain.
Only the first n turns are needed for a single observation. -/
def turns (θ ℓ : ℝ) (n : ℕ) : ℕ → ℝ
  | 0 => θ
  | k + 1 =>
    let x := turns θ ℓ n k
    update 0 (1 / n) x (target x ℓ)

/-- The evidence must be encodable before each turn, including the first. -/
def TargetsFit (θ ℓ : ℝ) (n : ℕ) : Prop :=
  ∀ k < n, ℓ ∈ evidenceRange (forecast (turns θ ℓ n k))

private theorem gain_angle (hθ : θ ∈ Ioo 0 (π / 2)) :
    gain 0 (forecast θ) = sin (2 * θ) / 2 := by
  obtain ⟨hc, hs⟩ := coordinates (Ioo_subset_Icc_self hθ)
  rw [original_gain, sqrt_mul (interior hθ).1.le, hc, hs, sin_two_mul]
  ring

/-- Even the largest sine signal cannot turn the hand through either boundary. -/
theorem turns_interior (hθ : θ ∈ Ioo 0 (π / 2)) (hn : 0 < n) (ℓ : ℝ) (k : ℕ) :
    turns θ ℓ n k ∈ Ioo 0 (π / 2) := by
  induction k with
  | zero => exact hθ
  | succ k ih =>
    set x := turns θ ℓ n k
    have hg : 0 ≤ gain 0 (forecast x) := by rw [original_gain]; exact sqrt_nonneg _
    have hstep : (1 : ℝ) / n ≤ 1 := div_le_self zero_le_one (Nat.one_le_cast.mpr hn)
    have hb : |1 / (n : ℝ) * gain 0 (forecast x) * sin (target x ℓ - x)| ≤
        gain 0 (forecast x) := by
      rw [abs_mul, abs_of_nonneg (by positivity : 0 ≤ (1 : ℝ) / n * gain 0 (forecast x))]
      exact (mul_le_of_le_one_right (by positivity) (abs_sin_le_one _)).trans
        (mul_le_of_le_one_left hg hstep)
    have hleft := sin_lt (show 0 < 2 * x by linarith [ih.1])
    have hright := sin_lt (show 0 < π - 2 * x by linarith [ih.2])
    rw [sin_pi_sub] at hright
    change update 0 (1 / n) x (target x ℓ) ∈ Ioo 0 (π / 2)
    rw [update, mem_Ioo]
    obtain ⟨hl, hr⟩ := abs_le.mp hb
    constructor <;> linarith [gain_angle ih]

theorem turns_succ (hθ : θ ∈ Ioo 0 (π / 2)) (hn : 0 < n)
    (fit : ℓ ∈ evidenceRange (forecast (turns θ ℓ n k))) :
    turns θ ℓ n (k + 1) = turns θ ℓ n k + 1 / n * velocity ℓ (turns θ ℓ n k) := by
  have hx := turns_interior hθ hn ℓ k
  have signal := (update_iff hx _ ℓ).mp (target_works hx fit).2
  rw [turns, update, signal, gain_angle hx, velocity]
  ring

private theorem forecast_lipschitz (x y : ℝ) : |forecast x - forecast y| ≤ |x - y| := by
  have h := abs_cos_sub_cos_le (2 * x) (2 * y)
  rw [cos_two_mul, cos_two_mul, ← mul_sub, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 2)] at h
  rw [abs_le] at h ⊢
  unfold forecast
  constructor <;> linarith [h.1, h.2]

private theorem velocity_lipschitz (ℓ x y : ℝ) :
    |velocity ℓ x - velocity ℓ y| ≤ |ℓ| / 2 * |x - y| := by
  have h := abs_sin_sub_sin_le (2 * x) (2 * y)
  rw [← mul_sub, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 2)] at h
  rw [velocity, velocity, ← mul_sub, abs_mul, abs_div, abs_neg,
    abs_of_pos (by norm_num : (0 : ℝ) < 4)]
  exact (mul_le_mul_of_nonneg_left h (by positivity : 0 ≤ |ℓ| / 4)).trans_eq (by ring)

private theorem angle_remainder (θ ℓ t : ℝ) {h : ℝ} (hh : 0 < h) :
    ∃ c ∈ Ioo t (t + h), bayesAngle θ ℓ (t + h) -
      (bayesAngle θ ℓ t + h * velocity ℓ (bayesAngle θ ℓ t)) =
        h ^ 2 / 2 * (ℓ ^ 2 / 16 * sin (4 * bayesAngle θ ℓ c)) := by
  simpa only [add_sub_cancel_left] using linear_remainder (bayesAngle_deriv θ ℓ)
    (bayesAngle_accel θ ℓ) (show t < t + h by linarith)

/-- One step propagates the current error and adds a local error of order h². -/
private theorem error_step (θ ℓ t x : ℝ) {h : ℝ} (hh : 0 < h) :
    |x + h * velocity ℓ x - bayesAngle θ ℓ (t + h)| ≤
      (1 + h * (|ℓ| / 2)) * |x - bayesAngle θ ℓ t| + h ^ 2 / 2 * (ℓ ^ 2 / 16) := by
  set y := bayesAngle θ ℓ t
  refine (abs_sub_le _ (y + h * velocity ℓ y) _).trans (add_le_add ?_ ?_)
  · rw [add_sub_add_comm, ← mul_sub]
    refine (abs_add_le _ _).trans ?_
    rw [abs_mul, abs_of_pos hh, add_mul, one_mul, mul_assoc]
    exact add_le_add_right (mul_le_mul_of_nonneg_left (velocity_lipschitz ℓ x y) hh.le) _
  · obtain ⟨c, _, hc⟩ := angle_remainder θ ℓ t hh
    rw [abs_sub_comm, hc, abs_mul, abs_mul, abs_of_nonneg (by positivity : 0 ≤ h ^ 2 / 2),
      abs_of_nonneg (by positivity : 0 ≤ ℓ ^ 2 / 16)]
    exact mul_le_mul_of_nonneg_left
      (mul_le_of_le_one_right (by positivity) (abs_sin_le_one _)) (by positivity)

/-- Geometric error bound at every prefix. The induction also covers zero evidence. -/
theorem turns_angle_bound (hθ : θ ∈ Ioo 0 (π / 2)) (hn : 0 < n)
    (fit : TargetsFit θ ℓ n) (hk : k ≤ n) :
    |turns θ ℓ n k - bayesAngle θ ℓ (k / n)| ≤
      |ℓ| / (16 * n) * ((1 + 1 / (n : ℝ) * (|ℓ| / 2)) ^ k - 1) := by
  induction k with
  | zero => simp [turns, bayesAngle_zero hθ]
  | succ k ih =>
    have hh : 0 < (1 : ℝ) / n := by positivity
    rw [turns_succ hθ hn (fit k hk), Nat.cast_succ, add_div]
    refine (error_step θ ℓ (k / n) (turns θ ℓ n k) hh).trans ?_
    refine (add_le_add_left (mul_le_mul_of_nonneg_left
      (ih (Nat.le_of_succ_le hk)) (by positivity : 0 ≤ 1 + 1 / (n : ℝ) * (|ℓ| / 2))) _).trans_eq ?_
    rw [pow_succ, ← sq_abs ℓ]
    ring

/-- The published forecast bound for one observation shared across n turns. -/
theorem bayesian_error_bound (hθ : θ ∈ Ioo 0 (π / 2)) (hn : 0 < n)
    (fit : TargetsFit θ ℓ n) :
    |forecast (turns θ ℓ n n) - bayes (forecast θ) ℓ 1| ≤
      |ℓ| / (16 * n) * (exp (|ℓ| / 2) - 1) := by
  have hn' : (n : ℝ) ≠ 0 := by positivity
  have h := turns_angle_bound hθ hn fit (le_refl n)
  rw [div_self hn'] at h
  rw [← forecast_bayesAngle hθ]
  refine (forecast_lipschitz _ _).trans (h.trans (mul_le_mul_of_nonneg_left
    (sub_le_sub_right ?_ 1) (by positivity)))
  have step := add_one_le_exp (1 / (n : ℝ) * (|ℓ| / 2))
  rw [add_comm] at step
  refine (pow_le_pow_left₀ (by positivity) step n).trans_eq ?_
  rw [← exp_nat_mul, ← mul_assoc, mul_one_div_cancel hn', one_mul]

/-- Convergence as the turn count grows, when the targets fit for all
sufficiently large counts. No condition on finitely many small counts is needed. -/
theorem bayesian_convergence (hθ : θ ∈ Ioo 0 (π / 2))
    (fit : ∀ᶠ n : ℕ in atTop, TargetsFit θ ℓ n) :
    Tendsto (fun n : ℕ => forecast (turns θ ℓ n n)) atTop (𝓝 (bayes (forecast θ) ℓ 1)) := by
  let C := |ℓ| / 16 * (exp (|ℓ| / 2) - 1)
  have lim : Tendsto (fun n : ℕ => C / n) atTop (𝓝 0) :=
    tendsto_const_nhds.div_atTop tendsto_natCast_atTop_atTop
  apply tendsto_iff_dist_tendsto_zero.mpr
  refine tendsto_of_tendsto_of_tendsto_of_le_of_le' tendsto_const_nhds lim
    (Eventually.of_forall fun _ => dist_nonneg) ?_
  filter_upwards [fit, eventually_gt_atTop 0] with n hnfit hn
  rw [Real.dist_eq]
  exact (bayesian_error_bound hθ hn hnfit).trans_eq (by unfold C; ring)

/-! ## A sufficient condition that uses only the exact posterior -/

private theorem bayesAngle_range (hθ : θ ∈ Ioo 0 (π / 2)) (hℓ : ℓ ≤ 0)
    (hfinal : bayesAngle θ ℓ 1 ≤ π / 4) (ht : t ≤ 1) :
    bayesAngle θ ℓ t ∈ Ioo 0 (π / 2) ∧ bayesAngle θ ℓ t ≤ π / 4 := by
  have htθ := tan_pos_of_pos_of_lt_pi_div_two hθ.1 hθ.2
  have h : bayesAngle θ ℓ t ≤ π / 4 := by
    apply le_trans _ hfinal
    exact arctan_mono (mul_le_mul_of_nonneg_left
      (exp_le_exp.mpr (mul_le_mul_of_nonneg_right ht (by linarith : 0 ≤ -ℓ / 2))) htθ.le)
  exact ⟨⟨arctan_pos.mpr (mul_pos htθ (exp_pos _)), arctan_lt_pi_div_two _⟩, h⟩

private theorem fits_before_midpoint (hθ : θ ∈ Ioo 0 (π / 2)) (hu : θ ≤ π / 4)
    (hℓ : ℓ ∈ Icc (-√2) 0) : ℓ ∈ evidenceRange (forecast θ) := by
  have h := cos_le_cos_of_nonneg_of_le_pi hθ.1.le (by linarith [pi_pos]) hu
  rw [cos_pi_div_four] at h
  rw [evidenceRange, mem_Icc, (coordinates (Ioo_subset_Icc_self hθ)).1]
  exact ⟨by linarith [hℓ.1], hℓ.2.trans (by positivity)⟩

/-- For evidence favouring blue no stronger than √2 in log units, if Bayes
ends at or above half red then all the targets fit, for any positive n. -/
theorem targetsFit_of_bayesAngle_le (hθ : θ ∈ Ioo 0 (π / 2)) (hℓ : ℓ ∈ Icc (-√2) 0)
    (hfinal : bayesAngle θ ℓ 1 ≤ π / 4) (hn : 0 < n) : TargetsFit θ ℓ n := by
  have hn' : (0 : ℝ) < n := by positivity
  have hh : 0 < (1 : ℝ) / n := by positivity
  have htime {j : ℕ} (hj : j ≤ n) : (j : ℝ) / n ≤ 1 :=
    (div_le_one hn').mpr (by exact_mod_cast hj)
  have below (j : ℕ) (hj : j ≤ n) :
      turns θ ℓ n j ≤ bayesAngle θ ℓ (j / n) := by
    induction j with
    | zero => simp [turns, bayesAngle_zero hθ]
    | succ j ih =>
      have hj' := Nat.le_of_succ_le hj
      have le := ih hj'
      have mid := (bayesAngle_range hθ hℓ.2 hfinal (htime hj')).2
      have hx := turns_interior hθ hn ℓ j
      have fit := fits_before_midpoint hx (le.trans mid) hℓ
      have hv : velocity ℓ (turns θ ℓ n j) ≤ velocity ℓ (bayesAngle θ ℓ (j / n)) := by
        apply mul_le_mul_of_nonneg_left _ (by linarith [hℓ.2] : 0 ≤ -ℓ / 4)
        exact sin_le_sin_of_le_of_le_pi_div_two (by linarith [hx.1, pi_pos])
          (by linarith) (by linarith)
      rw [turns_succ hθ hn fit, Nat.cast_succ, add_div]
      refine (add_le_add le (mul_le_mul_of_nonneg_left hv hh.le)).trans ?_
      obtain ⟨c, hc, eq⟩ := angle_remainder θ ℓ (j / n) hh
      have last := htime hj
      rw [Nat.cast_succ, add_div] at last
      obtain ⟨pos, top⟩ := bayesAngle_range hθ hℓ.2 hfinal (hc.2.le.trans last)
      have hs := sin_nonneg_of_nonneg_of_le_pi
        (show 0 ≤ 4 * bayesAngle θ ℓ c by linarith [pos.1]) (by linarith)
      apply sub_nonneg.mp
      rw [eq]
      positivity
  intro j hj
  exact fits_before_midpoint (turns_interior hθ hn ℓ j)
    ((below j hj.le).trans (bayesAngle_range hθ hℓ.2 hfinal (htime hj.le)).2) hℓ

/-! ## The flash in the urn, with prior 4/5 and likelihood ratio 1/4 -/

namespace Urn

def start : ℝ := arctan (1 / 2)
def evidence : ℝ := -log 4

private theorem start_mem : start ∈ Ioo 0 (π / 2) :=
  ⟨arctan_pos.mpr (by norm_num), arctan_lt_pi_div_two _⟩

theorem prior : forecast start = 4 / 5 := by
  rw [forecast, start, cos_sq_arctan]
  norm_num

private theorem log_four : log 4 = 2 * log 2 := by
  rw [show (4 : ℝ) = 2 ^ 2 by norm_num, log_pow]
  norm_num

theorem posterior_angle : bayesAngle start evidence 1 = π / 4 := by
  rw [bayesAngle, start, evidence, tan_arctan, log_four, neg_neg, one_mul,
    show 2 * log 2 / 2 = log 2 by ring, exp_log (by norm_num)]
  norm_num [arctan_one]

theorem posterior : bayes (4 / 5) evidence 1 = 1 / 2 := by
  rw [← prior, ← forecast_bayesAngle start_mem, posterior_angle, forecast, cos_pi_div_four,
    div_pow, sq_sqrt (by norm_num : (0 : ℝ) ≤ 2)]
  norm_num

theorem targets_fit (hn : 0 < n) : TargetsFit start evidence n := by
  apply targetsFit_of_bayesAngle_le start_mem _ posterior_angle.le hn
  have h : (1.4 : ℝ) ≤ √2 := (le_sqrt (by norm_num) (by norm_num)).mpr (by norm_num)
  rw [evidence, mem_Icc, log_four]
  constructor <;> linarith [log_two_lt_d9, log_pos (by norm_num : (1 : ℝ) < 2)]

theorem error_bound (hn : 0 < n) :
    |forecast (turns start evidence n n) - 1 / 2| ≤ log 4 / (16 * n) := by
  have h := bayesian_error_bound start_mem hn (targets_fit hn)
  rw [prior, posterior, evidence, abs_neg, abs_of_pos (log_pos (by norm_num : (1 : ℝ) < 4)),
    show log 4 / 2 = log 2 by rw [log_four]; ring, exp_log (by norm_num)] at h
  simpa only [show (2 : ℝ) - 1 = 1 by norm_num, mul_one, evidence] using h

/-- Nine or more equal turns guarantee error below one percentage point. -/
theorem one_percentage_point (hn : 9 ≤ n) :
    |forecast (turns start evidence n n) - 1 / 2| < 1 / 100 := by
  have hn' : (9 : ℝ) ≤ n := by exact_mod_cast hn
  refine lt_of_le_of_lt (error_bound (by omega)) ?_
  rw [div_lt_iff₀ (by linarith : (0 : ℝ) < 16 * n), log_four]
  linarith [log_two_lt_d9]

theorem convergence :
    Tendsto (fun n : ℕ => forecast (turns start evidence n n)) atTop (𝓝 (1 / 2)) := by
  have fit : ∀ᶠ n : ℕ in atTop, TargetsFit start evidence n :=
    (eventually_gt_atTop 0).mono fun _ hn => targets_fit hn
  have h := bayesian_convergence start_mem fit
  rwa [prior, posterior] at h

end Urn

end
end Equus.RRule

#print axioms Equus.RRule.forecast_bayesAngle
#print axioms Equus.RRule.bayesAngle_deriv
#print axioms Equus.RRule.bayesAngle_accel
#print axioms Equus.RRule.turns_interior
#print axioms Equus.RRule.turns_succ
#print axioms Equus.RRule.turns_angle_bound
#print axioms Equus.RRule.bayesian_error_bound
#print axioms Equus.RRule.bayesian_convergence
#print axioms Equus.RRule.targetsFit_of_bayesAngle_le
#print axioms Equus.RRule.Urn.prior
#print axioms Equus.RRule.Urn.posterior
#print axioms Equus.RRule.Urn.targets_fit
#print axioms Equus.RRule.Urn.error_bound
#print axioms Equus.RRule.Urn.one_percentage_point
#print axioms Equus.RRule.Urn.convergence
