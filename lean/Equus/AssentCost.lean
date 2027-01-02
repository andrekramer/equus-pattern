import Equus.ChevronAssent
import Equus.UniformBayesianCost

/-!
# What does it cost to throw the total away?

Compare a proposed route (u, s) to a reference route (z, q). The null
outcome records a refusal. KL is taken from the proposal to the reference.
Use Gibbs.kl so that charging an impossible outcome costs infinity.
-/

namespace Equus.Chevron
noncomputable section
open Real Set Gibbs
open GeometricAllowance (forecast)

variable {ι : Type*} [Fintype ι] {s q : ι → ℝ} {u z : ℝ}

theorem split_mem (hz : z ∈ Icc (0 : ℝ) 1) (hq : q ∈ stdSimplex ℝ ι) :
    split z q ∈ stdSimplex ℝ (Option ι) := by
  constructor
  · rintro (_ | i)
    · exact sub_nonneg.mpr hz.2
    · exact mul_nonneg hz.1 (hq.1 i)
  · rw [Fintype.sum_option]
    simp only [split, ← Finset.mul_sum, hq.2, mul_one, sub_add_cancel]

/-- A proposal must respect a forbidden null outcome. It needs a supported
vote only if it uses a slot. At zero admission the vote is immaterial. -/
theorem supported_split_iff (hs : s ∈ stdSimplex ℝ ι) :
    Supported (split u s) (split z q) ↔
      (z = 1 → u = 1) ∧ (u ≠ 0 → z ≠ 0 ∧ Supported s q) := by
  constructor
  · intro h
    constructor
    · intro hz
      have hn := h none (by simp [split, hz])
      exact (sub_eq_zero.mp hn).symm
    · intro hu
      have slot (i : ι) (hi : z * q i = 0) : s i = 0 :=
        (mul_eq_zero.mp (h (some i) hi)).resolve_left hu
      refine ⟨?_, fun i hi => slot i (by rw [hi, mul_zero])⟩
      intro hz
      have all_zero : ∀ i, s i = 0 := fun i => slot i (by rw [hz, zero_mul])
      have := hs.2
      simp [all_zero] at this
  · rintro ⟨hn, hv⟩ (_ | i) hi
    · exact sub_eq_zero.mpr (hn (sub_eq_zero.mp hi).symm).symm
    · change u * s i = 0
      by_cases hu : u = 0
      · simp [hu]
      exact mul_eq_zero.mpr (.inr ((hv hu).2 i ((mul_eq_zero.mp hi).resolve_left (hv hu).1)))

/-- Chain rule on any finite slot set. Zero candidate entries contribute zero.
The support condition is exactly the finite case of Gibbs.kl. -/
theorem kl_split (hs : s ∈ stdSimplex ℝ ι) (h : Supported (split u s) (split z q)) :
    kl (split u s) (split z q) = ↑(ForgettingBit.kl u z + u * klSum s q) := by
  have slots : (∑ i, u * s i * log (u * s i / (z * q i))) =
      u * log (u / z) + u * klSum s q := by
    calc
      _ = ∑ i, (s i * (u * log (u / z)) + u * (s i * log (s i / q i))) := by
        refine Finset.sum_congr rfl fun i _ => ?_
        by_cases hu : u = 0
        · simp [hu]
        by_cases hi : s i = 0
        · simp [hi]
        obtain ⟨hz, supp⟩ := ((supported_split_iff hs).mp h).2 hu
        have hq := mt (supp i) hi
        rw [log_div (mul_ne_zero hu hi) (mul_ne_zero hz hq), log_mul hu hi, log_mul hz hq,
          log_div hu hz, log_div hi hq]
        ring
      _ = _ := by
        rw [Finset.sum_add_distrib, ← Finset.sum_mul, hs.2, one_mul, ← Finset.mul_sum, klSum]
  rw [kl_eq_of_supported h, klSum, Fintype.sum_option]
  simp only [split, slots, ForgettingBit.kl]
  congr 1
  ring

