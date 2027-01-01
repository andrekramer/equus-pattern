import Equus.CliffordBoost
import Equus.Gibbs

/-!
# Chevron assent on two slots

A gate multiplies the two supports independently. For positive multipliers
its effect on the full record splits into a Bayesian boost and a common
scale. Only a probability interpretation of the gate requires an upper
bound of one. A hard zero is allowed for direct multiplication and routing.
-/

namespace Equus.Support
noncomputable section
open Real
open scoped Matrix

variable {a b d : ℝ}

/-- The two gains determine the common positive scale and the full log
likelihood ratio uniquely. Taking logs reduces this to sum and difference. -/
theorem assent_factors_iff (ha : 0 < a) (hb : 0 < b) (hd : 0 < d) (ℓ : ℝ) :
    d * exp (ℓ / 2) = a ∧ d * exp (-(ℓ / 2)) = b ↔
      d = √(a * b) ∧ ℓ = log (a / b) := by
  have eqlog {u v : ℝ} (hu : 0 < u) (hv : 0 < v) : u = v ↔ log u = log v :=
    ⟨congrArg log, fun h => log_injOn_pos hu hv h⟩
  rw [eqlog (mul_pos hd (exp_pos _)) ha, eqlog (mul_pos hd (exp_pos _)) hb,
    eqlog hd (sqrt_pos.mpr (mul_pos ha hb)), log_sqrt (mul_pos ha hb).le,
    log_mul hd.ne' (exp_pos _).ne', log_mul hd.ne' (exp_pos _).ne',
    log_exp, log_exp, log_mul ha.ne' hb.ne', log_div ha.ne' hb.ne']
  constructor <;> rintro ⟨h₁, h₂⟩ <;> constructor <;> linarith

private theorem factors (ha : 0 < a) (hb : 0 < b) :
    √(a * b) * exp (log (a / b) / 2) = a ∧
    √(a * b) * exp (-(log (a / b) / 2)) = b :=
  (assent_factors_iff ha hb (sqrt_pos.mpr (mul_pos ha hb)) _).mpr ⟨rfl, rfl⟩

variable (x : Support)

/-- Apply assent before normalisation. Either slot can be masked out. -/
def assent (ha : 0 ≤ a) (hb : 0 ≤ b) : Support :=
  ⟨a * x.red, b * x.blue, mul_nonneg ha x.red_nonneg, mul_nonneg hb x.blue_nonneg⟩

/-- The total admitted weight depends on the input as well as the gate. -/
theorem total_assent (ha : 0 ≤ a) (hb : 0 ≤ b) :
    (x.assent ha hb).total = a * x.red + b * x.blue := rfl

/-- Equality of both weights, including when either or both start at zero. -/
theorem assent_factor (ha : 0 < a) (hb : 0 < b) :
    x.assent ha.le hb.le =
      (x.boost (log (a / b))).scale (sqrt_pos.mpr (mul_pos ha hb)) := by
  obtain ⟨h₁, h₂⟩ := factors ha hb
  ext <;> simp only [assent, scale, boost, ← mul_assoc, h₁, h₂]

/-- One record with both weights positive already identifies both parameters. -/
theorem assent_factor_iff (hr : 0 < x.red) (hs : 0 < x.blue)
    (ha : 0 < a) (hb : 0 < b) (hd : 0 < d) (ℓ : ℝ) :
    x.assent ha.le hb.le = (x.boost ℓ).scale hd ↔
      d = √(a * b) ∧ ℓ = log (a / b) := by
  rw [← assent_factors_iff ha hb hd ℓ, Support.ext_iff]
  simp only [assent, scale, boost, ← mul_assoc, mul_left_inj' hr.ne', mul_left_inj' hs.ne']
  exact and_congr eq_comm eq_comm

