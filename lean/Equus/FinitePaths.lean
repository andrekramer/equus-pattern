import Equus.TwoStep
import Mathlib.Data.Fintype.Pi
import Mathlib.Algebra.BigOperators.Fin

/-!
# Finite paths and the KL chain rule

The start x is fixed. A path lists only the n subsequent states. With m+1
moves left, a time-dependent Markov policy uses row K m x. Only rows used
within the horizon must be stochastic. Candidate entries may be zero.
-/

namespace Equus.FiniteHorizon
noncomputable section
open Equus.Gibbs Equus.TwoStep

abbrev Path (S : Type*) (n : ℕ) := Fin n → S
abbrev Policy (S : Type*) := ℕ → S → S → ℝ

variable {S : Type*} {n : ℕ} {K R : Policy S}

/-- Add one state at the front of a path. -/
def prepend (y : S) (w : Path S n) : Path S (n + 1) :=
  Fin.cons (α := fun _ => S) y w

/-- The state just before move t, starting at x. -/
def source (x : S) (w : Path S n) (t : Fin n) : S := prepend x w t.castSucc

def endpoint (x : S) (w : Path S n) : S := prepend x w (Fin.last n)

/-- Number of moves left after this one. -/
def remaining (t : Fin n) : ℕ := n - (t.val + 1)

theorem remaining_lt (t : Fin n) : remaining t < n := by
  unfold remaining
  omega

@[simp] theorem endpoint_zero (x : S) (w : Path S 0) : endpoint x w = x := by
  simp [endpoint, prepend]

@[simp] theorem endpoint_prepend (x y : S) (w : Path S n) :
    endpoint x (prepend y w) = endpoint y w := by
  rw [endpoint, ← Fin.succ_last]
  exact Fin.cons_succ (α := fun _ => S) x (prepend y w) (Fin.last n)

@[simp] theorem source_zero (x : S) (w : Path S (n + 1)) : source x w 0 = x := by
  simp [source, prepend]

@[simp] theorem source_prepend (x y : S) (w : Path S n) (t : Fin n) :
    source x (prepend y w) t.succ = source y w t := by
  rw [source, Fin.castSucc_succ]
  exact Fin.cons_succ (α := fun _ => S) x (prepend y w) t.castSucc

@[simp] theorem remaining_zero : remaining (0 : Fin (n + 1)) = n := by
  simp [remaining]

@[simp] theorem remaining_succ (t : Fin n) : remaining t.succ = remaining t := by
  simp [remaining, Nat.succ_sub_succ_eq_sub]

/-- Probability of a path, as a product of the actual transition probabilities. -/
def law (n : ℕ) (K : Policy S) (x : S) (w : Path S n) : ℝ :=
  ∏ t : Fin n, K (remaining t) (source x w t) (w t)

@[simp] theorem law_zero (K : Policy S) (x : S) (w : Path S 0) : law 0 K x w = 1 := by
  simp [law]

theorem law_prepend (K : Policy S) (x y : S) (w : Path S n) :
    law (n+1) K x (prepend y w) = K n x y * law n K y w := by
  rw [law, Fin.prod_univ_succ]
  simp only [remaining_zero, source_zero, remaining_succ, source_prepend]
  simp only [prepend, Fin.cons_zero, Fin.cons_succ, law]

/-- Strict positivity is required of the reference rows in the real KL sum. -/
def Positive (n : ℕ) (R : Policy S) : Prop := ∀ m < n, ∀ x y, 0 < R m x y

theorem Positive.tail (h : Positive (n+1) R) : Positive n R :=
  fun m hm => h m (Nat.lt_succ_of_lt hm)

theorem law_pos (hR : Positive n R) (x : S) (w : Path S n) : 0 < law n R x w :=
  Finset.prod_pos fun t _ => hR _ (remaining_lt t) _ _

variable [Fintype S]

def Valid (n : ℕ) (K : Policy S) : Prop := ∀ m < n, ∀ x, K m x ∈ stdSimplex ℝ S

theorem Valid.tail (h : Valid (n+1) K) : Valid n K :=
  fun m hm => h m (Nat.lt_succ_of_lt hm)

/-- Split a finite sum over paths at the first move. -/
theorem sum_paths (f : Path S (n+1) → ℝ) :
    (∑ w, f w) = ∑ y, ∑ w : Path S n, f (prepend y w) := by
  rw [← (Fin.consEquiv (fun _ : Fin (n+1) => S)).sum_comp f, Fintype.sum_prod_type]
  rfl

