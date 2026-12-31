import Equus.MontyHall
import Equus.UniformBayesianCost

/-!
Apply the binary R-rule test to the two surviving hypotheses.
The initial choice was 0 and door 2 revealed a goat. With the prize
uniform, the prior odds of 0 against 1 were one. The likelihoods
below come directly from the two host laws in Equus.MontyHall.
-/

namespace Equus.GatePrice
noncomputable section

/-- Pair loss from "When Must a Neuron Learn Opposites?". Waiting
costs zero and acting costs the negative of the threshold payoff.
The two reports are equally likely and erased into a single record. -/
theorem thresholdPair (x y t : ℝ) :
    price ![1/2, 1/2] ![0, 0] ![-2*(x-t), -2*(y-t)] =
      (|x-t| + |y-t| - |x+y-2*t|)/2 := by
  rw [price_formula]
  simp only [avg, Fin.sum_univ_two, Matrix.cons_val_zero, Matrix.cons_val_one]
  rw [show (0 : ℝ) - -2*(x-t) = 2*(x-t) by ring,
      show (0 : ℝ) - -2*(y-t) = 2*(y-t) by ring,
      show (1:ℝ)/2*0 + 1/2*0 - (1/2*(-2*(x-t)) + 1/2*(-2*(y-t))) =
        x+y-2*t by ring]
  rw [abs_mul, abs_mul, abs_of_pos (by norm_num : (0:ℝ) < 2)]
  ring

end
end Equus.GatePrice

namespace Equus.HostTurn
noncomputable section
open Real Set MontyHall RRule
open GeometricAllowance (forecast gain original_gain update)

def evidence (knows : Bool) : ℝ :=
  log (opens knows 2 (0, 0) / opens knows 2 (0, 1))

theorem signal (knows : Bool) :
    evidence knows = if knows then -log 2 else 0 := by
  cases knows <;> norm_num (config := { decide := true }) [evidence, opens]
  rw [one_div, log_inv]

theorem firstDoor (knows : Bool) :
    bayes (forecast (π / 4)) (evidence knows) 1 = if knows then 1/3 else 1/2 := by
  have h : forecast (π/4) = 1/2 := by
    rw [forecast, cos_pi_div_four, div_pow, sq_sqrt (by norm_num : (0 : ℝ) ≤ 2)]
    norm_num
  rw [signal, h, bayes, one_mul]
  cases knows <;> simp only [Bool.false_eq_true, if_false, if_true, exp_zero]
  · norm_num
  · rw [exp_neg, exp_log (by norm_num : (0 : ℝ) < 2)]
    norm_num

theorem everySubdivision (knows : Bool) :
    ∀ n : ℕ, 0 < n → TargetsFit (π/4) (evidence knows) n := by
  have h : π/4 ∈ Ioo 0 (π/2) := ⟨by linarith [pi_pos], by linarith [pi_pos]⟩
  rw [all_targetsFit_iff h, firstDoor, signal, evidenceRange, mem_Icc]
  cases knows
  · simp only [Bool.false_eq_true, if_false]
    constructor <;> linarith [sqrt_nonneg (1/2), sqrt_nonneg (1-1/2)]
  · simp only [if_true]
    have hs : (1/2 : ℝ) ≤ √(1/3) := (le_sqrt (by norm_num) (by norm_num)).mpr (by norm_num)
    constructor <;> linarith [log_two_lt_d9, log_two_gt_d9, sqrt_nonneg (1-1/3)]

/-- Expected angular increment for target 0 on wins and π/2 on losses.
The win probability q is conditional on playing the door in question. -/
def drift (x q h : ℝ) : ℝ :=
  q * (update 0 h x 0 - x) + (1-q) * (update 0 h x (π/2) - x)

variable {x q h : ℝ}

theorem zeroDrift (hx : x ∈ Ioo 0 (π/2)) (hh : 0 < h) :
    drift x q h = 0 ↔ q * sin x = (1-q) * cos x := by
  have hp := RRule.interior hx
  have hg : 0 < gain 0 (forecast x) := by
    rw [original_gain]
    exact sqrt_pos.2 (mul_pos hp.1 (sub_pos.mpr hp.2))
  have hd : drift x q h = h * gain 0 (forecast x) * ((1-q) * cos x - q * sin x) := by
    simp only [drift, update, zero_sub, sin_neg, sin_pi_div_two_sub]
    ring
  rw [hd, mul_eq_zero, or_iff_right (mul_pos hh hg).ne', sub_eq_zero, eq_comm]

/-- The same angle gives squared odds or a calibrated probability depending
on its readout. This is a zero-drift identity, not a convergence result. -/
theorem readouts (hx : x ∈ Ioo 0 (π/2)) (hq : q ∈ Ioo 0 1)
    (hh : 0 < h) (hd : drift x q h = 0) :
    forecast x / (1 - forecast x) = (q / (1-q))^2 ∧
    √(forecast x) / (√(forecast x) + √(1-forecast x)) = q := by
  have he := (zeroDrift hx hh).mp hd
  have hs := sin_pos_of_pos_of_lt_pi hx.1 (by linarith [hx.2, pi_pos])
  have hc : 0 < cos x := cos_pos_of_mem_Ioo ⟨by linarith [hx.1, pi_pos], hx.2⟩
  obtain ⟨r, b⟩ := coordinates (Ioo_subset_Icc_self hx)
  constructor
  · have ho : cos x / sin x = q / (1-q) := by
      rw [div_eq_div_iff hs.ne' (sub_pos.mpr hq.2).ne', mul_comm (cos x), he]
    rw [blue, forecast, ← div_pow, ho]
  · rw [r, b, div_eq_iff (add_pos hc hs).ne']
    linarith

end
end Equus.HostTurn

#print axioms Equus.GatePrice.thresholdPair
#print axioms Equus.HostTurn.signal
#print axioms Equus.HostTurn.firstDoor
#print axioms Equus.HostTurn.everySubdivision
#print axioms Equus.HostTurn.zeroDrift
#print axioms Equus.HostTurn.readouts
