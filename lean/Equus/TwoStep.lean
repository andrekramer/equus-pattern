import Equus.Gibbs
import Mathlib.Data.Fintype.BigOperators

/-!
# Two successive choices on finite sets

The second row can depend on the first outcome. The reference rows are
strictly positive, so the real KL sums are finite, even for deterministic
choices. No division by a candidate probability is needed.
-/

namespace Equus.TwoStep
noncomputable section

open Real Equus.Gibbs

variable {α β : Type*}

/-- A first row and a family of conditional second rows give a law on pairs. -/
def joint (q : α → ℝ) (k : α → β → ℝ) (z : α × β) : ℝ := q z.1 * k z.1 z.2

variable [Fintype α] [Fintype β] {p q : α → ℝ} {r k : α → β → ℝ}

theorem joint_mem (hq : q ∈ stdSimplex ℝ α) (hk : ∀ i, k i ∈ stdSimplex ℝ β) :
    joint q k ∈ stdSimplex ℝ (α × β) := by
  refine ⟨fun z => mul_nonneg (hq.1 z.1) ((hk z.1).1 z.2), ?_⟩
  rw [Fintype.sum_prod_type]
  simpa only [joint, ← Finset.mul_sum, fun i => (hk i).2, mul_one] using hq.2

-- Splitting a logarithm needs positive mass. When either candidate factor
-- vanishes, both weighted contributions vanish as well.
private theorem split_term (x y : ℝ) {a b : ℝ} (ha : 0 < a) (hb : 0 < b) :
    x * y * log (x * y / (a * b)) =
      x * log (x / a) * y + x * (y * log (y / b)) := by
  by_cases hx : x = 0
  · simp [hx]
  by_cases hy : y = 0
  · simp [hy]
  rw [log_div (mul_ne_zero hx hy) (mul_pos ha hb).ne', log_mul hx hy,
    log_mul ha.ne' hb.ne', log_div hx ha.ne', log_div hy hb.ne']
  ring

/-- The second divergence is weighted by the first row actually used. -/
theorem kl_chain (hp : ∀ i, 0 < p i) (hr : ∀ i j, 0 < r i j)
    (hk : ∀ i, k i ∈ stdSimplex ℝ β) :
    klSum (joint q k) (joint p r) =
      klSum q p + ∑ i, q i * klSum (k i) (r i) := by
  unfold klSum
  rw [Fintype.sum_prod_type, ← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun i _ => ?_
  simp only [joint, fun j => split_term (q i) (k i j) (hp i) (hr i j),
    Finset.sum_add_distrib, ← Finset.mul_sum, (hk i).2, mul_one]

/-- Pay for changing the first row, then for the second row and its outcome. -/
def cost (p : α → ℝ) (r : α → β → ℝ) (c : β → ℝ) (q : α → ℝ) (k : α → β → ℝ) : ℝ :=
  klSum q p + ∑ i, q i * ((∑ j, k i j * c j) + klSum (k i) (r i))

/-- The sequential cost is the Gibbs objective on pairs, written in real sums. -/
theorem cost_eq_path (hp : ∀ i, 0 < p i) (hr : ∀ i j, 0 < r i j)
    (hk : ∀ i, k i ∈ stdSimplex ℝ β) (c : β → ℝ) :
    cost p r c q k =
      (∑ z, joint q k z * c z.2) + klSum (joint q k) (joint p r) := by
  rw [cost, kl_chain hp hr hk, Fintype.sum_prod_type]
  simp only [joint, mul_add, Finset.sum_add_distrib, mul_assoc, ← Finset.mul_sum]
  ring

end
end Equus.TwoStep

#print axioms Equus.TwoStep.kl_chain
#print axioms Equus.TwoStep.cost_eq_path
