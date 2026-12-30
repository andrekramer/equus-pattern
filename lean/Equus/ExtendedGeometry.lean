import Equus.BayesianEvidence
import Equus.ForgettingBit
import Mathlib.Algebra.Ring.GeomSum

/-!
# A binary hand with a scale

The two coordinates store nonnegative support for red and blue. They can
also record passes and misses. The empty record reads as half by convention.
Statements about odds or the price of a bit require the appropriate support.
-/

namespace Equus

@[ext] structure Support where
  red : ℝ
  blue : ℝ
  red_nonneg : 0 ≤ red
  blue_nonneg : 0 ≤ blue

namespace Support
noncomputable section
open Real Set GeometricAllowance

def empty : Support := ⟨0, 0, le_rfl, le_rfl⟩

def total (x : Support) : ℝ := x.red + x.blue
def balance (x : Support) : ℝ := x.red - x.blue
def prob (x : Support) : ℝ := if x.total = 0 then 1 / 2 else x.red / x.total
def interval (x : Support) : ℝ := x.total ^ 2 - x.balance ^ 2
def mu (x : Support) : ℝ := √x.interval

variable (x : Support)

theorem total_nonneg : 0 ≤ x.total := add_nonneg x.red_nonneg x.blue_nonneg

theorem total_zero_iff : x.total = 0 ↔ x = empty := by
  constructor
  · intro h
    unfold total at h
    ext <;> simp only [empty] <;> linarith [x.red_nonneg, x.blue_nonneg]
  · rintro rfl
    simp [empty, total]

@[simp] theorem prob_empty : empty.prob = 1 / 2 := by simp [prob, total, empty]

theorem prob_of_pos (hs : 0 < x.total) : x.prob = x.red / x.total :=
  if_neg hs.ne'

theorem prob_mem : x.prob ∈ Icc (0 : ℝ) 1 := by
  rcases x.total_nonneg.eq_or_lt with h | h
  · rw [(x.total_zero_iff).mp h.symm, prob_empty]
    norm_num
  rw [x.prob_of_pos h]
  exact ⟨div_nonneg x.red_nonneg h.le, (div_le_one h).mpr (le_add_of_nonneg_right x.blue_nonneg)⟩

theorem prob_interior (hr : 0 < x.red) (hb : 0 < x.blue) :
    x.prob ∈ Ioo (0 : ℝ) 1 := by
  have hs : 0 < x.total := add_pos hr hb
  rw [x.prob_of_pos hs]
  exact ⟨div_pos hr hs, (div_lt_one hs).mpr (lt_add_of_pos_right _ hb)⟩

