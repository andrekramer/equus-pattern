import Equus.AssentCost

/-!
# A reversible change to the matched R-rule

Use the sine of the displacement and evaluate the gain halfway between
the two angles. The apparent implicit equation has an arithmetic solution.
The update takes a supplied signed signal, not a posterior or a history.
All statements concern real arithmetic.
-/

namespace Equus.RRule.Reversible
noncomputable section
open Real Set
open GeometricAllowance (forecast gain original_gain update)
open PriceCurvature (prob prob_mem)

variable {u p θ ℓ : ℝ} {n : ℕ}

/-- Multiply the two amplitudes by 1+u and 1-u and renormalise.
The probability calculation needs no square root. -/
def turn (u p : ℝ) : ℝ :=
  p * (1 + u)^2 / (p * (1 + u)^2 + (1 - p) * (1 - u)^2)

/-- The same number of equal turns for each report. -/
def report (n : ℕ) (p ℓ : ℝ) : ℝ :=
  (turn (ℓ / (4 * n)))^[n] p

def replay (n : ℕ) (p : ℝ) (es : List ℝ) : ℝ := es.foldl (report n) p

/-- The two amplitude factors must be strictly positive. -/
def Fits (n : ℕ) (ℓ : ℝ) : Prop := |ℓ| < 4 * (n : ℝ)

theorem fits_iff (hn : 0 < n) : Fits n ℓ ↔ |ℓ / (4 * n)| < 1 := by
  rw [Fits, abs_div, abs_of_pos (by positivity : (0 : ℝ) < 4 * n),
    div_lt_one (by positivity)]

/-- Every signal admitted by the original matched target is small enough. -/
theorem fits_of_target (hn : 0 < n) (hθ : θ ∈ Ioo 0 (π / 2))
    (h : ℓ ∈ evidenceRange (forecast θ)) : Fits n ℓ := by
  unfold Fits
  linarith [half_evidence_le_one hθ h, Nat.one_le_cast (α := ℝ) |>.mpr hn]

/-! ## The same tangent, a different finite move -/

theorem turn_zero (p : ℝ) : turn 0 p = p := by simp [turn]