/-- At a fixed proposed total, the admission charge is unavoidable. It is
attained exactly by the reference vote, unless no slot is ever used. -/
theorem admission_floor (hs : s ∈ stdSimplex ℝ ι) (hq : q ∈ stdSimplex ℝ ι)
    (hu : 0 ≤ u) (h : Supported (split u s) (split z q)) :
    ↑(ForgettingBit.kl u z) ≤ kl (split u s) (split z q) ∧
    (kl (split u s) (split z q) = ↑(ForgettingBit.kl u z) ↔ u = 0 ∨ s = q) := by
  rw [kl_split hs h, WithTop.coe_le_coe, WithTop.coe_eq_coe, add_eq_left, mul_eq_zero]
  by_cases hu0 : u = 0
  · simp [hu0]
  have supp := (((supported_split_iff hs).mp h).2 hu0).2
  have nn := kl_nonneg hs hq
  have eq := kl_eq_zero_iff hs hq
  rw [kl_eq_of_supported supp, WithTop.coe_nonneg] at nn
  rw [kl_eq_of_supported supp, ← WithTop.coe_zero, WithTop.coe_eq_coe] at eq
  exact ⟨le_add_of_nonneg_right (mul_nonneg hu nn), or_congr_right eq⟩

private theorem binary_self (z : ℝ) : ForgettingBit.kl z z = 0 := by
  have term (x : ℝ) : x * log (x / x) = 0 := by
    by_cases hx : x = 0
    · simp [hx]
    · simp [div_self hx]
  rw [ForgettingBit.kl, term, term, add_zero]

/-- Preserving the total scales the cost of the conditional vote by z. -/
theorem kl_same_mass (hs : s ∈ stdSimplex ℝ ι) (h : Supported s q) (z : ℝ) :
    kl (split z s) (split z q) = ↑(z * klSum s q) := by
  rw [kl_split hs ((supported_split_iff hs).mpr ⟨id, fun hz => ⟨hz, h⟩⟩),
    binary_self, zero_add]

/-- Forcing admission adds a fixed price to any vote, even one that puts
weight on a forbidden slot and already has infinite cost. -/
theorem kl_forced (hs : s ∈ stdSimplex ℝ ι) (hz : 0 < z) :
    kl (split 1 s) (split z q) = ↑(-log z) + kl s q := by
  by_cases h : Supported s q
  · have supp : Supported (split 1 s) (split z q) :=
      (supported_split_iff hs).mpr ⟨fun _ => rfl, fun _ => ⟨hz.ne', h⟩⟩
    rw [kl_split hs supp, kl_eq_of_supported h, ← WithTop.coe_add]
    simp [ForgettingBit.kl]
  · have bad : ¬Supported (split 1 s) (split z q) :=
      fun supp => h (((supported_split_iff hs).mp supp).2 one_ne_zero).2
    rw [kl_eq_top_iff.mpr bad, kl_eq_top_iff.mpr h, WithTop.add_top]

/-- Reuse the exact conditional vote, but spend the entire unit on slots. -/
theorem forced_admission (hq : q ∈ stdSimplex ℝ ι) (hz : 0 < z) :
    kl (split 1 q) (split z q) = ↑(-log z) := by
  rw [kl_forced hq hz, (kl_eq_zero_iff hq hq).mpr rfl, add_zero]

/-- No vote can force admission against a gate that always refuses. -/
theorem admission_against_veto (hs : s ∈ stdSimplex ℝ ι) (hu : u ≠ 0) (q : ι → ℝ) :
    kl (split u s) (split 0 q) = ⊤ :=
  kl_eq_top_iff.mpr fun h => (((supported_split_iff hs).mp h).2 hu).1 rfl

/-- Refusing every time costs only the surprise of null. No comparison of
the votes is needed, even if their supports are disjoint. -/
theorem kl_refuse_all (hs : s ∈ stdSimplex ℝ ι) (hz : z < 1) (q : ι → ℝ) :
    kl (split 0 s) (split z q) = ↑(-log (1 - z)) := by
  have h : Supported (split 0 s) (split z q) :=
    (supported_split_iff hs).mpr ⟨fun e => (hz.ne e).elim, fun h => (h rfl).elim⟩
  rw [kl_split hs h]
  simp [ForgettingBit.kl]

