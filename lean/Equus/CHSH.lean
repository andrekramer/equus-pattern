import Equus.Intervention
import Mathlib.Data.Fintype.Pi
import Mathlib.Algebra.Order.BigOperators.Group.Finset

/-!
# What can two observers agree on?

A table gives the probability of equal answers for each question pair.
For each fixed history and random seed, each player answers only their own
question. The four answers make one of 16 plans. A single distribution over
plans for all four question pairs expresses independence of the preparation
from the current questions. The uniform game score counts every trial.
-/

namespace Equus.FourBeats.CHSH
noncomputable section

abbrev Table := Bool → Bool → ℝ
abbrev Plan := (Bool → Bool) × (Bool → Bool)

def agreeBit (a b : Bool) : ℝ := if a = b then 1 else 0

def agreement (s : Plan) : Table :=
  fun x y => agreeBit (s.1 x) (s.2 y)

/-- Agreement scores +1 and disagreement scores -1. -/
def correlation (p : Table) (x y : Bool) : ℝ := 2 * p x y - 1

def chsh (p : Table) : ℝ :=
  correlation p false false + correlation p false true +
  correlation p true false - correlation p true true

/-- Four equally likely question pairs. Only (true, true) asks for disagreement. -/
def winRate (p : Table) : ℝ :=
  (p false false + p false true + p true false + (1 - p true true)) / 4

theorem win_formula (p : Table) : winRate p = 1/2 + chsh p / 8 := by
  unfold winRate chsh correlation
  ring

theorem fixed_chsh (s : Plan) : |chsh (agreement s)| = 2 := by
  rcases s with ⟨a, b⟩
  simp only [chsh, correlation, agreement]
  cases a false <;> cases a true <;> cases b false <;> cases b true <;>
    norm_num [agreeBit]

/-- The weights may encode arbitrary shared history and private or shared coins. -/
structure LocalModel where
  weight : Plan → ℝ
  nonneg : ∀ s, 0 ≤ weight s
  normalised : ∑ s, weight s = 1

def LocalModel.table (m : LocalModel) : Table :=
  fun x y => ∑ s, m.weight s * agreement s x y

private theorem average_correlation (m : LocalModel) (x y : Bool) :
    correlation m.table x y = ∑ s, m.weight s * correlation (agreement s) x y := by
  have swap (u v : ℝ) : u * (2 * v) = 2 * (u * v) := mul_left_comm _ _ _
  simp only [correlation, LocalModel.table, mul_sub, mul_one, swap,
    Finset.sum_sub_distrib, m.normalised, ← Finset.mul_sum]

theorem classical_chsh (m : LocalModel) : |chsh m.table| ≤ 2 := by
  have avg : chsh m.table = ∑ s, m.weight s * chsh (agreement s) := by
    simp only [chsh, average_correlation, mul_sub, mul_add,
      Finset.sum_sub_distrib, Finset.sum_add_distrib]
  rw [avg]
  calc
    _ ≤ ∑ s, |m.weight s * chsh (agreement s)| := Finset.abs_sum_le_sum_abs _ _
    _ = ∑ s, m.weight s * 2 := by
      refine Finset.sum_congr rfl ?_
      intro s _
      rw [abs_mul, abs_of_nonneg (m.nonneg s), fixed_chsh]
    _ = 2 := by rw [← Finset.sum_mul, m.normalised, one_mul]

theorem classical_win (m : LocalModel) : winRate m.table ≤ 3/4 := by
  rw [win_formula]
  linarith [(le_abs_self _).trans (classical_chsh m)]

/-- Both players can always give the same constant answer. -/
theorem attainable : ∃ m : LocalModel, winRate m.table = 3/4 := by
  classical
  let same : Plan := (fun _ => false, fun _ => false)
  let m : LocalModel := {
    weight := fun s => if s = same then 1 else 0
    nonneg := by intro s; split <;> norm_num
    normalised := by simp }
  refine ⟨m, ?_⟩
  have table : m.table = agreement same := by
    funext x y
    simp [LocalModel.table, m, ite_mul]
  rw [table]
  norm_num [winRate, agreement, agreeBit, same]

/-- The single listener's direct reading after a signed cue followed by a nod. -/
def nodReading (x : ℝ) : ℝ := (readings (step (gain 1) (firstCue x) 1)).1

/-- A proposed table of agreement probabilities. Its definition has access
to both questions. It supplies no strategy for either player. -/
def proposed : Table :=
  fun x y => if x && y then nodReading (-1) else nodReading 1

theorem proposed_chsh : chsh proposed = 2 * Real.sqrt 2 := by
  have high : nodReading 1 = (2 + 1 * Real.sqrt 2) / 4 :=
    (common_nod 1 (by norm_num)).2
  have low : nodReading (-1) = (2 + (-1) * Real.sqrt 2) / 4 :=
    (common_nod (-1) (by norm_num)).2
  simp [chsh, correlation, proposed, high, low]
  ring

theorem proposed_win : winRate proposed = (2 + Real.sqrt 2) / 4 := by
  rw [win_formula, proposed_chsh]
  ring

theorem no_local_table (m : LocalModel) : m.table ≠ proposed := by
  intro h
  have bound := classical_win m
  rw [h, proposed_win] at bound
  linarith [Real.one_lt_sqrt_two]

end
end Equus.FourBeats.CHSH

#print axioms Equus.FourBeats.CHSH.classical_chsh
#print axioms Equus.FourBeats.CHSH.classical_win
#print axioms Equus.FourBeats.CHSH.attainable
#print axioms Equus.FourBeats.CHSH.proposed_chsh
#print axioms Equus.FourBeats.CHSH.no_local_table
