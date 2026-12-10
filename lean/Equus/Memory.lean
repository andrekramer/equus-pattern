import Mathlib.LinearAlgebra.Matrix.Rank
import Mathlib.Topology.Algebra.Module.FiniteDimension

/-! # Retaining differences for a later question

A row of `A` is a possible question. Its dot product with the history is the
score. The encoder sees the history alone. The decoder then sees a memory
state and a row index. A zero score permits either action.
-/

namespace Equus

abbrev Coords (n : ℕ) := Fin n → ℝ
abbrev Cues (c k : ℕ) := Matrix (Fin c) (Fin k) ℝ

variable {c k m : ℕ}

/-- Exact answers to every later cue, with no constraint on ties. -/
def Exact (A : Cues c k) (encode : Coords k → Coords m)
    (act : Coords m → Fin c → Bool) : Prop :=
  ∀ x i, (0 < A.mulVecLin x i → act (encode x) i = true) ∧
         (A.mulVecLin x i < 0 → act (encode x) i = false)

/-- The encoder is continuous. The binary action may have a sharp threshold. -/
def CanRetain (A : Cues c k) (m : ℕ) : Prop :=
  ∃ (encode : Coords k → Coords m) (act : Coords m → Fin c → Bool),
    Continuous encode ∧ Exact A encode act

/-- If opposite histories share a state, every allowed score must vanish there. -/
theorem scores_zero_of_antipodal_collision {A : Cues c k}
    {encode : Coords k → Coords m} {act : Coords m → Fin c → Bool}
    (correct : Exact A encode act) {x : Coords k} (same : encode x = encode (-x)) :
    A.mulVecLin x = 0 := by
  funext i
  change A.mulVecLin x i = 0
  rcases lt_trichotomy (A.mulVecLin x i) 0 with h | h | h
  · have opposite : 0 < A.mulVecLin (-x) i := by
      rw [map_neg, Pi.neg_apply]
      linarith
    have yes := (correct (-x) i).1 opposite
    rw [← same, (correct x i).2 h] at yes
    contradiction
  · exact h
  · have opposite : A.mulVecLin (-x) i < 0 := by
      rw [map_neg, Pi.neg_apply]
      linarith
    have no := (correct (-x) i).2 opposite
    rw [← same, (correct x i).1 h] at no
    contradiction

/-- A change d can force opposite actions for some baseline and cue exactly
when d is visible to at least one cue. A negative product means strictly
opposite scores, so the convention for ties plays no role. -/
theorem action_relevant_iff (A : Cues c k) (d : Coords k) :
    (∃ x i, A.mulVecLin x i * A.mulVecLin (x + d) i < 0) ↔ A.mulVecLin d ≠ 0 := by
  constructor
  · rintro ⟨x, i, flips⟩ silent
    rw [map_add, silent, add_zero] at flips
    exact (mul_self_nonneg (A.mulVecLin x i)).not_gt flips
  · intro visible
    obtain ⟨i, hi⟩ : ∃ i, A.mulVecLin d i ≠ 0 := by
      by_contra! silent
      exact visible (funext silent)
    -- Put the baseline halfway between -d and zero. The endpoint is d/2.
    refine ⟨(-(1 / 2) : ℝ) • d, i, ?_⟩
    rw [map_add, map_smul, Pi.add_apply, Pi.smul_apply, smul_eq_mul]
    nlinarith [sq_pos_of_ne_zero hi]

/-- Coordinates for the subspace of attainable score vectors. -/
noncomputable def scoreCoords (A : Cues c k) :
    A.mulVecLin.range ≃ₗ[ℝ] Coords A.rank :=
  (Module.finBasis ℝ A.mulVecLin.range).equivFun

/-- Encode all attainable scores in exactly rank(A) real registers. -/
noncomputable def retain (A : Cues c k) : Coords k →ₗ[ℝ] Coords A.rank :=
  (scoreCoords A).toLinearMap.comp A.mulVecLin.rangeRestrict

theorem canRetain_rank (A : Cues c k) : CanRetain A A.rank := by
  classical
  let act (z : Coords A.rank) (i : Fin c) : Bool :=
    decide (0 < ((scoreCoords A).symm z).val i)
  refine ⟨retain A, act, (retain A).continuous_of_finiteDimensional, ?_⟩
  intro x i
  have recover : ((scoreCoords A).symm (retain A x)).val = A.mulVecLin x := by
    simp [retain]
  constructor
  · intro h
    exact decide_eq_true (by rwa [recover])
  · intro h
    exact decide_eq_false (by rw [recover]; exact not_lt_of_gt h)

/-- Each summand uses just the input at position j. Starting from zero, adding
these vectors one at a time gives the same state as the full-history encoder. -/
theorem retain_sum_inputs (A : Cues c k) (x : Coords k) :
    ∑ j, retain A (Pi.single j (x j)) = retain A x := by
  rw [← map_sum]
  congr 1
  ext i
  simp

/-- The actual left-to-right pass. At step j the only input read is x j. -/
theorem retain_stream (A : Cues c k) (x : Coords k) :
    (List.finRange k).foldl (fun state j => state + retain A (Pi.single j (x j))) 0 =
      retain A x := by
  have contributions := retain_sum_inputs A x
  rwa [Fin.sum_univ_def, List.sum_eq_foldl, List.foldl_map] at contributions

end Equus
