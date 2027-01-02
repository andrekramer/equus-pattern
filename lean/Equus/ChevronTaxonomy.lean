import Equus.ChevronAssent
import Equus.Reset

/-!
# Which edits of a binary hand commute?

Compare both supports. Assent multiplies each coordinate. Mixing moves a
fraction of the total to a specified split. All parameters are held fixed
when the order of the operations changes.
-/

namespace Equus.Support
noncomputable section
open Real Set

variable (x : Support) {a b c d p q t u : ℝ}

/-! ## Multiplication, including hard masks -/

theorem assent_comm (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c) (hd : 0 ≤ d) :
    (x.assent ha hb).assent hc hd = (x.assent hc hd).assent ha hb := by
  ext <;> simp only [assent] <;> ring

theorem boost_as_assent (ℓ : ℝ) :
    x.boost ℓ = x.assent (exp_pos (ℓ / 2)).le (exp_pos (-(ℓ / 2))).le := rfl

theorem scale_as_assent (hd : 0 < d) : x.scale hd = x.assent hd.le hd.le := rfl

theorem boost_comm (ℓ k : ℝ) : (x.boost ℓ).boost k = (x.boost k).boost ℓ := by
  rw [boost_add, boost_add, add_comm]

/-- Strengthen the probability equality in scale_boost to record equality. -/
theorem scale_boost_comm (hd : 0 < d) (ℓ : ℝ) :
    (x.scale hd).boost ℓ = (x.boost ℓ).scale hd :=
  x.assent_comm hd.le hd.le (exp_pos _).le (exp_pos _).le

theorem scale_mul (ha : 0 < a) (hb : 0 < b) :
    (x.scale ha).scale hb = x.scale (mul_pos ha hb) := by
  ext <;> simp only [scale] <;> ring

theorem scale_one : x.scale zero_lt_one = x := by
  ext <;> simp [scale]

/-! ## Edits that keep the total -/

/-- Move a fraction t of the way to the split (p, 1-p). -/
def mix (ht : t ∈ Icc (0 : ℝ) 1) (hp : p ∈ Icc (0 : ℝ) 1) : Support where
  red := (1 - t) * x.red + t * (p * x.total)
  blue := (1 - t) * x.blue + t * ((1 - p) * x.total)
  red_nonneg := add_nonneg (mul_nonneg (sub_nonneg.mpr ht.2) x.red_nonneg)
    (mul_nonneg ht.1 (mul_nonneg hp.1 x.total_nonneg))
  blue_nonneg := add_nonneg (mul_nonneg (sub_nonneg.mpr ht.2) x.blue_nonneg)
    (mul_nonneg ht.1 (mul_nonneg (sub_nonneg.mpr hp.2) x.total_nonneg))

theorem total_mix (ht : t ∈ Icc (0 : ℝ) 1) (hp : p ∈ Icc (0 : ℝ) 1) :
    (x.mix ht hp).total = x.total := by
  simp only [total, mix]
  ring

/-- P_p assigns the whole total to the new split. In particular P_1 and
P_0 transfer the other slot's support, whereas a mask discards it. -/
def project (hp : p ∈ Icc (0 : ℝ) 1) : Support :=
  x.mix (t := 1) ⟨zero_le_one, le_rfl⟩ hp

theorem project_weights (hp : p ∈ Icc (0 : ℝ) 1) :
    (x.project hp).red = p * x.total ∧ (x.project hp).blue = (1 - p) * x.total := by
  simp [project, mix]

theorem total_project (hp : p ∈ Icc (0 : ℝ) 1) : (x.project hp).total = x.total :=
  x.total_mix _ hp

