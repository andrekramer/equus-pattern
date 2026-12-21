import Equus.Intervention
import Equus.GeometricAllowance
import Mathlib.Analysis.Matrix.PosDef

/-!
# An oriented distinction and the gain used to revise it

The original magnitude and the gain proposed in GeometricAllowance serve
different purposes. Test the substitution with the diagonal held fixed.
All statements concern complex scores, matrices and the Four Beats update.
-/

namespace Equus.OrientedDifference
noncomputable section
open scoped ComplexConjugate ComplexOrder
open GeometricAllowance

def matrix (p : ℝ) (z : ℂ) : Matrix (Fin 2) (Fin 2) ℂ :=
  !![(p : ℂ), z; conj z, 1 - (p : ℂ)]

def polar (r φ : ℝ) : ℂ := (r : ℂ) * Complex.exp ((φ : ℂ) * Complex.I)

/-- The determinant is real and depends only on the squared magnitude. -/
theorem determinant (p : ℝ) (z : ℂ) :
    (matrix p z).det = ((p * (1-p) - ‖z‖^2 : ℝ) : ℂ) := by
  rw [matrix, Matrix.det_fin_two_of, Complex.mul_conj, Complex.sq_norm]
  push_cast
  ring

theorem polar_det (p r φ : ℝ) :
    (matrix p (polar r φ)).det = ((p * (1-p) - r^2 : ℝ) : ℂ) := by
  rw [determinant, polar, norm_mul, Complex.norm_exp_ofReal_mul_I, mul_one,
    Complex.norm_real, Real.norm_eq_abs, sq_abs]

variable {p ε : ℝ}

/-- For the original R-rule factor every orientation has determinant zero. -/
theorem original_det (lo : 0 ≤ p) (hi : p ≤ 1) (φ : ℝ) :
    (matrix p (polar (gain 0 p) φ)).det = 0 := by
  rw [polar_det, original_gain, Real.sq_sqrt (mul_nonneg lo (sub_nonneg.mpr hi))]
  simp

/-- At either certainty a positive semidefinite matrix of this form
has no room for a nonzero off-diagonal entry. -/
theorem certainty_zero (hp : p = 0 ∨ p = 1) {z : ℂ}
    (h : (matrix p z).PosSemidef) : z = 0 := by
  have nonneg := h.det_nonneg
  rw [determinant, Complex.zero_le_real] at nonneg
  have zero : p * (1-p) = 0 := by rcases hp with rfl | rfl <;> norm_num
  rw [zero] at nonneg
  apply norm_eq_zero.mp
  nlinarith [norm_nonneg z]

