import Equus.ChevronAssent

/-!
# How far can repeated writes move a memory?

Work along one realised history. The weights and inputs may depend on all
earlier states. The bounds concern direct writes to a fixed slot.
-/

namespace Equus.Chevron
noncomputable section
open Finset
open Set (Icc)

variable {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]

/-- State after n writes at rate ρ, starting at x. Step t uses weight w t. -/
def memory (ρ : ℝ) (w : ℕ → ℝ) (v : ℕ → E) (x : E) : ℕ → E
  | 0 => x
  | t + 1 => (1 - ρ * w t) • memory ρ w v x t + (ρ * w t) • v t

private theorem displacement_succ (ρ : ℝ) (w : ℕ → ℝ) (v : ℕ → E) (x : E) (t : ℕ) :
    memory ρ w v x (t + 1) - x =
      (1 - ρ * w t) • (memory ρ w v x t - x) + (ρ * w t) • (v t - x) := by
  rw [memory, smul_sub, smul_sub, sub_add_sub_comm, ← add_smul, sub_add_cancel, one_smul]

variable {ρ D B : ℝ} {w : ℕ → ℝ} {v : ℕ → E} {x : E} {n k : ℕ}

private theorem retention_mem (hρ : ρ ∈ Icc (0 : ℝ) 1) {a : ℝ}
    (ha : a ∈ Icc (0 : ℝ) 1) : 1 - ρ * a ∈ Icc (0 : ℝ) 1 :=
  ⟨sub_nonneg.mpr (mul_le_one₀ hρ.2 ha.1 ha.2), sub_le_self _ (mul_nonneg hρ.1 ha.1)⟩

/-- The fraction of the original value retained is a product. Its complement
times the radius of the inputs bounds the distance moved. -/
theorem product_bound (hρ : ρ ∈ Icc (0 : ℝ) 1) (hw : ∀ t < n, w t ∈ Icc (0 : ℝ) 1)
    (hv : ∀ t < n, ‖v t - x‖ ≤ D) :
    ‖memory ρ w v x n - x‖ ≤ D * (1 - ∏ t ∈ range n, (1 - ρ * w t)) := by
  induction n with
  | zero => simp [memory]
  | succ n ih =>
    have prev := ih (fun t ht => hw t (Nat.lt_succ_of_lt ht))
      (fun t ht => hv t (Nat.lt_succ_of_lt ht))
    have ha := hw n (Nat.lt_succ_self n)
    have h₀ := mul_nonneg hρ.1 ha.1
    have h₁ := (retention_mem hρ ha).1
    rw [displacement_succ, prod_range_succ]
    refine (norm_add_le ..).trans ?_
    rw [norm_smul, norm_smul, Real.norm_of_nonneg h₁, Real.norm_of_nonneg h₀]
    exact (add_le_add (mul_le_mul_of_nonneg_left prev h₁)
      (mul_le_mul_of_nonneg_left (hv n (Nat.lt_succ_self n)) h₀)).trans_eq (by ring)

/-- A constant input attains the product formula, for any weight history. -/
theorem constant_input (ρ : ℝ) (w : ℕ → ℝ) (x y : E) (n : ℕ) :
    memory ρ w (fun _ => y) x n - x =
      (1 - ∏ t ∈ range n, (1 - ρ * w t)) • (y - x) := by
  induction n with
  | zero => simp [memory]
  | succ n ih =>
    rw [displacement_succ, ih, smul_smul, ← add_smul, prod_range_succ]
    congr 1
    ring

private theorem retained_le_one (hρ : ρ ∈ Icc (0 : ℝ) 1)
    (hw : ∀ t < n, w t ∈ Icc (0 : ℝ) 1) :
    (∏ t ∈ range n, (1 - ρ * w t)) ≤ 1 :=
  prod_le_one (fun t ht => (retention_mem hρ (hw t (mem_range.mp ht))).1)
    (fun t ht => (retention_mem hρ (hw t (mem_range.mp ht))).2)

/-- Sharpness with D equal to the distance from the initial value to the input. -/
theorem product_bound_attained (hρ : ρ ∈ Icc (0 : ℝ) 1)
    (hw : ∀ t < n, w t ∈ Icc (0 : ℝ) 1) (x y : E) :
    ‖memory ρ w (fun _ => y) x n - x‖ =
      ‖y - x‖ * (1 - ∏ t ∈ range n, (1 - ρ * w t)) := by
  rw [constant_input, norm_smul, Real.norm_of_nonneg (sub_nonneg.mpr (retained_le_one hρ hw)),
    mul_comm]

/-- Each additional write removes at most ρ times its weight from the
remaining fraction of the original value. -/
theorem product_le_sum (hρ : ρ ∈ Icc (0 : ℝ) 1) (hw : ∀ t < n, w t ∈ Icc (0 : ℝ) 1) :
    1 - (∏ t ∈ range n, (1 - ρ * w t)) ≤ ρ * ∑ t ∈ range n, w t := by
  induction n with
  | zero => simp
  | succ n ih =>
    have earlier : ∀ t < n, w t ∈ Icc (0 : ℝ) 1 := fun t ht => hw t (Nat.lt_succ_of_lt ht)
    have inc := mul_le_of_le_one_left (mul_nonneg hρ.1 (hw n (Nat.lt_succ_self n)).1)
      (retained_le_one hρ earlier)
    rw [prod_range_succ, sum_range_succ]
    linarith only [ih earlier, inc]

