import Equus.GatePrice
import Equus.Reset

/-!
# What does a zero KL charge certify?

The reference for excess cost is the optimal Doob row. It need not be
the passive row. A visit means positive probability under the issued
policy, at a specified time, from a specified starting state.
-/

namespace Equus.FiniteHorizon
noncomputable section
open Gibbs

variable {S : Type*} [Fintype S] {p q : S → ℝ}

/-- The reference row is strictly positive. The issued row may contain zeros. -/
theorem row_charge (hq : q ∈ stdSimplex ℝ S) (hp : p ∈ stdSimplex ℝ S)
    (pos : ∀ i, 0 < p i) :
    0 ≤ klSum q p ∧ (klSum q p = 0 ↔ q = p) := by
  have finite := kl_eq_of_supported (q := q) (supported_of_pos pos)
  have nn := kl_nonneg hq hp
  have eq := kl_eq_zero_iff hq hp
  rw [finite, WithTop.coe_nonneg] at nn
  rw [finite, ← WithTop.coe_zero, WithTop.coe_eq_coe] at eq
  exact ⟨nn, eq⟩

variable {n : ℕ} {K R : Policy S}

/-- A state is visited at time t if some positive-weight path uses it as source. -/
def Visited (K : Policy S) (x : S) (t : Fin n) (i : S) : Prop :=
  ∃ w : Path S n, 0 < law n K x w ∧ source x w t = i

/-- The time-t summand in the Four Equations excess identity. -/
def stepKL (K R : Policy S) (x : S) (t : Fin n) : ℝ :=
  ∑ w : Path S n, law n K x w *
    klSum (K (remaining t) (source x w t)) (R (remaining t) (source x w t))

/-- A zero expected charge determines exactly the rows used at this time.
A zero-weight path contributes zero regardless of its row. -/
theorem stepKL_spec (hk : Valid n K) (hr : Valid n R) (pos : Positive n R)
    (x : S) (t : Fin n) :
    0 ≤ stepKL K R x t ∧
    (stepKL K R x t = 0 ↔ ∀ i, Visited K x t i → K (remaining t) i = R (remaining t) i) := by
  have row (i : S) := row_charge (hk _ (remaining_lt t) i)
    (hr _ (remaining_lt t) i) (pos _ (remaining_lt t) i)
  have hw := (law_mem hk x).1
  have nn (w : Path S n) (_ : w ∈ Finset.univ) :=
    mul_nonneg (hw w) (row (source x w t)).1
  unfold stepKL
  refine ⟨Finset.sum_nonneg nn, ?_⟩
  rw [Finset.sum_eq_zero_iff_of_nonneg nn]
  constructor
  · rintro h i ⟨w, hw', rfl⟩
    exact (row _).2.mp ((mul_eq_zero.mp (h w (Finset.mem_univ _))).resolve_left hw'.ne')
  · intro h w _
    rcases (hw w).eq_or_lt with e | hpos
    · exact mul_eq_zero.mpr (.inl e.symm)
    · exact mul_eq_zero.mpr (.inr ((row _).2.mpr (h _ ⟨w, hpos, rfl⟩)))

variable [DecidableEq S] {P : Matrix S S ℝ}

/-- When optimal and passive coincide on the visited rows, today's
expected extra KL vanishes exactly when those rows are left unchanged. -/
theorem no_drift_iff_zero_kl (hp : Stochastic P) (pos : ∀ i j, 0 < P i j)
    (hk : Valid n K) (c : S → ℝ) (x : S) (t : Fin n)
    (flat : ∀ i, Visited K x t i → doob P c (remaining t) i = P i) :
    (∀ i, Visited K x t i → K (remaining t) i = P i) ↔ stepKL K (doob P c) x t = 0 := by
  rw [(stepKL_spec hk (doob_valid hp c n) (doob_positive hp pos c n) x t).2]
  exact ⟨fun h i hi => (h i hi).trans (flat i hi).symm,
    fun h i hi => (h i hi).trans (flat i hi)⟩