theorem prob_project (hs : 0 < x.total) (hp : p ∈ Icc (0 : ℝ) 1) :
    (x.project hp).prob = p := by
  rw [prob_of_pos _ (by rwa [total_project]), total_project, (x.project_weights hp).1,
    mul_div_cancel_right₀ _ hs.ne']

/-- The last projection wins, including on the empty hand. -/
theorem project_project (hp : p ∈ Icc (0 : ℝ) 1) (hq : q ∈ Icc (0 : ℝ) 1) :
    (x.project hp).project hq = x.project hq := by
  rw [Support.ext_iff, (project_weights _ hq).1, (project_weights _ hq).2, total_project]
  exact ⟨(x.project_weights hq).1.symm, (x.project_weights hq).2.symm⟩

theorem project_idempotent (hp : p ∈ Icc (0 : ℝ) 1) :
    (x.project hp).project hp = x.project hp :=
  x.project_project hp hp

theorem half_mem : (1/2 : ℝ) ∈ Icc (0 : ℝ) 1 := by norm_num [mem_Icc]

theorem project_half : x.project half_mem = x.reopen := by
  ext <;> simp [project, mix, reopen] <;> ring

theorem mu_reopen : x.reopen.mu = x.total ∧ x.mu ≤ x.reopen.mu := by
  have h := (x.reopen.mu_eq_total_iff.mpr rfl).trans x.total_reopen
  exact ⟨h, x.mu_le_total.trans_eq h.symm⟩

/-- Soften towards half while retaining all the evidence weight. -/
def soften (ht : t ∈ Icc (0 : ℝ) 1) : Support := x.mix ht half_mem

theorem soften_coordinates (ht : t ∈ Icc (0 : ℝ) 1) :
    (x.soften ht).total = x.total ∧ (x.soften ht).balance = (1 - t) * x.balance := by
  refine ⟨x.total_mix ht half_mem, ?_⟩
  simp only [soften, mix, balance]
  ring

theorem mu_soften (ht : t ∈ Icc (0 : ℝ) 1) : x.mu ≤ (x.soften ht).mu := by
  apply Real.sqrt_le_sqrt
  rw [interval, interval, (x.soften_coordinates ht).1, (x.soften_coordinates ht).2, mul_pow]
  exact sub_le_sub_left (mul_le_of_le_one_left (sq_nonneg _)
    (pow_le_one₀ (sub_nonneg.mpr ht.2) (sub_le_self _ ht.1))) _

/-! ## Order tests -/

/-- On a nonempty hand, two genuine moves commute exactly when their
target splits agree. The statement also covers no change and empty input. -/
theorem mix_comm_iff (ht : t ∈ Icc (0 : ℝ) 1) (hp : p ∈ Icc (0 : ℝ) 1)
    (hu : u ∈ Icc (0 : ℝ) 1) (hq : q ∈ Icc (0 : ℝ) 1) :
    (x.mix ht hp).mix hu hq = (x.mix hu hq).mix ht hp ↔
      t = 0 ∨ u = 0 ∨ p = q ∨ x = empty := by
  have zero : t * (u * ((p - q) * x.total)) = 0 ↔
      t = 0 ∨ u = 0 ∨ p = q ∨ x = empty := by
    simp only [mul_eq_zero, sub_eq_zero, total_zero_iff]
  rw [← zero, Support.ext_iff]
  simp only [mix, total]
  constructor
  · intro h
    linarith only [h.1]
  · intro h
    constructor <;> linarith only [h]

/-- A diagonal gate and a move towards a fixed split commute as maps
exactly for a common multiplier or a move of size zero. -/
theorem assent_mix_comm_iff (ha : 0 ≤ a) (hb : 0 ≤ b)
    (ht : t ∈ Icc (0 : ℝ) 1) (hp : p ∈ Icc (0 : ℝ) 1) :
    (∀ y : Support, (y.assent ha hb).mix ht hp = (y.mix ht hp).assent ha hb) ↔
      a = b ∨ t = 0 := by
  constructor
  · intro h
    have e := Support.ext_iff.mp (h ⟨1, 1, zero_le_one, zero_le_one⟩)
    simp only [assent, mix, total] at e
    have : (a - b) * t = 0 := by linarith only [e.1, e.2]
    simpa only [mul_eq_zero, sub_eq_zero] using this
  · rintro (rfl | rfl) y <;> ext <;> simp only [assent, mix, total] <;> ring

theorem soften_comm (ht : t ∈ Icc (0 : ℝ) 1) (hu : u ∈ Icc (0 : ℝ) 1) :
    (x.soften ht).soften hu = (x.soften hu).soften ht :=
  (x.mix_comm_iff ht half_mem hu half_mem).mpr (.inr (.inr (.inl rfl)))

theorem project_comm_iff (hp : p ∈ Icc (0 : ℝ) 1) (hq : q ∈ Icc (0 : ℝ) 1) :
    (x.project hp).project hq = (x.project hq).project hp ↔ p = q ∨ x = empty := by
  unfold project
  rw [mix_comm_iff]
  simp

theorem scale_mix_comm (hd : 0 < d) (ht : t ∈ Icc (0 : ℝ) 1)
    (hp : p ∈ Icc (0 : ℝ) 1) :
    (x.scale hd).mix ht hp = (x.mix ht hp).scale hd :=
  (assent_mix_comm_iff hd.le hd.le ht hp).mpr (.inl rfl) x

/-- Pointwise, the empty record is the only exception for a nonzero boost. -/
theorem reopen_boost_iff (ℓ : ℝ) :
    x.reopen.boost ℓ = (x.boost ℓ).reopen ↔ x = empty ∨ ℓ = 0 := by
  constructor
  · intro h
    by_cases hx : x = empty
    · exact .inl hx
    have hs : 0 < x.total := lt_of_le_of_ne x.total_nonneg (Ne.symm (mt x.total_zero_iff.mp hx))
    have he : exp (ℓ / 2) * (x.total / 2) = exp (-(ℓ / 2)) * (x.total / 2) :=
      (congrArg red h).trans (congrArg blue h).symm
    have := exp_injective (mul_right_cancel₀ (half_pos hs).ne' he)
    exact .inr (by linarith)
  · rintro (rfl | rfl)
    · ext <;> simp [reopen, boost, total, empty]
    · rw [boost_zero, boost_zero]

/-- Counting commutes with a diagonal edit exactly when the counted
coordinate has multiplier one. -/
theorem count_assent_iff (k : Bool) (ha : 0 ≤ a) (hb : 0 ≤ b) :
    (x.count k).assent ha hb = (x.assent ha hb).count k ↔ (if k then a else b) = 1 := by
  cases k <;> rw [Support.ext_iff] <;> simp [count, bit, assent, mul_add]

/-- A nontrivial move towards a split commutes with a count precisely
when it puts all the moved weight on the counted colour. -/
theorem count_mix_iff (k : Bool) (ht : t ∈ Icc (0 : ℝ) 1) (hp : p ∈ Icc (0 : ℝ) 1) :
    (x.count k).mix ht hp = (x.mix ht hp).count k ↔ t = 0 ∨ p = bit k := by
  have zero : t * (p - bit k) = 0 ↔ t = 0 ∨ p = bit k := by rw [mul_eq_zero, sub_eq_zero]
  rw [← zero, Support.ext_iff]
  simp only [mix, count, total]
  constructor
  · intro h
    linarith only [h.1]
  · intro h
    constructor <;> linarith only [h]

/-- A constant reset (including clearing) commutes with exactly those
operations which leave its seed fixed. -/
theorem reseed_comm_iff (seed : Support) (f : Support → Support) :
    Function.Commute f (fun _ => seed) ↔ f seed = seed :=
  ⟨fun h => h empty, fun h _ => h⟩

end
end Equus.Support

#print axioms Equus.Support.assent_comm
#print axioms Equus.Support.boost_as_assent
#print axioms Equus.Support.scale_as_assent
#print axioms Equus.Support.boost_comm
#print axioms Equus.Support.scale_boost_comm
#print axioms Equus.Support.scale_mul
#print axioms Equus.Support.scale_one
#print axioms Equus.Support.total_mix
#print axioms Equus.Support.project_weights
#print axioms Equus.Support.total_project
#print axioms Equus.Support.prob_project
#print axioms Equus.Support.project_project
#print axioms Equus.Support.project_idempotent
#print axioms Equus.Support.half_mem
#print axioms Equus.Support.project_half
#print axioms Equus.Support.mu_reopen
#print axioms Equus.Support.soften_coordinates
#print axioms Equus.Support.mu_soften
#print axioms Equus.Support.mix_comm_iff
#print axioms Equus.Support.assent_mix_comm_iff
#print axioms Equus.Support.soften_comm
#print axioms Equus.Support.project_comm_iff
#print axioms Equus.Support.scale_mix_comm
#print axioms Equus.Support.reopen_boost_iff
#print axioms Equus.Support.count_assent_iff
#print axioms Equus.Support.count_mix_iff
#print axioms Equus.Support.reseed_comm_iff
