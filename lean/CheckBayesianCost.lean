import Equus.BayesianCost
import Equus.TwoDrawUrn

/-!
# Full control cost of the urn with replacement

Every draw is 80/20. Only the final draw supplies evidence. Check the
finite-horizon bound at zero decisions and at every positive horizon,
including the two-draw example. Run with lake env lean CheckBayesianCost.lean.
-/

namespace Equus.RRule.Control.Check
noncomputable section
open Real Set FiniteHorizon
open GeometricAllowance (forecast)
open TwoDrawUrn (Colour urn urn_mem urn_pos flash terminal)

-- Zero candidate masses are legal in the scalar estimate.
example : ForgettingBit.kl 0 (1/2) ≤ 1 := by
  have h := ForgettingBit.kl_le_quadratic (p := 0) (q := 1/2)
    (by constructor <;> norm_num) (by constructor <;> norm_num)
  norm_num at h
  exact h

def replacement : Matrix Colour Colour ℝ := Matrix.of fun _ => urn

theorem stochastic : Stochastic replacement := fun _ => urn_mem
theorem positive : ∀ i j, 0 < replacement i j := fun _ => urn_pos

theorem initial_angle (s : Colour) : start replacement s = Urn.start := by
  have hs : Urn.start ∈ Icc 0 (π / 2) :=
    ⟨(arctan_pos.mpr (by norm_num : (0 : ℝ) < 1/2)).le, (arctan_lt_pi_div_two _).le⟩
  change arccos (√((4:ℝ)/5)) = Urn.start
  rw [← Urn.prior, (coordinates hs).1, arccos_cos hs.1 (by linarith [hs.2, pi_pos])]

theorem last_evidence : evidence replacement terminal 0 = Urn.evidence := by
  have weight (j : Colour) : Z replacement terminal 0 j = flash j := by
    have pos : 0 < flash j := by fin_cases j <;> norm_num [flash]
    simp [Z, terminal, exp_log pos]
  rw [evidence, weight, weight, show flash 0 / flash 1 = (4:ℝ)⁻¹ by norm_num [flash],
    log_inv, Urn.evidence]

theorem early_evidence (m : ℕ) : evidence replacement terminal (m+1) = 0 := by
  have eq : Z replacement terminal (m+1) 0 = Z replacement terminal (m+1) 1 := by
    rw [Z_succ, Z_succ]
    rfl
  rw [evidence, eq, div_self (Z_pos stochastic terminal (m+1) 1).ne', log_one]

/-- The controller really leaves every earlier draw alone. -/
theorem earlier_draw (n m : ℕ) (s : Colour) :
    policy replacement terminal n (m+1) s = urn := by
  have stationary (k : ℕ) : turns Urn.start 0 n k = Urn.start := by
    induction k with
    | zero => rfl
    | succ k ih => simp [turns, ih, GeometricAllowance.update, target]
  simp only [policy, initial_angle, early_evidence, stationary, Urn.prior]
  norm_num [urn]

/-- No feasibility assumption remains for this example. -/
theorem fits {n : ℕ} (hn : 0 < n) (T : ℕ) : Fits replacement terminal T n := by
  intro m _ s
  rw [initial_angle]
  cases m with
  | zero => rw [last_evidence]; exact Urn.targets_fit hn
  | succ m =>
    rw [early_evidence]
    intro k _
    exact ⟨mul_nonpos_of_nonpos_of_nonneg (by norm_num) (sqrt_nonneg _),
      mul_nonneg (by norm_num) (sqrt_nonneg _)⟩

theorem last_factor (s : Colour) :
    rowFactor replacement terminal 0 s = (log 4)^2 / 64 := by
  rw [rowFactor, last_evidence, show replacement s 0 = 4/5 from rfl,
    Urn.posterior, Urn.cost_factor]

theorem early_factor (m : ℕ) (s : Colour) :
    rowFactor replacement terminal (m+1) s = 0 := by
  simp [rowFactor, early_evidence, costFactor]

/-- Only the last decision contributes, however many draws precede it. -/
theorem path_factor (T : ℕ) :
    pathFactor replacement terminal (T+1) = (log 4)^2 / 64 := by
  unfold pathFactor
  induction T with
  | zero => simp [last_factor]
  | succ T ih =>
    rw [Fin.sum_univ_succ]
    simp only [remaining_zero, remaining_succ, early_factor, max_self, zero_add]
    exact ih

example {n : ℕ} (hn : 0 < n) (s : Colour) :
    controlCost replacement terminal 0 s (policy replacement terminal n) =
      value replacement terminal 0 s := by
  have h := excess_bound stochastic positive hn (fits hn 0) s
  simp [pathFactor] at h
  exact sub_eq_zero.mp h

theorem urn_excess {n : ℕ} (hn : 0 < n) (s : Colour) (T : ℕ) :
    controlCost replacement terminal (T+1) s (policy replacement terminal n) -
      value replacement terminal (T+1) s ∈ Icc 0 ((log 4)^2 / (64 * (n : ℝ)^2)) := by
  have h := excess_bound stochastic positive hn (fits hn (T+1)) s
  rwa [path_factor, div_div] at h

/-- A concrete budget in nats for the original two-draw control problem. -/
theorem nine_turns {n : ℕ} (hn : 9 ≤ n) (s : Colour) :
    controlCost replacement terminal 2 s (policy replacement terminal n) -
      value replacement terminal 2 s < 0.0004 := by
  refine (urn_excess (n := n) (by omega) s 1).2.trans_lt ?_
  have hn' : (9 : ℝ) ≤ n := by exact_mod_cast hn
  have hlog : log 4 < 1.4 := by
    rw [show (4 : ℝ) = 2 ^ 2 by norm_num, log_pow]
    push_cast
    linarith [log_two_lt_d9]
  have hsq := pow_le_pow_left₀ (log_pos (by norm_num : (1 : ℝ) < 4)).le hlog.le 2
  have hmin := pow_le_pow_left₀ (by norm_num : (0 : ℝ) ≤ 9) hn' 2
  rw [div_lt_iff₀ (by linarith : 0 < 64 * (n : ℝ)^2)]
  linarith

end
end Equus.RRule.Control.Check

#print axioms Equus.RRule.Control.Check.earlier_draw
#print axioms Equus.RRule.Control.Check.urn_excess
#print axioms Equus.RRule.Control.Check.nine_turns
