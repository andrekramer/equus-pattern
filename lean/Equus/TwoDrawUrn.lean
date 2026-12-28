import Equus.TwoStep
import Mathlib.Algebra.BigOperators.Fin
import Mathlib.Algebra.Order.Round
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Data.Fin.VecNotation
import Mathlib.Tactic.FinCases
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

/-!
# The cost of changing the first of two draws

Colour 0 is red and colour 1 is blue. The ball is replaced. Only the
second draw supplies evidence. We first optimise over all laws on pairs,
then locate the cost of a policy at each of its two decisions.
-/

namespace Equus.TwoDrawUrn
noncomputable section

open Real Equus.Gibbs Equus.TwoStep

abbrev Colour := Fin 2
abbrev Row := Colour → ℝ

def urn : Row := ![4/5, 1/5]
def fair : Row := fun _ => 1/2
def flash : Row := ![1/5, 4/5]
def terminal (j : Colour) : ℝ := -log (flash j)

def passive := joint urn (fun _ => urn)
def posterior := joint urn (fun _ => fair)
def bothFair := joint fair (fun _ => fair)

theorem urn_pos (i : Colour) : 0 < urn i := by
  fin_cases i <;> norm_num [urn]

theorem urn_mem : urn ∈ stdSimplex ℝ Colour := by
  refine ⟨fun i => (urn_pos i).le, ?_⟩
  norm_num [Fin.sum_univ_two, urn]

theorem fair_mem : fair ∈ stdSimplex ℝ Colour := by
  constructor
  · intro i
    norm_num [fair]
  · norm_num [Fin.sum_univ_two, fair]

private theorem weight (j : Colour) : exp (-terminal j) = flash j := by
  have pos : 0 < flash j := by fin_cases j <;> norm_num [flash]
  rw [terminal, neg_neg, exp_log pos]

private theorem colour_weight (j : Colour) : urn j * flash j = 4/25 := by
  fin_cases j <;> norm_num [urn, flash]

/-- Probability of a flash, summing over both draws. -/
theorem evidence : partition passive (fun z => terminal z.2) = 8/25 := by
  rw [partition, Fintype.sum_prod_type]
  simp only [passive, joint, weight, mul_assoc, colour_weight, Fin.sum_univ_two]
  norm_num [urn]

/-- The tilted law keeps the first draw unchanged and makes the second fair. -/
theorem posterior_eq : tilt passive (fun z => terminal z.2) = posterior := by
  funext z
  rw [tilt, evidence, weight]
  change urn z.1 * urn z.2 * flash z.2 / (8/25) = urn z.1 * (1/2)
  rw [mul_assoc, colour_weight]
  ring

/-- Both policies get the second marginal exactly right. -/
theorem same_final (j : Colour) :
    (∑ i, posterior (i, j)) = fair j ∧ (∑ i, bothFair (i, j)) = fair j := by
  simp only [posterior, bothFair, joint, ← Finset.sum_mul, urn_mem.2, fair_mem.2, one_mul,
    and_self]

/-- The passive law is positive on all four paths, so the real sum is finite. -/
def pathCost (Q : Colour × Colour → ℝ) : ℝ :=
  (∑ z, Q z * terminal z.2) + klSum Q passive

variable {Q : Colour × Colour → ℝ} {q : Row} {k : Colour → Row}

theorem path_gap (hQ : Q ∈ stdSimplex ℝ (Colour × Colour)) :
    pathCost Q = -log (8/25) + klSum Q posterior := by
  have hp : passive ∈ stdSimplex ℝ (Colour × Colour) :=
    joint_mem urn_mem (fun _ => urn_mem)
  have pos : ∀ z, 0 < passive z := fun z => mul_pos (urn_pos z.1) (urn_pos z.2)
  have h := gibbs_finite hp hQ (supported_of_pos pos) (fun z => terminal z.2)
  rw [evidence, posterior_eq] at h
  exact h

/-- The minimum and equality case hold even for dependent draws. -/
theorem optimal_path (hQ : Q ∈ stdSimplex ℝ (Colour × Colour)) :
    -log (8/25) ≤ pathCost Q ∧ (pathCost Q = -log (8/25) ↔ Q = posterior) := by
  have ht : posterior ∈ stdSimplex ℝ (Colour × Colour) :=
    joint_mem urn_mem (fun _ => fair_mem)
  have pos : ∀ z, 0 < posterior z := fun z => mul_pos (urn_pos z.1) (by norm_num [fair])
  have finite := kl_eq_of_supported (q := Q) (supported_of_pos pos)
  have hn := kl_nonneg hQ ht
  have he := kl_eq_zero_iff hQ ht
  rw [finite, WithTop.coe_nonneg] at hn
  rw [finite, ← WithTop.coe_zero, WithTop.coe_eq_coe] at he
  rw [path_gap hQ, add_eq_left]
  exact ⟨le_add_of_nonneg_right hn, he⟩

