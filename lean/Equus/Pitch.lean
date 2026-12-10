import Equus.Dimension
import Mathlib.LinearAlgebra.Matrix.Notation

namespace Equus

/-- From successive pitch changes (a, b), ask later for the sign of a+b or b-a. -/
def pitchCues : Cues 2 2 := !![1, 1; -1, 1]

theorem pitch_scores (a b : ℝ) :
    pitchCues.mulVecLin ![a, b] = ![a + b, b - a] := by
  ext i
  fin_cases i <;> simp [pitchCues, Matrix.mulVec, dotProduct, Fin.sum_univ_two]
  ring

theorem pitch_rank : pitchCues.rank = 2 := by
  have unit : IsUnit pitchCues := by
    rw [Matrix.isUnit_iff_isUnit_det, isUnit_iff_ne_zero]
    norm_num [pitchCues, Matrix.det_fin_two]
  simpa using pitchCues.rank_of_isUnit unit

/-- Two registers suffice, and one cannot handle both later questions. -/
theorem pitch_memory (m : ℕ) : CanRetain pitchCues m ↔ 2 ≤ m := by
  rw [canRetain_iff_rank_le, pitch_rank]

/-- If the question is fixed in advance, its single running score suffices. -/
theorem one_cue_suffices {k : ℕ} (A : Cues 1 k) : CanRetain A 1 := by
  apply (canRetain_iff_rank_le A 1).2
  exact A.rank_le_height

end Equus