/-- A hard zero on an occupied slot cannot come from any finite boost
followed by a strictly positive scale. -/
theorem assent_factor_exists_iff (hr : 0 < x.red) (hs : 0 < x.blue)
    (ha : 0 ≤ a) (hb : 0 ≤ b) :
    (∃ (ℓ d : ℝ) (hd : 0 < d), x.assent ha hb = (x.boost ℓ).scale hd) ↔
      0 < a ∧ 0 < b := by
  constructor
  · rintro ⟨ℓ, d, hd, h⟩
    rw [Support.ext_iff] at h
    simp only [assent, scale, boost, ← mul_assoc, mul_left_inj' hr.ne', mul_left_inj' hs.ne'] at h
    rw [h.1, h.2]
    exact ⟨mul_pos hd (exp_pos _), mul_pos hd (exp_pos _)⟩
  · rintro ⟨ha', hb'⟩
    exact ⟨_, _, _, x.assent_factor ha' hb'⟩

/-- The conditional vote is the exact binary Bayesian update. -/
theorem prob_assent (hs : 0 < x.total) (ha : 0 < a) (hb : 0 < b) :
    (x.assent ha.le hb.le).prob = RRule.bayes x.prob (log (a / b)) 1 := by
  rw [assent_factor x ha hb, prob_scale, prob_boost _ hs]

/-- The boost preserves length. The geometric mean accounts for all of its change. -/
theorem mu_assent (ha : 0 < a) (hb : 0 < b) :
    (x.assent ha.le hb.le).mu = √(a * b) * x.mu := by
  rw [assent_factor x ha hb, mu_scale, mu_boost]

/-- In the Clifford representation this is a scaled matrix exponential. -/
theorem Plane.vector_assent (ha : 0 < a) (hb : 0 < b) :
    Plane.vector (x.assent ha.le hb.le) =
      √(a * b) • (NormedSpace.exp ((log (a / b) / 2) • Plane.B) * Plane.vector x) := by
  rw [assent_factor x ha hb, Plane.vector_scale, Plane.vector_boost]

/-! ## The matrix in total and balance coordinates -/

def assentMatrix (a b : ℝ) : Plane.Mat :=
  !![(a + b) / 2, (a - b) / 2; (a - b) / 2, (a + b) / 2]

theorem assent_coordinates (ha : 0 ≤ a) (hb : 0 ≤ b) :
    assentMatrix a b *ᵥ ![x.total, x.balance] =
      ![(x.assent ha hb).total, (x.assent ha hb).balance] := by
  funext i
  fin_cases i <;>
    simp [assentMatrix, Matrix.mulVec, dotProduct, Fin.sum_univ_two, total, balance, assent] <;>
    ring

/-- The matrix parameter is half the log ratio passed to Support.boost. -/
theorem assent_matrix_factor (ha : 0 < a) (hb : 0 < b) :
    let η := log (a / b) / 2
    assentMatrix a b = √(a * b) • !![cosh η, sinh η; sinh η, cosh η] := by
  intro η
  obtain ⟨h₁, h₂⟩ := factors ha hb
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [assentMatrix, η, cosh_eq, sinh_eq] <;> linarith

end
end Equus.Support

/-! ## Routing any finite number of slots, including a null outcome -/

namespace Equus.Chevron
noncomputable section
open Real Set

variable {ι : Type*} [Fintype ι]

/-- Total weight admitted from a retrieval row p by gate r. -/
def mass (p r : ι → ℝ) : ℝ := ∑ i, p i * r i

def route (p r : ι → ℝ) : Option ι → ℝ
  | none => 1 - mass p r
  | some i => p i * r i

/-- Only a probability distribution when there is positive admitted mass. -/
def conditional (p r : ι → ℝ) (i : ι) : ℝ := p i * r i / mass p r

/-- Choose whether to admit, then which slot to use given admission. -/
def split (z : ℝ) (q : ι → ℝ) : Option ι → ℝ
  | none => 1 - z
  | some i => z * q i

variable {p r : ι → ℝ}

theorem mass_mem (hp : p ∈ stdSimplex ℝ ι) (hr : ∀ i, r i ∈ Icc (0 : ℝ) 1) :
    mass p r ∈ Icc (0 : ℝ) 1 := by
  refine ⟨Finset.sum_nonneg fun i _ => mul_nonneg (hp.1 i) (hr i).1, ?_⟩
  exact (Finset.sum_le_sum fun i _ => mul_le_of_le_one_right (hp.1 i) (hr i).2).trans_eq hp.2

