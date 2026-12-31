import Equus.BayesianConvergence

/-!
# When can the hand finish what it starts?

One observation is split into n equal turns. The target must fit at the
start of each turn. Measuring the error in half log odds gives a bound
on every feasible prefix, without assuming later targets exist.
-/

namespace Equus.RRule
noncomputable section

open Real Set Filter
open scoped Topology
open GeometricAllowance (forecast)

variable {θ x ℓ : ℝ} {n k : ℕ}

/-- Half the log odds of blue against red, on the open quadrant. -/
def halfLogOdds (x : ℝ) : ℝ := log (tan x)

private theorem sin_pos' (hx : x ∈ Ioo 0 (π / 2)) : 0 < sin x :=
  sin_pos_of_pos_of_lt_pi hx.1 (by linarith [hx.2, pi_pos])

private theorem cos_pos' (hx : x ∈ Ioo 0 (π / 2)) : 0 < cos x :=
  cos_pos_of_mem_Ioo ⟨by linarith [hx.1, pi_pos], hx.2⟩

theorem bayesAngle_interior (hθ : θ ∈ Ioo 0 (π / 2)) (ℓ t : ℝ) :
    bayesAngle θ ℓ t ∈ Ioo 0 (π / 2) :=
  ⟨arctan_pos.mpr (mul_pos (tan_pos_of_pos_of_lt_pi_div_two hθ.1 hθ.2) (exp_pos _)),
    arctan_lt_pi_div_two _⟩

theorem halfLogOdds_bayes (hθ : θ ∈ Ioo 0 (π / 2)) (ℓ : ℝ) :
    halfLogOdds (bayesAngle θ ℓ 1) = halfLogOdds θ + -ℓ / 2 := by
  rw [halfLogOdds, bayesAngle, tan_arctan,
    log_mul (tan_pos_of_pos_of_lt_pi_div_two hθ.1 hθ.2).ne' (exp_pos _).ne',
    log_exp, one_mul, halfLogOdds]

theorem evidenceRange_angle (hx : x ∈ Ioo 0 (π / 2)) :
    ℓ ∈ evidenceRange (forecast x) ↔ -sin x ≤ -ℓ / 2 ∧ -ℓ / 2 ≤ cos x := by
  obtain ⟨hc, hs⟩ := coordinates (Ioo_subset_Icc_self hx)
  rw [evidenceRange, mem_Icc, hc, hs]
  constructor <;> rintro ⟨a, b⟩ <;> constructor <;> linarith

theorem half_evidence_le_one (hx : x ∈ Ioo 0 (π / 2))
    (h : ℓ ∈ evidenceRange (forecast x)) : |ℓ| / 2 ≤ 1 := by
  obtain ⟨a, b⟩ := (evidenceRange_angle hx).mp h
  rw [div_le_iff₀ (by norm_num : (0 : ℝ) < 2), abs_le]
  constructor <;> linarith [sin_le_one x, cos_le_one x]

/-- The gain in angular coordinates. -/
private def g (x : ℝ) : ℝ := sin x * cos x

private theorem g_pos (hx : x ∈ Ioo 0 (π / 2)) : 0 < g x :=
  mul_pos (sin_pos' hx) (cos_pos' hx)

private theorem g_lipschitz (x z : ℝ) : |g x - g z| ≤ |x - z| := by
  have h := abs_sin_sub_sin_le (2 * x) (2 * z)
  rw [← mul_sub, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 2),
    sin_two_mul, sin_two_mul] at h
  unfold g
  rw [abs_le] at h ⊢
  constructor <;> linarith [h.1, h.2]

