import Equus.PosteriorFeasibility
import Equus.BayesianCost
import Equus.PriceCurvature

/-!
# A quadratic cost bound uniform in the posterior

Use half log odds instead of probability error. The price curvature is
bounded above even at very long odds. For a given n only its own targets
must fit. The posterior test can certify all n simultaneously.
-/

namespace Equus
noncomputable section

open Real Set
open ForgettingBit (kl kl_nonneg)

namespace PriceCurvature

/-- KL between two Bernoulli laws is at most half the square of
the difference in their half log odds, in either direction. -/
theorem kl_le_half_sq (s t : ℝ) : kl (prob s) (prob t) ≤ (t - s)^2 / 2 := by
  let h := t - s
  have dz (a : ℝ) : HasDerivAt (fun r => s + r * h) h a := by
    simpa using ((hasDerivAt_id' a).mul_const h).const_add s
  have dx (a : ℝ) : HasDerivAt (fun r => price (s + r * h)) (deriv price (s + a * h) * h) a :=
    (price_deriv _).differentiableAt.hasDerivAt.comp a (dz a)
  have dv (a : ℝ) : HasDerivAt (fun r => deriv price (s + r * h) * h)
      (deriv (deriv price) (s + a * h) * h * h) a :=
    ((curvature _).differentiableAt.hasDerivAt.comp a (dz a)).mul_const h
  obtain ⟨c, _, eq⟩ := RRule.linear_remainder dx dv (show (0 : ℝ) < 1 by norm_num)
  simp only [one_mul, zero_mul, add_zero, sub_zero, one_pow] at eq
  have he : gap s h = h^2 / 2 * deriv (deriv price) (s + c * h) := by
    unfold gap
    linarith only [eq]
  rw [gap_eq_kl, show s + h = t by unfold h; ring] at he
  have hub := mul_le_mul_of_nonneg_left (curvature_maximum (s + c * h)).1
    (show 0 ≤ h^2 / 2 by positivity)
  change _ ≤ h^2 / 2
  linarith only [he, hub]

end PriceCurvature

namespace RRule
open GeometricAllowance (forecast)

variable {θ ℓ : ℝ} {n : ℕ}

/-- The price coordinate favours red, while increasing the angle favours blue. -/
theorem prob_neg_halfLogOdds (hθ : θ ∈ Ioo 0 (π / 2)) :
    PriceCurvature.prob (-halfLogOdds θ) = forecast θ := by
  have ht := tan_pos_of_pos_of_lt_pi_div_two hθ.1 hθ.2
  rw [PriceCurvature.prob, halfLogOdds, mul_neg, exp_neg, two_mul, exp_add, exp_log ht]
  calc
    _ = 1 / (1 + tan θ ^ 2) := by field_simp; ring
    _ = _ := by rw [← cos_sq_arctan, arctan_tan (by linarith [hθ.1, pi_pos]) hθ.2, forecast]

theorem kl_le_odds_error {x z : ℝ} (hx : x ∈ Ioo 0 (π / 2)) (hz : z ∈ Ioo 0 (π / 2)) :
    kl (forecast x) (forecast z) ≤ (halfLogOdds x - halfLogOdds z)^2 / 2 := by
  have h := PriceCurvature.kl_le_half_sq (-halfLogOdds x) (-halfLogOdds z)
  rw [prob_neg_halfLogOdds hx, prob_neg_halfLogOdds hz] at h
  exact h.trans_eq (by ring)

/-- A complete feasible observation is within w²/(2n-1) in half log odds. -/
theorem halfLogOdds_error (hθ : θ ∈ Ioo 0 (π / 2)) (hn : 0 < n)
    (fit : TargetsFit θ ℓ n) :
    |halfLogOdds (turns θ ℓ n n) - halfLogOdds (bayesAngle θ ℓ 1)| ≤
      (|ℓ| / 2)^2 / (2 * (n : ℝ) - 1) := by
  have hn' : (n : ℝ) ≠ 0 := by positivity
  have h := halfLogOdds_prefix (k := n) hθ hn fit
  rw [mul_div_cancel₀ _ hn', sub_sub, mul_comm (n : ℝ) (2 * (n : ℝ) - 1),
    ← div_div, mul_div_cancel₀ _ hn'] at h
  rwa [halfLogOdds_bayes hθ]

/-- No inverse posterior variance. This holds even when only this
particular subdivision fits. -/
theorem uniform_cost_bound (hθ : θ ∈ Ioo 0 (π / 2)) (hn : 0 < n)
    (fit : TargetsFit θ ℓ n) :
    kl (forecast (turns θ ℓ n n)) (bayes (forecast θ) ℓ 1) ∈
      Icc 0 ((|ℓ| / 2)^4 / (2 * (2 * (n : ℝ) - 1)^2)) := by
  have hx := turns_interior hθ hn ℓ n
  have hz := bayesAngle_interior hθ ℓ 1
  rw [← forecast_bayesAngle hθ]
  refine ⟨kl_nonneg (Ioo_subset_Icc_self (interior hx)) (interior hz),
    (kl_le_odds_error hx hz).trans ?_⟩
  have he := pow_le_pow_left₀ (abs_nonneg _) (halfLogOdds_error hθ hn fit) 2
  rw [sq_abs] at he
  refine (div_le_div_of_nonneg_right he (by norm_num : (0 : ℝ) ≤ 2)).trans_eq ?_
  rw [div_pow, ← pow_mul, div_div, mul_comm _ (2 : ℝ)]

theorem uniform_cost_of_posterior (hθ : θ ∈ Ioo 0 (π / 2)) (hn : 0 < n)
    (hp : ℓ ∈ evidenceRange (bayes (forecast θ) ℓ 1)) :
    kl (forecast (turns θ ℓ n n)) (bayes (forecast θ) ℓ 1) ∈
      Icc 0 ((|ℓ| / 2)^4 / (2 * (2 * (n : ℝ) - 1)^2)) :=
  uniform_cost_bound hθ hn (targetsFit_of_posterior hθ hn hp)

namespace Control
open FiniteHorizon
open Gibbs (klSum)

variable {P : Matrix (Fin 2) (Fin 2) ℝ} {c : Fin 2 → ℝ} {T : ℕ}

/-- Check each exact Doob row once, independently of the turn count. -/
def PosteriorFits (P : Matrix (Fin 2) (Fin 2) ℝ) (c : Fin 2 → ℝ) (T : ℕ) : Prop :=
  ∀ m < T, ∀ i, evidence P c m ∈ evidenceRange (doob P c m i 0)

private theorem posterior_row (hp : Stochastic P) (pos : ∀ i j, 0 < P i j)
    (c : Fin 2 → ℝ) (m : ℕ) (i : Fin 2) :
    doob P c m i 0 = bayes (forecast (start P i)) (evidence P c m) 1 := by
  rw [(start_spec hp pos i).2, doob_row hp c m i]
  rfl

theorem fits_of_posterior (hp : Stochastic P) (pos : ∀ i j, 0 < P i j)
    (hn : 0 < n) (h : PosteriorFits P c T) : Fits P c T n := by
  intro m hm i
  apply targetsFit_of_posterior (start_spec hp pos i).1 hn
  rw [← posterior_row hp pos c m i]
  exact h m hm i

theorem unbounded_fits_iff (hp : Stochastic P) (pos : ∀ i j, 0 < P i j) :
    (∀ N : ℕ, ∃ n ≥ N, Fits P c T n) ↔ PosteriorFits P c T := by
  refine ⟨?_, fun h N => ⟨N+1, Nat.le_succ _, fits_of_posterior hp pos (Nat.succ_pos _) h⟩⟩
  intro h m hm i
  rw [posterior_row hp pos c m i]
  apply posterior_of_unbounded_targetsFit (start_spec hp pos i).1
  intro N
  obtain ⟨n, hn, fit⟩ := h N
  exact ⟨n, hn, fun k hk => fit m hm i k hk⟩

theorem all_fits_iff (hp : Stochastic P) (pos : ∀ i j, 0 < P i j) :
    (∀ n : ℕ, 0 < n → Fits P c T n) ↔ PosteriorFits P c T :=
  ⟨fun h => (unbounded_fits_iff hp pos).mp fun N => ⟨N+1, Nat.le_succ _, h _ (Nat.succ_pos _)⟩,
    fun h _ hn => fits_of_posterior hp pos hn h⟩

theorem uniform_row_bound (hp : Stochastic P) (pos : ∀ i j, 0 < P i j) (hn : 0 < n)
    (m : ℕ) (s : Fin 2) (fit : TargetsFit (start P s) (evidence P c m) n) :
    klSum (policy P c n m s) (doob P c m s) ≤
      (|evidence P c m| / 2)^4 / (2 * (2 * (n : ℝ) - 1)^2) := by
  obtain ⟨hs, prior⟩ := start_spec hp pos s
  have h := (uniform_cost_bound hs hn fit).2
  rw [prior] at h
  rw [doob_row hp c m s]
  simpa only [klSum, policy, Fin.sum_univ_two, Matrix.cons_val_zero,
    Matrix.cons_val_one, ForgettingBit.kl] using h

/-- Both rows use the same log ratio at a given time. The coefficient
requires just one term per decision and is zero for neutral evidence. -/
def evidenceSum (P : Matrix (Fin 2) (Fin 2) ℝ) (c : Fin 2 → ℝ) (T : ℕ) : ℝ :=
  ∑ t : Fin T, (|evidence P c (remaining t)| / 2)^4

theorem evidenceSum_le (hp : Stochastic P) (pos : ∀ i j, 0 < P i j) (hn : 0 < n)
    (fit : Fits P c T n) : evidenceSum P c T ≤ (T : ℝ) := by
  calc
    _ ≤ ∑ _t : Fin T, (1 : ℝ) := by
      apply Finset.sum_le_sum
      intro t _
      have h := fit (remaining t) (remaining_lt t) 0 0 hn
      rw [turns] at h
      exact pow_le_one₀ (by positivity) (half_evidence_le_one (start_spec hp pos 0).1 h)
    _ = _ := by simp

/-- Quantitative upper bound before replacing the evidence sum by T. -/
theorem uniform_excess_bound (hp : Stochastic P) (pos : ∀ i j, 0 < P i j) (hn : 0 < n)
    (fit : Fits P c T n) (s : Fin 2) :
    controlCost P c T s (policy P c n) - value P c T s ∈
      Icc 0 (evidenceSum P c T / (2 * (2 * (n : ℝ) - 1)^2)) := by
  have hK := valid P c T n
  refine ⟨sub_nonneg.mpr (optimal_policy hp pos hK c s).1, ?_⟩
  rw [evidenceSum, Finset.sum_div]
  exact excess_le_of_row_bound hp pos hK c s
    (fun m => (|evidence P c m| / 2)^4 / (2 * (2 * (n : ℝ) - 1)^2))
    (fun m hm i => uniform_row_bound hp pos hn m i (fit m hm i))

theorem uniform_path_kl_bound (hp : Stochastic P) (pos : ∀ i j, 0 < P i j) (hn : 0 < n)
    (fit : Fits P c T n) (s : Fin 2) :
    klSum (law T (policy P c n) s) (law T (doob P c) s) ∈
      Icc 0 (evidenceSum P c T / (2 * (2 * (n : ℝ) - 1)^2)) := by
  rw [← (excess hp pos (valid P c T n) c s).1]
  exact uniform_excess_bound hp pos hn fit s

/-- Uniform over all positive two-state models for which this n fits. -/
theorem horizon_bound (hp : Stochastic P) (pos : ∀ i j, 0 < P i j) (hn : 0 < n)
    (fit : Fits P c T n) (s : Fin 2) :
    controlCost P c T s (policy P c n) - value P c T s ∈
      Icc 0 ((T : ℝ) / (2 * (2 * (n : ℝ) - 1)^2)) := by
  have h := uniform_excess_bound hp pos hn fit s
  exact ⟨h.1, h.2.trans (div_le_div_of_nonneg_right (evidenceSum_le hp pos hn fit) (by positivity))⟩

end Control
end RRule
end
end Equus

#print axioms Equus.PriceCurvature.kl_le_half_sq
#print axioms Equus.RRule.halfLogOdds_error
#print axioms Equus.RRule.uniform_cost_bound
#print axioms Equus.RRule.uniform_cost_of_posterior
#print axioms Equus.RRule.Control.all_fits_iff
#print axioms Equus.RRule.Control.unbounded_fits_iff
#print axioms Equus.RRule.Control.uniform_excess_bound
#print axioms Equus.RRule.Control.uniform_path_kl_bound
#print axioms Equus.RRule.Control.horizon_bound
