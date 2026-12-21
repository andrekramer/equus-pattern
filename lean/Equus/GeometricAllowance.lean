import Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds
import Mathlib.Data.Real.Sqrt
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
# An exact geometric allowance and a possible R-rule

Start with the extra half-perimeter of a triangle on a unit base. Prove the
sharp height bound, then normalise it to keep the midpoint gain at 1/2.
Using this gain to set a learning rate is an assumption. Only the gain uses
the softened probability. The angle and the evidence retain their old meaning.
-/

namespace Equus.GeometricAllowance
noncomputable section

open Real

/-- The price above the collinear baseline, with the third site at (p,y). -/
def cost (p y : ℝ) : ℝ :=
  (√(p^2 + y^2) + √((1-p)^2 + y^2) - 1) / 2

def minor (ε : ℝ) : ℝ := √(ε * (1 + ε))

/-- Candidate height from the ellipse with horizontal semiaxis 1/2 + ε. -/
def height (ε p : ℝ) : ℝ :=
  minor ε * √(1 - (p - 1/2)^2 / (1/2 + ε)^2)

def soften (ε p : ℝ) : ℝ := (p + ε) / (1 + 2*ε)

def gain (ε p : ℝ) : ℝ := √(soften ε p * (1 - soften ε p))

variable {ε p : ℝ}

theorem original_gain (p : ℝ) : gain 0 p = √(p * (1 - p)) := by
  simp [gain, soften]

private theorem interior (he : 0 < ε) (lo : 0 ≤ p) (hi : p ≤ 1) :
    0 < soften ε p ∧ soften ε p < 1 := by
  unfold soften
  exact ⟨by positivity, (div_lt_one (by positivity)).2 (by linarith)⟩

