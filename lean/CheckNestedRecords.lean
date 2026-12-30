import Equus.NestedRecords
import Mathlib.Tactic.NormNum

/-!
# Exact examples for the value of additional memory

Run `lake env lean CheckNestedRecords.lean` after building Equus.NestedRecords.
These illustrative rational costs form a separate example from the Norm replays.
-/

namespace Equus.NestedRecords.Check
noncomputable section
open GatePrice

-- Store (latest, earlier) so the old record is just the first projection.
-- True means pass. Only two consecutive misses favour reopening.
abbrev Reports := Bool × Bool
def last : Reports → Bool := Prod.fst
def noneSeen (_ : Reports) := ()
def w (h : Reports) : ℝ := if h.1 then 1/4 else if h.2 then 1/8 else 3/8
def hold (h : Reports) : ℝ := if h.1 || h.2 then 1 else 3
def reopen (h : Reports) : ℝ := if h.1 then 3 else if h.2 then 2 else 1

theorem distribution : w ∈ stdSimplex ℝ Reports := by
  constructor
  · rintro ⟨a, b⟩
    cases a <;> cases b <;> norm_num [w]
  · norm_num [w, Fintype.sum_prod_type, Fintype.sum_bool]

theorem minima :
    best noneSeen w hold reopen = 7/4 ∧
    best last w hold reopen = 9/8 ∧ best id w hold reopen = 1 := by
  rw [best_id distribution.1]
  norm_num [best, pool, cell, avg, last, noneSeen, w, hold, reopen,
    Fintype.sum_prod_type, Fintype.sum_bool, min_def]

-- The first refinement saves 5/8. The remaining 1/8 requires the earlier report.
theorem split_price :
    value noneSeen last w hold reopen = 5/8 ∧ value last id w hold reopen = 1/8 ∧
      price w hold reopen = 3/4 := by
  rw [price_split last distribution.1]
  norm_num [value, minima.1, minima.2.1, minima.2.2, noneSeen]

-- Conditional on a latest miss, the earlier report is worth 1/4.
-- This branch is reached only half of the time.
example : pool last w false = 1/2 ∧
    price (given last w false) hold reopen = 1/4 ∧
    price (given last w true) hold reopen = 0 := by
  norm_num [price, given, pool, cell, avg, last, w, hold, reopen,
    Fintype.sum_prod_type, Fintype.sum_bool, min_def]

-- A threshold on the exact balance recovers the older bit at any positive
-- discount. This holds even when the difference is arbitrarily small.
theorem balance_saving {ρ : ℝ} (hρ : 0 < ρ) :
    let balance := fun h : Reports =>
      ((Support.empty.observe hρ h.2).observe hρ h.1).balance
    value last (fun h => (last h, earlierPass (last h) (balance h))) w hold reopen = 1/8 := by
  exact (two_report_value last Prod.snd id hρ w hold reopen).trans split_price.2.1

-- The clock gets exactly the same two holds in all four cases.
example {ρ : ℝ} (hρ : 0 < ρ) (readout : ℝ → Bool) :
    let reports := fun h : Reports => [h.2, h.1]
    let total := fun h => ((reports h).foldl (fun x b => x.observe hρ b) Support.empty).total
    value last (fun h => (last h, readout (total h))) w hold reopen = 0 := by
  exact clock_redundant last (fun h => [h.2, h.1]) (fun _ => 2) (fun _ => rfl)
    hρ readout w hold reopen

-- The richer record can separate two classes without separating the
-- conflicting histories within one class. Pool before optimising.
example : value noneSeen last (fun _ => 1/4) (fun h => if h.2 then 0 else 1)
    (fun h => if h.2 then 1 else 0) = 0 := by
  norm_num [value, best, pool, cell, avg, last, noneSeen,
    Fintype.sum_prod_type, Fintype.sum_bool, min_def]

-- A gate with more memory can still choose badly. Reopening on every pass
-- and holding on every miss costs more than the best latest-report rule.
example : best last w hold reopen - cost id w hold reopen
    (fun h => if h.1 then 1 else 0) = -13/8 := by
  rw [minima.2.1]
  norm_num [cost, gateCost, avg, w, hold, reopen, Fintype.sum_prod_type, Fintype.sum_bool]

-- The short record already distinguishes the two strict preferences.
-- An additional tie and a zero-weight counterexample are both harmless.
example : value (fun i : Fin 4 => decide (i.val < 2)) id
    ![1/4, 1/4, 1/2, 0] ![1, 2, 3, 1] ![3, 2, 1, 3] = 0 := by
  rw [value, best_id (by intro i; fin_cases i <;> norm_num)]
  norm_num [best, pool, cell, avg, Fin.sum_univ_succ, Fintype.sum_bool, min_def]

end
end Equus.NestedRecords.Check

#print axioms Equus.NestedRecords.Check.split_price
#print axioms Equus.NestedRecords.Check.balance_saving
