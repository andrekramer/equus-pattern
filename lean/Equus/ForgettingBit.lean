import Equus.GeometricAllowance
import Mathlib.Analysis.SpecialFunctions.Log.Basic

/-!
# The control cost of forgetting one bit

A fair cue selects one of two complementary target rows. Only the saved
record reaches the controller. Its output is the probability of choosing
red, so it may randomise even if the record is constant. Costs are in nats.
The target rows are strictly positive. The controller may use either endpoint.
-/

namespace Equus.ForgettingBit
noncomputable section

open Real Set
open GeometricAllowance (gain original_gain)

variable {k p : ℝ}

/-- Bernoulli KL from the chosen row to the target. Zero mass contributes zero. -/
def kl (k p : ℝ) : ℝ :=
  k * log (k / p) + (1 - k) * log ((1 - k) / (1 - p))

private theorem complement (hp : p ∈ Ioo (0 : ℝ) 1) : 1 - p ∈ Ioo (0 : ℝ) 1 :=
  ⟨sub_pos.mpr hp.2, sub_lt_self _ hp.1⟩

private theorem fair : (1 / 2 : ℝ) ∈ Ioo (0 : ℝ) 1 := by
  constructor <;> norm_num

-- Split the logarithm only when the numerator is nonzero.
private theorem split_term (x : ℝ) {y : ℝ} (hy : 0 < y) :
    x * log (x / y) = x * (log x - log y) := by
  by_cases hx : x = 0
  · simp [hx]
  · rw [log_div hx hy.ne']

private theorem expand (k : ℝ) (hp : p ∈ Ioo (0 : ℝ) 1) :
    kl k p = k * (log k - log p) + (1 - k) * (log (1 - k) - log (1 - p)) := by
  rw [kl, split_term _ hp.1, split_term _ (complement hp).1]

-- Apply strict log concavity to y / x. At x = 0 the inequality is -y < 0.
private theorem strict_term {x y : ℝ} (hx : 0 ≤ x) (hy : 0 < y) (hne : x ≠ y) :
    x - y < x * log (x / y) := by
  rcases hx.eq_or_lt with h | h
  · subst x
    simpa using hy
  have ne : y / x ≠ 1 := fun e => hne ((div_eq_one_iff_eq h.ne').mp e).symm
  have lt := mul_lt_mul_of_pos_left (log_lt_sub_one_of_pos (div_pos hy h) ne) h
  rw [log_div hy.ne' h.ne', show x * (y / x - 1) = y - x by field_simp] at lt
  rw [log_div h.ne' hy.ne']
  linarith

theorem kl_self (hp : p ∈ Ioo (0 : ℝ) 1) : kl p p = 0 := by
  rw [expand p hp]
  ring

theorem kl_pos (hk : k ∈ Icc (0 : ℝ) 1) (hp : p ∈ Ioo (0 : ℝ) 1) (hne : k ≠ p) :
    0 < kl k p := by
  have a := strict_term hk.1 hp.1 hne
  have b := strict_term (sub_nonneg.mpr hk.2) (complement hp).1
    (fun e => hne (sub_right_injective e))
  unfold kl
  linarith

theorem kl_nonneg (hk : k ∈ Icc (0 : ℝ) 1) (hp : p ∈ Ioo (0 : ℝ) 1) :
    0 ≤ kl k p := by
  rcases eq_or_ne k p with rfl | h
  · exact (kl_self hp).ge
  · exact (kl_pos hk hp h).le

/-- One step from a fair passive row, with terminal costs -log p and -log (1-p). -/
def cost (k p : ℝ) : ℝ :=
  k * (-log p) + (1 - k) * (-log (1 - p)) + kl k (1 / 2)

private theorem log_half : log (1 / 2) = -log 2 := by rw [one_div, log_inv]

/-- The minimum with the cue available is log 2. The excess is exactly KL. -/
theorem cost_eq (k : ℝ) (hp : p ∈ Ioo (0 : ℝ) 1) : cost k p = log 2 + kl k p := by
  rw [cost, expand k fair, expand k hp, show (1 : ℝ) - 1 / 2 = 1 / 2 by norm_num,
    log_half]
  ring

/-- The cue is fair. If the record is the same in both cases, one k must serve both. -/
theorem gain_identity (k : ℝ) (hp : p ∈ Ioo (0 : ℝ) 1) :
    (kl k p + kl k (1 - p)) / 2 = kl k (1 / 2) - log (2 * gain 0 p) := by
  have pos := mul_pos hp.1 (complement hp).1
  rw [expand k hp, expand k (complement hp), expand k fair, sub_sub_cancel,
    show (1 : ℝ) - 1 / 2 = 1 / 2 by norm_num, log_half, original_gain,
    log_mul two_ne_zero (sqrt_pos_of_pos pos).ne', log_sqrt pos.le,
    log_mul hp.1.ne' (complement hp).1.ne']
  ring

/-- Among all shared rows, only the fair one attains the lower bound. -/
theorem shared_optimal_iff (hk : k ∈ Icc (0 : ℝ) 1) (hp : p ∈ Ioo (0 : ℝ) 1) :
    (kl k p + kl k (1 - p)) / 2 = -log (2 * gain 0 p) ↔ k = 1 / 2 := by
  rw [gain_identity k hp]
  constructor
  · intro h
    by_contra ne
    linarith [kl_pos hk fair ne]
  · rintro rfl
    rw [kl_self fair, zero_sub]

/-- The full-information optimum log 2 is subtracted in each case.
The decision rule may be any function of the record, with no access to the cue. -/
def excesses {R : Type*} (a b : R) (p q : ℝ) : Set ℝ :=
  {v | ∃ act : R → ℝ, (∀ r, act r ∈ Icc (0 : ℝ) 1) ∧
    (cost (act a) p + cost (act b) q) / 2 - log 2 = v}

variable {R : Type*} {a b : R}

/-- A single retained bit suffices, for instance a = true and b = false. -/
theorem retained_minimum (hab : a ≠ b) (hp : p ∈ Ioo (0 : ℝ) 1) :
    IsLeast (excesses a b p (1 - p)) 0 := by
  classical
  have hq := complement hp
  constructor
  · refine ⟨fun r => if r = a then p else 1 - p, ?_, ?_⟩
    · intro r
      dsimp only
      split
      · exact Ioo_subset_Icc_self hp
      · exact Ioo_subset_Icc_self hq
    · simp [hab.symm]
      rw [cost_eq p hp, cost_eq _ hq, kl_self hp, kl_self hq]
      ring
  · rintro _ ⟨act, valid, rfl⟩
    rw [cost_eq _ hp, cost_eq _ hq]
    linarith [kl_nonneg (valid a) hp, kl_nonneg (valid b) hq]

/-- The exact extra cost of merging the two records, with an attaining policy. -/
theorem forgotten_minimum (a : R) (hp : p ∈ Ioo (0 : ℝ) 1) :
    IsLeast (excesses a a p (1 - p)) (-log (2 * gain 0 p)) := by
  constructor
  · refine ⟨fun _ => 1 / 2, fun _ => Ioo_subset_Icc_self fair, ?_⟩
    rw [cost_eq _ hp, cost_eq _ (complement hp)]
    linarith [gain_identity (1 / 2) hp, kl_self fair]
  · rintro _ ⟨act, valid, rfl⟩
    rw [cost_eq _ hp, cost_eq _ (complement hp)]
    linarith [gain_identity (act a) hp, kl_nonneg (valid a) fair]

/-- The price is the KL from the fair row to either target. -/
theorem price_eq_kl (hp : p ∈ Ioo (0 : ℝ) 1) :
    -log (2 * gain 0 p) = kl (1 / 2) p := by
  have h := gain_identity (1 / 2) hp
  rw [kl_self fair, zero_sub] at h
  rw [← h]
  simp only [kl, show (1 : ℝ) - 1 / 2 = 1 / 2 by norm_num, sub_sub_cancel]
  ring

theorem price_pos (hp : p ∈ Ioo (0 : ℝ) 1) (hne : p ≠ 1 / 2) :
    0 < -log (2 * gain 0 p) := by
  rw [price_eq_kl hp]
  exact kl_pos (Ioo_subset_Icc_self fair) hp hne.symm

/-- Forgetting is free precisely when the two target rows coincide. -/
theorem free_iff (hp : p ∈ Ioo (0 : ℝ) 1) : -log (2 * gain 0 p) = 0 ↔ p = 1 / 2 := by
  constructor
  · intro zero
    by_contra ne
    exact (price_pos hp ne).ne' zero
  · rintro rfl
    rw [price_eq_kl fair, kl_self fair]

/-- Always choosing a fixed colour pays another log 2 over the best shared row. -/
theorem fixed_colour (hk : k = 0 ∨ k = 1) (hp : p ∈ Ioo (0 : ℝ) 1) :
    (kl k p + kl k (1 - p)) / 2 = log 2 - log (2 * gain 0 p) := by
  rw [gain_identity k hp, expand k fair, show (1 : ℝ) - 1 / 2 = 1 / 2 by norm_num, log_half]
  rcases hk with rfl | rfl <;> simp

end
end Equus.ForgettingBit

#print axioms Equus.ForgettingBit.cost_eq
#print axioms Equus.ForgettingBit.gain_identity
#print axioms Equus.ForgettingBit.shared_optimal_iff
#print axioms Equus.ForgettingBit.retained_minimum
#print axioms Equus.ForgettingBit.forgotten_minimum
#print axioms Equus.ForgettingBit.price_eq_kl
#print axioms Equus.ForgettingBit.price_pos
#print axioms Equus.ForgettingBit.free_iff
#print axioms Equus.ForgettingBit.fixed_colour
