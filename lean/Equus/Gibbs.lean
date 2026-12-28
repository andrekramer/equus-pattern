import Mathlib.Analysis.Convex.StdSimplex
import Mathlib.InformationTheory.KullbackLeibler.KLFun
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring

/-!
# The Gibbs variational identity for a single transition

Both the passive row p and the candidate q are in the finite probability
simplex. The cost c is real-valued. A transition forbidden by p costs
infinity if q uses it. On the support of p, all calculations are real sums.
-/

namespace Equus.Gibbs
noncomputable section

open Real InformationTheory
open scoped Classical

variable {ι : Type*} {p q : ι → ℝ}

/-- Every outcome impossible under p is also impossible under q. -/
def Supported (q p : ι → ℝ) : Prop := ∀ i, p i = 0 → q i = 0

theorem supported_of_pos (hp : ∀ i, 0 < p i) : Supported q p :=
  fun i hi => ((hp i).ne' hi).elim

variable [Fintype ι]

/-- Real-valued KL sum for supported rows. A zero numerator contributes zero. -/
def klSum (q p : ι → ℝ) : ℝ := ∑ i, q i * log (q i / p i)

/-- KL in nats, with an explicit infinite value outside the passive support. -/
def kl (q p : ι → ℝ) : WithTop ℝ :=
  if Supported q p then ↑(klSum q p) else ⊤

theorem kl_eq_of_supported (h : Supported q p) : kl q p = ↑(klSum q p) :=
  if_pos h

theorem kl_eq_top_iff : kl q p = ⊤ ↔ ¬ Supported q p := by
  simp [kl]

/-- Express KL as a sum of nonnegative terms. The linear corrections
cancel because the two rows have the same total mass. -/
private theorem klSum_eq (hq : q ∈ stdSimplex ℝ ι) (hp : p ∈ stdSimplex ℝ ι)
    (h : Supported q p) :
    klSum q p = ∑ i, p i * klFun (q i / p i) := by
  calc
    klSum q p = ∑ i, (q i * log (q i / p i) + p i - q i) := by
      rw [Finset.sum_sub_distrib, Finset.sum_add_distrib, hp.2, hq.2, add_sub_cancel_right]
      rfl
    _ = _ := by
      refine Finset.sum_congr rfl fun i _ => ?_
      by_cases hi : p i = 0
      · simp [hi, h i hi]
      have cancel : p i * (q i / p i) = q i := by field_simp
      rw [klFun_apply, mul_sub, mul_add, ← mul_assoc, cancel, mul_one]

theorem kl_nonneg (hq : q ∈ stdSimplex ℝ ι) (hp : p ∈ stdSimplex ℝ ι) :
    0 ≤ kl q p := by
  by_cases h : Supported q p
  · rw [kl_eq_of_supported h, WithTop.coe_nonneg, klSum_eq hq hp h]
    exact Finset.sum_nonneg fun i _ =>
      mul_nonneg (hp.1 i) (klFun_nonneg (div_nonneg (hq.1 i) (hp.1 i)))
  · rw [kl_eq_top_iff.mpr h]
    exact le_top

theorem kl_eq_zero_iff (hq : q ∈ stdSimplex ℝ ι) (hp : p ∈ stdSimplex ℝ ι) :
    kl q p = 0 ↔ q = p := by
  constructor
  · intro hz
    have h : Supported q p := by
      by_contra bad
      rw [kl_eq_top_iff.mpr bad] at hz
      exact WithTop.top_ne_coe (a := (0 : ℝ)) hz
    rw [kl_eq_of_supported h, ← WithTop.coe_zero, WithTop.coe_eq_coe, klSum_eq hq hp h] at hz
    have each := (Finset.sum_eq_zero_iff_of_nonneg fun i _ =>
      mul_nonneg (hp.1 i) (klFun_nonneg (div_nonneg (hq.1 i) (hp.1 i)))).mp hz
    funext i
    by_cases hi : p i = 0
    · exact (h i hi).trans hi.symm
    have zero := (mul_eq_zero.mp (each i (Finset.mem_univ i))).resolve_left hi
    exact (div_eq_one_iff_eq hi).mp ((klFun_eq_zero_iff (div_nonneg (hq.1 i) (hp.1 i))).mp zero)
  · rintro rfl
    rw [kl, if_pos (show Supported q q from fun _ e => e)]
    have self : klSum q q = 0 := by
      refine Finset.sum_eq_zero fun i _ => ?_
      by_cases hi : q i = 0
      · simp [hi]
      · simp [div_self hi]
    rw [self, WithTop.coe_zero]

/-- Expected terminal cost plus the cost of departing from the passive row. -/
def objective (p c q : ι → ℝ) : WithTop ℝ :=
  ↑(∑ i, q i * c i) + kl q p

/-- The normalising constant Z. -/
def partition (p c : ι → ℝ) : ℝ := ∑ i, p i * exp (-c i)

/-- Reweight p by the exponential of minus the terminal cost. -/
def tilt (p c : ι → ℝ) (i : ι) : ℝ := p i * exp (-c i) / partition p c

theorem partition_pos (hp : p ∈ stdSimplex ℝ ι) (c : ι → ℝ) : 0 < partition p c := by
  obtain ⟨i, hi, hpi⟩ := Finset.exists_ne_zero_of_sum_ne_zero
    (show ∑ i, p i ≠ 0 by rw [hp.2]; exact one_ne_zero)
  exact Finset.sum_pos' (fun j _ => mul_nonneg (hp.1 j) (exp_pos _).le)
    ⟨i, hi, mul_pos (lt_of_le_of_ne (hp.1 i) (Ne.symm hpi)) (exp_pos _)⟩

theorem tilt_mem (hp : p ∈ stdSimplex ℝ ι) (c : ι → ℝ) :
    tilt p c ∈ stdSimplex ℝ ι := by
  have hz := partition_pos hp c
  refine ⟨fun i => div_nonneg (mul_nonneg (hp.1 i) (exp_pos _).le) hz.le, ?_⟩
  unfold tilt
  rw [← Finset.sum_div]
  exact div_self hz.ne'

theorem supported_tilt_iff (hp : p ∈ stdSimplex ℝ ι) (c : ι → ℝ) :
    Supported q (tilt p c) ↔ Supported q p := by
  simp [Supported, tilt, div_eq_zero_iff, (partition_pos hp c).ne', exp_ne_zero]

/-- The real-sum identity for later use with transition rows and path laws. -/
theorem gibbs_finite (hp : p ∈ stdSimplex ℝ ι) (hq : q ∈ stdSimplex ℝ ι)
    (h : Supported q p) (c : ι → ℝ) :
    (∑ i, q i * c i) + klSum q p = -log (partition p c) + klSum q (tilt p c) := by
  have hz := (partition_pos hp c).ne'
  calc
    _ = ∑ i, (q i * c i + q i * log (q i / p i)) := Finset.sum_add_distrib.symm
    _ = ∑ i, (q i * (-log (partition p c)) + q i * log (q i / tilt p c i)) := by
      refine Finset.sum_congr rfl fun i _ => ?_
      by_cases hi : q i = 0
      · simp [hi]
      have hpi := mt (h i) hi
      have hw := mul_ne_zero hpi (exp_ne_zero (-c i))
      unfold tilt
      rw [log_div hi hpi, log_div hi (div_ne_zero hw hz), log_div hw hz,
        log_mul hpi (exp_ne_zero _), log_exp]
      ring
    _ = _ := by
      rw [Finset.sum_add_distrib, ← Finset.sum_mul, hq.2, one_mul]
      rfl

/-- The excess over the free energy is exactly KL to the tilted row.
This holds even when both sides are infinite. -/
theorem gibbs_identity (hp : p ∈ stdSimplex ℝ ι) (hq : q ∈ stdSimplex ℝ ι) (c : ι → ℝ) :
    objective p c q = ↑(-log (partition p c)) + kl q (tilt p c) := by
  unfold objective kl
  rw [supported_tilt_iff hp c]
  by_cases h : Supported q p
  · simp only [if_pos h, ← WithTop.coe_add, gibbs_finite hp hq h c]
  · simp [h]

theorem optimal_iff (hp : p ∈ stdSimplex ℝ ι) (hq : q ∈ stdSimplex ℝ ι) (c : ι → ℝ) :
    objective p c q = ↑(-log (partition p c)) ↔ q = tilt p c := by
  rw [gibbs_identity hp hq, ← kl_eq_zero_iff hq (tilt_mem hp c)]
  simpa only [add_zero] using
    (WithTop.add_left_inj (x := (↑(-log (partition p c)) : WithTop ℝ))
      (y := kl q (tilt p c)) (z := 0) WithTop.coe_ne_top)

/-- Minimise over the whole probability simplex, including its boundary. -/
theorem gibbs_minimum (hp : p ∈ stdSimplex ℝ ι) (c : ι → ℝ) :
    IsLeast (objective p c '' stdSimplex ℝ ι) ↑(-log (partition p c)) := by
  have ht := tilt_mem hp c
  refine ⟨⟨tilt p c, ht, (optimal_iff hp ht c).mpr rfl⟩, ?_⟩
  rintro _ ⟨q, hq, rfl⟩
  rw [gibbs_identity hp hq]
  exact le_add_of_nonneg_right (kl_nonneg hq ht)

/-- With negative log likelihood as cost, the minimiser is the posterior
and the minimum is minus the log evidence. -/
theorem bayes (hp : p ∈ stdSimplex ℝ ι) {L : ι → ℝ} (hL : ∀ i, 0 < L i) :
    IsLeast (objective p (fun i => -log (L i)) '' stdSimplex ℝ ι)
      ↑(-log (∑ i, p i * L i)) ∧
    ∀ q ∈ stdSimplex ℝ ι,
      objective p (fun i => -log (L i)) q = ↑(-log (∑ i, p i * L i)) ↔
        q = fun i => p i * L i / (∑ j, p j * L j) := by
  have undo (i : ι) : exp (- -log (L i)) = L i := by rw [neg_neg, exp_log (hL i)]
  constructor
  · simpa only [partition, undo] using gibbs_minimum hp (fun i => -log (L i))
  · intro q hq
    have post : tilt p (fun i => -log (L i)) = fun i => p i * L i / (∑ j, p j * L j) := by
      funext i
      simp only [tilt, partition, undo]
    simpa only [post, partition, undo] using optimal_iff hp hq (fun i => -log (L i))

end
end Equus.Gibbs

#print axioms Equus.Gibbs.gibbs_finite
#print axioms Equus.Gibbs.gibbs_identity
#print axioms Equus.Gibbs.optimal_iff
#print axioms Equus.Gibbs.gibbs_minimum
#print axioms Equus.Gibbs.bayes
