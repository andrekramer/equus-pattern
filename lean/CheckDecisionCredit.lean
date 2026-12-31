import Equus.DecisionCredit
import Mathlib.Tactic.NormNum

/-!
# One observed path, three scores

Run `lake env lean CheckDecisionCredit.lean` after building Equus.DecisionCredit.
This is a four-decision example with the same exploration odds as Norm.
-/

namespace Equus.DecisionCredit.Check
noncomputable section
open GatePrice

def p : Fin 3 → ℝ := ![9/10, 1/20, 1/20]

theorem lottery : p ∈ stdSimplex ℝ (Fin 3) ∧ ∀ a, 0 < p a := by
  have pos (a) : 0 < p a := by fin_cases a <;> norm_num [p]
  exact ⟨⟨fun a => (pos a).le, by norm_num [p, Fin.sum_univ_succ]⟩, pos⟩

-- Cap 0 leaves on the second decision. Cap 1 leaves on the third if
-- the second report was a miss. All issue false on the fourth decision.
def policy (i : Fin 3) : History Bool → Bool
  | [_] => decide (i = 0)
  | [(_, y), _] => y && decide (i = 1)
  | _ => false

def tape : Tape Bool
  | [], _ => true
  | [_], x => !x
  | [_, _], x => x
  | _, _ => false

-- The chosen cap 2 observes miss, miss, pass, pass. The last answer
-- agrees with both other caps again. Neither can rejoin.
def seen : History Bool :=
  [(false, false), (false, false), (false, true), (false, true)]

example : replay policy tape 2 4 = seen := by decide

-- The first miss cancels. The second costs both survivors (3/4)/(1/10).
-- Two passes then give cap 2 alone a credit of (1/4)/(1/20) each.
theorem observed :
    score .shared policy p (1/4) 2 0 seen = 0 ∧
    score .shared policy p (1/4) 2 1 seen = 15/2 ∧
    score .shared policy p (1/4) 2 2 seen = -5/2 := by
  have h₁ : survivors policy [(false, true)] = Finset.univ := by decide
  have h₂ : survivors policy [(false, true), (false, true)] = {1, 2} := by decide
  have h₃ : survivors policy [(false, false), (false, true), (false, true)] = {2} := by decide
  have h₄ : survivors policy seen = {2} := by decide
  unfold seen at h₄ ⊢
  norm_num [score, group, increment, charge, miss, h₁, h₂, h₃, h₄,
    show p 1 = 1/20 from rfl, show p 2 = 1/20 from rfl,
    show ({1, 2} : Finset (Fin 3)) ≠ Finset.univ by decide,
    show ({2} : Finset (Fin 3)) ≠ Finset.univ by decide,
    show (2 : Fin 3) ≠ 1 by decide, show (1 : Fin 3) ≠ 2 by decide,
    show (0 : Fin 3) ≠ 2 by decide]

-- One observed difference is -10. The complete miss totals are 2 and 3.
-- The expectation is -1 for every scoring rule and every fixed baseline.
theorem comparison (r : Rule) (b : ℝ) :
    avg p (fun a => score r policy p b a 2 (replay policy tape a 4) -
                    score r policy p b a 1 (replay policy tape a 4)) = -1 := by
  rw [expected_difference r policy tape lottery.2]
  norm_num [replay, total, miss, policy, tape, show (2 : Fin 3) ≠ 0 by decide,
    show (2 : Fin 3) ≠ 1 by decide]

-- Remove cap 2 from the lottery. Cap 1 still covers it for two decisions.
-- After decision three their paths have separated and this argument ends.
def fewer : Fin 3 → ℝ := ![9/10, 1/10, 0]

theorem borrowed :
    avg fewer (fun a => score .shared policy fewer (1/4) a 2 (replay policy tape a 2) -
                        score .shared policy fewer (1/4) a 0 (replay policy tape a 2)) = 1 := by
  have nonneg (a) : 0 ≤ fewer a := by fin_cases a <;> norm_num [fewer]
  have h₂ : Covered .shared policy tape fewer 2 2 :=
    (shared_covered_iff ..).2 ⟨1, by decide, by norm_num [fewer]⟩
  have h₀ : Covered .shared policy tape fewer 2 0 :=
    (shared_covered_iff ..).2 ⟨0, rfl, by norm_num [fewer]⟩
  rw [expected_difference_of_covered .shared policy tape nonneg _ _ _ _ h₂ h₀]
  norm_num [replay, total, miss, policy, tape, show (2 : Fin 3) ≠ 0 by decide]

example : ¬ Covered .shared policy tape fewer 3 2 := by
  intro h
  obtain ⟨a, same, pos⟩ := (shared_covered_iff ..).1 h
  fin_cases a
  · exact (by decide : replay policy tape 0 3 ≠ replay policy tape 2 3) same
  · exact (by decide : replay policy tape 1 3 ≠ replay policy tape 2 3) same
  · norm_num [fewer] at pos

-- A distinct path with zero probability can hide a miss entirely.
def alwaysFalse (a : Bool) : ℝ := if a then 0 else 1
def answer (a : Bool) (_ : History Bool) := a
def report : Tape Bool := fun _ x => x

theorem no_coverage :
    avg alwaysFalse (fun a =>
      score .shared answer alwaysFalse 0 a true (replay answer report a 1) -
      score .shared answer alwaysFalse 0 a false (replay answer report a 1)) = 0 ∧
    total (replay answer report true 1) - total (replay answer report false 1) = 1 := by
  norm_num [avg, Fintype.sum_bool, alwaysFalse, answer, report, replay, score, total,
    miss, increment, charge]

end
end Equus.DecisionCredit.Check

#print axioms Equus.DecisionCredit.Check.observed
#print axioms Equus.DecisionCredit.Check.comparison
#print axioms Equus.DecisionCredit.Check.borrowed
#print axioms Equus.DecisionCredit.Check.no_coverage