/-- Apply forced admission to the original retrieval row and gate.
Individual assents may vanish, provided some mass gets through. -/
theorem forced_route {p r : ι → ℝ} (hp : p ∈ stdSimplex ℝ ι)
    (hr : ∀ i, r i ∈ Icc (0 : ℝ) 1) (hz : 0 < mass p r) :
    kl (split 1 (conditional p r)) (route p r) = ↑(-log (mass p r)) := by
  rw [← recover_route hz]
  exact forced_admission (conditional_mem hp (fun i => (hr i).1) hz) hz

/-! ## Two slots and a null outcome -/

/-- A binary vote, with the first slot favoured by positive log evidence. -/
def vote (x : ℝ) : Fin 2 → ℝ := ![x, 1 - x]

theorem vote_mem {x : ℝ} (hx : x ∈ Icc (0 : ℝ) 1) :
    vote x ∈ stdSimplex ℝ (Fin 2) := by
  constructor
  · intro i
    fin_cases i
    · exact hx.1
    · exact sub_nonneg.mpr hx.2
  · simp [vote, Fin.sum_univ_two]

/-- The two summands in the finite Gibbs calculation are exactly the
Bernoulli expression used by the R-rule cost theorem. -/
theorem klSum_vote (x y : ℝ) : klSum (vote x) (vote y) = ForgettingBit.kl x y := by
  simp [klSum, vote, Fin.sum_univ_two, ForgettingBit.kl]

theorem kl_split_vote {x y : ℝ} (hx : x ∈ Icc (0 : ℝ) 1) (hy : y ∈ Ioo (0 : ℝ) 1)
    (hz : 0 < z) (hn : z = 1 → u = 1) :
    kl (split u (vote x)) (split z (vote y)) =
      ↑(ForgettingBit.kl u z + u * ForgettingBit.kl x y) := by
  have pos (i : Fin 2) : 0 < vote y i := by
    fin_cases i
    · exact hy.1
    · exact sub_pos.mpr hy.2
  have supp : Supported (split u (vote x)) (split z (vote y)) :=
    (supported_split_iff (vote_mem hx)).mpr ⟨hn, fun _ => ⟨hz.ne', supported_of_pos pos⟩⟩
  rw [kl_split (vote_mem hx) supp, klSum_vote]

variable {p a b : ℝ}

/-- Identify both parts of the reference route from retrieval and assent.
The total may be one, in which case null is forbidden. -/
theorem route_eq_bayes (hp : p ∈ Ioo (0 : ℝ) 1)
    (ha : a ∈ Ioc (0 : ℝ) 1) (hb : b ∈ Ioc (0 : ℝ) 1) :
    let z := mass (vote p) ![a, b]
    z ∈ Ioc (0 : ℝ) 1 ∧
      route (vote p) ![a, b] = split z (vote (RRule.bayes p (log (a / b)) 1)) := by
  have hrow := vote_mem (Ioo_subset_Icc_self hp)
  have gate (i : Fin 2) : ![a, b] i ∈ Ioc (0 : ℝ) 1 := by
    fin_cases i
    · exact ha
    · exact hb
  have hz := mass_pos hrow (fun i => (gate i).1)
  have hsum := (conditional_mem hrow (fun i => (gate i).1.le) hz).2
  rw [Fin.sum_univ_two] at hsum
  have red : conditional (vote p) ![a, b] 0 = RRule.bayes p (log (a / b)) 1 := by
    rw [RRule.bayes_one p ha.1 hb.1]
    simp [conditional, mass, vote, Fin.sum_univ_two]
  refine ⟨⟨hz, (mass_mem hrow (fun i => Ioc_subset_Icc_self (gate i))).2⟩, ?_⟩
  rw [← recover_route hz]
  congr 1
  funext i
  fin_cases i
  · exact red
  · rw [← red]
    exact eq_sub_of_add_eq' hsum

open RRule
variable {θ : ℝ} {n : ℕ}

/-- The proposed route spends u on the R-rule vote after n matched turns. -/
def turnRoute (u θ ℓ : ℝ) (n : ℕ) : Option (Fin 2) → ℝ :=
  split u (vote (forecast (turns θ ℓ n n)))