theorem gain_bounds (he : 0 < ε) (lo : 0 ≤ p) (hi : p ≤ 1) :
    0 < gain ε p ∧ gain ε p ≤ 1/2 := by
  obtain ⟨h, h'⟩ := interior he lo hi
  unfold gain
  exact ⟨Real.sqrt_pos.2 (mul_pos h (sub_pos.mpr h')),
    Real.sqrt_le_iff.mpr ⟨by norm_num, by nlinarith [sq_nonneg (soften ε p - 1/2)]⟩⟩

private theorem height_eq (he : 0 < ε) (p : ℝ) :
    height ε p = 2 * minor ε * gain ε p := by
  have ellipse : 1 - (p - 1/2)^2 / (1/2 + ε)^2 =
      4 * (soften ε p * (1 - soften ε p)) := by
    unfold soften
    field_simp
    ring
  unfold height gain
  rw [ellipse, Real.sqrt_mul (by norm_num : (0 : ℝ) ≤ 4),
    show √(4 : ℝ) = 2 from
      (Real.sqrt_eq_iff_eq_sq (by norm_num) (by norm_num)).2 (by norm_num)]
  ring

/-- Scaling the height by twice the vertical semiaxis gives exactly the
usual R-rule factor evaluated at the softened probability. -/
theorem normalized_height (he : 0 < ε) (p : ℝ) :
    height ε p / (2 * minor ε) = gain ε p := by
  have hb : 0 < minor ε := by unfold minor; positivity
  rw [height_eq he]
  exact mul_div_cancel_left₀ _ (by positivity)

/-- The midpoint keeps the old gain. -/
theorem midpoint (he : 0 < ε) :
    height ε (1/2) = minor ε ∧ gain ε (1/2) = 1/2 := by
  have hh : height ε (1/2) = minor ε := by simp [height]
  have hb : 0 < minor ε := by unfold minor; positivity
  refine ⟨hh, ?_⟩
  rw [← normalized_height he, hh]
  field_simp

/-! ## Check the height against the two actual distances. -/

/-- At the boundary the distance to one focus is ε + q, where q is
the softened coordinate as measured from that end of the base. -/
private theorem focus {x y q : ℝ} (he : 0 < ε) (hq : 0 ≤ q)
    (hx : x = (1 + 2*ε) * q - ε) (hy : y^2 = 4 * (ε * (1+ε)) * (q * (1-q))) :
    √(x^2 + y^2) = ε + q := by
  apply (Real.sqrt_eq_iff_eq_sq (by positivity) (by positivity)).mpr
  rw [hx, hy]
  ring

theorem boundary (he : 0 < ε) (lo : 0 ≤ p) (hi : p ≤ 1) :
    cost p (height ε p) = ε := by
  obtain ⟨h, h'⟩ := interior he lo hi
  have hx : p = (1 + 2*ε) * soften ε p - ε := by
    unfold soften
    field_simp
    ring
  have hy : height ε p ^ 2 =
      4 * (ε * (1+ε)) * (soften ε p * (1 - soften ε p)) := by
    rw [height_eq he, mul_pow, mul_pow, minor, gain, Real.sq_sqrt (by positivity),
      Real.sq_sqrt (mul_nonneg h.le (sub_nonneg.mpr h'.le))]
    ring
  have left := focus he h.le hx hy
  have right : √((1-p)^2 + height ε p ^ 2) = ε + (1 - soften ε p) := by
    apply focus he (sub_nonneg.mpr h'.le)
    · linarith only [hx]
    · rw [hy]
      ring
  rw [cost, left, right]
  ring

private theorem cost_order (p x y : ℝ) : cost p x ≤ cost p y ↔ |x| ≤ |y| := by
  unfold cost
  constructor
  · intro le
    by_contra! bad
    have lt := sq_lt_sq.mpr bad
    have a := Real.sqrt_lt_sqrt (by positivity) (add_lt_add_right lt (p^2))
    have b := Real.sqrt_lt_sqrt (by positivity) (add_lt_add_right lt ((1-p)^2))
    linarith only [le, a, b]
  · intro le
    have le' := sq_le_sq.mpr le
    have a := Real.sqrt_le_sqrt (add_le_add_right le' (p^2))
    have b := Real.sqrt_le_sqrt (add_le_add_right le' ((1-p)^2))
    linarith only [a, b]

/-- The exact affordable interval, including p = 0 and p = 1. -/
theorem affordable_iff (he : 0 < ε) (lo : 0 ≤ p) (hi : p ≤ 1) (y : ℝ) :
    cost p y ≤ ε ↔ |y| ≤ height ε p := by
  have hn : 0 ≤ height ε p := by unfold height minor; positivity
  simpa only [boundary he lo hi, abs_of_nonneg hn] using cost_order p y (height ε p)

/-- At either certainty the modified factor is strictly positive.
This is the exact value, before multiplying by the learning rate. -/
theorem endpoint_gain (he : 0 < ε) (hp : p = 0 ∨ p = 1) :
    gain ε p = minor ε / (1 + 2*ε) := by
  have eq : soften ε p * (1 - soften ε p) = ε * (1 + ε) / (1 + 2*ε)^2 := by
    unfold soften
    rcases hp with rfl | rfl <;> field_simp <;> ring
  rw [gain, eq, Real.sqrt_div (by positivity), Real.sqrt_sq (by positivity), minor]

theorem endpoint_height (he : 0 < ε) (hp : p = 0 ∨ p = 1) :
    height ε p = 2*ε*(1+ε) / (1+2*ε) := by
  rw [height_eq he, endpoint_gain he hp, ← mul_div_assoc, mul_assoc, ← sq,
    minor, Real.sq_sqrt (by positivity)]
  ring

/-! ## One step of the proposed rule -/

def forecast (θ : ℝ) : ℝ := cos θ ^ 2

/-- Only the gain sees a softened probability. The signed discrepancy
still compares the evidence α with the original expectation θ. -/
def update (ε η θ α : ℝ) : ℝ :=
  θ + η * gain ε (forecast θ) * sin (α - θ)

theorem geometric_update (he : 0 < ε) (η θ α : ℝ) :
    update ε η θ α =
      θ + η * (height ε (forecast θ) / (2 * minor ε)) * sin (α - θ) := by
  rw [update, normalized_height he]

theorem agreement (ε η θ : ℝ) : update ε η θ θ = θ := by
  simp [update]

/-- With the original gain, either certainty survives all evidence. -/
theorem original_stuck (η α : ℝ) {θ : ℝ} (hc : θ = 0 ∨ θ = π/2) :
    update 0 η θ α = θ := by
  rcases hc with rfl | rfl <;> simp [update, original_gain, forecast]

private theorem step_bounds {r d : ℝ} (hr : 0 < r) (hr' : r ≤ 1)
    (hd : 0 < d) (hd' : d ≤ π/2) :
    0 < r * sin d ∧ r * sin d < d := by
  have hs := Real.sin_pos_of_pos_of_lt_pi hd (by linarith [Real.pi_pos])
  exact ⟨mul_pos hr hs,
    lt_of_le_of_lt (mul_le_of_le_one_left hs.le hr') (Real.sin_lt hd)⟩

/-- With positive allowance and learning rate at most one, a distinct
first-quadrant observation takes either certain forecast strictly inside
the probability interval in one step. -/
theorem revises_certainty (he : 0 < ε) {η θ α : ℝ} (hη : 0 < η) (hη' : η ≤ 1)
    (hc : θ = 0 ∨ θ = π/2) (ha : 0 ≤ α) (ha' : α ≤ π/2) (diff : α ≠ θ) :
    0 < forecast (update ε η θ α) ∧ forecast (update ε η θ α) < 1 := by
  obtain ⟨hθ, hθ'⟩ : 0 ≤ θ ∧ θ ≤ π/2 := by
    rcases hc with rfl | rfl <;> constructor <;> linarith [Real.pi_pos]
  obtain ⟨hg, hg'⟩ := gain_bounds (p := forecast θ) he (sq_nonneg _) (Real.cos_sq_le_one θ)
  have hr := mul_pos hη hg
  have hr' : η * gain ε (forecast θ) ≤ 1 :=
    (mul_le_of_le_one_left hg.le hη').trans (by linarith)
  have moved : 0 < update ε η θ α ∧ update ε η θ α < π/2 := by
    unfold update
    rcases lt_or_gt_of_ne diff with h | h
    · obtain ⟨lo, hi⟩ := step_bounds hr hr' (sub_pos.mpr h) (by linarith)
      rw [show α - θ = -(θ - α) by ring, Real.sin_neg, mul_neg]
      constructor <;> linarith
    · obtain ⟨lo, hi⟩ := step_bounds hr hr' (sub_pos.mpr h) (by linarith)
      constructor <;> linarith
  have pos : 0 < cos (update ε η θ α) :=
    Real.cos_pos_of_mem_Ioo ⟨by linarith [moved.1, Real.pi_pos], moved.2⟩
  have lt := Real.cos_lt_cos_of_nonneg_of_le_pi_div_two le_rfl moved.2.le moved.1
  rw [Real.cos_zero] at lt
  unfold forecast
  exact ⟨pow_pos pos _, by nlinarith⟩

end
end Equus.GeometricAllowance

#print axioms Equus.GeometricAllowance.affordable_iff
#print axioms Equus.GeometricAllowance.normalized_height
#print axioms Equus.GeometricAllowance.endpoint_height
#print axioms Equus.GeometricAllowance.midpoint
#print axioms Equus.GeometricAllowance.geometric_update
#print axioms Equus.GeometricAllowance.original_stuck
#print axioms Equus.GeometricAllowance.agreement
#print axioms Equus.GeometricAllowance.revises_certainty