theorem law_mem (hK : Valid n K) (x : S) : law n K x ∈ stdSimplex ℝ (Path S n) := by
  refine ⟨fun w => Finset.prod_nonneg fun t _ => (hK _ (remaining_lt t) _).1 _, ?_⟩
  induction n generalizing x with
  | zero => rw [Fintype.sum_unique, law_zero]
  | succ n ih =>
    rw [sum_paths]
    simp only [law_prepend, ← Finset.mul_sum, fun y => ih hK.tail y, mul_one]
    exact (hK n (Nat.lt_succ_self n) x).2

/-- Sum of row divergences charged at the states of this particular path. -/
def charges (K R : Policy S) (x : S) (w : Path S n) : ℝ :=
  ∑ t : Fin n, klSum (K (remaining t) (source x w t)) (R (remaining t) (source x w t))

theorem charges_prepend (K R : Policy S) (x y : S) (w : Path S n) :
    charges K R x (prepend y w) = klSum (K n x) (R n x) + charges K R y w := by
  rw [charges, Fin.sum_univ_succ]
  simp only [remaining_zero, source_zero, remaining_succ, source_prepend, charges]

/-- Expected total of the row charges under the candidate policy. -/
def expectedKL (n : ℕ) (K R : Policy S) (x : S) : ℝ :=
  ∑ w : Path S n, law n K x w * charges K R x w

private theorem expectedKL_succ (hK : Valid (n+1) K) (R : Policy S) (x : S) :
    expectedKL (n+1) K R x =
      klSum (K n x) (R n x) + ∑ y, K n x y * expectedKL n K R y := by
  let a := klSum (K n x) (R n x)
  have step (y : S) :
      (∑ w : Path S n, law n K y w * (a + charges K R y w)) = a + expectedKL n K R y := by
    simp only [mul_add, Finset.sum_add_distrib, ← Finset.sum_mul,
      (law_mem hK.tail y).2, one_mul, expectedKL]
  rw [expectedKL, sum_paths]
  simp only [law_prepend, charges_prepend, mul_assoc, ← Finset.mul_sum]
  change (∑ y, K n x y * ∑ w : Path S n, law n K y w * (a + charges K R y w)) = _
  simp only [step]
  simp only [mul_add, Finset.sum_add_distrib, ← Finset.sum_mul,
    (hK n (Nat.lt_succ_self n) x).2, one_mul, a]

/-- One use of the two-step chain rule, with an entire suffix as the second outcome. -/
private theorem kl_succ (hK : Valid (n+1) K) (hR : Positive (n+1) R) (x : S) :
    klSum (law (n+1) K x) (law (n+1) R x) =
      klSum (K n x) (R n x) + ∑ y, K n x y * klSum (law n K y) (law n R y) := by
  calc
    _ = klSum (joint (K n x) (law n K)) (joint (R n x) (law n R)) := by
      unfold klSum
      rw [sum_paths, Fintype.sum_prod_type]
      simp only [joint, law_prepend]
    _ = _ := kl_chain (hR n (Nat.lt_succ_self n) x) (law_pos hR.tail) (law_mem hK.tail)

/-- Path KL is the expected sum of the local KL charges. The proof never
conditions on a path of zero mass. -/
theorem path_chain (hK : Valid n K) (hR : Positive n R) (x : S) :
    klSum (law n K x) (law n R x) = expectedKL n K R x := by
  induction n generalizing x with
  | zero => simp [klSum, expectedKL, charges]
  | succ n ih =>
    rw [kl_succ hK hR, expectedKL_succ hK]
    simp only [fun y => ih hK.tail hR.tail y]

/-- Equivalent form with the time sum outside the expectation. -/
theorem chain_by_time (hK : Valid n K) (hR : Positive n R) (x : S) :
    klSum (law n K x) (law n R x) =
      ∑ t : Fin n, ∑ w : Path S n, law n K x w *
        klSum (K (remaining t) (source x w t)) (R (remaining t) (source x w t)) := by
  rw [path_chain hK hR, expectedKL]
  simp only [charges, Finset.mul_sum]
  exact Finset.sum_comm

end
end Equus.FiniteHorizon

#print axioms Equus.FiniteHorizon.law_mem
#print axioms Equus.FiniteHorizon.path_chain
#print axioms Equus.FiniteHorizon.chain_by_time