theorem turnRoute_mem (hu : u ∈ Icc (0 : ℝ) 1) (θ ℓ : ℝ) (n : ℕ) :
    turnRoute u θ ℓ n ∈ stdSimplex ℝ (Option (Fin 2)) :=
  split_mem hu (vote_mem ⟨sq_nonneg _, cos_sq_le_one _⟩)

/-- Even an exact vote cannot remove an error in how often the proposal
admits. Only the excess over that charge gets the quadratic bound. -/
theorem rrule_cost_interval (hθ : θ ∈ Ioo 0 (π / 2)) (hn : 0 < n)
    (ha : a ∈ Ioc (0 : ℝ) 1) (hb : b ∈ Ioc (0 : ℝ) 1)
    (fit : TargetsFit θ (log (a / b)) n) (hu : u ∈ Icc (0 : ℝ) 1)
    (hnull : mass (vote (forecast θ)) ![a, b] = 1 → u = 1) :
    let ℓ := log (a / b)
    let row := vote (forecast θ)
    let base := ForgettingBit.kl u (mass row ![a, b])
    kl (turnRoute u θ ℓ n) (route row ![a, b]) ∈
      Icc (↑base : WithTop ℝ) ↑(base + u * ((|ℓ| / 2)^4 / (2 * (2 * (n : ℝ) - 1)^2)) : ℝ) := by
  dsimp only
  obtain ⟨hz, ref⟩ := route_eq_bayes (interior hθ) ha hb
  have hx := interior (turns_interior hθ hn (log (a / b)) n)
  have hy := bayes_interior (interior hθ) (log (a / b))
  have bound := uniform_cost_bound hθ hn fit
  rw [turnRoute, ref, kl_split_vote (Ioo_subset_Icc_self hx) hy hz.1 hnull,
    mem_Icc, WithTop.coe_le_coe, WithTop.coe_le_coe]
  exact ⟨le_add_of_nonneg_right (mul_nonneg hu.1 bound.1),
    add_le_add le_rfl (mul_le_mul_of_nonneg_left bound.2 hu.1)⟩

/-- Retaining the exact total z leaves just the z-weighted cost of the vote. -/
theorem rrule_cost_bound (hθ : θ ∈ Ioo 0 (π / 2)) (hn : 0 < n)
    (ha : a ∈ Ioc (0 : ℝ) 1) (hb : b ∈ Ioc (0 : ℝ) 1)
    (fit : TargetsFit θ (log (a / b)) n) :
    let ℓ := log (a / b)
    let row := vote (forecast θ)
    let z := mass row ![a, b]
    kl (turnRoute z θ ℓ n) (route row ![a, b]) ∈
      Icc (0 : WithTop ℝ) ↑(z * ((|ℓ| / 2)^4 / (2 * (2 * (n : ℝ) - 1)^2)) : ℝ) := by
  have hz := (route_eq_bayes (interior hθ) ha hb).1
  simpa only [binary_self, WithTop.coe_zero, zero_add] using
    rrule_cost_interval hθ hn ha hb fit (Ioc_subset_Icc_self hz) id

end
end Equus.Chevron

#print axioms Equus.Chevron.split_mem
#print axioms Equus.Chevron.supported_split_iff
#print axioms Equus.Chevron.kl_split
#print axioms Equus.Chevron.admission_floor
#print axioms Equus.Chevron.kl_same_mass
#print axioms Equus.Chevron.kl_forced
#print axioms Equus.Chevron.forced_admission
#print axioms Equus.Chevron.admission_against_veto
#print axioms Equus.Chevron.kl_refuse_all
#print axioms Equus.Chevron.forced_route
#print axioms Equus.Chevron.vote_mem
#print axioms Equus.Chevron.klSum_vote
#print axioms Equus.Chevron.kl_split_vote
#print axioms Equus.Chevron.route_eq_bayes
#print axioms Equus.Chevron.turnRoute_mem
#print axioms Equus.Chevron.rrule_cost_interval
#print axioms Equus.Chevron.rrule_cost_bound
