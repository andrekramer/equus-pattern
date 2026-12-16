import Mathlib.Data.Complex.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-!
# Which two turns can get every entry right?

Each member multiplies by a fixed complex number and adds the current real cue.
They share the input and their real outputs are averaged. No angles or damping
rates are assumed. This is a statement about an exact requirement on all real
phrases, separate from the finite numerical experiment.
-/

namespace Equus.FourBeats
noncomputable section

/-- Four cues from rest and one silent beat. -/
def afterCues (z : ℂ) (a b c d : ℝ) : ℂ :=
  (((a * z + b) * z + c) * z + d) * z

def firstReply (z w : ℂ) (a b c d : ℝ) : ℝ :=
  ((afterCues z a b c d).re + (afterCues w a b c d).re) / 2

def tap (z w : ℂ) (k : ℕ) : ℝ := ((z^k).re + (w^k).re) / 2

theorem first_taps (z w : ℂ) (a b c d : ℝ) :
    firstReply z w a b c d =
      a * tap z w 4 + b * tap z w 3 + c * tap z w 2 + d * tap z w 1 := by
  have expand (u : ℂ) :
      afterCues u a b c d = a * u^4 + b * u^3 + c * u^2 + d * u := by
    unfold afterCues
    ring
  simp only [firstReply, expand, Complex.add_re, Complex.mul_re, Complex.ofReal_re,
    Complex.ofReal_im, tap, pow_one]
  ring

private theorem zero_slope (f g : ℝ) (h : ∀ x : ℝ, f + x*g < 0) : g = 0 := by
  by_contra hn
  have impossible := h (-f/g)
  rw [div_mul_cancel₀ _ hn] at impossible
  linarith

/-- Just one positive first cue, followed by arbitrary real cues, suffices.
The real parts are opposite and both complex numbers lie on the diagonals.
Thus the lengths agree. Their common positive length is unconstrained. -/
theorem forced_turns (z w : ℂ) (ok : ∀ b c d : ℝ, firstReply z w 1 b c d < 0) :
    z.re ≠ 0 ∧ w.re = -z.re ∧ z.im^2 = z.re^2 ∧ w.im^2 = z.re^2 ∧
    Complex.normSq z = Complex.normSq w := by
  have h₁ := zero_slope (tap z w 4) (tap z w 1)
    (fun x => by simpa [first_taps] using ok 0 0 x)
  have h₂ := zero_slope (tap z w 4) (tap z w 2)
    (fun x => by simpa [first_taps] using ok 0 x 0)
  have h₃ := zero_slope (tap z w 4) (tap z w 3)
    (fun x => by simpa [first_taps] using ok x 0 0)
  have h₄ : tap z w 4 < 0 := by simpa [first_taps] using ok 0 0 0
  simp only [tap, pow_succ, pow_zero, one_mul, Complex.mul_re, Complex.mul_im] at h₁ h₂ h₃
  have opp : w.re = -z.re := by linarith only [h₁]
  rw [opp] at h₂ h₃
  have sum : z.im^2 + w.im^2 = 2*z.re^2 := by linarith only [h₂]
  have nz : z.re ≠ 0 := by
    intro hz
    rw [hz] at sum
    have zi : z.im = 0 := by nlinarith only [sum, sq_nonneg w.im]
    have wi : w.im = 0 := by nlinarith only [sum, sq_nonneg z.im]
    have z0 : z = 0 := Complex.ext hz zi
    have w0 : w = 0 := Complex.ext (by simp [opp, hz]) wi
    simp [tap, z0, w0] at h₄
  have prod : z.re * (w.im^2 - z.im^2) = 0 := by linarith only [h₃]
  have eq := (mul_eq_zero.mp prod).resolve_left nz
  refine ⟨nz, opp, by linarith only [eq, sum], by linarith only [eq, sum], ?_⟩
  rw [Complex.normSq_apply, Complex.normSq_apply, opp]
  linarith only [eq]

/-- Third reply after two more silent beats. -/
def thirdReply (z w : ℂ) (a b c d : ℝ) : ℝ :=
  ((afterCues z a b c d * z^2).re + (afterCues w a b c d * w^2).re) / 2

private theorem sixth_real (u : ℂ) :
    (u^6).re = 2 * (u^2).re * (u^4).re - (Complex.normSq u)^2 * (u^2).re := by
  simp only [Complex.normSq_apply, pow_succ, pow_zero, one_mul, Complex.mul_re, Complex.mul_im]
  ring

/-- Order 3,4,1,2 needs cue three on the first reply and cue one on the third.
Even these two entry requirements are incompatible for two equal-weight rotors. -/
theorem no_half_swap (z w : ℂ)
    (first : ∀ a b d : ℝ, firstReply z w a b 1 d < 0)
    (third : thirdReply z w 1 0 0 0 < 0) : False := by
  have h₁ := zero_slope (tap z w 2) (tap z w 1)
    (fun x => by simpa [first_taps] using first 0 0 x)
  have h₂ : tap z w 2 < 0 := by simpa [first_taps] using first 0 0 0
  have h₃ := zero_slope (tap z w 2) (tap z w 3)
    (fun x => by simpa [first_taps, add_comm] using first 0 x 0)
  have h₄ := zero_slope (tap z w 2) (tap z w 4)
    (fun x => by simpa [first_taps, add_comm] using first x 0 0)
  have impulse (u : ℂ) : afterCues u 1 0 0 0 * u^2 = u^6 := by
    simp only [afterCues, Complex.ofReal_one, Complex.ofReal_zero]
    ring
  rw [thirdReply, impulse, impulse, sixth_real, sixth_real] at third
  simp only [tap, pow_succ, pow_zero, one_mul, Complex.mul_re, Complex.mul_im] at h₁ h₃
  have opp : w.re = -z.re := by linarith only [h₁]
  rw [opp] at h₃
  have prod : z.re * (w.im^2 - z.im^2) = 0 := by linarith only [h₃]
  rcases mul_eq_zero.mp prod with hz | heq
  · simp only [tap, pow_succ, pow_zero, one_mul, Complex.mul_re, Complex.mul_im,
      opp, hz, neg_zero, zero_mul, mul_zero, add_zero] at h₂ h₄
    have vz : z.im^2 = 0 := by nlinarith only [h₄, sq_nonneg (w.im^2), sq_nonneg (z.im^2)]
    have vw : w.im^2 = 0 := by nlinarith only [h₄, sq_nonneg (w.im^2), sq_nonneg (z.im^2)]
    linarith only [h₂, vz, vw]
  · have same : (w^2).re = (z^2).re := by
      simp only [pow_two, Complex.mul_re, opp]
      linarith only [heq]
    unfold tap at h₂ h₄
    rw [same] at h₂ third
    have neg : (z^2).re < 0 := by linarith only [h₂]
    have cancel : (w^4).re = -(z^4).re := by linarith only [h₄]
    rw [cancel] at third
    linarith only [third, mul_nonpos_of_nonneg_of_nonpos (sq_nonneg (Complex.normSq z)) neg.le,
      mul_nonpos_of_nonneg_of_nonpos (sq_nonneg (Complex.normSq w)) neg.le]

end
end Equus.FourBeats

#print axioms Equus.FourBeats.forced_turns
#print axioms Equus.FourBeats.no_half_swap
