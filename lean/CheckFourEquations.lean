import Equus.FourEquations
import Equus.TwoDrawUrn

/-!
# Boundary cases and a link to the two-draw urn

Run `lake env lean CheckFourEquations.lean` after building the library.
-/

namespace Equus.FiniteHorizon.Check
noncomputable section
open Real Equus.Gibbs
open Equus.TwoDrawUrn (Colour Row urn fair terminal flash urn_mem fair_mem urn_pos)

variable {S : Type*} [Fintype S] [DecidableEq S]

-- No decisions. The only cost is the terminal cost of the start state.
example (P : Matrix S S ℝ) (c : S → ℝ) (x : S) : value P c 0 x = c x := by
  simp [value, Z]

-- At one step we get exactly the previous Gibbs normaliser.
example (P : Matrix S S ℝ) (c : S → ℝ) (x : S) :
    Z P c 1 x = partition (P x) c := by
  rw [Z_succ]
  simp [Z, partition]

/-- Each passive row is the original urn, since the ball is replaced. -/
def replacement : Matrix Colour Colour ℝ := Matrix.of fun _ => urn

theorem one_flash (x : Colour) : Z replacement terminal 1 x = 8/25 := by
  have weight (j : Colour) : Z replacement terminal 0 j = flash j := by
    have pos : 0 < flash j := by fin_cases j <;> norm_num [flash]
    simp [Z, terminal, exp_log pos]
  rw [Z_succ]
  simp only [weight, Fin.sum_univ_two]
  change (4 : ℝ)/5 * (1/5) + 1/5 * (4/5) = 8/25
  norm_num

theorem two_flash (x : Colour) : Z replacement terminal 2 x = 8/25 := by
  rw [Z_succ]
  simp only [one_flash, ← Finset.sum_mul]
  change (∑ i, urn i) * (8/25) = 8/25
  rw [urn_mem.2, one_mul]

-- At two steps the first transition stays at the passive odds.
example (x : Colour) : doob replacement terminal 1 x = urn := by
  funext y
  rw [doob, one_flash, two_flash]
  change urn y * (8/25) / (8/25) = urn y
  ring

-- The second transition becomes fair after either first colour.
example (x : Colour) : doob replacement terminal 0 x = fair := by
  funext y
  have pos : 0 < flash y := by fin_cases y <;> norm_num [flash]
  rw [doob, one_flash]
  simp [Z, terminal, exp_log pos, replacement]
  fin_cases y <;> norm_num [urn, flash, fair]

def two (q : Row) (k : Colour → Row) : Policy Colour :=
  fun m i => if m = 0 then k i else q

/-- The new path encoding and the old pair encoding give the same cost,
even if the second decision depends on the first. -/
theorem agrees_with_urn {q : Row} {k : Colour → Row} (hq : q ∈ stdSimplex ℝ Colour)
    (hk : ∀ i, k i ∈ stdSimplex ℝ Colour) (x : Colour) :
    controlCost replacement terminal 2 x (two q k) = TwoDrawUrn.policyCost q k := by
  have valid : Valid 2 (two q k) := by
    intro m _ i
    unfold two
    split
    · exact hk i
    · exact hq
  have pos : ∀ i j, 0 < replacement i j := fun _ => urn_pos
  rw [control_eq_path pos valid, TwoDrawUrn.policy_eq_path q hk]
  unfold pathCost TwoDrawUrn.pathCost klSum
  simp [sum_paths, law_prepend, two, passive, replacement, Fintype.sum_prod_type,
    TwoDrawUrn.passive, TwoStep.joint]

-- Recover the exact 0.2231-nat example using the new value and control objective.
example (x : Colour) :
    controlCost replacement terminal 2 x (two fair (fun _ => fair)) -
      value replacement terminal 2 x = log (5/4) := by
  rw [agrees_with_urn fair_mem (fun _ => fair_mem), value, two_flash, ← TwoDrawUrn.best_cost]
  exact TwoDrawUrn.penalty

-- Deterministic rows with zeros are allowed at every horizon.
def forceRed : Policy Colour := fun _ _ => ![1, 0]

theorem force_valid (n : ℕ) : Valid n forceRed := by
  intro m _ i
  constructor
  · intro j
    fin_cases j <;> norm_num [forceRed]
  · norm_num [forceRed, Fin.sum_univ_two]

example (n : ℕ) (x : Colour) :
    controlCost replacement (fun _ => 0) n x forceRed = n * log (5/4) := by
  have row (m : ℕ) (i : Colour) :
      klSum (forceRed m i) (passive replacement m i) = log (5/4) := by
    norm_num [klSum, Fin.sum_univ_two, forceRed, passive, replacement, urn]
  have charge (w : Path Colour n) :
      charges forceRed (passive replacement) x w = n * log (5/4) := by
    simp [charges, row]
  simp only [controlCost, charge, zero_add, ← Finset.sum_mul,
    (law_mem (force_valid n) x).2, one_mul]

end
end Equus.FiniteHorizon.Check
