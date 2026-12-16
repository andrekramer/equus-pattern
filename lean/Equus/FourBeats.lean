import Equus.Pitch
import Mathlib.Data.Real.Sqrt

/-!
# Two turns of the same matrix

Each pair is (position, tendency). Both receive the same signed gesture.
With k = ρ / √2 the two updates apply ρ times a 45° or 135° rotation
before adding the gesture. Only the mean position is heard.
The rates, injection and readout are supplied, not learned.
-/

namespace Equus.FourBeats
noncomputable section

abbrev Pair := ℝ × ℝ
abbrev State := Pair × Pair

def step (k : ℝ) (s : State) (x : ℝ) : State :=
  ((k * (s.1.1 - s.1.2) + x, k * (s.1.1 + s.1.2)),
   (-k * (s.2.1 + s.2.2) + x, k * (s.2.1 - s.2.2)))

def hear (s : State) : ℝ := (s.1.1 + s.2.1) / 2

def gain (ρ : ℝ) := ρ / Real.sqrt 2

private theorem gain_sq (ρ : ℝ) : gain ρ ^ 2 = ρ ^ 2 / 2 := by
  rw [gain, div_pow, Real.sq_sqrt (by norm_num)]

/-- Two beats after a gesture, even the mean of the full pairs vanishes. -/
theorem halfway (ρ x : ℝ) :
    let f := step (gain ρ)
    f (f (f 0 x) 0) 0 = ((0, ρ^2*x), (0, -(ρ^2*x))) := by
  have h : ρ^2 = 2 * gain ρ ^ 2 := by rw [gain_sq]; ring
  dsimp [step]
  rw [h]
  ext <;> simp <;> ring

/-- The equivalent scalar recurrence, valid even with intervening gestures. -/
theorem four_steps (ρ : ℝ) (s : State) (a b c d : ℝ) :
    let f := step (gain ρ)
    hear (f (f (f (f s a) b) c) d) = d - ρ^4 * hear s := by
  have scale : ρ^4 = 4 * gain ρ ^ 4 := by
    rw [show gain ρ ^ 4 = (gain ρ ^ 2)^2 by ring, gain_sq]
    ring
  dsimp [hear, step]
  rw [scale]
  ring

/-- The state at the end of the first bar, starting from rest. -/
def listen (ρ : ℝ) (x : Coords 4) : State :=
  let f := step (gain ρ)
  f (f (f (f 0 (x 0)) (x 1)) (x 2)) (x 3)

/-- Four consecutive readings with no further gestures. -/
def reply (ρ : ℝ) (s : State) : Coords 4 :=
  let tick := fun z => step (gain ρ) z 0
  let a := tick s
  let b := tick a
  let c := tick b
  ![hear a, hear b, hear c, hear (tick c)]

theorem echo (ρ : ℝ) (x : Coords 4) :
    reply ρ (listen ρ x) = -(ρ^4) • x := by
  have shift := four_steps ρ
  dsimp only at shift
  ext i
  fin_cases i <;> simp [reply, listen, shift] <;> simp [hear, step] <;> ring_nf <;> simp

/-- Can the record answer the sign of any one beat, chosen after listening?
Zero permits either answer. The encoder must work on all real phrases. -/
def CanAnswer (ρ : ℝ) (m : ℕ) : Prop :=
  ∃ (E : Coords 4 → Coords m) (act : Coords m → Fin 4 → Bool),
    Continuous E ∧ ∀ x i,
      (0 < reply ρ (listen ρ x) i → act (E x) i = true) ∧
      (reply ρ (listen ρ x) i < 0 → act (E x) i = false)

theorem memory (ρ : ℝ) (pos : 0 < ρ) (m : ℕ) : CanAnswer ρ m ↔ 4 ≤ m := by
  let A : Cues 4 4 := (-(ρ^4) : ℝ) • (1 : Cues 4 4)
  have scores (x : Coords 4) : A.mulVecLin x = reply ρ (listen ρ x) := by
    rw [echo]
    simp [A]
  have inj : Function.Injective A.mulVecLin := by
    intro x y h
    rw [scores, scores, echo, echo] at h
    exact smul_right_injective _ (neg_ne_zero.mpr (pow_ne_zero 4 pos.ne')) h
  have rank : A.rank = 4 := by
    rw [Matrix.rank, LinearMap.finrank_range_of_inj inj]
    simp
  rw [← rank, ← canRetain_iff_rank_le]
  simp only [CanAnswer, CanRetain, Exact, scores]

end
end Equus.FourBeats

#print axioms Equus.FourBeats.halfway
#print axioms Equus.FourBeats.four_steps
#print axioms Equus.FourBeats.echo
#print axioms Equus.FourBeats.memory
