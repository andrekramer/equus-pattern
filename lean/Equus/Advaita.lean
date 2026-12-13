import Equus.Observation

/-! # Two applications to Advaita

Real-valued margins model a native cell with fixed membership. Reflect uses
integer counts and a later report of the true cause and onset. Neither result
assumes that the learner has access to the evaluator's hidden state.
-/

namespace Equus.Advaita

open LinearMap Module

/-- A fixed archive retains the sum of two evidence margins. Compare an
encoder that sees both banks with one that only ever sees their sum.
The later question asks for the sign after decay by factors r and s. -/
theorem bank_memory (r s : ℝ) (d : ℕ) :
    let A : Cues 1 2 := !![1, 1]
    let B : Cues 1 2 := !![r, s]
    (CanSaveFrom (1 : Cues 2 2) A B d ↔ r = s ∨ 1 ≤ d) ∧
    (CanSaveFrom A A B d ↔ r = s) := by
  intro A B
  have zero : missingDim A B = 0 ↔ r = s := by
    rw [missingDim_eq_zero_iff]
    change (∃ act, Exact B A.mulVecLin act) ↔ r = s
    rw [← no_blindSpot_iff, pooled_blindSpot, not_not]
  have bound : missingDim A B ≤ 1 := by
    have h := (unseen A B).range.finrank_le
    simpa [missingDim, finrank_pi] using h
  have full : missingDim (1 : Cues 2 2) B = 0 := by
    rw [missingDim, unseen, range_comp, Submodule.range_subtype,
      Matrix.mulVecLin_one, ker_id, Submodule.map_bot, finrank_bot]
  have sub : ker (1 : Cues 2 2).mulVecLin ≤ ker A.mulVecLin := by simp
  have cost := missingDim_split B sub
  rw [full, zero_add] at cost
  have same : forgottenDim A A B = 0 := by
    have h := missingDim_split (O := A) (A := A) B le_rfl
    omega
  constructor
  · rw [canSaveFrom_iff B d sub, full, ← cost, ← zero]
    omega
  · rw [canSaveFrom_iff B d (le_refl (ker A.mulVecLin)), same, zero]
    simp

inductive Cause
  | source
  | sensor

/-- At each step and cause take the planner's confident-assertion indicator
minus the rechecker's. Positive scores count against the planner. -/
abbrev Differences (n : ℕ) := Fin n → Cause → ℤ

variable {n : ℕ}

/-- Count the difference in confidently wrong steps. The first t steps are
unchanged. Thereafter the given cause is true, so its confident assertions
cease to count as wrong. The endpoint t = n represents no change. -/
def wrongGap (x : Differences n) (c : Cause) (t : Fin (n+1)) : ℤ :=
  ∑ i, (x i .source + x i .sensor - if t.val ≤ i.val then x i c else 0)

/-- Moving the onset by one step changes exactly one term. -/
theorem wrongGap_step (x : Differences n) (c : Cause) (i : Fin n) :
    wrongGap x c i.succ - wrongGap x c i.castSucc = x i c := by
  rw [wrongGap, wrongGap, ← Finset.sum_sub_distrib, Finset.sum_eq_single i]
  · simp
  · intro j _ h
    have same : i.succ.val ≤ j.val ↔ i.castSucc.val ≤ j.val := by
      change i.val + 1 ≤ j.val ↔ i.val ≤ j.val
      omega
    simp only [same, sub_self]
  · simp

/-- Two traces have the same exact paired count for every possible later
truth report iff their time-indexed differences agree. This characterises
the information required for counts. Sign-only decisions may need less. -/
theorem wrongGap_eq_iff (x y : Differences n) :
    (∀ c t, wrongGap x c t = wrongGap y c t) ↔ x = y := by
  constructor
  · intro h
    funext i c
    rw [← wrongGap_step x c i, h, h, wrongGap_step]
  · rintro rfl _ _
    rfl

/-- Before any truth report, a given trace permits a guaranteed choice iff
no two possible schedules require opposite answers. The record is fixed
across schedules, whatever summary of that trace the evaluator kept. -/
theorem unverified_iff (x : Differences n) {Y : Type*} (record : Y) :
    CanJudge (fun _ : Cause × Fin (n+1) => record)
      (fun s (_ : Unit) => (wrongGap x s.1 s.2 : ℝ)) ↔
    ¬ ∃ c t c' t', 0 < wrongGap x c t ∧ wrongGap x c' t' < 0 := by
  rw [canJudge_iff]
  apply not_congr
  constructor
  · rintro ⟨⟨c, t⟩, ⟨c', t'⟩, _, _, pos, neg⟩
    dsimp only at pos neg
    exact ⟨c, t, c', t', by exact_mod_cast pos, by exact_mod_cast neg⟩
  · rintro ⟨c, t, c', t', pos, neg⟩
    refine ⟨(c, t), (c', t'), (), rfl, ?_, ?_⟩
    · dsimp only
      exact_mod_cast pos
    · dsimp only
      exact_mod_cast neg

end Equus.Advaita
