import Equus.ChangingQuestions
import Equus.Pitch

/-! # What observation misses and memory discards

First consider arbitrary possible histories and real scores, with no linearity
or topology. Then specialise to linear observations O, archived scores A and
later questions B. The archive is computed from observations: ker O ≤ ker A.
-/

namespace Equus

section General

variable {X Y Z I : Type*}

/-- A record suffices if it determines the required decision for every cue.
A score of zero permits either answer. -/
def CanJudge (record : X → Y) (score : X → I → ℝ) : Prop :=
  ∃ act : Y → I → Bool, ∀ x i,
    (0 < score x i → act (record x) i = true) ∧
    (score x i < 0 → act (record x) i = false)

/-- Two possible histories agree on the entire available record, but one
cue requires strictly opposite decisions. The positive history comes first. -/
def Conflict (record : X → Y) (score : X → I → ℝ) : Prop :=
  ∃ x y i, record x = record y ∧ 0 < score x i ∧ score y i < 0

/-- A decoder exists exactly when there is no conflict on any fibre.
Choose yes if some history on that fibre requires it. -/
theorem canJudge_iff (record : X → Y) (score : X → I → ℝ) :
    CanJudge record score ↔ ¬ Conflict record score := by
  classical
  constructor
  · rintro ⟨act, h⟩ ⟨x, y, i, same, pos, neg⟩
    have yes := (h x i).1 pos
    rw [same, (h y i).2 neg] at yes
    contradiction
  · intro h
    refine ⟨fun r i => decide (∃ x, record x = r ∧ 0 < score x i), fun x i => ⟨?_, ?_⟩⟩
    · intro pos
      exact decide_eq_true ⟨x, rfl, pos⟩
    · intro neg
      apply decide_eq_false
      rintro ⟨y, same, pos⟩
      exact h ⟨y, x, i, same, pos, neg⟩

/-- Compression preserves every old conflict. New conflicts join histories
whose observations differed. Both kinds can occur for the same task. -/
theorem conflict_after_compression (observe : X → Y) (save : Y → Z)
    (score : X → I → ℝ) :
    Conflict (save ∘ observe) score ↔ Conflict observe score ∨
      ∃ x y i, observe x ≠ observe y ∧ save (observe x) = save (observe y) ∧
        0 < score x i ∧ score y i < 0 := by
  constructor
  · rintro ⟨x, y, i, same, pos, neg⟩
    by_cases h : observe x = observe y
    · exact Or.inl ⟨x, y, i, h, pos, neg⟩
    · exact Or.inr ⟨x, y, i, h, same, pos, neg⟩
  · rintro (⟨x, y, i, same, pos, neg⟩ | ⟨x, y, i, _, same, pos, neg⟩)
    · exact ⟨x, y, i, congrArg save same, pos, neg⟩
    · exact ⟨x, y, i, same, pos, neg⟩

end General

open LinearMap Module

variable {o a b k d : ℕ}

/-- Remaining dimension of the requested scores at a fixed record. -/
noncomputable def missingDim (A : Cues a k) (B : Cues b k) : ℕ :=
  finrank ℝ (unseen A B).range

/-- With a constant record, the original rank bound is recovered. -/
theorem missingDim_zero_archive (B : Cues b k) :
    missingDim (0 : Cues a k) B = B.rank := by
  have onto : Function.Surjective (ker (0 : Cues a k).mulVecLin).subtype := by
    intro x
    exact ⟨⟨x, by simp⟩, rfl⟩
  unfold missingDim unseen
  rw [range_comp_of_range_eq_top _ (range_eq_top.mpr onto)]
  rfl

/-- Measure what was lost by archiving A instead of O, identifying score
changes that already look alike under full observation. This is the image
of B(ker A) in the quotient of the score space by B(ker O). -/
noncomputable def forgottenDim (O : Cues o k) (A : Cues a k) (B : Cues b k) : ℕ :=
  finrank ℝ ((unseen A B).range.map (unseen O B).range.mkQ)

/-- Information that never reached observation cannot reach the archive. -/
theorem unseen_le {O : Cues o k} {A : Cues a k} (B : Cues b k)
    (h : ker O.mulVecLin ≤ ker A.mulVecLin) :
    (unseen O B).range ≤ (unseen A B).range := by
  rintro _ ⟨x, rfl⟩
  exact ⟨⟨x.val, h x.property⟩, rfl⟩