/-- A policy chooses a first row q, then a second row k i after seeing i. -/
def policyCost (q : Row) (k : Colour → Row) : ℝ :=
  cost urn (fun _ => urn) terminal q k

theorem policy_eq_path (q : Row) (hk : ∀ i, k i ∈ stdSimplex ℝ Colour) :
    policyCost q k = pathCost (joint q k) :=
  cost_eq_path urn_pos (fun _ => urn_pos) hk terminal

theorem best_cost : policyCost urn (fun _ => fair) = -log (8/25) := by
  rw [policy_eq_path urn (fun _ => fair_mem)]
  exact (optimal_path (joint_mem urn_mem (fun _ => fair_mem))).2.mpr rfl

/-- The unique optimal policy leaves the first draw alone. Both colours
can occur on that draw, so both conditional second rows are determined. -/
theorem optimal_policy (hq : q ∈ stdSimplex ℝ Colour) (hk : ∀ i, k i ∈ stdSimplex ℝ Colour) :
    policyCost urn (fun _ => fair) ≤ policyCost q k ∧
    (policyCost q k = policyCost urn (fun _ => fair) ↔ q = urn ∧ ∀ i, k i = fair) := by
  rw [best_cost, policy_eq_path q hk]
  have opt := optimal_path (joint_mem hq hk)
  refine ⟨opt.1, opt.2.trans ?_⟩
  constructor
  · intro h
    have first : q = urn := by
      funext i
      have row := congrArg (fun f : Colour × Colour → ℝ => ∑ j, f (i, j)) h
      simpa only [posterior, joint, ← Finset.mul_sum, (hk i).2, fair_mem.2, mul_one] using row
    subst q
    refine ⟨rfl, fun i => ?_⟩
    funext j
    exact mul_left_cancel₀ (urn_pos i).ne' (congrFun h (i, j))
  · rintro ⟨rfl, h⟩
    rw [show k = fun _ => fair from funext h]
    rfl

/-- Split the excess cost between the two decisions, including zero-probability choices. -/
theorem excess (hq : q ∈ stdSimplex ℝ Colour) (hk : ∀ i, k i ∈ stdSimplex ℝ Colour) :
    policyCost q k - policyCost urn (fun _ => fair) =
      klSum q urn + ∑ i, q i * klSum (k i) fair := by
  rw [best_cost, policy_eq_path q hk, path_gap (joint_mem hq hk), add_sub_cancel_left]
  exact kl_chain urn_pos (r := fun _ => fair) (fun _ _ => by norm_num [fair]) hk

/-- For a fair second draw after either colour, all excess is on draw one. -/
theorem first_only (hq : q ∈ stdSimplex ℝ Colour) :
    policyCost q (fun _ => fair) - policyCost urn (fun _ => fair) = klSum q urn := by
  rw [excess hq (fun _ => fair_mem)]
  have self : klSum fair fair = 0 := by norm_num [klSum, fair]
  simp [self]

/-- Changing the first draw from 80/20 to 50/50 costs exactly log(5/4) nats. -/
theorem penalty :
    policyCost fair (fun _ => fair) - policyCost urn (fun _ => fair) = log (5/4) := by
  rw [first_only fair_mem, klSum, Fin.sum_univ_two]
  change 1/2 * log ((1/2)/(4/5)) + 1/2 * log ((1/2)/(1/5)) = log (5/4)
  rw [← mul_add, ← log_mul (by norm_num) (by norm_num),
    show ((1/2)/(4/5) : ℝ) * ((1/2)/(1/5)) = 5/4 * (5/4) by norm_num,
    log_mul (by norm_num) (by norm_num)]
  ring

/-- Bound the log series at x = 1/9, where (1+x)/(1-x) = 5/4. -/
theorem penalty_bounds :
    0.22314355 < policyCost fair (fun _ => fair) - policyCost urn (fun _ => fair) ∧
    policyCost fair (fun _ => fair) - policyCost urn (fun _ => fair) < 0.22314356 := by
  rw [penalty]
  have h := sum_range_sub_log_div_le (x := (1 : ℝ)/9) (by norm_num) 5
  norm_num [Finset.sum_range_succ] at h
  obtain ⟨lo, hi⟩ := abs_le.mp h
  constructor <;> linarith

/-- Rounding to four decimal places gives 0.2231 nats. -/
theorem penalty_rounded :
    round (10000 * (policyCost fair (fun _ => fair) - policyCost urn (fun _ => fair))) = 2231 := by
  rw [round_eq_iff, Set.mem_Ico]
  norm_num
  constructor <;> linarith [penalty_bounds.1, penalty_bounds.2]

end
end Equus.TwoDrawUrn

#print axioms Equus.TwoDrawUrn.same_final
#print axioms Equus.TwoDrawUrn.optimal_path
#print axioms Equus.TwoDrawUrn.optimal_policy
#print axioms Equus.TwoDrawUrn.excess
#print axioms Equus.TwoDrawUrn.penalty
#print axioms Equus.TwoDrawUrn.penalty_rounded
