import Equus.ChevronAssent

/-!
# Exact checks for "What does attention lose when it normalises?"

Run `lake env lean CheckChevronAssent.lean` after `lake build Equus.ChevronAssent`.
-/

namespace Equus.Chevron.Check
noncomputable section
open Real

def urn : Support := ⟨4/5, 1/5, by norm_num, by norm_num⟩

-- The Bayesian boost is identical for the two sensors. The common scale
-- is 2/5 in the first case and 1/5 in the second.
theorem sensors :
    let first := urn.assent (a := 1/5) (b := 4/5) (by norm_num) (by norm_num)
    let second := urn.assent (a := 1/10) (b := 2/5) (by norm_num) (by norm_num)
    let boosted := urn.boost (log (1/4))
    first = boosted.scale (r := 2/5) (by norm_num) ∧
    second = boosted.scale (r := 1/5) (by norm_num) ∧
    first.prob = 1/2 ∧ second.prob = 1/2 ∧
    first.total = 8/25 ∧ second.total = 4/25 ∧
    first.red = 4/25 ∧ second.red = 2/25 := by
  intro first second boosted
  have h₁ := urn.assent_factor (a := 1/5) (b := 4/5) (by norm_num) (by norm_num)
  have h₂ := urn.assent_factor (a := 1/10) (b := 2/5) (by norm_num) (by norm_num)
  have root₁ : √((1/5 : ℝ) * (4/5)) = 2/5 := by
    rw [Real.sqrt_eq_iff_mul_self_eq_of_pos (by norm_num)]
    norm_num
  have root₂ : √((1/10 : ℝ) * (2/5)) = 1/5 := by
    rw [Real.sqrt_eq_iff_mul_self_eq_of_pos (by norm_num)]
    norm_num
  simp only [root₁, root₂, show (1/5 : ℝ)/(4/5) = 1/4 by norm_num,
    show (1/10 : ℝ)/(2/5) = 1/4 by norm_num] at h₁ h₂
  refine ⟨h₁, h₂, ?_⟩
  norm_num [first, second, urn, Support.assent, Support.prob, Support.total]

-- For two active candidates Phase 8 uses the larger assent to calculate novelty.
def eligible (p r : Fin 2 → ℝ) : ℝ := (1 - mass p r) * (1 - max (r 0) (r 1))

/-- Even the full slot/null distribution can lose information used for allocation. -/
theorem same_route :
    let p : Fin 2 → ℝ := ![4/5, 1/5]
    let r : Fin 2 → ℝ := ![1/5, 4/5]
    let p' : Fin 2 → ℝ := ![1/2, 1/2]
    let r' : Fin 2 → ℝ := ![8/25, 8/25]
    route p r = route p' r' ∧
    eligible p r = 17/125 ∧ eligible p' r' = 289/625 := by
  intro p r p' r'
  constructor
  · funext i
    cases i with
    | none => norm_num [route, mass, Fin.sum_univ_two, p, r, p', r']
    | some i => fin_cases i <;> norm_num [route, p, r, p', r']
  · norm_num [eligible, max_def, mass, Fin.sum_univ_two, p, r, p', r']

-- An absent slot cannot contribute even if its gate is fully open.
example : route ![1, 0] ![0, 1] none = 1 := by
  norm_num [route, mass, Fin.sum_univ_two]

-- A hard mask on an occupied slot needs a different operation.
example : ¬ ∃ (ℓ d : ℝ) (hd : 0 < d),
    urn.assent (a := 1) (b := 0) (by norm_num) (by norm_num) =
      (urn.boost ℓ).scale hd := by
  rw [Support.assent_factor_exists_iff _ (by norm_num [urn]) (by norm_num [urn])]
  norm_num

end
end Equus.Chevron.Check

#print axioms Equus.Chevron.Check.sensors
#print axioms Equus.Chevron.Check.same_route