/-- A budget on the actual weights controls the final displacement. -/
theorem cumulative_bound (hρ : ρ ∈ Icc (0 : ℝ) 1) (hw : ∀ t < n, w t ∈ Icc (0 : ℝ) 1)
    (hD : 0 ≤ D) (hv : ∀ t < n, ‖v t - x‖ ≤ D) :
    ‖memory ρ w v x n - x‖ ≤ D * ρ * ∑ t ∈ range n, w t := by
  rw [mul_assoc]
  exact (product_bound hρ hw hv).trans (mul_le_mul_of_nonneg_left (product_le_sum hρ hw) hD)

/-- The same budget works at every exit k ≤ n, even if the choice of k
depends on the states seen so far. -/
theorem budget_at_exit (hρ : ρ ∈ Icc (0 : ℝ) 1) (hw : ∀ t < n, w t ∈ Icc (0 : ℝ) 1)
    (hD : 0 ≤ D) (hv : ∀ t < n, ‖v t - x‖ ≤ D)
    (hB : (∑ t ∈ range n, w t) ≤ B) (hk : k ≤ n) :
    ‖memory ρ w v x k - x‖ ≤ D * ρ * B := by
  have hsum : (∑ t ∈ range k, w t) ≤ ∑ t ∈ range n, w t :=
    sum_le_sum_of_subset_of_nonneg (range_mono hk) fun t ht _ => (hw t (mem_range.mp ht)).1
  exact (cumulative_bound hρ (fun t ht => hw t (lt_of_lt_of_le ht hk)) hD
    (fun t ht => hv t (lt_of_lt_of_le ht hk))).trans
      (mul_le_mul_of_nonneg_left (hsum.trans hB) (mul_nonneg hD hρ.1))

/-- For a direct Chevron write the weight of any one slot is at most the
total admitted across all slots. This includes passes with zero admission. -/
theorem admitted_mass_bound {ι : Type*} [Fintype ι] {p r : ℕ → ι → ℝ}
    (i : ι) (hp : ∀ t < n, p t ∈ stdSimplex ℝ ι)
    (hr : ∀ t < n, ∀ j, r t j ∈ Icc (0 : ℝ) 1)
    (hρ : ρ ∈ Icc (0 : ℝ) 1) (hD : 0 ≤ D) (hv : ∀ t < n, ‖v t - x‖ ≤ D)
    (hk : k ≤ n) :
    ‖memory ρ (fun t => route (p t) (r t) (some i)) v x k - x‖ ≤
      D * ρ * ∑ t ∈ range n, mass (p t) (r t) := by
  have pos (t) (ht : t < n) (j : ι) : 0 ≤ p t j * r t j :=
    mul_nonneg ((hp t ht).1 j) (hr t ht j).1
  have le (t) (ht : t < n) : p t i * r t i ≤ mass (p t) (r t) :=
    single_le_sum (f := fun j => p t j * r t j) (fun j _ => pos t ht j) (mem_univ i)
  apply budget_at_exit hρ _ hD hv _ hk
  · exact fun t ht => ⟨pos t ht i, (le t ht).trans (mass_mem (hp t ht) (hr t ht)).2⟩
  · exact sum_le_sum fun t ht => le t (mem_range.mp ht)

/-- A veto at every step preserves the slot for any sequence of inputs. -/
theorem veto (ρ : ℝ) (v : ℕ → E) (x : E) (n : ℕ) :
    memory ρ (fun _ => 0) v x n = x := by
  induction n with
  | zero => rfl
  | succ n ih => simp [memory, ih]

/-- Unit input into an empty scalar slot at a fixed write weight. -/
theorem unit_writes (ρ a : ℝ) (n : ℕ) :
    memory ρ (fun _ => a) (fun _ => (1 : ℝ)) 0 n = 1 - (1 - ρ * a) ^ n := by
  simpa [prod_const] using constant_input ρ (fun _ => a) (0 : ℝ) 1 n

/-- However small the positive effective step, some finite run passes half. -/
theorem eventually_above_half {a : ℝ} (ha : 0 < ρ * a) :
    ∃ n, 1/2 < memory ρ (fun _ => a) (fun _ => (1 : ℝ)) 0 n := by
  obtain ⟨n, hn⟩ := exists_pow_lt_of_lt_one (show (0 : ℝ) < 1/2 by norm_num)
    (show 1 - ρ * a < 1 by linarith)
  refine ⟨n, ?_⟩
  rw [unit_writes]
  linarith

end
end Equus.Chevron

#print axioms Equus.Chevron.product_bound
#print axioms Equus.Chevron.constant_input
#print axioms Equus.Chevron.product_bound_attained
#print axioms Equus.Chevron.product_le_sum
#print axioms Equus.Chevron.cumulative_bound
#print axioms Equus.Chevron.budget_at_exit
#print axioms Equus.Chevron.admitted_mass_bound
#print axioms Equus.Chevron.veto
#print axioms Equus.Chevron.unit_writes
#print axioms Equus.Chevron.eventually_above_half
