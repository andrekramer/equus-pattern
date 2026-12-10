import Equus.Antipodes

namespace Equus

variable {c k m n : ℕ}

/-- Extend a coordinate vector with zeros, or drop coordinates past n. -/
private def resize (m n : ℕ) : Coords m →ₗ[ℝ] Coords n where
  toFun x i := if h : i.val < m then x ⟨i.val, h⟩ else 0
  map_add' x y := by ext i; by_cases h : i.val < m <;> simp [h]
  map_smul' a x := by ext i; by_cases h : i.val < m <;> simp [h]

private theorem resize_back (h : m ≤ n) (x : Coords m) :
    resize n m (resize m n x) = x := by
  ext i
  simp [resize, i.isLt, lt_of_lt_of_le i.isLt h]

/-- Extra registers can be left unused. -/
theorem canRetain_of_le {A : Cues c k} (works : CanRetain A m) (h : m ≤ n) :
    CanRetain A n := by
  obtain ⟨encode, act, hc, correct⟩ := works
  refine ⟨fun x => resize m n (encode x), fun z => act (resize n m z),
    (resize m n).continuous_of_finiteDimensional.comp hc, ?_⟩
  intro x i
  simpa only [resize_back h] using correct x i

/-- Necessity, including nonlinear encoders and arbitrary binary decoders. -/
theorem rank_le_of_canRetain {A : Cues c k} (works : CanRetain A m) : A.rank ≤ m := by
  classical
  obtain ⟨encode, act, hc, correct⟩ := works
  by_contra! smaller
  -- Every attainable score vector has a history. Choose such histories linearly.
  let L := A.mulVecLin
  obtain ⟨sectionMap, section_spec⟩ :=
    L.rangeRestrict.exists_rightInverse_of_surjective L.range_rangeRestrict
  have recover : Function.LeftInverse L.rangeRestrict sectionMap :=
    LinearMap.congr_fun section_spec
  -- Vary m+1 independent score coordinates, and feed their histories to the encoder.
  let embed : Coords (m + 1) →ₗ[ℝ] Coords k :=
    sectionMap.comp ((scoreCoords A).symm.toLinearMap.comp (resize (m + 1) A.rank))
  obtain ⟨u, nonzero, same⟩ := antipodal_collision (hc.comp embed.continuous_of_finiteDimensional)
  change encode (embed u) = encode (embed (-u)) at same
  rw [map_neg] at same
  have silent := scores_zero_of_antipodal_collision correct same
  -- Exact actions force all these scores to vanish. Recovering u now forces u = 0.
  have zeroScores : L.rangeRestrict (embed u) = 0 := Subtype.ext silent
  change L.rangeRestrict (sectionMap ((scoreCoords A).symm (resize _ _ u))) = 0 at zeroScores
  rw [recover] at zeroScores
  have paddedZero : resize (m + 1) A.rank u = 0 := by
    simpa using congrArg (scoreCoords A) zeroScores
  apply nonzero
  rw [← resize_back smaller u, paddedZero, map_zero]

/-- The minimum number of continuous real memory coordinates equals the cue rank. -/
theorem canRetain_iff_rank_le (A : Cues c k) (m : ℕ) :
    CanRetain A m ↔ A.rank ≤ m :=
  ⟨rank_le_of_canRetain, canRetain_of_le (canRetain_rank A)⟩

end Equus