/-- Rank-nullity of the quotient map restricted to the archive's ambiguity.
The forgotten dimension counts only loss beyond the observation limit. -/
theorem missingDim_split {O : Cues o k} {A : Cues a k} (B : Cues b k)
    (h : ker O.mulVecLin ≤ ker A.mulVecLin) :
    missingDim A B = missingDim O B + forgottenDim O A B := by
  have dim := ((unseen O B).range.mkQ.comp
    (unseen A B).range.subtype).finrank_range_add_finrank_ker
  rw [range_comp, Submodule.range_subtype, ker_comp, Submodule.ker_mkQ,
    (Submodule.comapSubtypeEquivOfLe (unseen_le B h)).finrank_eq, add_comm] at dim
  exact dim.symm

/-- A rank formula involving only the three input matrices. -/
theorem forgottenDim_eq {O : Cues o k} {A : Cues a k} (B : Cues b k)
    (h : ker O.mulVecLin ≤ ker A.mulVecLin) :
    forgottenDim O A B =
      ((A.fromRows B).rank - A.rank) - ((O.fromRows B).rank - O.rank) := by
  rw [rank_fromRows, rank_fromRows, Nat.add_sub_cancel_left, Nat.add_sub_cancel_left]
  change forgottenDim O A B = missingDim A B - missingDim O B
  rw [missingDim_split B h, Nat.add_sub_cancel_left]

/-- A zero-dimensional ambiguity is precisely exact judgement from the record. -/
theorem missingDim_eq_zero_iff (A : Cues a k) (B : Cues b k) :
    missingDim A B = 0 ↔ CanJudge A.mulVecLin B.mulVecLin := by
  change missingDim A B = 0 ↔ ∃ act, Exact B A.mulVecLin act
  rw [← no_blindSpot_iff, missingDim, Submodule.finrank_eq_zero, LinearMap.range_eq_bot]
  constructor
  · rintro h ⟨x, silent, visible⟩
    exact visible (LinearMap.congr_fun h ⟨x, mem_ker.mpr silent⟩)
  · intro h
    apply LinearMap.ext
    intro x
    exact Classical.byContradiction fun hn => h ⟨x.val, mem_ker.mp x.property, hn⟩

/-- The additional encoder has access to O x only. The eventual decoder
sees the original archive and the saved supplement, then receives a cue. -/
def CanSaveFrom (O : Cues o k) (A : Cues a k) (B : Cues b k) (d : ℕ) : Prop :=
  ∃ save : Coords o → Coords d, Continuous save ∧
    CanJudge (fun x => (A.mulVecLin x, save (O.mulVecLin x))) B.mulVecLin

/-- Choose a representative history for every attainable observation.
Extending to all observations keeps the representative map linear. -/
private theorem representative (O : Cues o k) :
    ∃ R : Coords o →ₗ[ℝ] Coords k, ∀ x,
      O.mulVecLin (R (O.mulVecLin x)) = O.mulVecLin x := by
  obtain ⟨s, hs⟩ := O.mulVecLin.rangeRestrict.exists_rightInverse_of_surjective
    O.mulVecLin.range_rangeRestrict
  obtain ⟨R, hR⟩ := s.exists_extend
  refine ⟨R, fun x => ?_⟩
  let y := O.mulVecLin.rangeRestrict x
  have back : R (O.mulVecLin x) = s y := LinearMap.congr_fun hR y
  rw [back]
  exact congrArg Subtype.val (LinearMap.congr_fun hs y)

/-- If the archive factors through observation, its value is constant on
each observation fibre. -/
private theorem agree {O : Cues o k} {A : Cues a k}
    (h : ker O.mulVecLin ≤ ker A.mulVecLin) {x y : Coords k}
    (e : O.mulVecLin x = O.mulVecLin y) : A.mulVecLin x = A.mulVecLin y := by
  have hx : x - y ∈ ker O.mulVecLin := by rw [mem_ker, map_sub, e, sub_self]
  exact sub_eq_zero.mp ((map_sub A.mulVecLin _ _).symm.trans (h hx))

