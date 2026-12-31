import Equus.BayesianConvergence
import Equus.BoostControl

/-!
# The cost of approximating a Bayesian transition

Use n matched R-rule turns for one observation. A first-order forecast
error bound gives a quadratic upper bound on the cost in nats. For a
two-state control problem, use the passive row as the prior and the
backward weights as likelihoods. T counts decisions, n counts turns per
decision. The path estimate holds for the law induced by those turns.
-/

namespace Equus
noncomputable section

open Real Set Filter
open scoped Asymptotics

namespace ForgettingBit

private theorem log_term_le {x y : ℝ} (hx : 0 ≤ x) (hy : 0 < y) :
    x * log (x / y) ≤ x * (x / y - 1) := by
  rcases hx.eq_or_lt with h | h
  · simp [← h]
  exact mul_le_mul_of_nonneg_left (log_le_sub_one_of_pos (div_pos h hy)) hx

/-- The binary KL is at most the Pearson chi-squared divergence.
A deterministic candidate is allowed, but the reference is interior. -/
theorem kl_le_quadratic {p q : ℝ} (hp : p ∈ Icc (0 : ℝ) 1) (hq : q ∈ Ioo (0 : ℝ) 1) :
    kl p q ≤ (p - q)^2 / (q * (1 - q)) := by
  have hq' := sub_pos.mpr hq.2
  refine (add_le_add (log_term_le hp.1 hq.1)
    (log_term_le (sub_nonneg.mpr hp.2) hq')).trans_eq ?_
  have h := hq.1
  field_simp
  ring

end ForgettingBit

namespace RRule
open GeometricAllowance (forecast)
open ForgettingBit (kl kl_nonneg kl_le_quadratic)

variable {θ ℓ : ℝ} {n : ℕ}

/-- The numerator in the forecast error bound, squared and divided by
the posterior variance. This coefficient is independent of n. -/
def costFactor (q ℓ : ℝ) : ℝ :=
  (|ℓ| / 16 * (exp (|ℓ| / 2) - 1))^2 / (q * (1 - q))

theorem bayes_interior {p : ℝ} (hp : p ∈ Ioo (0 : ℝ) 1) (ℓ : ℝ) :
    bayes p ℓ 1 ∈ Ioo (0 : ℝ) 1 := by
  have a := mul_pos hp.1 (exp_pos (1 * ℓ))
  have b := sub_pos.mpr hp.2
  exact ⟨div_pos a (add_pos a b), (div_lt_one (add_pos a b)).mpr (lt_add_of_pos_right _ b)⟩

/-- Only the final forecast is charged. The n intermediate turns all
belong to the same decision. -/
theorem bayesian_cost_bound (hθ : θ ∈ Ioo 0 (π / 2)) (hn : 0 < n)
    (fit : TargetsFit θ ℓ n) :
    let q := bayes (forecast θ) ℓ 1
    kl (forecast (turns θ ℓ n n)) q ∈ Icc 0 (costFactor q ℓ / (n : ℝ)^2) := by
  dsimp only
  have hp := Ioo_subset_Icc_self (interior (turns_interior hθ hn ℓ n))
  have hq := bayes_interior (interior hθ) ℓ
  have he := pow_le_pow_left₀ (abs_nonneg _) (bayesian_error_bound hθ hn fit) 2
  rw [sq_abs] at he
  refine ⟨kl_nonneg hp hq, (kl_le_quadratic hp hq).trans ?_⟩
  refine (div_le_div_of_nonneg_right he (mul_pos hq.1 (sub_pos.mpr hq.2)).le).trans_eq ?_
  unfold costFactor
  ring

private theorem quadratic_rate {f : ℕ → ℝ} {C : ℝ}
    (h : ∀ᶠ n : ℕ in atTop, f n ∈ Icc 0 (C / (n : ℝ)^2)) :
    f =O[atTop] (fun n : ℕ => 1 / (n : ℝ)^2) := by
  refine Asymptotics.isBigO_iff.mpr ⟨C, ?_⟩
  filter_upwards [h] with n hn
  rw [Real.norm_eq_abs, abs_of_nonneg hn.1, Real.norm_eq_abs,
    abs_of_nonneg (by positivity : 0 ≤ 1 / (n : ℝ)^2), ← mul_div_assoc, mul_one]
  exact hn.2

theorem bayesian_cost_rate (hθ : θ ∈ Ioo 0 (π / 2))
    (fit : ∀ᶠ n : ℕ in atTop, TargetsFit θ ℓ n) :
    (fun n => kl (forecast (turns θ ℓ n n)) (bayes (forecast θ) ℓ 1))
      =O[atTop] (fun n : ℕ => 1 / (n : ℝ)^2) := by
  apply quadratic_rate (C := costFactor (bayes (forecast θ) ℓ 1) ℓ)
  filter_upwards [eventually_gt_atTop 0, fit] with n hn hnfit
  exact bayesian_cost_bound hθ hn hnfit

namespace Urn

theorem cost_factor : costFactor (1/2) evidence = (log 4)^2 / 64 := by
  have h : log 4 / 2 = log 2 := by
    rw [show (4 : ℝ) = 2 ^ 2 by norm_num, log_pow]
    push_cast
    ring
  rw [costFactor, evidence, abs_neg, abs_of_pos (log_pos (by norm_num : (1 : ℝ) < 4)),
    h, exp_log (by norm_num)]
  ring

/-- In the flash example every subdivision fits and q is exactly half. -/
theorem cost_bound (hn : 0 < n) :
    kl (forecast (turns start evidence n n)) (1/2) ∈
      Icc 0 ((log 4)^2 / (64 * (n : ℝ)^2)) := by
  have hs : start ∈ Ioo 0 (π / 2) :=
    ⟨arctan_pos.mpr (by norm_num), arctan_lt_pi_div_two _⟩
  have h := bayesian_cost_bound hs hn (targets_fit hn)
  dsimp only at h
  rwa [prior, posterior, cost_factor, div_div] at h

end Urn
end RRule

namespace FiniteHorizon
open Gibbs (klSum)

/-- A uniform bound at each time suffices. The expectation is taken under
the candidate policy and does not introduce a factor for the number of paths. -/
theorem excess_le_of_row_bound {S : Type*} [Fintype S] [DecidableEq S]
    {P : Matrix S S ℝ} (hp : Stochastic P) (pos : ∀ i j, 0 < P i j)
    {T : ℕ} {K : Policy S} (hK : Valid T K) (c : S → ℝ) (s : S) (B : ℕ → ℝ)
    (hB : ∀ m < T, ∀ i, klSum (K m i) (doob P c m i) ≤ B m) :
    controlCost P c T s K - value P c T s ≤ ∑ t : Fin T, B (remaining t) := by
  obtain ⟨gap, chain⟩ := excess hp pos hK c s
  rw [gap, chain]
  refine Finset.sum_le_sum fun t _ => ?_
  have hw := law_mem hK s
  calc
    _ ≤ ∑ w : Path S T, law T K s w * B (remaining t) :=
      Finset.sum_le_sum fun w _ =>
        mul_le_mul_of_nonneg_left (hB _ (remaining_lt t) (source s w t)) (hw.1 w)
    _ = _ := by rw [← Finset.sum_mul, hw.2, one_mul]

end FiniteHorizon

namespace RRule.Control
open FiniteHorizon
open GeometricAllowance (forecast)
open Gibbs (klSum)

variable {P : Matrix (Fin 2) (Fin 2) ℝ} {c : Fin 2 → ℝ} {T n : ℕ}

/-- Each decision starts from the passive row at the current state. -/
def start (P : Matrix (Fin 2) (Fin 2) ℝ) (s : Fin 2) : ℝ := arccos (√(P s 0))

/-- m moves remain after this decision. -/
def evidence (P : Matrix (Fin 2) (Fin 2) ℝ) (c : Fin 2 → ℝ) (m : ℕ) : ℝ :=
  log (Z P c m 0 / Z P c m 1)

def policy (P : Matrix (Fin 2) (Fin 2) ℝ) (c : Fin 2 → ℝ) (n : ℕ) : Policy (Fin 2) :=
  fun m s =>
    let p := forecast (turns (start P s) (evidence P c m) n n)
    ![p, 1 - p]

def Fits (P : Matrix (Fin 2) (Fin 2) ℝ) (c : Fin 2 → ℝ) (T n : ℕ) : Prop :=
  ∀ m < T, ∀ s, TargetsFit (start P s) (evidence P c m) n

theorem valid (P : Matrix (Fin 2) (Fin 2) ℝ) (c : Fin 2 → ℝ) (T n : ℕ) :
    Valid T (policy P c n) := by
  intro m _ s
  constructor
  · intro i
    fin_cases i
    · exact sq_nonneg _
    · exact sub_nonneg.mpr (cos_sq_le_one _)
  · simp [policy, Fin.sum_univ_two]

theorem start_spec (hp : Stochastic P) (pos : ∀ i j, 0 < P i j) (s : Fin 2) :
    start P s ∈ Ioo 0 (π / 2) ∧ forecast (start P s) = P s 0 := by
  have sum : P s 0 + P s 1 = 1 := by simpa [Fin.sum_univ_two] using (hp s).2
  have lo := sqrt_pos.mpr (pos s 0)
  have hi : √(P s 0) < 1 := (sqrt_lt' zero_lt_one).mpr (by linarith [pos s 1])
  exact ⟨⟨arccos_pos.mpr hi, arccos_lt_pi_div_two.mpr lo⟩, by
    rw [forecast, start, cos_arccos (by linarith) hi.le, sq_sqrt (pos s 0).le]⟩

/-- The exact reference is the optimal boost of the same passive row. -/
theorem doob_row (hp : Stochastic P) (c : Fin 2 → ℝ) (m : ℕ) (s : Fin 2) :
    let q := bayes (P s 0) (evidence P c m) 1
    doob P c m s = ![q, 1 - q] := by
  have ht : 0 < (Support.Control.row hp s).total := by
    rw [Support.Control.row_total]; norm_num
  have hr : (Support.Control.row hp s).prob = P s 0 := by
    rw [Support.prob_of_pos _ ht, Support.Control.row_total, div_one]
    rfl
  rw [← Support.Control.policy_eq_doob hp]
  simp only [Support.Control.policy, Support.prob_boost _ ht, hr, evidence]

def rowFactor (P : Matrix (Fin 2) (Fin 2) ℝ) (c : Fin 2 → ℝ) (m : ℕ) (s : Fin 2) : ℝ :=
  costFactor (bayes (P s 0) (evidence P c m) 1) (evidence P c m)

theorem row_bound (hp : Stochastic P) (pos : ∀ i j, 0 < P i j) (hn : 0 < n)
    (m : ℕ) (s : Fin 2) (fit : TargetsFit (start P s) (evidence P c m) n) :
    klSum (policy P c n m s) (doob P c m s) ≤ rowFactor P c m s / (n : ℝ)^2 := by
  obtain ⟨hs, prior⟩ := start_spec hp pos s
  have h := (bayesian_cost_bound hs hn fit).2
  rw [prior] at h
  rw [doob_row hp c m s]
  simpa only [klSum, policy, Fin.sum_univ_two, Matrix.cons_val_zero,
    Matrix.cons_val_one, rowFactor, ForgettingBit.kl] using h

/-- Sum the larger of the two state coefficients at each decision. -/
def pathFactor (P : Matrix (Fin 2) (Fin 2) ℝ) (c : Fin 2 → ℝ) (T : ℕ) : ℝ :=
  ∑ t : Fin T, max (rowFactor P c (remaining t) 0) (rowFactor P c (remaining t) 1)

/-- The full expected excess above the Four Equations optimum is bounded
for every feasible subdivision, including a horizon of zero decisions. -/
theorem excess_bound (hp : Stochastic P) (pos : ∀ i j, 0 < P i j) (hn : 0 < n)
    (fit : Fits P c T n) (s : Fin 2) :
    controlCost P c T s (policy P c n) - value P c T s ∈
      Icc 0 (pathFactor P c T / (n : ℝ)^2) := by
  have hK := valid P c T n
  refine ⟨sub_nonneg.mpr (optimal_policy hp pos hK c s).1, ?_⟩
  rw [pathFactor, Finset.sum_div]
  refine excess_le_of_row_bound hp pos hK c s
    (fun m => max (rowFactor P c m 0) (rowFactor P c m 1) / (n : ℝ)^2) ?_
  intro m hm i
  refine (row_bound hp pos hn m i (fit m hm i)).trans
    (div_le_div_of_nonneg_right ?_ (sq_nonneg _))
  fin_cases i
  · exact le_max_left _ _
  · exact le_max_right _ _

/-- The same bound controls the KL of entire paths, in candidate-to-optimum order. -/
theorem path_kl_bound (hp : Stochastic P) (pos : ∀ i j, 0 < P i j) (hn : 0 < n)
    (fit : Fits P c T n) (s : Fin 2) :
    klSum (law T (policy P c n) s) (law T (doob P c) s) ∈
      Icc 0 (pathFactor P c T / (n : ℝ)^2) := by
  rw [← (excess hp pos (valid P c T n) c s).1]
  exact excess_bound hp pos hn fit s

theorem excess_rate (hp : Stochastic P) (pos : ∀ i j, 0 < P i j)
    (fit : ∀ᶠ n : ℕ in atTop, Fits P c T n) (s : Fin 2) :
    (fun n => controlCost P c T s (policy P c n) - value P c T s)
      =O[atTop] (fun n : ℕ => 1 / (n : ℝ)^2) := by
  apply quadratic_rate (C := pathFactor P c T)
  filter_upwards [eventually_gt_atTop 0, fit] with n hn hnfit
  exact excess_bound hp pos hn hnfit s

end RRule.Control
end
end Equus

#print axioms Equus.ForgettingBit.kl_le_quadratic
#print axioms Equus.RRule.bayesian_cost_bound
#print axioms Equus.RRule.bayesian_cost_rate
#print axioms Equus.RRule.Urn.cost_bound
#print axioms Equus.FiniteHorizon.excess_le_of_row_bound
#print axioms Equus.RRule.Control.excess_bound
#print axioms Equus.RRule.Control.path_kl_bound
#print axioms Equus.RRule.Control.excess_rate