/-- Counterfactual substitution: keep p in the diagonal and use the
softened gain as the radius. No learning rate enters this calculation. -/
theorem substituted_det (he : 0 < ε) (lo : 0 ≤ p) (hi : p ≤ 1) (φ : ℝ) :
    (matrix p (polar (gain ε p) φ)).det =
      ((-(ε * (1+ε) * (2*p-1)^2 / (1+2*ε)^2) : ℝ) : ℂ) := by
  have hq : 0 ≤ soften ε p := by unfold soften; positivity
  have hq' : soften ε p ≤ 1 := by
    unfold soften
    exact (div_le_one (by positivity)).2 (by linarith)
  rw [polar_det, gain, Real.sq_sqrt (mul_nonneg hq (sub_nonneg.mpr hq'))]
  apply congrArg Complex.ofReal
  unfold soften
  field_simp
  ring

theorem substituted_negative (he : 0 < ε) (lo : 0 ≤ p) (hi : p ≤ 1)
    (away : p ≠ 1/2) (φ : ℝ) :
    (matrix p (polar (gain ε p) φ)).det < 0 := by
  have hs : 0 < (2*p-1)^2 := sq_pos_of_ne_zero (by intro h; apply away; linarith)
  rw [substituted_det he lo hi, Complex.neg_iff, Complex.ofReal_re, Complex.ofReal_im]
  exact ⟨neg_neg_of_pos (by positivity), rfl⟩

theorem not_posSemidef (he : 0 < ε) (lo : 0 ≤ p) (hi : p ≤ 1)
    (away : p ≠ 1/2) (φ : ℝ) :
    ¬ (matrix p (polar (gain ε p) φ)).PosSemidef := by
  intro h
  exact (not_lt_of_ge h.det_nonneg) (substituted_negative he lo hi away φ)

theorem midpoint_det (he : 0 < ε) (φ : ℝ) :
    (matrix (1/2) (polar (gain ε (1/2)) φ)).det = 0 := by
  rw [polar_det, (midpoint he).2]
  norm_num

/-! ## Link with the two scores in Four Beats -/

def cross (a b : ℂ) : ℂ := a * conj b / (FourBeats.total a b : ℂ)

variable {a b : ℂ}

/-- The phase convention is the argument of a times the conjugate of b. -/
theorem cross_polar (h : 0 < FourBeats.total a b) :
    cross a b = polar (gain 0 (FourBeats.direct a b)) (a * conj b).arg := by
  rw [cross, polar, original_gain, FourBeats.r_factor h, Complex.ofReal_div,
    div_mul_eq_mul_div, Complex.norm_mul_exp_arg_mul_I]

theorem cross_det (h : 0 < FourBeats.total a b) :
    (matrix (FourBeats.direct a b) (cross a b)).det = 0 := by
  obtain ⟨lo, hi⟩ := FourBeats.direct_bounds h
  rw [cross_polar h, original_det lo hi]

/-- With equal positive retention, the real part gives today's difference
reading and the imaginary part supplies the next one in silence. -/
theorem readings {ρ : ℝ} (pos : 0 < ρ) (h : 0 < FourBeats.total a b) :
    let s := FourBeats.silentScores ρ a b
    FourBeats.rotated a b = 1/2 - (cross a b).re ∧
    FourBeats.rotated s.1 s.2 = 1/2 - (cross a b).im := by
  dsimp only
  rw [FourBeats.cross_term h, FourBeats.next_beat pos h, FourBeats.tension, cross,
    Complex.div_ofReal_re, Complex.div_ofReal_im,
    show conj a * b = conj (a * conj b) by simp, Complex.conj_im, neg_div, sub_eq_add_neg]
  exact ⟨rfl, by ring⟩

/-- Two quantities visible to the observer, computed from the full rotors. -/
def summary (s : FourBeats.State) : ℝ × ℂ :=
  let a := FourBeats.asScore s.1
  let b := FourBeats.asScore s.2
  (FourBeats.direct a b, cross a b)

/-- Two histories from rest give the same certain summary. A common input
makes their next direct readings disagree. The same fixed rule acts in
both cases, with the sign of the first rotor still in the full state. -/
theorem equally_certain :
    let ρ := Real.sqrt 2 / 2
    let s := FourBeats.listen ρ ![-1, -1/2, 0, 1/4]
    let t := FourBeats.listen ρ ![1, 1/2, 0, -1/4]
    let next := fun u => FourBeats.step (FourBeats.gain ρ) u (1/2)
    summary s = (1, 0) ∧ summary t = (1, 0) ∧
    (summary (next s)).1 = 4/5 ∧ (summary (next t)).1 = 0 := by
  have hk : FourBeats.gain (Real.sqrt 2 / 2) = 1/2 := by
    unfold FourBeats.gain
    have h : Real.sqrt 2 ≠ 0 := by positivity
    field_simp
  have third (a b c d : ℝ) : (![a, b, c, d] : Coords 4) 2 = c := rfl
  have fourth (a b c d : ℝ) : (![a, b, c, d] : Coords 4) 3 = d := rfl
  have hs : FourBeats.listen (Real.sqrt 2 / 2) ![-1, -1/2, 0, 1/4] =
      ((1/2, -1/2), (0, 0)) := by
    norm_num [FourBeats.listen, hk, FourBeats.step, third, fourth]
  have ht : FourBeats.listen (Real.sqrt 2 / 2) ![1, 1/2, 0, -1/4] =
      ((-1/2, 1/2), (0, 0)) := by
    norm_num [FourBeats.listen, hk, FourBeats.step, third, fourth]
  dsimp only
  rw [hs, ht, hk]
  have zero : FourBeats.asScore (0, 0) = 0 := rfl
  simp only [summary, zero, cross, map_zero, mul_zero, zero_div]
  norm_num [FourBeats.step, FourBeats.direct, FourBeats.total,
    FourBeats.asScore, Complex.normSq_apply]

end
end Equus.OrientedDifference

#print axioms Equus.OrientedDifference.determinant
#print axioms Equus.OrientedDifference.original_det
#print axioms Equus.OrientedDifference.certainty_zero
#print axioms Equus.OrientedDifference.substituted_det
#print axioms Equus.OrientedDifference.substituted_negative
#print axioms Equus.OrientedDifference.not_posSemidef
#print axioms Equus.OrientedDifference.midpoint_det
#print axioms Equus.OrientedDifference.cross_det
#print axioms Equus.OrientedDifference.readings
#print axioms Equus.OrientedDifference.equally_certain
