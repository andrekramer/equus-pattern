import Equus.Complementarity

/-!
# What can a listener predict from the three readings?

An observer sees the two normalised readings and the signed tension, with
no access to the original gesture or the signed mean position. During silence
the readings evolve autonomously. A common new cue can separate two states
whose entire silent traces agree.
-/

namespace Equus.FourBeats
noncomputable section
open scoped ComplexConjugate

def asScore (z : Pair) : ℂ := ⟨z.1, z.2⟩

def energy (s : State) : ℝ := total (asScore s.1) (asScore s.2)

/-- The observer gets p, p' and τ, in that order. -/
def readings (s : State) : ℝ × ℝ × ℝ :=
  let a := asScore s.1
  let b := asScore s.2
  (direct a b, rotated a b, tension a b)

/-- Advance the three readings without consulting the original state. -/
def advance (r : ℝ × ℝ × ℝ) : ℝ × ℝ × ℝ :=
  (r.1, 1/2 + r.2.2, 1/2 - r.2.1)

theorem silent_update {ρ : ℝ} (pos : 0 < ρ) (s : State) (h : 0 < energy s) :
    let t := step (gain ρ) s 0
    0 < energy t ∧ readings t = advance (readings s) := by
  let t := step (gain ρ) s 0
  have live : 0 < total (asScore s.1) (asScore s.2) := h
  have scale : ρ^2 = 2 * gain ρ ^ 2 := by
    rw [gain, div_pow, Real.sq_sqrt (by norm_num)]
    ring
  have scores : silentScores ρ (asScore s.1) (asScore s.2) =
      (asScore t.1, asScore t.2) := rfl
  have ht := (silent_products ρ (asScore s.1) (asScore s.2)).1
  have nextReading := next_beat pos live
  rw [scores] at ht nextReading
  change energy t = ρ^2 * energy s at ht
  have length : Complex.normSq (asScore t.1) = ρ^2 * Complex.normSq (asScore s.1) := by
    rw [scale]
    simp only [t, step, asScore, Complex.normSq_apply]
    ring
  have area : (conj (asScore t.1) * asScore t.2).im =
      ρ^2 * (asScore s.1 * conj (asScore s.2)).re := by
    rw [scale]
    simp only [t, step, asScore, Complex.mul_im, Complex.mul_re, Complex.conj_re,
      Complex.conj_im]
    ring
  refine ⟨?_, Prod.ext ?_ (Prod.ext ?_ ?_)⟩
  · change 0 < energy t
    rw [ht]
    exact mul_pos (pow_pos pos 2) h
  · change Complex.normSq (asScore t.1) / energy t = Complex.normSq (asScore s.1) / energy s
    rw [ht, length, mul_div_mul_left _ _ (pow_ne_zero 2 pos.ne')]
  · change rotated (asScore t.1) (asScore t.2) = 1/2 + tension (asScore s.1) (asScore s.2)
    exact nextReading
  · change (conj (asScore t.1) * asScore t.2).im / energy t =
      1/2 - rotated (asScore s.1) (asScore s.2)
    rw [ht, area, mul_div_mul_left _ _ (pow_ne_zero 2 pos.ne'), energy,
      cross_term live, sub_sub_cancel]

/-- All the observations available by waiting, including the present one. -/
def silentTrace (ρ : ℝ) (s : State) (n : ℕ) : ℝ × ℝ × ℝ :=
  readings ((fun z => step (gain ρ) z 0)^[n] s)

theorem predict_silence {ρ : ℝ} (pos : 0 < ρ) (s : State) (h : 0 < energy s) (n : ℕ) :
    silentTrace ρ s n = advance^[n] (readings s) := by
  induction n generalizing s with
  | zero => rfl
  | succ n ih =>
    obtain ⟨live, update⟩ := silent_update pos s h
    unfold silentTrace
    rw [Function.iterate_succ_apply, Function.iterate_succ_apply advance, ← update]
    exact ih _ live

/-- The first signed gesture, from rest. We use unit retention for the example. -/
def firstCue (x : ℝ) : State := step (gain 1) 0 x

theorem initial_readings (x : ℝ) (hx : x^2 = 1) :
    energy (firstCue x) = 2 ∧ readings (firstCue x) = (1/2, 0, 0) := by
  norm_num [energy, readings, firstCue, step, asScore, rotated_formula, direct,
    tension, total, Complex.normSq_apply, Complex.mul_im, ← pow_two, hx]

/-- A unit nod and a unit wink have the same full passive trace. -/
theorem silent_agreement : silentTrace 1 (firstCue 1) = silentTrace 1 (firstCue (-1)) := by
  obtain ⟨en, rn⟩ := initial_readings 1 (by norm_num)
  obtain ⟨ew, rwink⟩ := initial_readings (-1) (by norm_num)
  funext n
  rw [predict_silence (by norm_num : (0 : ℝ) < 1) (firstCue 1) (by rw [en]; norm_num),
    predict_silence (by norm_num : (0 : ℝ) < 1) (firstCue (-1)) (by rw [ew]; norm_num), rn, rwink]

/-- Instead of waiting, give the very same unit nod on the next beat.
The squared lengths still have the same sum, while the first shares differ. -/
theorem common_nod (x : ℝ) (hx : x^2 = 1) :
    let t := step (gain 1) (firstCue x) 1
    energy t = 4 ∧ (readings t).1 = (2 + x * Real.sqrt 2) / 4 := by
  let t := step (gain 1) (firstCue x) 1
  have sq : (gain 1 * x)^2 = 1/2 := by
    rw [mul_pow, hx, gain, div_pow, Real.sq_sqrt (by norm_num)]
    norm_num
  have twice : 2 * gain 1 = Real.sqrt 2 := by
    rw [gain, ← mul_div_assoc, div_eq_iff (by positivity), Real.mul_self_sqrt (by norm_num)]
    ring
  have ht : energy t = 4 := by
    simp [energy, t, step, firstCue, total, asScore, Complex.normSq_apply]
    linear_combination 4 * sq
  refine ⟨ht, ?_⟩
  change Complex.normSq (asScore t.1) / energy t = _
  rw [ht]
  congr 1
  simp [t, step, firstCue, asScore, Complex.normSq_apply]
  linear_combination 2 * sq + x * twice

/-- Even a predictor given the entire silent continuation cannot always
predict the first reading under a nod. Both preparations and replies are live. -/
theorem no_passive_predictor :
    ¬ ∃ predict : (ℕ → ℝ × ℝ × ℝ) → ℝ, ∀ s : State,
      0 < energy s → 0 < energy (step (gain 1) s 1) →
      predict (silentTrace 1 s) = (readings (step (gain 1) s 1)).1 := by
  rintro ⟨predict, good⟩
  obtain ⟨tn, pn⟩ := common_nod 1 (by norm_num)
  obtain ⟨tw, pw⟩ := common_nod (-1) (by norm_num)
  have nod := good (firstCue 1)
    (by rw [(initial_readings 1 (by norm_num)).1]; norm_num) (by rw [tn]; norm_num)
  have wink := good (firstCue (-1))
    (by rw [(initial_readings (-1) (by norm_num)).1]; norm_num) (by rw [tw]; norm_num)
  rw [silent_agreement, wink, pw, pn] at nod
  linarith [Real.one_lt_sqrt_two]

end
end Equus.FourBeats

#print axioms Equus.FourBeats.predict_silence
#print axioms Equus.FourBeats.initial_readings
#print axioms Equus.FourBeats.silent_agreement
#print axioms Equus.FourBeats.common_nod
#print axioms Equus.FourBeats.no_passive_predictor
