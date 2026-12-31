import Equus.UniformBayesianCost

/-!
# Two observers see the same flash

The likelihood ratio is 1/4 for both observers. A prior of 4/5 passes
the posterior test. A prior of 3/5 passes the initial test but fails on
the second of two turns. No rounded angle or numerical oracle is used.
-/

namespace Equus.RRule.Check
noncomputable section

open Real Set
open GeometricAllowance (forecast)
open Urn (evidence)

private theorem flash : evidence = -2 * log 2 := by
  rw [Urn.evidence, show (4 : ℝ) = 2^2 by norm_num, log_pow]
  push_cast
  ring

/-- Reprove feasibility for the first observer using only the posterior. -/
theorem eighty_all : ∀ n : ℕ, 0 < n → TargetsFit Urn.start evidence n := by
  have hx : Urn.start ∈ Ioo 0 (π / 2) :=
    ⟨arctan_pos.mpr (by norm_num), arctan_lt_pi_div_two _⟩
  rw [all_targetsFit_iff hx, Urn.prior, Urn.posterior, flash, evidenceRange, mem_Icc]
  have h : (0.7 : ℝ) ≤ √(1/2) := (le_sqrt (by norm_num) (by norm_num)).mpr (by norm_num)
  constructor <;> linarith [log_two_lt_d9, log_two_gt_d9, sqrt_nonneg (1 - 1/2)]

def sixty : ℝ := arctan (√(2/3))

private theorem sixty_mem : sixty ∈ Ioo 0 (π / 2) :=
  ⟨arctan_pos.mpr (by positivity), arctan_lt_pi_div_two _⟩

theorem sixty_prior : forecast sixty = 3 / 5 := by
  rw [forecast, sixty, cos_sq_arctan, sq_sqrt (by norm_num)]
  norm_num

theorem sixty_posterior : bayes (forecast sixty) evidence 1 = 3 / 11 := by
  rw [sixty_prior, bayes, Urn.evidence, one_mul, exp_neg, exp_log (by norm_num)]
  norm_num

theorem sixty_one : TargetsFit sixty evidence 1 := by
  intro j hj
  have h : (0.7 : ℝ) ≤ √(3/5) := (le_sqrt (by norm_num) (by norm_num)).mpr (by norm_num)
  rw [show j = 0 by omega, turns, sixty_prior, evidenceRange, mem_Icc, flash]
  constructor <;> linarith [log_two_lt_d9, log_two_gt_d9, sqrt_nonneg (1 - 3/5)]

theorem sixty_fails_test : ¬ (∀ N : ℕ, ∃ n ≥ N, TargetsFit sixty evidence n) := by
  rw [unbounded_targetsFit_iff sixty_mem, sixty_posterior, flash, evidenceRange, mem_Icc]
  have h : √(3/11) ≤ (0.6 : ℝ) := (sqrt_le_iff).mpr (by norm_num)
  rintro ⟨a, _⟩
  linarith [log_two_gt_d9]