/-- No amount of observation-only storage can resolve an unobservable
conflict. Otherwise the forgotten dimension is the sharp additional cost. -/
theorem canSaveFrom_iff {O : Cues o k} {A : Cues a k} (B : Cues b k) (d : ℕ)
    (h : ker O.mulVecLin ≤ ker A.mulVecLin) :
    CanSaveFrom O A B d ↔ missingDim O B = 0 ∧ forgottenDim O A B ≤ d := by
  have cost : CanSupplement A B d ↔ missingDim O B + forgottenDim O A B ≤ d := by
    rw [← missingDim_split B h, canSupplement_iff, rank_fromRows, Nat.add_sub_cancel_left]
    rfl
  obtain ⟨R, hR⟩ := representative O
  constructor
  · rintro ⟨save, hc, act, correct⟩
    have full : CanSupplement A B d :=
      ⟨fun x => save (O.mulVecLin x), fun y z => act (y, z),
        hc.comp O.mulVecLin.continuous_of_finiteDimensional, correct⟩
    refine ⟨(missingDim_eq_zero_iff O B).mpr ?_, (Nat.le_add_left _ _).trans (cost.mp full)⟩
    refine ⟨fun y => act (A.mulVecLin (R y), save y), fun x i => ?_⟩
    dsimp only
    rw [agree h (hR x)]
    exact correct x i
  · rintro ⟨zero, budget⟩
    have inc : ker O.mulVecLin ≤ ker B.mulVecLin := by
      have ok := (missingDim_eq_zero_iff O B).mp zero
      have no := (no_blindSpot_iff O B).mpr ok
      intro x hx
      exact mem_ker.mpr (Classical.byContradiction fun hn => no ⟨x, mem_ker.mp hx, hn⟩)
    obtain ⟨save, act, hc, correct⟩ := cost.mpr (by simpa [zero] using budget)
    refine ⟨fun y => save (R y), hc.comp R.continuous_of_finiteDimensional,
      fun p => act p.1 p.2, fun x i => ?_⟩
    have result := correct (R (O.mulVecLin x)) i
    rw [agree h (hR x), agree inc (hR x)] at result
    exact result

/-- Preserve the observable part of B, even if some original questions are
unanswerable. Histories left indistinguishable may differ in score only by
a change that is already possible with identical observations. -/
def PreservesObservable (O : Cues o k) (A : Cues a k) (B : Cues b k) (d : ℕ) : Prop :=
  ∃ save : Coords o → Coords d, Continuous save ∧ ∀ x y,
    A.mulVecLin x = A.mulVecLin y → save (O.mulVecLin x) = save (O.mulVecLin y) →
    B.mulVecLin x - B.mulVecLin y ∈ (unseen O B).range

