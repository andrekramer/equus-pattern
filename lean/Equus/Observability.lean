import Equus.ChangingQuestions
import Mathlib.Logic.Equiv.Fin.Basic

/-!
# How much state must survive a silence?

The encoder sees the entire initial state. Only after encoding do we choose
a beat and an output channel. A different question is whether the current
output alone would have sufficed. Both results assume fixed linear dynamics.
-/

namespace Equus.Observability
noncomputable section

variable {n p H : ℕ}

/-- Evolve for t silent steps, with the initial state at time zero. -/
def state (F : Cues n n) (s : Coords n) : ℕ → Coords n
  | 0 => s
  | t + 1 => F.mulVecLin (state F s t)

/-- The observable channels at time t. -/
def reading (F : Cues n n) (C : Cues p n) (s : Coords n) (t : ℕ) : Coords p :=
  C.mulVecLin (state F s t)

theorem state_eq (F : Cues n n) (s : Coords n) (t : ℕ) :
    state F s t = (F ^ t).mulVecLin s := by
  induction t with
  | zero => simp [state]
  | succ t ih => rw [state, ih, pow_succ', Matrix.mulVecLin_mul, LinearMap.comp_apply]

/-- Stack C, C F, ..., C F^(H-1) in time order. The empty horizon has no rows. -/
def matrix (F : Cues n n) (C : Cues p n) (H : ℕ) : Cues (H * p) n :=
  Matrix.of fun r =>
    let ti : Fin H × Fin p := finProdFinEquiv.symm r
    (C * F ^ ti.1.val) ti.2

/-- Each stacked row answers the corresponding question about the actual recurrence. -/
theorem matrix_reading (F : Cues n n) (C : Cues p n) (s : Coords n)
    (t : Fin H) (i : Fin p) :
    (matrix F C H).mulVecLin s (finProdFinEquiv (t, i)) = reading F C s t.val i := by
  have row : matrix F C H (finProdFinEquiv (t, i)) = (C * F ^ t.val) i := by
    let e : Fin H × Fin p ≃ Fin (H * p) := finProdFinEquiv
    change (C * F ^ (e.symm (e (t, i))).1.val) (e.symm (e (t, i))).2 = _
    rw [e.symm_apply_apply]
  change (matrix F C H (finProdFinEquiv (t, i))) ⬝ᵥ s = _
  rw [row]
  change (C * F ^ t.val).mulVecLin s i = _
  rw [Matrix.mulVecLin_mul, LinearMap.comp_apply, reading, state_eq]

/-- The decoder can use any record of type X. Ties allow either answer. -/
def CanRead {X : Type} (F : Cues n n) (C : Cues p n) (H : ℕ)
    (save : Coords n → X) : Prop :=
  ∃ act : X → Fin H → Fin p → Bool, ∀ s t i,
    (0 < reading F C s t.val i → act (save s) t i = true) ∧
    (reading F C s t.val i < 0 → act (save s) t i = false)

/-- One continuous record must serve every later choice of time and channel. -/
def CanPredict (F : Cues n n) (C : Cues p n) (H m : ℕ) : Prop :=
  ∃ save : Coords n → Coords m, Continuous save ∧ CanRead F C H save

/-- Flattening the question index leaves the decision problem unchanged. -/
theorem canRead_iff (F : Cues n n) (C : Cues p n) (H : ℕ) {m : ℕ}
    (save : Coords n → Coords m) :
    CanRead F C H save ↔ ∃ act, Exact (matrix F C H) save act := by
  let e : Fin H × Fin p ≃ Fin (H * p) := finProdFinEquiv
  constructor
  · rintro ⟨act, h⟩
    refine ⟨fun z r => act z (e.symm r).1 (e.symm r).2, ?_⟩
    intro s r
    obtain ⟨⟨t, i⟩, rfl⟩ := e.surjective r
    simp only [e, Equiv.symm_apply_apply, matrix_reading]
    exact h s t i
  · rintro ⟨act, h⟩
    refine ⟨fun z t i => act z (finProdFinEquiv (t, i)), ?_⟩
    intro s t i
    simpa only [matrix_reading] using h s (finProdFinEquiv (t, i))

/-- The finite-horizon observability rank is the exact continuous memory cost
for delayed sign questions, even with nonlinear encoding and arbitrary decoding. -/
theorem memory (F : Cues n n) (C : Cues p n) (H m : ℕ) :
    CanPredict F C H m ↔ (matrix F C H).rank ≤ m := by
  rw [← canRetain_iff_rank_le]
  simp only [CanPredict, canRead_iff, CanRetain]
  constructor
  · rintro ⟨save, hc, act, h⟩
    exact ⟨save, act, hc, h⟩
  · rintro ⟨save, act, hc, h⟩
    exact ⟨save, hc, act, h⟩

theorem invisible_iff (F : Cues n n) (C : Cues p n) (H : ℕ) (d : Coords n) :
    (matrix F C H).mulVecLin d = 0 ↔ ∀ t : Fin H, reading F C d t.val = 0 := by
  constructor
  · intro h t
    funext i
    rw [← matrix_reading, h]
    rfl
  · intro h
    funext r
    obtain ⟨⟨t, i⟩, rfl⟩ := (finProdFinEquiv : Fin H × Fin p ≃ Fin (H * p)).surjective r
    rw [matrix_reading, h]
    rfl

/-- With access only to today's reading, exact answers are possible iff
every difference hidden today remains hidden throughout the horizon. -/
theorem current_reading_iff (F : Cues n n) (C : Cues p n) (H : ℕ) :
    CanRead F C H C.mulVecLin ↔
      ∀ d : Coords n, C.mulVecLin d = 0 → ∀ t : Fin H, reading F C d t.val = 0 := by
  rw [canRead_iff, ← no_blindSpot_iff]
  simp only [BlindSpot, not_exists, not_and, not_not, invisible_iff]

/-- A longer choice of reading times cannot lower the required memory. -/
theorem rank_mono (F : Cues n n) (C : Cues p n) {h k : ℕ} (le : h ≤ k) :
    (matrix F C h).rank ≤ (matrix F C k).rank := by
  apply (memory F C h _).mp
  obtain ⟨save, hc, act, correct⟩ := (memory F C k _).mpr (le_refl _)
  exact ⟨save, hc, fun z t i => act z (t.castLE le) i,
    fun s t i => correct s (t.castLE le) i⟩

/-! ## A single rotating pair, observed through position alone -/

def turn : Cues 2 2 := !![0, -1; 1, 0]
def position : Cues 1 2 := !![1, 0]

theorem one_beat (m : ℕ) : CanPredict turn position 1 m ↔ 1 ≤ m := by
  have onto : Function.Surjective (matrix turn position 1).mulVecLin := by
    intro y
    refine ⟨![y 0, 0], ?_⟩
    funext r
    obtain ⟨⟨t, i⟩, rfl⟩ := (finProdFinEquiv : Fin 1 × Fin 1 ≃ Fin (1 * 1)).surjective r
    rw [matrix_reading]
    have ht : t.val = 0 := by omega
    have slot : finProdFinEquiv (t, i) = (0 : Fin (1 * 1)) := by
      apply Fin.ext
      omega
    rw [ht, slot]
    fin_cases i
    simp [reading, state, position, Matrix.mulVec, dotProduct, Fin.sum_univ_two]
  rw [memory, Matrix.rank, LinearMap.range_eq_top.mpr onto]
  simp

/-- The same one-channel readout requires two coordinates if either the
present or next sign can be requested. Further beats add no new dimensions. -/
theorem two_or_more (H m : ℕ) (long : 2 ≤ H) :
    CanPredict turn position H m ↔ 2 ≤ m := by
  have inj : Function.Injective (matrix turn position H).mulVecLin := by
    intro x y same
    have now := congrFun same (finProdFinEquiv ((⟨0, by omega⟩ : Fin H), (0 : Fin 1)))
    have later := congrFun same (finProdFinEquiv ((⟨1, by omega⟩ : Fin H), (0 : Fin 1)))
    rw [matrix_reading, matrix_reading] at now later
    simp [reading, state, position, turn, Matrix.mulVec, dotProduct, Fin.sum_univ_two] at now later
    ext i
    fin_cases i
    · exact now
    · exact later
  rw [memory, Matrix.rank, LinearMap.finrank_range_of_inj inj]
  simp

end
end Equus.Observability

#print axioms Equus.Observability.memory
#print axioms Equus.Observability.current_reading_iff
#print axioms Equus.Observability.rank_mono
#print axioms Equus.Observability.one_beat
#print axioms Equus.Observability.two_or_more