private theorem logOdds_deriv (hx : x ∈ Ioo 0 (π / 2)) :
    HasDerivAt halfLogOdds (1 / g x) x := by
  have hc := cos_pos' hx
  have hs := sin_pos' hx
  convert (hasDerivAt_tan hc.ne').log (tan_pos_of_pos_of_lt_pi_div_two hx.1 hx.2).ne' using 1
  rw [tan_eq_sin_div_cos, g]
  field_simp

private theorem segment {t : ℝ} (hx : x ∈ Ioo 0 (π / 2)) (ht : 0 ≤ t) (ht' : t ≤ 1) :
    x + t * g x ∈ Ioo 0 (π / 2) := by
  have hg := g_pos hx
  have h := sin_lt (show 0 < π - 2 * x by linarith [hx.2])
  rw [sin_pi_sub, sin_two_mul] at h
  have : g x < π / 2 - x := by unfold g; linarith
  exact ⟨add_pos_of_pos_of_nonneg hx.1 (mul_nonneg ht hg.le),
    by linarith [mul_le_of_le_one_left hg.le ht']⟩

/-- The admissible target limits how small the gain can become during
a turn towards blue. This relative estimate stays useful near certainty. -/
private theorem gain_floor {t N : ℝ} (hx : x ∈ Ioo 0 (π / 2)) (hN : 1 ≤ N)
    (ht : 0 ≤ t) (hfit : t * N ≤ cos x) :
    g x * (2 * N - 1) ≤ g (x + t * g x) * (2 * N) := by
  have ht' : t ≤ 1 :=
    (le_mul_of_one_le_right ht hN).trans (hfit.trans (cos_le_one x))
  have hz := segment hx ht ht'
  have hg := g_pos hx
  have hs := sin_pos' hx
  have hd := abs_cos_sub_cos_le x (x + t * g x)
  rw [show x - (x + t * g x) = -(t * g x) by ring, abs_neg,
    abs_of_nonneg (mul_nonneg ht hg.le)] at hd
  have hsin := sin_le_sin_of_le_of_le_pi_div_two (by linarith [hx.1, pi_pos] : -(π/2) ≤ x)
    hz.2.le (le_add_of_nonneg_right (mul_nonneg ht hg.le))
  have hdrop : g x - g (x + t * g x) ≤ sin x * (t * g x) := by
    have a := mul_le_mul_of_nonneg_left (le_trans (le_abs_self _) hd) hs.le
    have b := mul_le_mul_of_nonneg_right hsin (cos_pos' hz).le
    unfold g at *
    linarith
  have cut : 2 * (t * N) * sin x ≤ 1 := by
    have a := sin_le_one (2 * x)
    rw [sin_two_mul] at a
    nlinarith [mul_le_mul_of_nonneg_right hfit hs.le]
  linarith only [mul_le_mul_of_nonneg_right hdrop (show 0 ≤ N by linarith),
    mul_le_mul_of_nonneg_right cut hg.le]

private theorem slope_bound {t N : ℝ} (hx : x ∈ Ioo 0 (π / 2)) (hN : 1 ≤ N)
    (ht : 0 ≤ t) (hfit : t * N ≤ cos x) :
    |g x / g (x + t * g x) - 1| ≤ t * (2 * N) / (2 * N - 1) := by
  have ht' : t ≤ 1 :=
    (le_mul_of_one_le_right ht hN).trans (hfit.trans (cos_le_one x))
  have hz := g_pos (segment hx ht ht')
  have h := g_lipschitz x (x + t * g x)
  rw [show x - (x + t * g x) = -(t * g x) by ring, abs_neg,
    abs_of_nonneg (mul_nonneg ht (g_pos hx).le)] at h
  have hp : 0 < 2 * N - 1 := by linarith
  rw [div_sub_one hz.ne', abs_div, abs_of_pos hz, div_le_div_iff₀ hz hp]
  refine (mul_le_mul_of_nonneg_right h hp.le).trans ?_
  linarith only [mul_le_mul_of_nonneg_left (gain_floor hx hN ht hfit) ht]

/-- Compare the error with t² by Cauchy's mean value theorem.
The common factor t in the two derivatives supplies the factor 1/2. -/
private theorem positive_step {w N : ℝ} (hx : x ∈ Ioo 0 (π / 2)) (hN : 1 ≤ N)
    (hw : 0 ≤ w) (hfit : w ≤ cos x) :
    |halfLogOdds (x + w / N * g x) - halfLogOdds x - w / N| ≤
      w ^ 2 / (N * (2 * N - 1)) := by
  rcases hw.eq_or_lt with h | hw
  · simp [← h]
  have hn : 0 < N := by linarith
  have hp : 0 < 2 * N - 1 := by linarith
  let d := w / N
  let f (t : ℝ) := halfLogOdds (x + t * g x) - t
  let v (t : ℝ) := g x / g (x + t * g x) - 1
  have df (t : ℝ) (ht : t ∈ Icc 0 d) : HasDerivAt f (v t) t := by
    have ht' := ht.2.trans ((div_le_one hn).mpr ((hfit.trans (cos_le_one x)).trans hN))
    have dz := ((hasDerivAt_id' t).mul_const (g x)).const_add x
    convert ((logOdds_deriv (segment hx ht.1 ht')).comp t dz).sub (hasDerivAt_id' t) using 1
    unfold v
    ring
  have dg (t : ℝ) : HasDerivAt (fun s => s ^ 2) (2 * t) t := by
    simpa using (hasDerivAt_id' t).pow 2
  obtain ⟨c, hc, eq⟩ := exists_ratio_hasDerivAt_eq_ratio_slope f v (show 0 < d from div_pos hw hn)
    (fun t ht => (df t ht).continuousAt.continuousWithinAt) (fun t ht => df t (Ioo_subset_Icc_self ht))
    _ _ (fun t _ => (dg t).continuousAt.continuousWithinAt) (fun t _ => dg t)
  have hvc : |v c| ≤ c * (2 * N) / (2 * N - 1) :=
    slope_bound hx hN hc.1.le (((le_div_iff₀ hn).mp hc.2.le).trans hfit)
  have he : halfLogOdds (x + d * g x) - halfLogOdds x - d = d ^ 2 * v c / (2 * c) := by
    rw [eq_div_iff (by linarith [hc.1] : 2 * c ≠ 0)]
    simp only [f, zero_mul, add_zero, sub_zero, zero_pow (by decide : 2 ≠ 0)] at eq
    linarith only [eq]
  rw [he, abs_div, abs_mul, abs_of_nonneg (sq_nonneg _),
    abs_of_pos (by linarith [hc.1] : 0 < 2 * c)]
  refine (div_le_div_of_nonneg_right (mul_le_mul_of_nonneg_left hvc (sq_nonneg d))
    (by linarith [hc.1] : 0 ≤ 2 * c)).trans_eq ?_
  have hc' := hc.1
  unfold d
  field_simp

private theorem reflect_odds (x : ℝ) : halfLogOdds (π / 2 - x) = -halfLogOdds x := by
  rw [halfLogOdds, halfLogOdds, tan_eq_sin_div_cos, tan_eq_sin_div_cos,
    sin_pi_div_two_sub, cos_pi_div_two_sub, ← inv_div, log_inv]

private theorem step_error {N : ℝ} (hx : x ∈ Ioo 0 (π / 2)) (hN : 1 ≤ N)
    (hfit : ℓ ∈ evidenceRange (forecast x)) :
    |halfLogOdds (x + 1 / N * velocity ℓ x) - halfLogOdds x - -ℓ / 2 / N| ≤
      (|ℓ| / 2) ^ 2 / (N * (2 * N - 1)) := by
  obtain ⟨a, b⟩ := (evidenceRange_angle hx).mp hfit
  rcases le_total ℓ 0 with hl | hl
  · rw [abs_of_nonpos hl, show 1 / N * velocity ℓ x = -ℓ / 2 / N * g x by
      rw [velocity, sin_two_mul, g]; ring]
    exact positive_step hx hN (by linarith) b
  · have hr : π / 2 - x ∈ Ioo 0 (π / 2) :=
      ⟨sub_pos.mpr hx.2, sub_lt_self _ hx.1⟩
    have fit : ℓ / 2 ≤ cos (π / 2 - x) := by rw [cos_pi_div_two_sub]; linarith
    have h := positive_step hr hN (by linarith) fit
    rw [show π / 2 - x + ℓ / 2 / N * g (π / 2 - x) = π / 2 - (x + 1 / N * velocity ℓ x) by
      rw [velocity, sin_two_mul, g, sin_pi_div_two_sub, cos_pi_div_two_sub]; ring,
      reflect_odds, reflect_odds] at h
    rw [abs_of_nonneg hl, ← abs_neg (_ - _ - _)]
    convert h using 2
    ring

/-- Error after k turns. We require feasibility only for those k turns,
so the estimate can be used inductively to certify the next one. -/
theorem halfLogOdds_prefix (hθ : θ ∈ Ioo 0 (π / 2)) (hn : 0 < n)
    (fit : ∀ j < k, ℓ ∈ evidenceRange (forecast (turns θ ℓ n j))) :
    |halfLogOdds (turns θ ℓ n k) - halfLogOdds θ - k * (-ℓ / 2 / n)| ≤
      k * ((|ℓ| / 2) ^ 2 / (n * (2 * (n : ℝ) - 1))) := by
  induction k with
  | zero => simp [turns]
  | succ k ih =>
    have localFit := fit k (Nat.lt_succ_self k)
    have h := step_error (turns_interior hθ hn ℓ k) (Nat.one_le_cast.mpr hn) localFit
    have prev := ih (fun j hj => fit j (Nat.lt_succ_of_lt hj))
    rw [turns_succ hθ hn localFit, Nat.cast_succ]
    refine le_trans ?_ ((add_le_add prev h).trans_eq (by ring))
    exact (le_of_eq (congrArg abs (by ring))).trans (abs_add_le _ _)

/-- For k ≤ n the accumulated error costs at most one nominal increment.
In particular even the penultimate hand cannot have passed the posterior. -/
private theorem prefix_slack (hθ : θ ∈ Ioo 0 (π / 2)) (hn : 0 < n) (hk : k ≤ n)
    (hw : |ℓ| / 2 ≤ 1) (fit : ∀ j < k, ℓ ∈ evidenceRange (forecast (turns θ ℓ n j))) :
    |halfLogOdds (turns θ ℓ n k) - halfLogOdds θ - k * (-ℓ / 2 / n)| ≤
      |ℓ| / 2 / n := by
  have hN : (1 : ℝ) ≤ n := Nat.one_le_cast.mpr hn
  have hp : 0 < 2 * (n : ℝ) - 1 := by linarith
  have hn' : 0 < (n : ℝ) := by positivity
  refine (halfLogOdds_prefix hθ hn fit).trans ?_
  refine (mul_le_mul_of_nonneg_right (Nat.cast_le (α := ℝ) |>.mpr hk)
    (show 0 ≤ (|ℓ| / 2) ^ 2 / (n * (2 * (n : ℝ) - 1)) by positivity)).trans ?_
  rw [mul_comm (n : ℝ) (2 * (n : ℝ) - 1), ← div_div, mul_div_cancel₀ _ hn'.ne']
  exact (div_le_div_of_nonneg_right (pow_le_of_le_one (by positivity) hw (by decide : (2 : ℕ) ≠ 0))
    hp.le).trans (div_le_div_of_nonneg_left (by positivity) hn' (by linarith))

private theorem odds_order {z : ℝ} (hx : x ∈ Ioo 0 (π / 2)) (hz : z ∈ Ioo 0 (π / 2))
    (h : halfLogOdds x ≤ halfLogOdds z) : x ≤ z := by
  have ht := (log_le_log_iff (tan_pos_of_pos_of_lt_pi_div_two hx.1 hx.2)
    (tan_pos_of_pos_of_lt_pi_div_two hz.1 hz.2)).mp h
  exact le_of_not_gt fun e => (tan_lt_tan_of_nonneg_of_lt_pi_div_two hz.1.le hx.2 e).not_ge ht

/-- The exact posterior is an inclusive test. Before every turn the
hand has at least as much room in the required direction. -/
theorem targetsFit_of_posterior (hθ : θ ∈ Ioo 0 (π / 2)) (hn : 0 < n)
    (hp : ℓ ∈ evidenceRange (bayes (forecast θ) ℓ 1)) : TargetsFit θ ℓ n := by
  rw [← forecast_bayesAngle hθ] at hp
  have hq := bayesAngle_interior hθ ℓ 1
  obtain ⟨a, b⟩ := (evidenceRange_angle hq).mp hp
  have hw := half_evidence_le_one hq hp
  intro k hk
  induction k using Nat.strong_induction_on with
  | h k ih =>
    have h := abs_le.mp (prefix_slack hθ hn hk.le hw (fun j hj => ih j hj (hj.trans hk)))
    have hx := turns_interior hθ hn ℓ k
    have hk' : (k : ℝ) + 1 ≤ n := by exact_mod_cast hk
    have hn' : 0 < (n : ℝ) := by positivity
    have room := mul_le_mul_of_nonneg_right hk' (by positivity : 0 ≤ |ℓ| / 2 / (n : ℝ))
    rw [mul_div_cancel₀ _ hn'.ne'] at room
    apply (evidenceRange_angle hx).mpr
    rcases le_total ℓ 0 with hl | hl
    · rw [abs_of_nonpos hl] at room h
      have hle : turns θ ℓ n k ≤ bayesAngle θ ℓ 1 := by
        apply odds_order hx hq
        rw [halfLogOdds_bayes hθ]
        linarith only [room, h.2]
      exact ⟨by linarith [sin_pos' hx],
        b.trans (cos_le_cos_of_nonneg_of_le_pi hx.1.le (by linarith [hq.2, pi_pos]) hle)⟩
    · rw [abs_of_nonneg hl] at room h
      have hle : bayesAngle θ ℓ 1 ≤ turns θ ℓ n k := by
        apply odds_order hq hx
        rw [halfLogOdds_bayes hθ]
        rw [neg_div, neg_div] at h
        linarith only [room, h.1]
      have hs := sin_le_sin_of_le_of_le_pi_div_two (by linarith [hq.1, pi_pos]) hx.2.le hle
      exact ⟨by linarith, by linarith [cos_pos' hx]⟩

private theorem last_error (hθ : θ ∈ Ioo 0 (π / 2)) (hn : 0 < n) (fit : TargetsFit θ ℓ n) :
    |halfLogOdds (turns θ ℓ n (n - 1)) - halfLogOdds (bayesAngle θ ℓ 1)| ≤ 2 / n := by
  have hw := half_evidence_le_one (turns_interior hθ hn ℓ 0) (fit 0 hn)
  have h := prefix_slack hθ hn (Nat.sub_le n 1) hw (fun j hj => fit j (by omega))
  have hn' : 0 < (n : ℝ) := by positivity
  rw [halfLogOdds_bayes hθ]
  refine (abs_sub_le _ (halfLogOdds θ + ((n - 1 : ℕ) : ℝ) * (-ℓ / 2 / n)) _).trans ?_
  rw [← sub_sub, add_sub_add_left_eq_sub, Nat.cast_sub hn, Nat.cast_one]
  rw [Nat.cast_sub hn, Nat.cast_one] at h
  rw [show ((n : ℝ) - 1) * (-ℓ / 2 / n) - -ℓ / 2 = ℓ / 2 / n by field_simp; ring,
    abs_div, abs_div, abs_of_pos hn', abs_of_pos (by norm_num : (0 : ℝ) < 2)]
  refine (add_le_add h (le_refl _)).trans ?_
  rw [← add_div]
  exact div_le_div_of_nonneg_right (by linarith) hn'.le

private theorem recover_angle (hx : x ∈ Ioo 0 (π / 2)) :
    arctan (exp (halfLogOdds x)) = x := by
  rw [halfLogOdds, exp_log (tan_pos_of_pos_of_lt_pi_div_two hx.1 hx.2),
    arctan_tan (by linarith [hx.1, pi_pos]) hx.2]

/-- Necessity requires only arbitrarily large feasible counts. The
last target is evaluated at turn n-1, whose angle tends to the posterior. -/
theorem posterior_of_unbounded_targetsFit (hθ : θ ∈ Ioo 0 (π / 2))
    (fit : ∀ N : ℕ, ∃ n ≥ N, TargetsFit θ ℓ n) :
    ℓ ∈ evidenceRange (bayes (forecast θ) ℓ 1) := by
  choose m hm ok using fun i : ℕ => fit (i + 1)
  have pos (i : ℕ) : 0 < m i := by have := hm i; omega
  let x (i : ℕ) := turns θ ℓ (m i) (m i - 1)
  have hx (i : ℕ) := turns_interior hθ (pos i) ℓ (m i - 1)
  have hq := bayesAngle_interior hθ ℓ 1
  have hm' := tendsto_atTop_mono hm (tendsto_add_atTop_nat 1)
  have lim : Tendsto (fun i => halfLogOdds (x i)) atTop (𝓝 (halfLogOdds (bayesAngle θ ℓ 1))) := by
    rw [tendsto_iff_dist_tendsto_zero]
    simp only [Real.dist_eq]
    exact squeeze_zero (fun _ => abs_nonneg _) (fun i => last_error hθ (pos i) (ok i))
      (tendsto_const_nhds.div_atTop (tendsto_natCast_atTop_atTop.comp hm'))
  have lim' : Tendsto x atTop (𝓝 (bayesAngle θ ℓ 1)) := by
    have h := (continuous_arctan.comp continuous_exp).continuousAt.tendsto.comp lim
    simp only [Function.comp_def, recover_angle hq] at h
    exact h.congr' (Eventually.of_forall fun i => recover_angle (hx i))
  have last (i : ℕ) : -sin (x i) ≤ -ℓ / 2 ∧ -ℓ / 2 ≤ cos (x i) :=
    (evidenceRange_angle (hx i)).mp (ok i _ (Nat.sub_lt (pos i) Nat.one_pos))
  rw [← forecast_bayesAngle hθ, evidenceRange_angle hq]
  have hs := continuous_sin.continuousAt.tendsto.comp lim'
  have hc := continuous_cos.continuousAt.tendsto.comp lim'
  exact ⟨le_of_tendsto_of_tendsto' hs.neg tendsto_const_nhds (fun i => (last i).1),
    le_of_tendsto_of_tendsto' tendsto_const_nhds hc (fun i => (last i).2)⟩

theorem unbounded_targetsFit_iff (hθ : θ ∈ Ioo 0 (π / 2)) :
    (∀ N : ℕ, ∃ n ≥ N, TargetsFit θ ℓ n) ↔ ℓ ∈ evidenceRange (bayes (forecast θ) ℓ 1) :=
  ⟨posterior_of_unbounded_targetsFit hθ, fun hp N =>
    ⟨N+1, Nat.le_succ _, targetsFit_of_posterior hθ (Nat.succ_pos _) hp⟩⟩

/-- One test on the exact posterior certifies every positive turn count. -/
theorem all_targetsFit_iff (hθ : θ ∈ Ioo 0 (π / 2)) :
    (∀ n : ℕ, 0 < n → TargetsFit θ ℓ n) ↔ ℓ ∈ evidenceRange (bayes (forecast θ) ℓ 1) :=
  ⟨fun h => posterior_of_unbounded_targetsFit hθ fun N => ⟨N+1, Nat.le_succ _, h _ (Nat.succ_pos _)⟩,
    fun hp _ hn => targetsFit_of_posterior hθ hn hp⟩

end
end Equus.RRule

#print axioms Equus.RRule.halfLogOdds_prefix
#print axioms Equus.RRule.all_targetsFit_iff
#print axioms Equus.RRule.unbounded_targetsFit_iff