/-- Scale and probability recover both supports, including at the empty record. -/
theorem recover :
    x.total * x.prob = x.red ∧ x.total * (1 - x.prob) = x.blue := by
  have h : x.total * x.prob = x.red := by
    rcases x.total_nonneg.eq_or_lt with z | hs
    · rw [x.total_zero_iff.mp z.symm]
      simp [total, empty]
    rw [x.prob_of_pos hs, mul_div_cancel₀ _ hs.ne']
  exact ⟨h, by rw [mul_sub, mul_one, h, total, add_sub_cancel_left]⟩

theorem balance_eq : x.balance = x.total * (2 * x.prob - 1) := by
  rw [balance, mul_sub, mul_one, mul_left_comm, x.recover.1, total]
  ring

theorem prob_of_balance (hs : 0 < x.total) :
    x.prob = (1 + x.balance / x.total) / 2 := by
  rw [x.balance_eq, mul_div_cancel_left₀ _ hs.ne']
  ring

theorem interval_eq : x.interval = 4 * x.red * x.blue := by
  unfold interval total balance
  ring

theorem interval_bias : x.interval = x.total ^ 2 * (1 - (2 * x.prob - 1) ^ 2) := by
  rw [interval, x.balance_eq]
  ring

theorem mu_sq : x.mu ^ 2 = x.interval := by
  apply sq_sqrt
  rw [interval_eq]
  exact mul_nonneg (mul_nonneg (by norm_num) x.red_nonneg) x.blue_nonneg

/-- This is the original R-rule gain, with no softening. -/
theorem mu_gain : x.mu = 2 * x.total * gain 0 x.prob := by
  have h : x.interval = (2 * x.total) ^ 2 * (x.prob * (1 - x.prob)) := by
    rw [interval_bias]
    ring
  rw [mu, h, sqrt_mul (sq_nonneg _), sqrt_sq (by linarith [x.total_nonneg]), original_gain]

theorem mu_zero_iff : x.mu = 0 ↔ x.red = 0 ∨ x.blue = 0 := by
  rw [← sq_eq_zero_iff, mu_sq, interval_eq]
  simp

theorem mu_le_total : x.mu ≤ x.total :=
  (sqrt_le_iff).mpr ⟨x.total_nonneg, sub_le_self _ (sq_nonneg _)⟩

theorem mu_eq_total_iff : x.mu = x.total ↔ x.red = x.blue := by
  constructor
  · intro h
    have e := x.mu_sq
    rw [h, interval] at e
    exact sub_eq_zero.mp (sq_eq_zero_iff.mp (show x.balance ^ 2 = 0 by linarith))
  · intro e
    rw [mu, interval, balance, e, sub_self, zero_pow (by decide), sub_zero,
      sqrt_sq x.total_nonneg]

/-- The complementary-target price only sees the ratio of scale to length.
It requires two positive supports. The empty record has no such ratio. -/
theorem log_ratio (hr : 0 < x.red) (hb : 0 < x.blue) :
    log (x.total / x.mu) = -log (2 * gain 0 x.prob) := by
  have hs : 0 < x.total := add_pos hr hb
  rw [mu_gain, mul_comm 2 x.total, mul_assoc, ← log_inv]
  congr 1
  simpa using (mul_div_mul_left (1 : ℝ) (2 * gain 0 x.prob) hs.ne')

theorem one_bit_price {R : Type*} (a : R) (hr : 0 < x.red) (hb : 0 < x.blue) :
    IsLeast (ForgettingBit.excesses a a x.prob (1 - x.prob)) (log (x.total / x.mu)) ∧
    log (x.total / x.mu) = ForgettingBit.kl (1/2) x.prob := by
  rw [x.log_ratio hr hb]
  exact ⟨ForgettingBit.forgotten_minimum a (x.prob_interior hr hb),
    ForgettingBit.price_eq_kl (x.prob_interior hr hb)⟩

/-! ## Accumulation and discounting -/

/-- True counts towards red (or pass), false towards blue (or miss). -/
def bit (b : Bool) : ℝ := if b then 1 else 0

def count (b : Bool) : Support where
  red := x.red + bit b
  blue := x.blue + (1 - bit b)
  red_nonneg := add_nonneg x.red_nonneg (by cases b <;> norm_num [bit])
  blue_nonneg := add_nonneg x.blue_nonneg (by cases b <;> norm_num [bit])

theorem total_count (b : Bool) : (x.count b).total = x.total + 1 := by
  simp only [count, total]
  ring

theorem balance_count (b : Bool) : (x.count b).balance = x.balance + (2 * bit b - 1) := by
  simp only [count, balance]
  ring

theorem interval_count (b : Bool) :
    (x.count b).interval = x.interval + 4 * (if b then x.blue else x.red) := by
  cases b <;> simp [interval_eq, count, bit] <;> ring

theorem count_commute (a b : Bool) : (x.count a).count b = (x.count b).count a := by
  ext <;> simp only [count] <;> ring

theorem prob_count (b : Bool) :
    (x.count b).prob = (x.red + bit b) / (x.total + 1) := by
  rw [prob_of_pos (x.count b) (by rw [total_count]; linarith [x.total_nonneg]), total_count]
  rfl

theorem count_step (b : Bool) :
    (x.count b).prob - x.prob = (bit b - x.prob) / (x.total + 1) := by
  rw [prob_count, ← x.recover.1]
  have h : 0 < x.total + 1 := by linarith [x.total_nonneg]
  field_simp
  ring

/-- A common positive rescaling. For a discount use a factor below one. -/
def scale {r : ℝ} (hr : 0 < r) : Support :=
  ⟨r * x.red, r * x.blue, mul_nonneg hr.le x.red_nonneg, mul_nonneg hr.le x.blue_nonneg⟩

variable {r : ℝ} (hr : 0 < r)

theorem total_scale : (x.scale hr).total = r * x.total := by simp [scale, total, mul_add]

theorem balance_scale : (x.scale hr).balance = r * x.balance := by
  simp [scale, balance, mul_sub]

theorem prob_scale : (x.scale hr).prob = x.prob := by
  simp only [prob, total_scale, mul_eq_zero, hr.ne', false_or]
  rw [show (x.scale hr).red = r * x.red from rfl, mul_div_mul_left _ _ hr.ne']

theorem mu_scale : (x.scale hr).mu = r * x.mu := by
  rw [mu_gain, total_scale, prob_scale, mu_gain]
  ring

/-- A discount strictly amplifies the next turn unless the cue already agrees
exactly or the record was empty. -/
theorem discount_increases_step (hd : r < 1) (hs : 0 < x.total) (b : Bool)
    (hne : bit b ≠ x.prob) :
    |(x.count b).prob - x.prob| < |((x.scale hr).count b).prob - (x.scale hr).prob| := by
  rw [count_step, count_step, prob_scale, total_scale, abs_div, abs_div,
    abs_of_pos (show 0 < x.total + 1 by positivity),
    abs_of_pos (show 0 < r * x.total + 1 by positivity)]
  exact div_lt_div_of_pos_left (abs_pos.mpr (sub_ne_zero.mpr hne))
    (by positivity) (by nlinarith)

/-- Each observation first discounts the previous record, then adds one unit. -/
def observe (b : Bool) : Support := (x.scale hr).count b

theorem total_observe (b : Bool) : (x.observe hr b).total = r * x.total + 1 := by
  rw [observe, total_count, total_scale]

theorem balance_observe (b : Bool) :
    (x.observe hr b).balance = r * x.balance + (2 * bit b - 1) := by
  rw [observe, balance_count, balance_scale]

/-- At the same age every history has the same total. This ideal clock
is evaluated before any rounding or clipping by a finite-memory gate. -/
theorem history_total (bs : List Bool) :
    (bs.foldl (fun y b => y.observe hr b) x).total =
      r ^ bs.length * x.total + ∑ i ∈ Finset.range bs.length, r ^ i := by
  induction bs generalizing x with
  | nil => simp
  | cons b bs ih =>
    rw [List.foldl_cons, ih, total_observe, List.length_cons, pow_succ, geom_sum_succ']
    ring

theorem clock (bs : List Bool) :
    (bs.foldl (fun y b => y.observe hr b) empty).total =
      ∑ i ∈ Finset.range bs.length, r ^ i := by
  rw [history_total]
  simp [total, empty]

/-- With a genuine discount, the more recent of two opposite cues wins
the comparison even when the two records have the same initial support. -/
theorem order_matters (hd : r < 1) :
    ((x.observe hr true).observe hr false).prob <
      ((x.observe hr false).observe hr true).prob := by
  simp only [observe, prob_count, total_scale, total_count]
  apply (div_lt_div_iff_of_pos_right (by have := x.total_nonneg; positivity)).mpr
  simp [count, scale, bit]
  linarith

/-! ## A boost by half the new log likelihood ratio -/

/-- Reciprocal likelihood factors choose the representative that preserves
the interval. They give the same posterior as ordinary Bayesian reweighting. -/
def boost (ℓ : ℝ) : Support where
  red := exp (ℓ/2) * x.red
  blue := exp (-(ℓ/2)) * x.blue
  red_nonneg := mul_nonneg (exp_pos _).le x.red_nonneg
  blue_nonneg := mul_nonneg (exp_pos _).le x.blue_nonneg

theorem boost_zero : x.boost 0 = x := by
  ext <;> simp [boost]

theorem boost_add (a b : ℝ) : (x.boost a).boost b = x.boost (a+b) := by
  ext <;> simp only [boost, add_div, neg_add, exp_add] <;> ring

theorem boost_coordinates (ℓ : ℝ) :
    (x.boost ℓ).total = cosh (ℓ/2) * x.total + sinh (ℓ/2) * x.balance ∧
    (x.boost ℓ).balance = sinh (ℓ/2) * x.total + cosh (ℓ/2) * x.balance := by
  simp only [total, balance, boost, cosh_eq, sinh_eq]
  constructor <;> ring

theorem interval_boost (ℓ : ℝ) : (x.boost ℓ).interval = x.interval := by
  rw [interval_eq, interval_eq]
  calc
    _ = (exp (ℓ/2) * exp (-(ℓ/2))) * (4 * x.red * x.blue) := by
      simp only [boost]
      ring
    _ = _ := by rw [← exp_add, add_neg_cancel, exp_zero, one_mul]

theorem mu_boost (ℓ : ℝ) : (x.boost ℓ).mu = x.mu := by
  rw [mu, interval_boost, mu]

theorem boost_nonempty (hs : 0 < x.total) (ℓ : ℝ) : 0 < (x.boost ℓ).total := by
  rcases x.red_nonneg.eq_or_lt with h | h
  · have hb : 0 < x.blue := by unfold total at hs; linarith
    exact add_pos_of_nonneg_of_pos (x.boost ℓ).red_nonneg (mul_pos (exp_pos _) hb)
  · exact add_pos_of_pos_of_nonneg (mul_pos (exp_pos _) h) (x.boost ℓ).blue_nonneg

/-- The bias of a nonempty hand obeys the collinear velocity addition law. -/
theorem boost_bias (hs : 0 < x.total) (ℓ : ℝ) :
    let v := 2 * x.prob - 1
    let w := tanh (ℓ/2)
    2 * (x.boost ℓ).prob - 1 = (v + w) / (1 + v * w) := by
  intro v w
  have h := x.boost_nonempty hs ℓ
  have eq : 2 * (x.boost ℓ).prob - 1 = (x.boost ℓ).balance / (x.boost ℓ).total := by
    rw [balance_eq, mul_div_cancel_left₀ _ h.ne']
  rw [eq, (x.boost_coordinates ℓ).1, (x.boost_coordinates ℓ).2, x.balance_eq]
  have hc := cosh_pos (ℓ/2)
  rw [← mul_div_mul_left (v + w) _ (mul_pos hc hs).ne']
  unfold w v
  rw [tanh_eq_sinh_div_cosh]
  congr 1 <;> field_simp
  ring

/-- The odds form needs a positive denominator. The probability form below
also covers certainty at either pole. -/
theorem odds_boost (hb : 0 < x.blue) (ℓ : ℝ) :
    (x.boost ℓ).red / (x.boost ℓ).blue = exp ℓ * (x.red / x.blue) := by
  have hn := exp_pos (ℓ/2)
  simp only [boost, exp_neg]
  rw [show exp ℓ = exp (ℓ/2) * exp (ℓ/2) by rw [← exp_add, add_halves]]
  field_simp

/-- The half convention at the empty record is deliberately excluded. -/
theorem prob_boost (hs : 0 < x.total) (ℓ : ℝ) :
    (x.boost ℓ).prob = RRule.bayes x.prob ℓ 1 := by
  have red : exp (ℓ/2) * (x.boost ℓ).red = x.red * exp ℓ := by
    simp only [boost, ← mul_assoc, ← exp_add, add_halves]
    ring
  have blue : exp (ℓ/2) * (x.boost ℓ).blue = x.blue := by
    simp only [boost, ← mul_assoc, ← exp_add, add_neg_cancel, exp_zero, one_mul]
  calc
    (x.boost ℓ).prob = (x.red * exp ℓ) / (x.red * exp ℓ + x.blue) := by
      rw [prob_of_pos _ (x.boost_nonempty hs ℓ),
        ← mul_div_mul_left _ _ (exp_ne_zero (ℓ/2)), total, mul_add, red, blue]
    _ = RRule.bayes x.prob ℓ 1 := by
      symm
      rw [RRule.bayes, one_mul, ← mul_div_mul_left _ _ hs.ne', mul_add, ← mul_assoc,
        x.recover.1, x.recover.2]

theorem prob_tempered (hs : 0 < x.total) (ℓ t : ℝ) :
    (x.boost (t * ℓ)).prob = RRule.bayes x.prob ℓ t := by
  rw [x.prob_boost hs]
  simp [RRule.bayes]

theorem posterior (hs : 0 < x.total) {a b : ℝ} (ha : 0 < a) (hb : 0 < b) :
    (x.boost (log (a / b))).prob =
      x.prob * a / (x.prob * a + (1 - x.prob) * b) := by
  rw [x.prob_boost hs, RRule.bayes_one _ ha hb]

/-- Positive rescaling leaves the posterior unchanged. -/
theorem scale_boost (ℓ : ℝ) : ((x.scale hr).boost ℓ).prob = (x.boost ℓ).prob := by
  have h : (x.scale hr).boost ℓ = (x.boost ℓ).scale hr := by
    ext <;> simp only [scale, boost] <;> ring
  rw [h, prob_scale]

end
end Support
end Equus

#print axioms Equus.Support.recover
#print axioms Equus.Support.interval_bias
#print axioms Equus.Support.mu_gain
#print axioms Equus.Support.mu_eq_total_iff
#print axioms Equus.Support.one_bit_price
#print axioms Equus.Support.count_step
#print axioms Equus.Support.count_commute
#print axioms Equus.Support.prob_scale
#print axioms Equus.Support.mu_scale
#print axioms Equus.Support.discount_increases_step
#print axioms Equus.Support.balance_observe
#print axioms Equus.Support.clock
#print axioms Equus.Support.order_matters
#print axioms Equus.Support.boost_add
#print axioms Equus.Support.boost_coordinates
#print axioms Equus.Support.mu_boost
#print axioms Equus.Support.boost_bias
#print axioms Equus.Support.odds_boost
#print axioms Equus.Support.prob_boost
#print axioms Equus.Support.posterior
#print axioms Equus.Support.scale_boost