/-- Cosine drops at least at its initial rate in this quadrant.
The first of two turns therefore leaves less room than log 2. -/
theorem sixty_two : ¬ TargetsFit sixty evidence 2 := by
  intro fit
  let z := turns sixty evidence 2 1
  have hz : z ∈ Ioo 0 (π / 2) := turns_interior sixty_mem (by decide) _ _
  have d : z - sixty = log 2 / 2 * (sin sixty * cos sixty) := by
    unfold z
    rw [turns_succ (k := 0) sixty_mem (by decide : 0 < 2) (fit 0 (by decide)),
      turns, velocity, flash, sin_two_mul]
    push_cast
    ring
  have hs := sin_pos_of_pos_of_lt_pi sixty_mem.1 (by linarith [sixty_mem.2, pi_pos])
  have hc := cos_pos_of_mem_Ioo (x := sixty) ⟨by linarith [sixty_mem.1, pi_pos], sixty_mem.2⟩
  have hl := log_pos (by norm_num : (1 : ℝ) < 2)
  have hlt : sixty < z := by
    rw [← sub_pos, d]
    positivity
  obtain ⟨u, hu, eq⟩ := exists_hasDerivAt_eq_slope cos (fun v => -sin v) hlt
    continuous_cos.continuousOn (fun v _ => hasDerivAt_cos v)
  have hsin := sin_le_sin_of_le_of_le_pi_div_two
    (by linarith [sixty_mem.1, pi_pos] : -(π / 2) ≤ sixty) (hu.2.le.trans hz.2.le) hu.1.le
  have hdrop : cos z ≤ cos sixty - sin sixty * (z - sixty) := by
    rw [eq_div_iff (sub_pos.mpr hlt).ne'] at eq
    linarith only [eq, mul_le_mul_of_nonneg_right hsin (sub_pos.mpr hlt).le]
  have sq : sin sixty ^ 2 = 2 / 5 := by rw [← blue, sixty_prior]; norm_num
  have hc' : cos sixty ≤ 0.78 := by
    have a : cos sixty ^ 2 = 3 / 5 := sixty_prior
    nlinarith
  have h : cos z ≤ (1 - log 2 / 5) * cos sixty := by
    rw [d] at hdrop
    refine hdrop.trans_eq ?_
    linear_combination -(log 2 * cos sixty / 2) * sq
  have small := h.trans (mul_le_mul_of_nonneg_left hc' (by linarith [log_two_lt_d9]))
  have need : -evidence / 2 ≤ cos z := ((evidenceRange_angle hz).mp (fit 1 (by decide))).2
  rw [flash] at need
  linarith only [need, small, log_two_gt_d9]

-- Reverse the flash and exchange red and blue. The posterior is again fair.
example {x : ℝ} (hx : x ∈ Ioo 0 (π / 2)) (hp : forecast x = 1/5) :
    ∀ n : ℕ, 0 < n → TargetsFit x (-evidence) n := by
  have hq : bayes (1/5) (-evidence) 1 = 1 / 2 := by
    rw [bayes, Urn.evidence, neg_neg, one_mul, exp_log (by norm_num)]
    norm_num
  rw [all_targetsFit_iff hx, hp, hq, flash, evidenceRange, mem_Icc]
  have h : (0.7 : ℝ) ≤ √(1 - 1/2) := (le_sqrt (by norm_num) (by norm_num)).mpr (by norm_num)
  constructor <;> linarith [log_two_lt_d9, log_two_gt_d9, sqrt_nonneg (1/2)]

-- Either endpoint of the posterior interval is included.
example {θ ℓ : ℝ} (hx : θ ∈ Ioo 0 (π / 2))
    (h : ℓ = -2 * √(bayes (forecast θ) ℓ 1) ∨ ℓ = 2 * √(1 - bayes (forecast θ) ℓ 1)) :
    ∀ n : ℕ, 0 < n → TargetsFit θ ℓ n := by
  rw [all_targetsFit_iff hx, evidenceRange, mem_Icc]
  have a := sqrt_nonneg (bayes (forecast θ) ℓ 1)
  have b := sqrt_nonneg (1 - bayes (forecast θ) ℓ 1)
  rcases h with e | e <;> constructor <;> linarith

-- A feasible turn is still covered even when the posterior test fails.
example : ForgettingBit.kl (forecast (turns sixty evidence 1 1)) (3/11) ≤ (log 2)^4 / 2 := by
  have h := (uniform_cost_bound sixty_mem (by decide) sixty_one).2
  rw [sixty_posterior] at h
  have he : |evidence| / 2 = log 2 := by
    rw [flash, abs_of_neg (by linarith [log_two_gt_d9] : -2 * log 2 < 0)]
    ring
  rw [he] at h
  norm_num at h
  exact h

-- The empty horizon has no targets and incurs no excess.
open FiniteHorizon in
example {P : Matrix (Fin 2) (Fin 2) ℝ} (hp : Stochastic P) (pos : ∀ i j, 0 < P i j)
    (c : Fin 2 → ℝ) {n : ℕ} (hn : 0 < n) (s : Fin 2) :
    controlCost P c 0 s (Control.policy P c n) = value P c 0 s := by
  have h : Control.PosteriorFits P c 0 := fun m hm => (Nat.not_lt_zero m hm).elim
  have b := Control.horizon_bound hp pos hn (Control.fits_of_posterior hp pos hn h) s
  simp at b
  exact sub_eq_zero.mp b

end
end Equus.RRule.Check

#print axioms Equus.RRule.Check.eighty_all
#print axioms Equus.RRule.Check.sixty_one
#print axioms Equus.RRule.Check.sixty_fails_test
#print axioms Equus.RRule.Check.sixty_two