theorem turn_deriv (p ℓ : ℝ) :
    HasDerivAt (fun t => turn (t * ℓ / 4) p) (p * (1 - p) * ℓ) 0 := by
  have d := ((hasDerivAt_id' (0 : ℝ)).mul_const ℓ).div_const 4
  have a := ((d.const_add 1).pow 2).const_mul p
  have b := ((d.const_sub 1).pow 2).const_mul (1 - p)
  convert a.div (a.add b) (by simp) using 1
  simp
  ring

/-- Match the original definition of first-order agreement with Bayes. -/
theorem first_order (p ℓ : ℝ) :
    FirstOrder (fun t => turn (t * ℓ / 4) p) (bayes p ℓ) := by
  have d := (turn_deriv p ℓ).sub (bayes_deriv p ℓ)
  rw [sub_self, hasDerivAt_iff_isLittleO_nhds_zero] at d
  constructor
  · simp [turn_zero, bayes_zero]
  · simpa only [Pi.sub_apply, zero_add, zero_mul, zero_div, turn_zero, bayes_zero, sub_self,
      smul_zero, sub_zero] using d

/-- Angular description for the proof. The implementation only uses turn. -/
def angle (u θ : ℝ) : ℝ := arctan (tan θ * ((1 - u) / (1 + u)))

theorem angle_interior (hθ : θ ∈ Ioo 0 (π / 2)) (hu : |u| < 1) :
    angle u θ ∈ Ioo 0 (π / 2) := by
  obtain ⟨a, b⟩ := abs_lt.mp hu
  exact ⟨arctan_pos.mpr (mul_pos (tan_pos_of_pos_of_lt_pi_div_two hθ.1 hθ.2)
    (div_pos (by linarith) (by linarith))), arctan_lt_pi_div_two _⟩

theorem forecast_angle (hθ : θ ∈ Ioo 0 (π / 2)) (hu : |u| < 1) :
    forecast (angle u θ) = turn u (forecast θ) := by
  have hc : 0 < cos θ := cos_pos_of_mem_Ioo ⟨by linarith [hθ.1, pi_pos], hθ.2⟩
  have hp : 0 < 1 + u := by linarith [(abs_lt.mp hu).1]
  rw [turn, blue, forecast, angle, cos_sq_arctan, tan_eq_sin_div_cos, forecast]
  field_simp

/-- Exchange old and new angles and negate u. The equation is unchanged. -/
theorem chord (hθ : θ ∈ Ioo 0 (π / 2)) (hu : |u| < 1) :
    sin (angle u θ - θ) = -u * sin (θ + angle u θ) := by
  have hy := angle_interior hθ hu
  have hc : 0 < cos θ := cos_pos_of_mem_Ioo ⟨by linarith [hθ.1, pi_pos], hθ.2⟩
  have hd : 0 < cos (angle u θ) :=
    cos_pos_of_mem_Ioo ⟨by linarith [hy.1, pi_pos], hy.2⟩
  have hp : 0 < 1 + u := by linarith [(abs_lt.mp hu).1]
  have eq : tan (angle u θ) = tan θ * ((1 - u) / (1 + u)) := tan_arctan _
  rw [tan_eq_sin_div_cos, tan_eq_sin_div_cos] at eq
  field_simp at eq
  rw [sin_sub, sin_add]
  linarith only [eq]

/-- This is the original R-rule displacement evaluated at the midpoint,
with the same signed input -ℓ/2. The left side is now a sine. -/
theorem midpoint_gain (hθ : θ ∈ Ioo 0 (π / 2)) {t : ℝ} (hu : |t * ℓ / 4| < 1) :
    let y := angle (t * ℓ / 4) θ
    let m := (θ + y) / 2
    sin (y - θ) = t * gain 0 (forecast m) * (-ℓ / 2) := by
  intro y m
  have hy := angle_interior hθ hu
  have hm : m ∈ Ioo 0 (π / 2) := by
    unfold m y
    constructor <;> linarith [hθ.1, hθ.2, hy.1, hy.2]
  obtain ⟨hc, hs⟩ := coordinates (Ioo_subset_Icc_self hm)
  have eq : θ + y = 2 * m := by unfold m; ring
  rw [chord hθ hu, eq, sin_two_mul, original_gain, sqrt_mul (interior hm).1.le, hc, hs]
  ring

/-- If a literal target is required, it must fit at the midpoint. -/
theorem midpoint_target (hθ : θ ∈ Ioo 0 (π / 2)) {t : ℝ} (hu : |t * ℓ / 4| < 1) :
    let y := angle (t * ℓ / 4) θ
    let m := (θ + y) / 2
    ℓ ∈ evidenceRange (forecast m) →
      sin (y - θ) = update 0 t m (target m ℓ) - m := by
  intro y m fit
  have hy := angle_interior hθ hu
  have hm : m ∈ Ioo 0 (π / 2) := by
    unfold m y
    constructor <;> linarith [hθ.1, hθ.2, hy.1, hy.2]
  have sig := (update_iff hm _ ℓ).mp (target_works hm fit).2
  rw [update, sig, add_sub_cancel_left]
  exact midpoint_gain hθ hu

/-! ## What the arithmetic update actually counts -/

/-- The half log odds coordinate is used for analysis only. -/
def shift (u : ℝ) : ℝ := log (1 + u) - log (1 - u)

/-- Increment in red half log odds for an entire report. -/
def effective (n : ℕ) (ℓ : ℝ) : ℝ := n * shift (ℓ / (4 * n))

theorem effective_neg (n : ℕ) (ℓ : ℝ) : effective n (-ℓ) = -effective n ℓ := by
  simp only [effective, neg_div, shift, sub_neg_eq_add, ← sub_eq_add_neg]
  ring

theorem exists_prob (hp : p ∈ Ioo 0 1) : ∃ s, prob s = p := by
  refine ⟨log (p / (1 - p)) / 2, ?_⟩
  have h := sub_pos.mpr hp.2
  rw [prob, mul_div_cancel₀ _ (by norm_num : (2 : ℝ) ≠ 0), exp_log (div_pos hp.1 h)]
  field_simp
  ring

theorem bayes_prob (s ℓ : ℝ) : bayes (prob s) ℓ 1 = prob (s + ℓ / 2) := by
  have hc : 1 - prob s = 1 / (1 + exp (2 * s)) := by
    rw [prob]
    field_simp
    ring
  rw [bayes, hc, prob, prob, one_mul, mul_add, exp_add, mul_div_cancel₀ _ (by norm_num : (2 : ℝ) ≠ 0)]
  field_simp
  ring

theorem turn_prob (s : ℝ) (hu : |u| < 1) :
    turn u (prob s) = prob (s + shift u) := by
  have a : 0 < 1 + u := by linarith [(abs_lt.mp hu).1]
  have b : 0 < 1 - u := by linarith [(abs_lt.mp hu).2]
  rw [turn, ← bayes_one (prob s) (pow_pos a 2) (pow_pos b 2), bayes_prob,
    log_div (by positivity) (by positivity), log_pow, log_pow, shift]
  congr 2
  push_cast
  ring

theorem report_prob (s : ℝ) (hn : 0 < n) (fit : Fits n ℓ) :
    report n (prob s) ℓ = prob (s + effective n ℓ) := by
  have h := (fits_iff hn).mp fit
  generalize he : ℓ / (4 * (n : ℝ)) = u at h
  have it (k : ℕ) : (turn u)^[k] (prob s) = prob (s + k * shift u) := by
    induction k with
    | zero => simp
    | succ k ih =>
      rw [Function.iterate_succ_apply', ih, turn_prob _ h, Nat.cast_succ]
      congr 1
      ring
  rw [report, effective, he, it]

theorem report_interior (hp : p ∈ Ioo 0 1) (hn : 0 < n) (fit : Fits n ℓ) :
    report n p ℓ ∈ Ioo 0 1 := by
  obtain ⟨s, rfl⟩ := exists_prob hp
  rw [report_prob s hn fit]
  exact prob_mem _

/-- A report and its opposite undo one another for any interior prior.
No condition on the side of half or an earlier stored state is needed. -/
theorem reverse_report (hp : p ∈ Ioo 0 1) (hn : 0 < n) (fit : Fits n ℓ) :
    report n (report n p ℓ) (-ℓ) = p := by
  obtain ⟨s, rfl⟩ := exists_prob hp
  have neg : Fits n (-ℓ) := by simpa [Fits] using fit
  rw [report_prob s hn fit, report_prob _ hn neg, effective_neg, add_neg_cancel_right]

theorem replay_prob (s : ℝ) (hn : 0 < n) {es : List ℝ} (fit : ∀ r ∈ es, Fits n r) :
    replay n (prob s) es = prob (s + (es.map (effective n)).sum) := by
  induction es generalizing s with
  | nil => simp [replay]
  | cons r es ih =>
    change replay n (report n (prob s) r) es = _
    rw [report_prob s hn (fit r (by simp)), ih _ (fun z hz => fit z (by simp [hz]))]
    simp [add_assoc]

/-- Precisely which histories restore the probability? -/
theorem returns_iff (hp : p ∈ Ioo 0 1) (hn : 0 < n) {es : List ℝ}
    (fit : ∀ r ∈ es, Fits n r) :
    replay n p es = p ↔ (es.map (effective n)).sum = 0 := by
  obtain ⟨s, rfl⟩ := exists_prob hp
  rw [replay_prob s hn fit, PriceCurvature.prob_injective.eq_iff, add_eq_left]

/-- Reversibility extends to arbitrary reorderings of any list paired
with its negatives, even with several different magnitudes. -/
theorem paired (hp : p ∈ Ioo 0 1) (hn : 0 < n) {es xs : List ℝ}
    (fit : ∀ r ∈ xs, Fits n r) (order : es.Perm (xs ++ xs.map Neg.neg)) :
    replay n p es = p := by
  have ok (r : ℝ) (hr : r ∈ es) : Fits n r := by
    rcases List.mem_append.mp (order.mem_iff.mp hr) with h | h
    · exact fit r h
    obtain ⟨z, hz, rfl⟩ := List.mem_map.mp h
    simpa [Fits] using fit z hz
  have neg (ys : List ℝ) :
      ((ys.map Neg.neg).map (effective n)).sum = -(ys.map (effective n)).sum := by
    induction ys with
    | nil => simp
    | cons y ys ih => simp only [List.map_cons, List.sum_cons, ih, effective_neg]; ring
  rw [returns_iff hp hn ok, (order.map (effective n)).sum_eq, List.map_append, List.sum_append,
    neg, add_neg_cancel]

/-! ## Cost of using the reversible turn instead of exact Bayes -/

private theorem shift_deriv (hu : |u| < 1) :
    HasDerivAt (fun x => shift x - 2 * x) (2 * u^2 / (1 - u^2)) u := by
  obtain ⟨a, b⟩ := abs_lt.mp hu
  have hp : 0 < 1 + u := by linarith
  have hm : 0 < 1 - u := by linarith
  have d := hasDerivAt_id' u
  convert (((d.const_add 1).log hp.ne').sub ((d.const_sub 1).log hm.ne')).sub
    (d.const_mul 2) using 1
  rw [show 1 - u^2 = (1 - u) * (1 + u) by ring]
  field_simp
  ring

/-- Compare the excess over 2u with the cube by Cauchy's mean value theorem. -/
theorem shift_excess (pos : 0 < u) (hu : u < 1) :
    ∃ c ∈ Ioo 0 u, shift u - 2 * u = 2 * u^3 / (3 * (1 - c^2)) := by
  have df (x : ℝ) (hx : x ∈ Icc 0 u) := shift_deriv
    (show |x| < 1 by rw [abs_of_nonneg hx.1]; exact hx.2.trans_lt hu)
  have dg (x : ℝ) : HasDerivAt (fun z => z^3) (3 * x^2) x := by
    simpa using (hasDerivAt_id' x).pow 3
  obtain ⟨c, hc, eq⟩ := exists_ratio_hasDerivAt_eq_ratio_slope
    (fun x => shift x - 2 * x) (fun x => 2 * x^2 / (1 - x^2)) pos
    (fun x hx => (df x hx).continuousAt.continuousWithinAt)
    (fun x hx => df x (Ioo_subset_Icc_self hx)) _ _
    (fun x _ => (dg x).continuousAt.continuousWithinAt) (fun x _ => dg x)
  have cp := hc.1
  have den : 0 < 1 - c^2 := by nlinarith [hc.2.trans hu]
  have zero : shift 0 = 0 := by simp [shift]
  simp only [zero, mul_zero, sub_zero, zero_pow (by decide : 3 ≠ 0)] at eq
  rw [← mul_div_assoc, div_eq_iff den.ne'] at eq
  refine ⟨c, hc, ?_⟩
  rw [eq_div_iff (by positivity)]
  apply mul_right_cancel₀ (pow_ne_zero 2 cp.ne')
  linarith only [eq]

theorem shift_bound (hu : |u| ≤ 1 / 2) :
    |shift u - 2 * u| ≤ 8 / 9 * |u|^3 := by
  have aux (v : ℝ) (hv : 0 ≤ v) (small : v ≤ 1 / 2) :
      |shift v - 2 * v| ≤ 8 / 9 * v^3 := by
    rcases hv.eq_or_lt with h | h
    · simp [← h, shift]
    obtain ⟨c, hc, eq⟩ := shift_excess h (by linarith)
    have lower : 3 / 4 ≤ 1 - c^2 := by nlinarith [hc.1, hc.2]
    have den : 0 < 3 * (1 - c^2) := by linarith
    rw [eq, abs_of_pos (by positivity), div_le_iff₀ den]
    linarith only [mul_le_mul_of_nonneg_left lower (pow_nonneg hv 3)]
  rcases le_total 0 u with h | h
  · rw [abs_of_nonneg h] at hu ⊢
    exact aux u h hu
  · rw [abs_of_nonpos h] at hu ⊢
    have fact := aux (-u) (by linarith) hu
    rw [show shift (-u) - 2 * -u = -(shift u - 2 * u) by
          simp only [shift, sub_neg_eq_add, ← sub_eq_add_neg]; ring, abs_neg] at fact
    exact fact

/-- Error in red half log odds over one complete report. -/
theorem effective_error (hn : 0 < n) (small : |ℓ| ≤ 2 * (n : ℝ)) :
    |effective n ℓ - ℓ / 2| ≤ |ℓ|^3 / (72 * (n : ℝ)^2) := by
  have h : |ℓ / (4 * (n : ℝ))| ≤ 1 / 2 := by
    rw [abs_div, abs_of_pos (by positivity : (0 : ℝ) < 4 * n), div_le_iff₀ (by positivity)]
    linarith
  have bound := mul_le_mul_of_nonneg_left (shift_bound h) (Nat.cast_nonneg (α := ℝ) n)
  rw [← abs_of_nonneg (Nat.cast_nonneg (α := ℝ) n), ← abs_mul,
    abs_of_nonneg (Nat.cast_nonneg (α := ℝ) n)] at bound
  rw [mul_sub, show (n : ℝ) * (2 * (ℓ / (4 * n))) = ℓ / 2 by field_simp; ring,
    abs_div, abs_of_pos (by positivity : (0 : ℝ) < 4 * n)] at bound
  refine bound.trans_eq ?_
  field_simp
  ring

/-- The binary KL charge is uniform in the prior. -/
theorem cost_bound (hp : p ∈ Ioo 0 1) (hn : 0 < n) (small : |ℓ| ≤ 2 * (n : ℝ)) :
    ForgettingBit.kl (report n p ℓ) (bayes p ℓ 1) ≤ ℓ^6 / (10368 * (n : ℝ)^4) := by
  have fit : Fits n ℓ := by unfold Fits; linarith [Nat.one_le_cast (α := ℝ) |>.mpr hn]
  obtain ⟨s, rfl⟩ := exists_prob hp
  rw [report_prob s hn fit, bayes_prob]
  refine (PriceCurvature.kl_le_half_sq _ _).trans ?_
  rw [add_sub_add_left_eq_sub, ← sq_abs, abs_sub_comm]
  refine (div_le_div_of_nonneg_right (pow_le_pow_left₀ (abs_nonneg _)
    (effective_error hn small) 2) (by norm_num : (0 : ℝ) ≤ 2)).trans_eq ?_
  rw [div_pow, ← pow_mul, show (3 : ℕ) * 2 = 6 by decide, ← abs_pow,
    abs_of_nonneg (by positivity : (0 : ℝ) ≤ ℓ^6)]
  ring

/-- Retain the true admission total. The slot and null route pays only
the admitted fraction of the one-report charge. -/
theorem route_cost_bound {a b : ℝ} (hp : p ∈ Ioo 0 1)
    (ha : a ∈ Ioc (0 : ℝ) 1) (hb : b ∈ Ioc (0 : ℝ) 1)
    (hn : 0 < n) (small : |log (a / b)| ≤ 2 * (n : ℝ)) :
    let ℓ := log (a / b)
    let z := Chevron.mass (Chevron.vote p) ![a, b]
    Gibbs.kl (Chevron.split z (Chevron.vote (report n p ℓ)))
      (Chevron.route (Chevron.vote p) ![a, b]) ≤
      ↑(z * (ℓ^6 / (10368 * (n : ℝ)^4)) : ℝ) := by
  dsimp only
  obtain ⟨hz, ref⟩ := Chevron.route_eq_bayes hp ha hb
  have fit : Fits n (log (a / b)) := by
    unfold Fits
    linarith [Nat.one_le_cast (α := ℝ) |>.mpr hn]
  have hx := report_interior hp hn fit
  have hq := bayes_interior hp (log (a / b))
  have pos (i : Fin 2) : 0 < Chevron.vote (bayes p (log (a / b)) 1) i := by
    fin_cases i
    · exact hq.1
    · exact sub_pos.mpr hq.2
  rw [ref, Chevron.kl_same_mass (Chevron.vote_mem (Ioo_subset_Icc_self hx))
    (Gibbs.supported_of_pos pos), Chevron.klSum_vote, WithTop.coe_le_coe]
  exact mul_le_mul_of_nonneg_left (cost_bound hp hn small) hz.1.le

/-! ## The limit of a stronger cancellation requirement -/

/-- Rigidity for any rule whose only state is the interior probability.
On all real signals, cancelling every opposite pair and every zero-sum
triple, with the matched tangent and neutral update, forces exact Bayes.
This does not assume that our rational rule accepts unbounded signals. -/
theorem exact_of_pair_and_triple (T : ℝ → ℝ → ℝ)
    (inside : ∀ q ∈ Ioo (0 : ℝ) 1, ∀ a, T q a ∈ Ioo 0 1)
    (neutral : ∀ q ∈ Ioo (0 : ℝ) 1, T q 0 = q)
    (matched : ∀ q ∈ Ioo (0 : ℝ) 1, HasDerivAt (T q) (q * (1 - q)) 0)
    (pair : ∀ q ∈ Ioo (0 : ℝ) 1, ∀ a, T (T q a) (-a) = q)
    (triple : ∀ q ∈ Ioo (0 : ℝ) 1, ∀ a b, T (T (T q a) b) (-(a + b)) = q)
    (hp : p ∈ Ioo 0 1) (ℓ : ℝ) :
    T p ℓ = bayes p ℓ 1 := by
  have add (a b : ℝ) : T (T p a) b = T p (a + b) := by
    have h := pair _ (inside _ (inside _ hp a) b) (-(a + b))
    rw [neg_neg, triple _ hp] at h
    exact h.symm
  have flow (x : ℝ) : HasDerivAt (T p) (T p x * (1 - T p x)) x := by
    have d := matched _ (inside _ hp x)
    rw [hasDerivAt_iff_isLittleO_nhds_zero] at d ⊢
    simpa only [zero_add, add, add_zero] using d
  let residual (x : ℝ) := log (T p x) - log (1 - T p x) - x
  have flat (x : ℝ) : HasDerivAt residual 0 x := by
    have h := inside _ hp x
    have a := h.1
    have b := sub_pos.mpr h.2
    have d := flow x
    convert ((d.log a.ne').sub ((d.const_sub 1).log b.ne')).sub (hasDerivAt_id' x) using 1
    field_simp
    ring
  have h := is_const_of_deriv_eq_zero (fun x => (flat x).differentiableAt)
    (fun x => (flat x).deriv) ℓ 0
  unfold residual at h
  rw [neutral _ hp, sub_zero] at h
  obtain ⟨s, es⟩ := exists_prob hp
  obtain ⟨t, et⟩ := exists_prob (inside _ hp ℓ)
  rw [← et, ← es, PriceCurvature.log_odds, PriceCurvature.log_odds] at h
  rw [← et, ← es, bayes_prob, show t = s + ℓ / 2 by linarith]

end
end Equus.RRule.Reversible

#print axioms Equus.RRule.Reversible.first_order
#print axioms Equus.RRule.Reversible.forecast_angle
#print axioms Equus.RRule.Reversible.midpoint_gain
#print axioms Equus.RRule.Reversible.midpoint_target
#print axioms Equus.RRule.Reversible.report_interior
#print axioms Equus.RRule.Reversible.reverse_report
#print axioms Equus.RRule.Reversible.returns_iff
#print axioms Equus.RRule.Reversible.paired
#print axioms Equus.RRule.Reversible.effective_error
#print axioms Equus.RRule.Reversible.cost_bound
#print axioms Equus.RRule.Reversible.route_cost_bound
#print axioms Equus.RRule.Reversible.exact_of_pair_and_triple
