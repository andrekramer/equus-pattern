import Mathlib.Analysis.SpecificLimits.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-!
# Mutual reinforcement during silence

The two real coordinates are an active impression A and a normative
expectation N. Each retains three quarters of itself. Both links have
the same weight c. There is no new observation during these steps.
-/

namespace Equus.MutualReinforcement
noncomputable section
open Filter Topology

abbrev State := ℝ × ℝ

def step (c : ℝ) (s : State) : State :=
  (3/4 * s.1 + c * s.2, c * s.1 + 3/4 * s.2)

def total (s : State) : ℝ := s.1 + s.2

def gap (s : State) : ℝ := s.1 - s.2

/-- Cut both links. Each component loses one quarter per tick. -/
theorem isolated (s : State) (n : ℕ) :
    (step 0)^[n] s = ((3/4 : ℝ)^n * s.1, (3/4 : ℝ)^n * s.2) := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Function.iterate_succ_apply', ih, pow_succ]
    unfold step
    apply Prod.ext <;> dsimp <;> ring

theorem isolated_limit (s : State) :
    Tendsto (fun n : ℕ => (step 0)^[n] s) atTop (𝓝 ((0, 0) : State)) := by
  have h := tendsto_pow_atTop_nhds_zero_of_lt_one
    (by norm_num : (0 : ℝ) ≤ 3/4) (by norm_num)
  simpa only [isolated, zero_mul] using
    (h.mul_const s.1).prodMk_nhds (h.mul_const s.2)

/-- The sum and the signed difference evolve independently. -/
theorem one_step (c : ℝ) (s : State) :
    total (step c s) = (3/4 + c) * total s ∧
    gap (step c s) = (3/4 - c) * gap s := by
  simp only [step, total, gap]
  constructor <;> ring

/-- For a nonzero initial sum, exact conservation needs precisely this link weight. -/
theorem balance_iff (c : ℝ) (s : State) (h : total s ≠ 0) :
    total (step c s) = total s ↔ c = 1/4 := by
  rw [(one_step c s).1]
  constructor
  · intro eq
    have zero : (c - 1/4) * total s = 0 := by linarith only [eq]
    exact sub_eq_zero.mp ((mul_eq_zero.mp zero).resolve_right h)
  · rintro rfl
    ring

/-- At the chosen coupling the sum survives and the gap halves each tick. -/
theorem coupled (s : State) (n : ℕ) :
    total ((step (1/4))^[n] s) = total s ∧
    gap ((step (1/4))^[n] s) = (1/2 : ℝ)^n * gap s := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Function.iterate_succ_apply']
    obtain ⟨a, b⟩ := one_step (1/4) ((step (1/4))^[n] s)
    rw [a, b, ih.1, ih.2, pow_succ]
    constructor <;> ring

theorem closed_form (s : State) (n : ℕ) :
    (step (1/4))^[n] s =
      ((total s + (1/2 : ℝ)^n * gap s) / 2, (total s - (1/2 : ℝ)^n * gap s) / 2) := by
  obtain ⟨a, b⟩ := coupled s n
  simp only [total, gap] at a b ⊢
  apply Prod.ext <;> dsimp <;> linarith only [a, b]

private theorem decay (s : State) :
    Tendsto (fun n : ℕ => (1/2 : ℝ)^n * gap s) atTop (𝓝 0) := by
  have h := tendsto_pow_atTop_nhds_zero_of_lt_one
    (by norm_num : (0 : ℝ) ≤ 1/2) (by norm_num)
  simpa only [zero_mul] using h.mul_const (gap s)

/-- Both coordinates tend to the initial mean, which may itself be zero. -/
theorem mean_limit (s : State) :
    Tendsto (fun n : ℕ => (step (1/4))^[n] s) atTop
      (𝓝 (total s / 2, total s / 2)) := by
  have h : Tendsto (fun _ : ℕ => total s) atTop (𝓝 (total s)) := tendsto_const_nhds
  simpa only [closed_form, add_zero, sub_zero] using
    ((h.add (decay s)).div_const 2).prodMk_nhds ((h.sub (decay s)).div_const 2)

/-- In exact arithmetic a disagreement survives every finite number of steps. -/
theorem gap_nonzero (s : State) (h : gap s ≠ 0) (n : ℕ) :
    gap ((step (1/4))^[n] s) ≠ 0 := by
  rw [(coupled s n).2]
  exact mul_ne_zero (pow_ne_zero n (by norm_num)) h

/-- Eventually a detector with any fixed positive threshold misses the gap. -/
theorem below_threshold (s : State) {δ : ℝ} (hδ : 0 < δ) :
    ∃ n₀ : ℕ, ∀ n ≥ n₀, |gap ((step (1/4))^[n] s)| < δ := by
  have h : Tendsto (fun n : ℕ => |gap ((step (1/4))^[n] s)|) atTop (𝓝 0) := by
    simpa only [(coupled s _).2, abs_zero] using (decay s).abs
  exact eventually_atTop.1 (h.eventually (gt_mem_nhds hδ))

/-- Darkness at a moment when a flash was expected. -/
theorem missed_flash (n : ℕ) :
    (step (1/4))^[n] (0, 1) =
      ((1 - (1/2 : ℝ)^n) / 2, (1 + (1/2 : ℝ)^n) / 2) := by
  rw [closed_form]
  simp [total, gap, sub_eq_add_neg]

end
end Equus.MutualReinforcement

#print axioms Equus.MutualReinforcement.isolated_limit
#print axioms Equus.MutualReinforcement.balance_iff
#print axioms Equus.MutualReinforcement.coupled
#print axioms Equus.MutualReinforcement.mean_limit
#print axioms Equus.MutualReinforcement.gap_nonzero
#print axioms Equus.MutualReinforcement.below_threshold
#print axioms Equus.MutualReinforcement.missed_flash
