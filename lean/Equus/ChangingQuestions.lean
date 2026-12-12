import Equus.Dimension

/-! # Changing the questions

The archive is fixed: it keeps A x. Which new questions B can we answer from
that archive? If we plan in advance, how many *additional* continuous real
coordinates must we collect, even if nonlinear summaries are allowed?
-/

namespace Equus

open LinearMap Module

variable {a b k d : ℕ}

/-- A difference that is invisible to the archive but visible to the new questions. -/
def BlindSpot (A : Cues a k) (B : Cues b k) : Prop :=
  ∃ x, A.mulVecLin x = 0 ∧ B.mulVecLin x ≠ 0

/-- Any linear score that kills the archive's kernel factors through the archive. -/
private theorem factor_scores (A : Cues a k) (F : Coords k →ₗ[ℝ] Coords b)
    (h : ker A.mulVecLin ≤ ker F) :
    ∃ D : Coords a →ₗ[ℝ] Coords b, ∀ x, D (A.mulVecLin x) = F x := by
  obtain ⟨s, hs⟩ := A.mulVecLin.rangeRestrict.exists_rightInverse_of_surjective
    A.mulVecLin.range_rangeRestrict
  obtain ⟨D, hD⟩ := (F.comp s).exists_extend
  refine ⟨D, fun x => ?_⟩
  let y := A.mulVecLin.rangeRestrict x
  have same : A.mulVecLin (s y) = A.mulVecLin x :=
    congrArg Subtype.val (LinearMap.congr_fun hs y)
  have silent : s y - x ∈ ker A.mulVecLin := by
    rw [mem_ker, map_sub, same, sub_self]
  have eq : F (s y) = F x := sub_eq_zero.mp ((map_sub F _ _).symm.trans (h silent))
  exact (LinearMap.congr_fun hD y).trans eq