/-- Even when the full task is impossible, the quotient dimension has an
operational meaning. It is the least continuous extra storage that leaves
exactly the same score ambiguity as retaining the entire observation. -/
theorem forgottenDim_minimum {O : Cues o k} {A : Cues a k} (B : Cues b k)
    (h : ker O.mulVecLin ≤ ker A.mulVecLin) :
    IsLeast {d | PreservesObservable O A B d} (forgottenDim O A B) := by
  let U := (unseen O B).range
  let Q := U.mkQ.comp B.mulVecLin
  let V := (unseen A B).range.map U.mkQ
  have same (x y : Coords k) :
      Q x = Q y ↔ B.mulVecLin x - B.mulVecLin y ∈ U :=
    Submodule.Quotient.eq U
  have observed (x y : Coords k) (e : O.mulVecLin x = O.mulVecLin y) : Q x = Q y := by
    apply (same x y).mpr
    exact ⟨⟨x - y, by rw [mem_ker, map_sub, e, sub_self]⟩, map_sub B.mulVecLin x y⟩
  constructor
  · -- The supplement keeps only coordinates that the old record leaves free.
    obtain ⟨R, hR⟩ := representative O
    let basis := (Module.finBasis ℝ V).equivFun
    obtain ⟨E, hE⟩ := basis.toLinearMap.exists_extend
    let save := E.comp (Q.comp R)
    have read (x : Coords k) : save (O.mulVecLin x) = E (Q x) := by
      simp only [save, comp_apply, observed _ _ (hR x)]
    refine ⟨save, save.continuous_of_finiteDimensional, ?_⟩
    intro x y ha hs
    rw [read, read] at hs
    have mem : Q x - Q y ∈ V := by
      rw [← map_sub]
      exact ⟨B.mulVecLin (x - y), ⟨⟨x - y, by rw [mem_ker, map_sub, ha, sub_self]⟩, rfl⟩, rfl⟩
    let v : V := ⟨Q x - Q y, mem⟩
    have ev : E (Q x - Q y) = basis v := LinearMap.congr_fun hE v
    have hv : v = 0 := basis.injective (by rw [← ev, map_sub, hs, sub_self, map_zero])
    exact (same x y).mp (sub_eq_zero.mp (congrArg Subtype.val hv))
  · -- Any successful record answers all signs in coordinates of the quotient.
    rintro d ⟨save, hc, preserve⟩
    let basis := (Module.finBasis ℝ (Coords b ⧸ U)).equivFun
    let C := LinearMap.toMatrix' (basis.toLinearMap.comp Q)
    have eval (x : Coords k) : C.mulVecLin x = basis (Q x) :=
      LinearMap.toMatrix'_mulVec (basis.toLinearMap.comp Q) x
    have dim : missingDim A C = forgottenDim O A B := by
      have eq : unseen A C = basis.toLinearMap.comp (U.mkQ.comp (unseen A B)) :=
        LinearMap.ext fun x => eval x.val
      rw [missingDim, eq, range_comp, LinearEquiv.finrank_map_eq, range_comp]
      rfl
    have works : CanSaveFrom O A C d := by
      refine ⟨save, hc, (canJudge_iff _ _).mpr ?_⟩
      rintro ⟨x, y, i, heq, pos, neg⟩
      have e := (same x y).mpr (preserve x y (congrArg Prod.fst heq) (congrArg Prod.snd heq))
      rw [eval, e, ← eval] at pos
      exact (not_lt_of_gt pos) neg
    obtain ⟨zero, bound⟩ := (canSaveFrom_iff C d h).mp works
    rw [← dim, missingDim_split C h, zero, zero_add]
    exact bound

/-- The listener hears only the first change and archives a constant.
Both pitch scores depend on the unheard change. Their difference, twice
the first change, was observed and then forgotten. -/
theorem pitch_observation :
    let O : Cues 1 2 := !![1, 0]
    let A : Cues 1 2 := 0
    missingDim O pitchCues = 1 ∧ forgottenDim O A pitchCues = 1 ∧
      (∀ d, ¬ CanSaveFrom O A pitchCues d) ∧
      IsLeast {d | PreservesObservable O A pitchCues d} 1 := by
  intro O A
  have sub : ker O.mulVecLin ≤ ker A.mulVecLin := by simp [A]
  have total : missingDim A pitchCues = 2 := by
    exact (missingDim_zero_archive (a := 1) pitchCues).trans pitch_rank
  have one : O.rank = 1 := by
    have onto : Function.Surjective O.mulVecLin := by
      intro y
      refine ⟨![y 0, 0], ?_⟩
      funext i
      fin_cases i
      simp [O, Matrix.mulVec, dotProduct, Fin.sum_univ_two]
    rw [Matrix.rank, range_eq_top.mpr onto, finrank_top, finrank_pi, Fintype.card_fin]
  have positive : missingDim O pitchCues ≠ 0 := by
    intro zero
    have judge := (missingDim_eq_zero_iff O pitchCues).mp zero
    apply (no_blindSpot_iff O pitchCues).mpr judge
    refine ⟨![0, 1], ?_, ?_⟩
    · funext i
      fin_cases i
      simp [O, Matrix.mulVec, dotProduct, Fin.sum_univ_two]
    · rw [pitch_scores]
      intro eq
      have := congrFun eq 0
      norm_num at this
  have limit := (O.fromRows pitchCues).rank_le_card_width
  rw [rank_fromRows, one, Fintype.card_fin] at limit
  change 1 + missingDim O pitchCues ≤ 2 at limit
  have hidden : missingDim O pitchCues = 1 := by omega
  rw [missingDim_split pitchCues sub] at total
  have forgotten : forgottenDim O A pitchCues = 1 := by omega
  refine ⟨hidden, forgotten, fun d works => positive ((canSaveFrom_iff _ _ sub).mp works).1, ?_⟩
  simpa only [forgotten] using forgottenDim_minimum pitchCues sub

end Equus
