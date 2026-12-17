import Equus.FourBeats
import Equus.TriangleValue
import Mathlib.Analysis.SpecialFunctions.Complex.Arg

/-!
# Two readings of one pair

The inputs are two complex scores. A probability is the first score's share
of their total squared length. All probability claims exclude the zero pair.
The same 45° turn as in FourBeats produces a second reading. The R-rule
factor bounds its displacement from 1/2, and this bound is attained.
The signed area accounts for the rest of the squared bound. When the two
scores are the duet's rotors, this area determines the next silent reading.
-/

namespace Equus.FourBeats
noncomputable section
open scoped ComplexConjugate

def total (a b : ℂ) : ℝ := Complex.normSq a + Complex.normSq b

def direct (a b : ℂ) : ℝ := Complex.normSq a / total a b

def turn (a b : ℂ) : ℂ × ℂ :=
  ((a - b) / (Real.sqrt 2 : ℂ), (a + b) / (Real.sqrt 2 : ℂ))

def rotated (a b : ℂ) : ℝ := direct (turn a b).1 (turn a b).2

private theorem half_sq (z : ℂ) :
    Complex.normSq (z / (Real.sqrt 2 : ℂ)) = Complex.normSq z / 2 := by
  rw [Complex.normSq_div, Complex.normSq_ofReal, Real.mul_self_sqrt (by norm_num)]

theorem turn_total (a b : ℂ) : total (turn a b).1 (turn a b).2 = total a b := by
  simp only [total, turn, half_sq, Complex.normSq_sub, Complex.normSq_add]
  ring

theorem rotated_formula (a b : ℂ) :
    rotated a b = Complex.normSq (a - b) / (2 * total a b) := by
  rw [rotated, direct, turn_total]
  dsimp only [turn]
  rw [half_sq, div_div]

variable {a b : ℂ}

theorem direct_bounds (h : 0 < total a b) : 0 ≤ direct a b ∧ direct a b ≤ 1 := by
  refine ⟨div_nonneg (Complex.normSq_nonneg a) h.le, (div_le_one h).2 ?_⟩
  exact le_add_of_nonneg_right (Complex.normSq_nonneg b)

theorem rotated_bounds (h : 0 < total a b) : 0 ≤ rotated a b ∧ rotated a b ≤ 1 :=
  direct_bounds (by rw [turn_total]; exact h : 0 < total (turn a b).1 (turn a b).2)