/-- Zero total excess iff the issued policy agrees with the optimal policy
at every visit. No constraints are imposed on unreachable rows. -/
theorem zero_excess_iff_visited (hp : Stochastic P) (pos : ∀ i j, 0 < P i j)
    (hk : Valid n K) (c : S → ℝ) (x : S) :
    controlCost P c n x K - value P c n x = 0 ↔
      ∀ t : Fin n, ∀ i, Visited K x t i → K (remaining t) i = doob P c (remaining t) i := by
  have step := stepKL_spec hk (doob_valid hp c n) (doob_positive hp pos c n) x
  obtain ⟨gap, chain⟩ := excess hp pos hk c x
  rw [gap, chain]
  change (∑ t : Fin n, stepKL K (doob P c) x t) = 0 ↔ _
  rw [Finset.sum_eq_zero_iff_of_nonneg (fun t _ => (step t).1)]
  exact ⟨fun h t => (step t).2.mp (h t (Finset.mem_univ _)),
    fun h t _ => (step t).2.mpr (h t)⟩

end
end Equus.FiniteHorizon

#print axioms Equus.FiniteHorizon.row_charge
#print axioms Equus.FiniteHorizon.stepKL_spec
#print axioms Equus.FiniteHorizon.no_drift_iff_zero_kl
#print axioms Equus.FiniteHorizon.zero_excess_iff_visited

/-! ## A hand can pay zero and still remember the old total -/

namespace Equus.Support
noncomputable section
open FiniteHorizon GatePrice

/-- Score the current hand against a fair passive row for n decisions,
with zero terminal cost. The scoring draws do not update the hand. -/
def quietExcess (x : Support) (n : ℕ) : ℝ :=
  controlCost (target (1/2)) (fun _ => 0) n 0 (script (fun _ => x.prob)) -
    value (target (1/2)) (fun _ => 0) n 0

private theorem fair_interior : (1/2 : ℝ) ∈ Set.Ioo (0 : ℝ) 1 := by
  norm_num [Set.mem_Ioo]

/-- The Four Equations replay identity charges the displayed probability. -/
theorem quietExcess_eq (x : Support) (n : ℕ) :
    x.quietExcess n = n * ForgettingBit.kl x.prob (1/2) := by
  obtain ⟨gap, rows⟩ := replay_charge (n := n) (k := fun _ => x.prob)
    fair_interior (fun _ _ => x.prob_mem) 0
  rw [quietExcess, gap, rows]
  simp

/-- Even a positive number of observations of this unchanged row can
certify only its probability. -/
theorem quietExcess_zero_iff (x : Support) {n : ℕ} (hn : 0 < n) :
    x.quietExcess n = 0 ↔ x.prob = 1/2 := by
  rw [quietExcess_eq, mul_eq_zero, or_iff_right (Nat.cast_ne_zero.mpr hn.ne')]
  exact ⟨fun hz => by
    by_contra h
    exact (ForgettingBit.kl_pos x.prob_mem fair_interior h).ne' hz,
    fun h => by rw [h, ForgettingBit.kl_self fair_interior]⟩

/-- Counterexample for every finite quiet horizon, including a single visit.
A subsequent red count reveals any difference in the retained totals. -/
theorem zero_excess_not_reset :
    (∀ x : Support, ∀ n, x.reopen.quietExcess n = 0) ∧ ¬PassesCounts reopen := by
  refine ⟨fun x n => ?_, reopen_fails⟩
  rw [quietExcess_eq, prob_reopen, ForgettingBit.kl_self fair_interior, mul_zero]

end
end Equus.Support

#print axioms Equus.Support.quietExcess_eq
#print axioms Equus.Support.quietExcess_zero_iff
#print axioms Equus.Support.zero_excess_not_reset