/-- An arbitrary decoder for the new signs exists iff every new score is a
linear combination of the saved scores. Even the decoder need not be continuous. -/
theorem retrospective (A : Cues a k) (B : Cues b k) :
    (∃ act, Exact B A.mulVecLin act) ↔ ∃ D : Cues b a, B = D * A := by
  classical
  constructor
  · rintro ⟨act, h⟩
    have inc : ker A.mulVecLin ≤ ker B.mulVecLin := by
      intro x hx
      have zero := mem_ker.mp hx
      exact mem_ker.mpr (scores_zero_of_antipodal_collision h
        (by rw [map_neg, zero, neg_zero]))
    obtain ⟨F, hF⟩ := factor_scores A B.mulVecLin inc
    refine ⟨LinearMap.toMatrix' F, Matrix.toLin'.injective ?_⟩
    apply LinearMap.ext
    intro x
    change B.mulVecLin x = (LinearMap.toMatrix' F * A).mulVecLin x
    rw [Matrix.mulVecLin_mul, comp_apply, Matrix.mulVecLin_apply (LinearMap.toMatrix' F),
      LinearMap.toMatrix'_mulVec, hF]
  · rintro ⟨D, rfl⟩
    refine ⟨fun y i => decide (0 < D.mulVecLin y i), fun x i => ?_⟩
    rw [Matrix.mulVecLin_mul, comp_apply]
    exact ⟨fun h => decide_eq_true h, fun h => decide_eq_false (not_lt_of_gt h)⟩

/-- Failure gives a concrete pair of histories with the same archive and
strictly opposite required answers to at least one new question. -/
theorem blindSpot_iff (A : Cues a k) (B : Cues b k) :
    BlindSpot A B ↔ ∃ x y i, A.mulVecLin x = A.mulVecLin y ∧
      B.mulVecLin x i * B.mulVecLin y i < 0 := by
  constructor
  · rintro ⟨d, hd, visible⟩
    obtain ⟨x, i, opposite⟩ := (action_relevant_iff B d).mpr visible
    exact ⟨x, x + d, i, by rw [map_add, hd, add_zero], opposite⟩
  · rintro ⟨x, y, i, same, opposite⟩
    refine ⟨x - y, by rw [map_sub, same, sub_self], ?_⟩
    rw [map_sub, sub_ne_zero]
    intro eq
    rw [eq] at opposite
    exact (mul_self_nonneg _).not_gt opposite

theorem no_blindSpot_iff (A : Cues a k) (B : Cues b k) :
    ¬ BlindSpot A B ↔ ∃ act, Exact B A.mulVecLin act := by
  classical
  constructor
  · intro h
    obtain ⟨D, hD⟩ := factor_scores A B.mulVecLin
      (fun x hx => mem_ker.mpr (by_contra fun hn => h ⟨x, mem_ker.mp hx, hn⟩))
    refine ⟨fun y i => decide (0 < D y i), fun x i => ?_⟩
    dsimp only
    rw [hD]
    exact ⟨fun h => decide_eq_true h, fun h => decide_eq_false (not_lt_of_gt h)⟩
  · rintro ⟨_, h⟩ ⟨x, silent, visible⟩
    exact visible (scores_zero_of_antipodal_collision h (by rw [map_neg, silent, neg_zero]))

/-- The new scores still free to vary when the archived scores are fixed. -/
noncomputable def unseen (A : Cues a k) (B : Cues b k) :=
  B.mulVecLin.comp (ker A.mulVecLin).subtype

/-- Rank-nullity on the old kernel computes the extra dimension. -/
theorem rank_fromRows (A : Cues a k) (B : Cues b k) :
    (A.fromRows B).rank = A.rank + finrank ℝ (unseen A B).range := by
  let C := (A.fromRows B).mulVecLin
  have both (x : Coords k) : x ∈ ker C ↔ x ∈ ker A.mulVecLin ∧ x ∈ ker B.mulVecLin := by
    simp only [C, mem_ker, Matrix.mulVecLin_apply, Matrix.fromRows_mulVec]
    constructor
    · intro h
      exact ⟨funext (fun i => congrFun h (.inl i)), funext (fun i => congrFun h (.inr i))⟩
    · rintro ⟨h, g⟩
      funext i
      cases i with
      | inl j => exact congrFun h j
      | inr j => exact congrFun g j
  have sub : ker C ≤ ker A.mulVecLin := fun x hx => ((both x).mp hx).1
  have hker : ker (unseen A B) = (ker C).comap (ker A.mulVecLin).subtype := by
    ext x
    change x.val ∈ ker B.mulVecLin ↔ x.val ∈ ker C
    rw [both, and_iff_right x.property]
  have h := (unseen A B).finrank_range_add_finrank_ker
  rw [hker, (Submodule.comapSubtypeEquivOfLe sub).finrank_eq] at h
  have hA := A.mulVecLin.finrank_range_add_finrank_ker
  have hC := C.finrank_range_add_finrank_ker
  change finrank ℝ C.range = finrank ℝ A.mulVecLin.range + _
  omega

/-- The original linear archive stays fixed. The extra record is written
while x is still available, before one of the new questions is chosen. -/
def CanSupplement (A : Cues a k) (B : Cues b k) (d : ℕ) : Prop :=
  ∃ (save : Coords k → Coords d) (act : Coords a → Coords d → Fin b → Bool),
    Continuous save ∧ ∀ x i,
      (0 < B.mulVecLin x i → act (A.mulVecLin x) (save x) i = true) ∧
      (B.mulVecLin x i < 0 → act (A.mulVecLin x) (save x) i = false)

/-- Restrict to histories with the identical old record zero. Then the new
record alone must solve the original delayed-question problem on this space. -/
private theorem necessary {A : Cues a k} {B : Cues b k}
    (works : CanSupplement A B d) : finrank ℝ (unseen A B).range ≤ d := by
  obtain ⟨save, act, hc, correct⟩ := works
  let K := ker A.mulVecLin
  let e := (Module.finBasis ℝ K).equivFun.symm
  let T := K.subtype.comp e.toLinearMap
  let C := LinearMap.toMatrix' ((unseen A B).comp e.toLinearMap)
  have eval (x : Coords (finrank ℝ K)) : C.mulVecLin x = B.mulVecLin (T x) :=
    LinearMap.toMatrix'_mulVec ((unseen A B).comp e.toLinearMap) x
  have rank : C.rank = finrank ℝ (unseen A B).range := by
    have eq : C.mulVecLin = (unseen A B).comp e.toLinearMap :=
      LinearMap.ext eval
    unfold Matrix.rank
    rw [eq, range_comp_of_range_eq_top _ (range_eq_top.mpr e.surjective)]
  rw [← rank]
  apply rank_le_of_canRetain
  refine ⟨fun x => save (T x), act 0, hc.comp T.continuous_of_finiteDimensional, ?_⟩
  intro x i
  have zero : A.mulVecLin (T x) = 0 := (e x).property
  rw [eval]
  simpa only [zero] using correct (T x) i

/-- A linear supplement suffices. Extend coordinates of B restricted to
ker A, then reconstruct the remaining part of B from the old record. -/
private theorem sufficient (A : Cues a k) (B : Cues b k)
    (h : finrank ℝ (unseen A B).range ≤ d) : CanSupplement A B d := by
  classical
  let L := unseen A B
  let e := (Module.finBasis ℝ L.range).equivFun
  obtain ⟨E, hE⟩ := (e.toLinearMap.comp L.rangeRestrict).exists_extend
  let read := L.range.subtype.comp e.symm.toLinearMap
  have silent : ker A.mulVecLin ≤ ker (B.mulVecLin - read.comp E) := by
    intro x hx
    let u : ker A.mulVecLin := ⟨x, hx⟩
    have he : E x = e (L.rangeRestrict u) := LinearMap.congr_fun hE u
    rw [mem_ker, LinearMap.sub_apply, comp_apply, he, sub_eq_zero]
    change B.mulVecLin x = (e.symm (e (L.rangeRestrict u))).val
    rw [e.symm_apply_apply]
    rfl
  obtain ⟨D, hD⟩ := factor_scores A _ silent
  let save (x : Coords k) (i : Fin d) :=
    if hi : i.val < finrank ℝ L.range then E x ⟨i.val, hi⟩ else 0
  let take (z : Coords d) (i : Fin (finrank ℝ L.range)) := z (i.castLE h)
  have back (x : Coords k) : take (save x) = E x := by
    funext i
    simp [take, save, i.isLt]
  refine ⟨save, fun y z i => decide (0 < (D y + read (take z)) i), ?_, ?_⟩
  · apply continuous_pi
    intro i
    by_cases hi : i.val < finrank ℝ L.range
    · simp only [save, dif_pos hi]
      exact (continuous_apply _).comp E.continuous_of_finiteDimensional
    · simp only [save, dif_neg hi]
      exact continuous_const
  · intro x i
    dsimp only
    rw [back, hD, LinearMap.sub_apply, comp_apply, sub_add_cancel]
    exact ⟨fun h => decide_eq_true h, fun h => decide_eq_false (not_lt_of_gt h)⟩

/-- Sharp even against nonlinear continuous supplements. The archived scores
do not have to be re-encoded, and redundant old rows give no free capacity. -/
theorem canSupplement_iff (A : Cues a k) (B : Cues b k) (d : ℕ) :
    CanSupplement A B d ↔ (A.fromRows B).rank - A.rank ≤ d := by
  rw [rank_fromRows, Nat.add_sub_cancel_left]
  exact ⟨necessary, sufficient A B⟩

/-- With a pooled fast and slow margin, different decay weights create a
blind spot. Equal weights give a control where pooling remains sufficient. -/
theorem pooled_blindSpot (r s : ℝ) :
    BlindSpot (!![1, 1] : Cues 1 2) (!![r, s] : Cues 1 2) ↔ r ≠ s := by
  constructor
  · rintro ⟨x, zero, visible⟩ rfl
    apply visible
    have h := congrFun zero 0
    simp [Matrix.mulVec, dotProduct, Fin.sum_univ_two] at h
    funext i
    fin_cases i
    simp [Matrix.mulVec, dotProduct, Fin.sum_univ_two, ← mul_add, h]
  · intro h
    refine ⟨![1, -1], ?_, ?_⟩
    · funext i
      fin_cases i
      simp [Matrix.mulVec, dotProduct, Fin.sum_univ_two]
    · intro eq
      have same := congrFun eq 0
      simp [Matrix.mulVec, dotProduct, Fin.sum_univ_two] at same
      exact h (by linarith)

end Equus