/-- The coefficient in the R-rule is the normalised magnitude of the cross term. -/
theorem r_factor (h : 0 < total a b) :
    Real.sqrt (direct a b * (1 - direct a b)) = ‖a * conj b‖ / total a b := by
  have rest : 1 - direct a b = Complex.normSq b / total a b := by
    rw [direct, ← div_self h.ne', ← sub_div, total, add_sub_cancel_left]
  rw [← Real.sqrt_sq (div_nonneg (norm_nonneg (a * conj b)) h.le)]
  congr 1
  rw [rest, direct, div_pow, Complex.sq_norm, Complex.normSq_mul, Complex.normSq_conj,
    div_mul_div_comm, pow_two]

theorem cross_term (h : 0 < total a b) :
    rotated a b = 1/2 - (a * conj b).re / total a b := by
  rw [rotated_formula, Complex.normSq_sub]
  change (total a b - 2 * (a * conj b).re) / (2 * total a b) = _
  field_simp

/-- Relative phase is the argument of a times the conjugate of b. If either score
vanishes its coefficient is zero, so no choice of phase is needed. -/
theorem phase_rule (h : 0 < total a b) :
    rotated a b = 1/2 - Real.sqrt (direct a b * (1 - direct a b)) *
      Real.cos (a * conj b).arg := by
  rw [cross_term h, r_factor h, div_mul_eq_mul_div, Complex.norm_mul_cos_arg]

theorem phase_bound (h : 0 < total a b) :
    |rotated a b - 1/2| ≤ Real.sqrt (direct a b * (1 - direct a b)) := by
  rw [phase_rule h, sub_sub_cancel_left, abs_neg, abs_mul, abs_of_nonneg (Real.sqrt_nonneg _)]
  exact mul_le_of_le_one_right (Real.sqrt_nonneg _) (Real.abs_cos_le_one _)

/-- Signed area of the parallelogram spanned by the scores, divided by their
total squared length. The order matters: positive when b leads a by a quarter turn. -/
def tension (a b : ℂ) : ℝ := (conj a * b).im / total a b

/-- The R-rule factor is the radius in the plane of displacement and tension. -/
theorem tension_identity (h : 0 < total a b) :
    direct a b * (1 - direct a b) = (rotated a b - 1/2)^2 + tension a b ^ 2 := by
  obtain ⟨lo, hi⟩ := direct_bounds h
  rw [← Real.sq_sqrt (mul_nonneg lo (sub_nonneg.mpr hi)), r_factor h, div_pow,
    Complex.sq_norm, Complex.normSq_apply, cross_term h, tension,
    show conj a * b = conj (a * conj b) by simp, Complex.conj_im]
  ring

theorem tension_sphere (h : 0 < total a b) :
    (2 * direct a b - 1)^2 + (2 * rotated a b - 1)^2 + (2 * tension a b)^2 = 1 := by
  linear_combination -4 * tension_identity h

theorem complementarity (h : 0 < total a b) :
    (2 * direct a b - 1)^2 + (2 * rotated a b - 1)^2 ≤ 1 := by
  exact (le_add_of_nonneg_right (sq_nonneg (2 * tension a b))).trans_eq (tension_sphere h)

/-- Equal or opposite signs attain the two extremes at any prescribed p. -/
theorem endpoints (p : ℝ) (lo : 0 ≤ p) (hi : p ≤ 1) :
    ∃ a b : ℂ, total a b = 1 ∧ direct a b = p ∧ direct a (-b) = p ∧
      rotated a b = 1/2 - Real.sqrt (p * (1 - p)) ∧
      rotated a (-b) = 1/2 + Real.sqrt (p * (1 - p)) := by
  let a : ℂ := Real.sqrt p
  let b : ℂ := Real.sqrt (1 - p)
  have ha : Complex.normSq a = p := by
    dsimp only [a]
    rw [Complex.normSq_ofReal, Real.mul_self_sqrt lo]
  have hb : Complex.normSq b = 1 - p := by
    dsimp only [b]
    rw [Complex.normSq_ofReal, Real.mul_self_sqrt (sub_nonneg.mpr hi)]
  have t : total a b = 1 := by rw [total, ha, hb]; ring
  have u : total a (-b) = 1 := by rw [total, Complex.normSq_neg]; exact t
  refine ⟨a, b, t, by rw [direct, ha, t, div_one],
    by rw [direct, ha, u, div_one], ?_⟩
  rw [cross_term (show 0 < total a b by rw [t]; norm_num),
    cross_term (show 0 < total a (-b) by rw [u]; norm_num), t, u, Real.sqrt_mul lo]
  simp [a, b]

/-- The full scalar gain for a nonnegative learning rate is an attained maximum. -/
theorem r_rule_max {p η : ℝ} (lo : 0 ≤ p) (hi : p ≤ 1) (rate : 0 ≤ η) :
    IsGreatest {d : ℝ | ∃ a b : ℂ, 0 < total a b ∧ direct a b = p ∧
      d = η * |rotated a b - 1/2|} (η * Real.sqrt (p * (1 - p))) := by
  constructor
  · obtain ⟨a, b, t, e, _, low, _⟩ := endpoints p lo hi
    refine ⟨a, b, by rw [t]; norm_num, e, ?_⟩
    rw [low, sub_sub_cancel_left, abs_neg, abs_of_nonneg (Real.sqrt_nonneg _)]
  · rintro d ⟨a, b, h, rfl, rfl⟩
    exact mul_le_mul_of_nonneg_left (phase_bound h) rate

/-- The value triangle gives exactly the same maximum, at the same scale. -/
theorem triangle_max {p η : ℝ} (lo : 0 ≤ p) (hi : p ≤ 1) (rate : 0 ≤ η) :
    IsGreatest {d : ℝ | ∃ a b : ℂ, 0 < total a b ∧ direct a b = p ∧
      d = η * |rotated a b - 1/2|}
      (η * Real.sqrt ((1 - 0) * TriangleValue.gain 0 p 1 p p / 2)) := by
  rw [TriangleValue.r_weight η p lo hi]
  exact r_rule_max lo hi rate

/-- Read the two rotor pairs themselves as scores after one silent beat.
This uses the duet's actual update, before averaging the positions. -/
def silentScores (ρ : ℝ) (a b : ℂ) : ℂ × ℂ :=
  let s := step (gain ρ) ((a.re, a.im), (b.re, b.im)) 0
  (⟨s.1.1, s.1.2⟩, ⟨s.2.1, s.2.2⟩)

/-- The relative quarter turn moves the signed area into the dot product
with a minus sign. Both quantities scale by the same squared retention. -/
theorem silent_products (ρ : ℝ) (a b : ℂ) :
    let s := silentScores ρ a b
    total s.1 s.2 = ρ^2 * total a b ∧
    (s.1 * conj s.2).re = -(ρ^2) * (conj a * b).im := by
  have scale : ρ^2 = 2 * gain ρ ^ 2 := by
    rw [gain, div_pow, Real.sq_sqrt (by norm_num)]
    ring
  rw [scale]
  simp only [silentScores, step, total, Complex.normSq_apply, Complex.mul_re,
    Complex.mul_im, Complex.conj_re, Complex.conj_im]
  constructor <;> ring

/-- Today's signed tension is tomorrow's displacement from half, for a
nonzero pair, common positive retention and no intervening gesture. -/
theorem next_beat {ρ : ℝ} (pos : 0 < ρ) (h : 0 < total a b) :
    rotated (silentScores ρ a b).1 (silentScores ρ a b).2 = 1/2 + tension a b := by
  obtain ⟨lengths, cross⟩ := silent_products ρ a b
  have live : 0 < total (silentScores ρ a b).1 (silentScores ρ a b).2 := by
    rw [lengths]
    positivity
  rw [cross_term live, lengths, cross, tension, neg_mul, neg_div, sub_neg_eq_add,
    mul_div_mul_left _ _ (pow_ne_zero 2 pos.ne')]

/-- Both readings agree now, yet on the next silent beat the readings are opposite. -/
theorem opposite_tensions {ρ : ℝ} (pos : 0 < ρ) :
    let readings := fun b : ℂ =>
      (direct 1 b, rotated 1 b, tension 1 b,
        rotated (silentScores ρ 1 b).1 (silentScores ρ 1 b).2)
    readings Complex.I = (1/2, 1/2, 1/2, 1) ∧
    readings (-Complex.I) = (1/2, 1/2, -1/2, 0) := by
  have hp : 0 < total 1 Complex.I := by norm_num [total]
  have hn : 0 < total 1 (-Complex.I) := by norm_num [total]
  dsimp only
  rw [next_beat pos hp, next_beat pos hn, cross_term hp, cross_term hn]
  norm_num [direct, tension, total]

/-- Reading the signed reply against a fixed unit reference. -/
def gapBelief (y : ℝ) : ℝ := rotated 1 y

theorem gap_formula (y : ℝ) : gapBelief y = (1 - y)^2 / (2 * (1 + y^2)) := by
  rw [gapBelief, rotated_formula, ← Complex.ofReal_one, ← Complex.ofReal_sub]
  simp only [total, Complex.normSq_ofReal, pow_two, one_mul]

theorem gap_entry (y : ℝ) : 1/2 < gapBelief y ↔ y < 0 := by
  rw [gap_formula, div_lt_div_iff₀ (by norm_num) (by positivity)]
  constructor <;> intro <;> nlinarith

/-- With a half threshold, the player enters exactly on an earlier nod. -/
theorem reply_entry (ρ : ℝ) (pos : 0 < ρ) (x : Coords 4) (i : Fin 4) :
    1/2 < gapBelief (reply ρ (listen ρ x) i) ↔ 0 < x i := by
  rw [gap_entry, echo, Pi.smul_apply, smul_eq_mul, neg_mul, neg_lt_zero]
  exact mul_pos_iff_of_pos_left (pow_pos pos 4)

theorem reference_direct (y : ℝ) : direct 1 y = 1 / (1 + y^2) := by
  rw [direct, total, Complex.normSq_ofReal, map_one, pow_two]

theorem gesture_values :
    (direct 1 ((-1/3 : ℝ) : ℂ) = 9/10 ∧ gapBelief (-1/3) = 4/5) ∧
    (direct 1 ((0 : ℝ) : ℂ) = 1 ∧ gapBelief 0 = 1/2) ∧
    (direct 1 ((1/3 : ℝ) : ℂ) = 9/10 ∧ gapBelief (1/3) = 1/5) := by
  simp only [reference_direct, gap_formula]
  norm_num

end
end Equus.FourBeats

#print axioms Equus.FourBeats.phase_rule
#print axioms Equus.FourBeats.tension_identity
#print axioms Equus.FourBeats.tension_sphere
#print axioms Equus.FourBeats.complementarity
#print axioms Equus.FourBeats.silent_products
#print axioms Equus.FourBeats.next_beat
#print axioms Equus.FourBeats.opposite_tensions
#print axioms Equus.FourBeats.r_rule_max
#print axioms Equus.FourBeats.triangle_max
#print axioms Equus.FourBeats.reply_entry
#print axioms Equus.FourBeats.gesture_values
