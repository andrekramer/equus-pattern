import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Data.Real.Sqrt
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring

/-!
# Signed belief area and the value of keeping a binary cue

Use the column convention H(x,y) = (x-y,x+y). In a binary experiment
the posterior is l or h with probabilities 1-w and w. Its mean is p.
The formulas below are algebraic. Probability interpretations additionally
use 0 ≤ l ≤ p ≤ h ≤ 1 and 0 ≤ w ≤ 1. The four interval formulas and
the base-times-height identity avoid any integration assumptions.
-/

namespace TriangleValue

noncomputable section

def signedH (x y a b : ℝ) : ℝ :=
  ((x - y) * (a + b) - (x + y) * (a - b)) / 2

def area (t q : ℝ) : ℝ := signedH (1 - t) t (1 - q) q

theorem area_eq (t q : ℝ) : area t q = q - t := by
  unfold area signedH
  ring

/-- The two joint masses can be used before normalising the rectangles. -/
theorem joint (t p n a : ℝ) :
    signedH (1 - t) t ((1 - p) * n) (p * a) =
      p * a - t * ((1 - p) * n + p * a) := by
  unfold signedH
  ring

/-- Exact link to the square-root probability angle. -/
theorem turn (α β : ℝ) :
    area (Real.sin α ^ 2) (Real.sin β ^ 2) =
      Real.sin (β + α) * Real.sin (β - α) := by
  rw [area_eq, Real.sin_add, Real.sin_sub]
  linear_combination (Real.sin α)^2 * Real.sin_sq_add_cos_sq β -
    (Real.sin β)^2 * Real.sin_sq_add_cos_sq α

/-- Wait for zero or enter for 2(1-t) if correct and -2t otherwise. -/
def best (t q : ℝ) : ℝ := max 0 (q * (2 * (1 - t)) - (1 - q) * (2 * t))

theorem best_eq (t q : ℝ) : best t q = (q - t) + |q - t| := by
  unfold best
  rw [show q * (2 * (1 - t)) - (1 - q) * (2 * t) = 2 * (q - t) by ring]
  rcases le_total t q with h | h
  · rw [abs_of_nonneg (sub_nonneg.mpr h), max_eq_right (by linarith)]
    ring
  · rw [abs_of_nonpos (sub_nonpos.mpr h), max_eq_left (by linarith)]
    ring

def gain (l p h w t : ℝ) : ℝ :=
  (1 - w) * |area t l| + w * |area t h| - |area t p|

variable {l p h w t : ℝ}

theorem value_of_cue (mean : p = (1 - w) * l + w * h) (t : ℝ) :
    gain l p h w t = (1 - w) * best t l + w * best t h - best t p := by
  simp only [gain, area_eq, best_eq]
  rw [mean]
  ring

theorem below (mean : p = (1 - w) * l + w * h) (lp : l ≤ p) (ph : p ≤ h)
    (tl : t ≤ l) : gain l p h w t = 0 := by
  simp only [gain, area_eq, abs_of_nonneg (sub_nonneg.mpr tl),
    abs_of_nonneg (sub_nonneg.mpr (tl.trans lp)),
    abs_of_nonneg (sub_nonneg.mpr ((tl.trans lp).trans ph))]
  rw [mean]
  ring

theorem left_side (mean : p = (1 - w) * l + w * h) (lt : l ≤ t) (tp : t ≤ p)
    (ph : p ≤ h) : gain l p h w t = 2 * (1 - w) * (t - l) := by
  simp only [gain, area_eq, abs_of_nonpos (sub_nonpos.mpr lt),
    abs_of_nonneg (sub_nonneg.mpr tp), abs_of_nonneg (sub_nonneg.mpr (tp.trans ph))]
  rw [mean]
  ring

theorem right_side (mean : p = (1 - w) * l + w * h) (lp : l ≤ p) (pt : p ≤ t)
    (th : t ≤ h) : gain l p h w t = 2 * w * (h - t) := by
  simp only [gain, area_eq, abs_of_nonpos (sub_nonpos.mpr (lp.trans pt)),
    abs_of_nonpos (sub_nonpos.mpr pt), abs_of_nonneg (sub_nonneg.mpr th)]
  rw [mean]
  ring

theorem above (mean : p = (1 - w) * l + w * h) (lp : l ≤ p) (ph : p ≤ h)
    (ht : h ≤ t) : gain l p h w t = 0 := by
  simp only [gain, area_eq, abs_of_nonpos (sub_nonpos.mpr ht),
    abs_of_nonpos (sub_nonpos.mpr (ph.trans ht)),
    abs_of_nonpos (sub_nonpos.mpr (lp.trans (ph.trans ht)))]
  rw [mean]
  ring

/-- Base times peak height over two equals the posterior variance. -/
theorem triangle_area (mean : p = (1 - w) * l + w * h) (lp : l ≤ p) (ph : p ≤ h) :
    (h - l) * gain l p h w p / 2 = (1 - w) * (l - p)^2 + w * (h - p)^2 := by
  rw [left_side mean lp le_rfl ph, mean]
  ring

/-- The same area is the expected reduction in Bernoulli variance. -/
theorem variance_drop (mean : p = (1 - w) * l + w * h) (lp : l ≤ p) (ph : p ≤ h) :
    (h - l) * gain l p h w p / 2 =
      p * (1 - p) - ((1 - w) * l * (1 - l) + w * h * (1 - h)) := by
  rw [triangle_area mean lp ph, mean]
  ring

theorem perfect (p : ℝ) (lo : 0 ≤ p) (hi : p ≤ 1) :
    (1 - 0) * gain 0 p 1 p p / 2 = p * (1 - p) := by
  rw [variance_drop (by ring : p = (1 - p) * 0 + p * 1) lo hi]
  ring

theorem area_bound (mean : p = (1 - w) * l + w * h)
    (lo : 0 ≤ l) (lp : l ≤ p) (ph : p ≤ h) (hi : h ≤ 1)
    (w₀ : 0 ≤ w) (w₁ : w ≤ 1) :
    (h - l) * gain l p h w p / 2 ≤ p * (1 - p) := by
  rw [variance_drop mean lp ph]
  exact sub_le_self _ (add_nonneg
    (mul_nonneg (mul_nonneg (sub_nonneg.mpr w₁) lo)
      (sub_nonneg.mpr (lp.trans (ph.trans hi))))
    (mul_nonneg (mul_nonneg w₀ (lo.trans (lp.trans ph))) (sub_nonneg.mpr hi)))

/-- Only the scalar weighting in the R-Rule is addressed here. -/
theorem r_weight (η p : ℝ) (lo : 0 ≤ p) (hi : p ≤ 1) :
    η * Real.sqrt ((1 - 0) * gain 0 p 1 p p / 2) =
      η * Real.sqrt (p * (1 - p)) := by
  rw [perfect p lo hi]

end
end TriangleValue