theorem mass_pos (hp : p ∈ stdSimplex ℝ ι) (hr : ∀ i, 0 < r i) :
    0 < mass p r := by
  have undo (i : ι) : exp (- -log (r i)) = r i := by rw [neg_neg, exp_log (hr i)]
  simpa only [mass, Gibbs.partition, undo] using
    Gibbs.partition_pos hp (fun i => -log (r i))

theorem route_mem (hp : p ∈ stdSimplex ℝ ι) (hr : ∀ i, r i ∈ Icc (0 : ℝ) 1) :
    route p r ∈ stdSimplex ℝ (Option ι) := by
  constructor
  · rintro (_ | i)
    · exact sub_nonneg.mpr (mass_mem hp hr).2
    · exact mul_nonneg (hp.1 i) (hr i).1
  · rw [Fintype.sum_option]
    exact sub_add_cancel 1 (mass p r)

/-- With no admission all slot weights vanish, even if some gate values
are positive on slots that were never retrieved. -/
theorem mass_zero_iff (hp : p ∈ stdSimplex ℝ ι) (hr : ∀ i, 0 ≤ r i) :
    mass p r = 0 ↔ ∀ i, route p r (some i) = 0 := by
  simpa only [mass, route, Finset.mem_univ, forall_const] using
    (Finset.sum_eq_zero_iff_of_nonneg
      (s := Finset.univ) (fun i _ => mul_nonneg (hp.1 i) (hr i)))

theorem conditional_mem (hp : p ∈ stdSimplex ℝ ι) (hr : ∀ i, 0 ≤ r i)
    (hz : 0 < mass p r) : conditional p r ∈ stdSimplex ℝ ι := by
  refine ⟨fun i => div_nonneg (mul_nonneg (hp.1 i) (hr i)) hz.le, ?_⟩
  unfold conditional
  rw [← Finset.sum_div]
  exact div_self hz.ne'

theorem recover_route (hz : 0 < mass p r) :
    split (mass p r) (conditional p r) = route p r := by
  funext i
  cases i with
  | none => rfl
  | some i => exact mul_div_cancel₀ _ hz.ne'

/-- The finite conditional vote is the unique Gibbs minimiser when all
assents are positive. Z plays the role of the evidence. -/
theorem conditional_optimal (hp : p ∈ stdSimplex ℝ ι) (hr : ∀ i, 0 < r i)
    {q : ι → ℝ} (hq : q ∈ stdSimplex ℝ ι) :
    Gibbs.objective p (fun i => -log (r i)) q = ↑(-log (mass p r)) ↔
      q = conditional p r :=
  (Gibbs.bayes hp hr).2 q hq

/-- The two-slot support record stores the finite route's non-null entries. -/
theorem route_pair (x : Support) {a b : ℝ} (ha : 0 ≤ a) (hb : 0 ≤ b) :
    let y := x.assent ha hb
    let w := route ![x.red, x.blue] ![a, b]
    w (some 0) = y.red ∧ w (some 1) = y.blue ∧ w none = 1 - y.total := by
  simp [route, mass, Fin.sum_univ_two, Support.assent, Support.total, mul_comm]

end
end Equus.Chevron

#print axioms Equus.Support.assent_factors_iff
#print axioms Equus.Support.assent_factor
#print axioms Equus.Support.assent_factor_iff
#print axioms Equus.Support.assent_factor_exists_iff
#print axioms Equus.Support.prob_assent
#print axioms Equus.Support.mu_assent
#print axioms Equus.Support.Plane.vector_assent
#print axioms Equus.Support.assent_coordinates
#print axioms Equus.Support.assent_matrix_factor
#print axioms Equus.Chevron.mass_pos
#print axioms Equus.Chevron.route_mem
#print axioms Equus.Chevron.mass_zero_iff
#print axioms Equus.Chevron.conditional_mem
#print axioms Equus.Chevron.recover_route
#print axioms Equus.Chevron.conditional_optimal
#print axioms Equus.Chevron.route_pair
