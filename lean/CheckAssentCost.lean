import Equus.AssentCost

/-!
# Two sensors with the same posterior and different admission costs

Run `lake env lean CheckAssentCost.lean` after `lake build Equus.AssentCost`.
-/

namespace Equus.Chevron.Check
noncomputable section
open Real Set Gibbs RRule

def flash (a b : ℝ) := route (vote (4/5)) ![a, b]

theorem flash_routes :
    flash (1/5) (4/5) = split (8/25) (vote (1/2)) ∧
    flash (1/10) (2/5) = split (4/25) (vote (1/2)) := by
  constructor <;> funext i <;> fin_cases i <;>
    norm_num [flash, route, split, mass, vote, Fin.sum_univ_two]

/-- Halving the two assents raises the cost of forcing admission by log 2. -/
theorem forced_costs :
    let forced := split 1 (vote (1/2))
    kl forced (flash (1/5) (4/5)) = ↑(-log (8/25)) ∧
    kl forced (flash (1/10) (2/5)) = ↑(-log (4/25)) ∧
    -log (4/25) = -log (8/25) + log 2 := by
  dsimp only
  rw [flash_routes.1, flash_routes.2]
  have h := vote_mem (x := 1/2) (by norm_num [mem_Icc])
  refine ⟨forced_admission h (by norm_num), forced_admission h (by norm_num), ?_⟩
  rw [show (8/25 : ℝ) = 4/25 * 2 by norm_num, log_mul (by norm_num) (by norm_num)]
  ring

/-- Keeping each total has the opposite effect. For the same proposed
vote the second sensor incurs exactly half the first sensor's KL. -/
theorem vote_costs {x : ℝ} (hx : x ∈ Icc (0 : ℝ) 1) :
    let c := ForgettingBit.kl x (1/2)
    kl (split (8/25) (vote x)) (flash (1/5) (4/5)) = ↑(8/25 * c) ∧
    kl (split (4/25) (vote x)) (flash (1/10) (2/5)) = ↑(4/25 * c) := by
  have supp : Supported (vote x) (vote (1/2)) :=
    supported_of_pos (by intro i; fin_cases i <;> norm_num [vote])
  dsimp only
  rw [flash_routes.1, flash_routes.2, kl_same_mass (vote_mem hx) supp,
    kl_same_mass (vote_mem hx) supp, klSum_vote]
  exact ⟨rfl, rfl⟩

/-- Both likelihood ratios are 1/4, so the urn feasibility proof works
for every positive number of turns for both gates. -/
theorem flash_bounds {n : ℕ} (hn : 0 < n) :
    let approx := fun z => turnRoute z Urn.start Urn.evidence n
    let bound := (|Urn.evidence| / 2)^4 / (2 * (2 * (n : ℝ) - 1)^2)
    kl (approx (8/25)) (flash (1/5) (4/5)) ∈ Icc (0 : WithTop ℝ) ↑(8/25 * bound : ℝ) ∧
    kl (approx (4/25)) (flash (1/10) (2/5)) ∈ Icc (0 : WithTop ℝ) ↑(4/25 * bound : ℝ) := by
  have hθ : Urn.start ∈ Ioo 0 (π / 2) :=
    ⟨arctan_pos.mpr (by norm_num), arctan_lt_pi_div_two _⟩
  have first : log ((1/5) / (4/5)) = Urn.evidence := by
    rw [show (1/5 : ℝ) / (4/5) = 1/4 by norm_num, one_div, log_inv, Urn.evidence]
  have second : log ((1/10) / (2/5)) = Urn.evidence := by
    rw [show (1/10 : ℝ) / (2/5) = 1/4 by norm_num, one_div, log_inv, Urn.evidence]
  have z₁ : mass (vote (4/5)) ![1/5, 4/5] = 8/25 := by
    norm_num [mass, vote, Fin.sum_univ_two]
  have z₂ : mass (vote (4/5)) ![1/10, 2/5] = 4/25 := by
    norm_num [mass, vote, Fin.sum_univ_two]
  constructor
  · simpa only [Urn.prior, first, z₁, flash] using
      rrule_cost_bound (a := 1/5) (b := 4/5) hθ hn (by norm_num [mem_Ioc])
        (by norm_num [mem_Ioc]) (by rw [first]; exact Urn.targets_fit hn)
  · simpa only [Urn.prior, second, z₂, flash] using
      rrule_cost_bound (a := 1/10) (b := 2/5) hθ hn (by norm_num [mem_Ioc])
        (by norm_num [mem_Ioc]) (by rw [second]; exact Urn.targets_fit hn)

/-- When both routes send everything to null, even opposite votes cost zero. -/
theorem both_refuse : kl (split 0 (vote 1)) (split 0 (vote 0)) = 0 := by
  rw [kl_refuse_all (vote_mem (by norm_num [mem_Icc])) zero_lt_one]
  simp

/-- A complete veto, a forbidden null outcome and a masked slot. -/
theorem forbidden_outcomes :
    let q := vote (1/2)
    kl (split 1 q) (split 0 q) = ⊤ ∧
    kl (split (1/2) q) (split 1 q) = ⊤ ∧
    kl (split (1/2) q) (split (1/2) (vote 1)) = ⊤ := by
  dsimp only
  refine ⟨admission_against_veto (vote_mem (by norm_num [mem_Icc])) one_ne_zero _,
    kl_eq_top_iff.mpr ?_, kl_eq_top_iff.mpr ?_⟩
  · intro h
    have := h none (by norm_num [split])
    norm_num [split] at this
  · intro h
    have := h (some 1) (by norm_num [split, vote])
    norm_num [split, vote] at this

end
end Equus.Chevron.Check

#print axioms Equus.Chevron.Check.flash_routes
#print axioms Equus.Chevron.Check.forced_costs
#print axioms Equus.Chevron.Check.vote_costs
#print axioms Equus.Chevron.Check.flash_bounds
#print axioms Equus.Chevron.Check.both_refuse
#print axioms Equus.Chevron.Check.forbidden_outcomes
