import Equus.PosteriorFeasibility

/-!
# Confidence after cancelling evidence

An observation supplies its full log likelihood ratio to each matched target.
Only the step size is divided by the number of turns. We use half log odds
of the other colour against the chosen one. On the chosen half of the
dial this function lies strictly below its tangent for any nonzero move.
-/

namespace Equus.RRule.Drift
noncomputable section

open Real Set
open GeometricAllowance (forecast)

variable {x y θ ℓ d : ℝ} {n : ℕ}

private theorem sin_pos (hx : x ∈ Ioo 0 (π / 2)) : 0 < sin (2 * x) :=
  sin_pos_of_pos_of_lt_pi (by linarith [hx.1]) (by linarith [hx.2])

private theorem odds_deriv (hx : x ∈ Ioo 0 (π / 2)) :
    HasDerivAt halfLogOdds (2 / sin (2 * x)) x := by
  have hc : 0 < cos x := cos_pos_of_mem_Ioo ⟨by linarith [hx.1, pi_pos], hx.2⟩
  have hs := sin_pos_of_pos_of_lt_pi hx.1 (by linarith [hx.2, pi_pos])
  convert (hasDerivAt_tan hc.ne').log (tan_pos_of_pos_of_lt_pi_div_two hx.1 hx.2).ne' using 1
  rw [tan_eq_sin_div_cos, sin_two_mul]
  field_simp

private theorem secant (hx : x ∈ Ioo 0 (π / 2)) (hy : y ∈ Ioo 0 (π / 2)) (h : x < y) :
    ∃ c ∈ Ioo x y, 2 / sin (2 * c) * (y - x) = halfLogOdds y - halfLogOdds x := by
  have mem (z : ℝ) (hz : z ∈ Icc x y) : z ∈ Ioo 0 (π / 2) :=
    ⟨hx.1.trans_le hz.1, hz.2.trans_lt hy.2⟩
  obtain ⟨c, hc, eq⟩ := exists_hasDerivAt_eq_slope halfLogOdds (fun z => 2 / sin (2*z)) h
    (fun z hz => (odds_deriv (mem z hz)).continuousAt.continuousWithinAt)
    (fun z hz => odds_deriv (mem z (Ioo_subset_Icc_self hz)))
  exact ⟨c, hc, (eq_div_iff (sub_pos.mpr h).ne').mp eq⟩

private theorem slope_falls (hx : x ∈ Ioo 0 (π / 2)) (hy : y ≤ π / 4) (h : x < y) :
    2 / sin (2 * y) < 2 / sin (2 * x) :=
  div_lt_div_of_pos_left (by norm_num) (sin_pos hx)
    (sin_lt_sin_of_lt_of_le_pi_div_two (by linarith [hx.1, pi_pos])
      (by linarith) (by linarith))

/-- Strict concavity of blue half log odds on the red half of the dial.
Either endpoint can be exactly at half. -/
theorem below_tangent (hx : x ∈ Ioo 0 (π / 2)) (hy : y ∈ Ioo 0 (π / 2))
    (sx : x ≤ π / 4) (sy : y ≤ π / 4) (ne : x ≠ y) :
    halfLogOdds y < halfLogOdds x + 2 / sin (2 * x) * (y - x) := by
  rcases ne.lt_or_gt with h | h
  · obtain ⟨c, hc, eq⟩ := secant hx hy h
    have lt := mul_lt_mul_of_pos_right (slope_falls hx (hc.2.le.trans sy) hc.1) (sub_pos.mpr h)
    linarith only [lt, eq]
  · obtain ⟨c, hc, eq⟩ := secant hy hx h
    have hc' : c ∈ Ioo 0 (π / 2) := ⟨hy.1.trans hc.1, hc.2.trans hx.2⟩
    have lt := mul_lt_mul_of_pos_right (slope_falls hc' sx hc.2) (sub_pos.mpr h)
    linarith only [lt, eq]

private theorem middle : π / 4 ∈ Ioo (0 : ℝ) (π / 2) :=
  ⟨by positivity, by linarith [pi_pos]⟩

private theorem middle_odds : halfLogOdds (π / 4) = 0 := by
  rw [halfLogOdds, tan_pi_div_four, log_one]

/-- If the tangent prediction still favours red, the angle cannot cross half. -/
private theorem stays (hx : x ∈ Ioo 0 (π / 2)) (sx : x ≤ π / 4)
    (pred : halfLogOdds x + d ≤ 0) : x + d * sin (2 * x) / 2 ≤ π / 4 := by
  have h : 0 ≤ halfLogOdds x + 2 / sin (2 * x) * (π / 4 - x) := by
    rcases sx.eq_or_lt with e | h
    · simp [e, middle_odds]
    · simpa only [middle_odds] using (below_tangent hx middle sx le_rfl h.ne).le
  have a := mul_le_mul_of_nonneg_right
    (show d ≤ 2 / sin (2 * x) * (π / 4 - x) by linarith) (sin_pos hx).le
  rw [mul_right_comm, div_mul_cancel₀ _ (sin_pos hx).ne'] at a
  linarith

private theorem step (hx : x ∈ Ioo 0 (π / 2)) (hy : y ∈ Ioo 0 (π / 2))
    (sx : x ≤ π / 4) (sy : y ≤ π / 4) (move : y = x + d * sin (2 * x) / 2) :
    halfLogOdds y ≤ halfLogOdds x + d ∧ (d ≠ 0 → halfLogOdds y < halfLogOdds x + d) := by
  by_cases hd : d = 0
  · simp [move, hd]
  have ne : x ≠ y := by
    have nz := div_ne_zero (mul_ne_zero hd (sin_pos hx).ne') (by norm_num : (2 : ℝ) ≠ 0)
    intro h
    apply nz
    linarith only [h, move]
  have h := below_tangent hx hy sx sy ne
  have eq : 2 / sin (2 * x) * (y - x) = d := by
    rw [move, add_sub_cancel_left]
    have := sin_pos hx
    field_simp
  rw [eq] at h
  exact ⟨h.le, fun _ => h⟩

/-- All turns in a report have the same sign. We need only the two report
boundaries on the chosen side, or the one-step Bayesian prediction there. -/
private theorem report {z : ℕ → ℝ} (hn : 0 < n)
    (inside : ∀ k, z k ∈ Ioo 0 (π / 2))
    (move : ∀ k < n, z (k + 1) = z k + d * sin (2 * z k) / 2)
    (start : z 0 ≤ π / 4)
    (finish : z n ≤ π / 4 ∨ halfLogOdds (z 0) + n * d ≤ 0) :
    z n ≤ π / 4 ∧ halfLogOdds (z n) ≤ halfLogOdds (z 0) + n * d ∧
      (d ≠ 0 → halfLogOdds (z n) < halfLogOdds (z 0) + n * d) := by
  have later (hd : 0 ≤ d) (k : ℕ) (hk : k ≤ n) : z k ≤ z n := by
    have inc (j : ℕ) (hj : j < n) : z j ≤ z (j+1) := by
      rw [move j hj]
      have := sin_pos (inside j)
      exact le_add_of_nonneg_right (by positivity)
    exact monotoneOn_of_le_succ (s := Iic n) Set.ordConnected_Iic (fun j _ _ hj => inc j hj)
      (show k ∈ Iic n from hk) (mem_Iic.mpr (Nat.le_refl n)) hk
  have prefix_bound (k : ℕ) (hk : k ≤ n) :
      z k ≤ π / 4 ∧ halfLogOdds (z k) ≤ halfLogOdds (z 0) + k * d ∧
      (0 < k → d ≠ 0 → halfLogOdds (z k) < halfLogOdds (z 0) + k * d) := by
    induction k with
    | zero => simp [start]
    | succ k ih =>
      obtain ⟨sx, old, _⟩ := ih (Nat.le_of_succ_le hk)
      have sy : z (k + 1) ≤ π / 4 := by
        rcases le_total d 0 with hd | hd
        · rw [move k hk]
          have h := mul_nonpos_of_nonpos_of_nonneg hd (sin_pos (inside k)).le
          linarith
        rcases finish with last | pred
        · exact (later hd _ hk).trans last
        rw [move k hk]
        apply stays (inside k) sx
        have le := mul_le_mul_of_nonneg_right (show (k : ℝ) + 1 ≤ n by exact_mod_cast hk) hd
        linarith only [pred, le, old]
      obtain ⟨le, lt⟩ := step (inside k) (inside (k + 1)) sx sy (move k hk)
      rw [Nat.cast_succ]
      exact ⟨sy, by linarith only [le, old], fun _ ne => by linarith only [lt ne, old]⟩
  obtain ⟨a, b, c⟩ := prefix_bound n le_rfl
  exact ⟨a, b, c hn⟩

/-- Choose the colour whose confidence is being measured. -/
def confidence (red : Bool) (p : ℝ) : ℝ := if red then p else 1 - p

private def view (red : Bool) (x : ℝ) : ℝ := if red then x else π / 2 - x
private def signal (red : Bool) (ℓ : ℝ) : ℝ := if red then ℓ else -ℓ

private theorem view_mem (red : Bool) (hx : x ∈ Ioo 0 (π / 2)) :
    view red x ∈ Ioo 0 (π / 2) := by
  cases red
  · change π / 2 - x ∈ Ioo 0 (π / 2)
    exact ⟨by linarith [hx.2], by linarith [hx.1]⟩
  · exact hx

private theorem view_forecast (red : Bool) (x : ℝ) :
    forecast (view red x) = confidence red (forecast x) := by
  cases red
  · change cos (π / 2 - x) ^ 2 = 1 - forecast x
    rw [cos_pi_div_two_sub, blue]
  · rfl

private theorem odds_mono : StrictMonoOn halfLogOdds (Ioo 0 (π / 2)) :=
  fun _ hx _ hy h => log_lt_log (tan_pos_of_pos_of_lt_pi_div_two hx.1 hx.2)
    (tan_lt_tan_of_nonneg_of_lt_pi_div_two hx.1.le hy.2 h)

private theorem forecast_anti : StrictAntiOn forecast (Ioo 0 (π / 2)) := by
  intro x hx y hy lt
  have h := cos_lt_cos_of_nonneg_of_le_pi_div_two hx.1.le hy.2.le lt
  have pos : 0 < cos y := cos_pos_of_mem_Ioo ⟨by linarith [hy.1, pi_pos], hy.2⟩
  exact pow_lt_pow_left₀ h pos.le (by decide : (2 : ℕ) ≠ 0)

private theorem side (red : Bool) (hx : x ∈ Ioo 0 (π / 2)) :
    1 / 2 ≤ confidence red (forecast x) ↔ view red x ≤ π / 4 := by
  have eq : forecast (π / 4) = 1 / 2 := by
    rw [forecast, cos_pi_div_four, div_pow, sq_sqrt (by norm_num)]
    norm_num
  rw [← view_forecast, ← eq]
  exact forecast_anti.le_iff_ge middle (view_mem red hx)

private theorem odds_bayes (red : Bool) (hx : x ∈ Ioo 0 (π / 2)) (ℓ : ℝ) :
    halfLogOdds (view red (bayesAngle x ℓ 1)) =
      halfLogOdds (view red x) - signal red ℓ / 2 := by
  have reflect (t : ℝ) : halfLogOdds (π / 2 - t) = -halfLogOdds t := by
    rw [halfLogOdds, halfLogOdds, tan_eq_sin_div_cos, tan_eq_sin_div_cos,
      sin_pi_div_two_sub, cos_pi_div_two_sub, ← inv_div, log_inv]
  cases red <;> simp [view, signal, reflect, halfLogOdds_bayes hx] <;> ring

private theorem viewed_turns (red : Bool) (hθ : θ ∈ Ioo 0 (π / 2))
    (hn : 0 < n) (fit : TargetsFit θ ℓ n) (k : ℕ) (hk : k < n) :
    view red (turns θ ℓ n (k + 1)) =
      view red (turns θ ℓ n k) + (-signal red ℓ / 2 / n) *
        sin (2 * view red (turns θ ℓ n k)) / 2 := by
  rw [turns_succ hθ hn (fit k hk), velocity]
  cases red <;> simp only [view, signal, Bool.false_eq_true, ↓reduceIte]
  · rw [show 2 * (π / 2 - turns θ ℓ n k) = π - 2 * turns θ ℓ n k by ring, sin_pi_sub]
    ring
  · ring

/-- Pass the ending angle of each report to the next report. -/
def replay (θ : ℝ) (n : ℕ) (es : List ℝ) : ℝ :=
  es.foldl (fun x ℓ => turns x ℓ n n) θ

theorem replay_snoc (θ : ℝ) (n : ℕ) (es : List ℝ) (ℓ : ℝ) :
    replay θ n (es ++ [ℓ]) = turns (replay θ n es) ℓ n n := by
  simp [replay]

theorem replay_interior (hθ : θ ∈ Ioo 0 (π / 2)) (hn : 0 < n) (es : List ℝ) :
    replay θ n es ∈ Ioo 0 (π / 2) := by
  induction es using List.reverseRecOn with
  | nil => exact hθ
  | append_singleton es ℓ ih =>
    rw [replay_snoc]
    exact turns_interior ih hn _ _

/-- Successive exact forecasts use precisely the sum of the log likelihood
ratios, so the reference for each prefix is the sequential Bayesian replay. -/
theorem bayes_replay (hθ : θ ∈ Ioo 0 (π / 2)) (es : List ℝ) :
    es.foldl (fun p ℓ => bayes p ℓ 1) (forecast θ) = bayes (forecast θ) es.sum 1 := by
  induction es using List.reverseRecOn with
  | nil => simp [bayes]
  | append_singleton a ℓ ih =>
    rw [List.foldl_append, ih, List.foldl_cons, List.foldl_nil,
      List.sum_append, List.sum_singleton, ← forecast_bayesAngle hθ,
      ← forecast_bayesAngle (bayesAngle_interior hθ _ _), ← forecast_bayesAngle hθ]
    apply congrArg forecast
    apply odds_mono.injOn (bayesAngle_interior (bayesAngle_interior hθ _ _) _ _)
      (bayesAngle_interior hθ _ _)
    rw [halfLogOdds_bayes (bayesAngle_interior hθ _ _), halfLogOdds_bayes hθ,
      halfLogOdds_bayes hθ]
    ring

/-- Check every target from the R-rule's own incoming hand. -/
def Fits (θ : ℝ) (n : ℕ) (es : List ℝ) : Prop :=
  ∀ a ℓ, a ++ [ℓ] <+: es → TargetsFit (replay θ n a) ℓ n

/-- Compare with the exact cumulative log likelihood. At each boundary it
suffices that one of the two forecasts still favours the chosen colour. -/
private theorem accumulated (red : Bool) (hθ : θ ∈ Ioo 0 (π / 2)) (hn : 0 < n)
    {es : List ℝ} (fit : Fits θ n es)
    (oneSide : ∀ a, a <+: es →
      1 / 2 ≤ confidence red (forecast (replay θ n a)) ∨
      1 / 2 ≤ confidence red (bayes (forecast θ) a.sum 1)) :
    let final := view red (replay θ n es)
    let ref := halfLogOdds (view red θ) - signal red es.sum / 2
    final ≤ π / 4 ∧ halfLogOdds final ≤ ref ∧
      ((∃ ℓ ∈ es, ℓ ≠ 0) → halfLogOdds final < ref) := by
  induction es using List.reverseRecOn with
  | nil =>
    have start : θ = replay θ n [] := rfl
    have atZero : bayes (forecast θ) ([] : List ℝ).sum 1 = forecast θ := by
      simp [bayes]
    have h := oneSide [] List.prefix_rfl
    rw [← start, atZero, or_self, side red hθ] at h
    simp [replay, signal, h]
  | append_singleton es ℓ ih =>
    have pre := List.prefix_append es [ℓ]
    obtain ⟨sx, old, strict⟩ := ih (fun a r ha => fit a r (ha.trans pre))
      (fun a ha => oneSide a (ha.trans pre))
    let z := fun k => view red (turns (replay θ n es) ℓ n k)
    let d := -signal red ℓ / 2 / n
    have time : (n : ℝ) * d = -signal red ℓ / 2 :=
      mul_div_cancel₀ _ (by positivity : (n : ℝ) ≠ 0)
    have sum : signal red (es ++ [ℓ]).sum = signal red es.sum + signal red ℓ := by
      cases red <;> simp [signal, add_comm]
    have inside (k : ℕ) := view_mem red (turns_interior (replay_interior hθ hn es) hn ℓ k)
    have endSide : z n ≤ π / 4 ∨ halfLogOdds (z 0) + n * d ≤ 0 := by
      rcases oneSide _ List.prefix_rfl with actual | exactSide
      · rw [side red (replay_interior hθ hn _), replay_snoc] at actual
        exact Or.inl actual
      · rw [← forecast_bayesAngle hθ, side red (bayesAngle_interior hθ _ _)] at exactSide
        have pred := odds_mono.monotoneOn
          (view_mem red (bayesAngle_interior hθ _ _)) middle exactSide
        rw [middle_odds, odds_bayes red hθ, sum] at pred
        right
        change halfLogOdds (view red (replay θ n es)) + n * d ≤ 0
        linarith only [time, pred, old]
    obtain ⟨last, le, lt⟩ := report hn inside
      (viewed_turns red (replay_interior hθ hn es) hn (fit es ℓ List.prefix_rfl)) sx endSide
    dsimp only [z, turns] at le lt
    dsimp only
    rw [replay_snoc, sum]
    refine ⟨last, by linarith only [le, time, old], ?_⟩
    rintro ⟨r, hr, ne⟩
    rcases List.mem_append.mp hr with ha | hb
    · linarith only [le, time, strict ⟨r, ha, ne⟩]
    · have ne : ℓ ≠ 0 := (List.mem_singleton.mp hb) ▸ ne
      have nd : d ≠ 0 := by
        have ns : signal red ℓ ≠ 0 := by cases red <;> simp [signal, ne]
        unfold d
        exact div_ne_zero (div_ne_zero (neg_ne_zero.mpr ns) (by norm_num)) (by positivity)
      linarith only [lt nd, time, old]

/-- The favoured colour is strictly more probable than under exact Bayes
after any informative history that stays on one side. The comparison
includes a start or a visit at exactly half. -/
theorem confidence_gt_bayes (red : Bool) (hθ : θ ∈ Ioo 0 (π / 2)) (hn : 0 < n)
    {es : List ℝ} (fit : Fits θ n es) (info : ∃ ℓ ∈ es, ℓ ≠ 0)
    (oneSide : ∀ a, a <+: es →
      1 / 2 ≤ confidence red (forecast (replay θ n a)) ∨
      1 / 2 ≤ confidence red (bayes (forecast θ) a.sum 1)) :
    confidence red (bayes (forecast θ) es.sum 1) <
      confidence red (forecast (replay θ n es)) := by
  have lt := (accumulated red hθ hn fit oneSide).2.2 info
  rw [← forecast_bayesAngle hθ, ← view_forecast, ← view_forecast]
  have hx := view_mem red (replay_interior hθ hn es)
  have hy := view_mem red (bayesAngle_interior hθ es.sum 1)
  exact forecast_anti hx hy ((odds_mono.lt_iff_lt hx hy).mp
    (by rw [odds_bayes red hθ]; exact lt))

/-- Evidence cancels exactly in Bayes. With feasible targets, a nonzero
report and no crossing of half, the matched R-rule ends strictly more
confident in the chosen colour. Checking either forecast at every report
boundary suffices. Use true for red and false for blue. -/
theorem cancelling_drift (red : Bool) (hθ : θ ∈ Ioo 0 (π / 2)) (hn : 0 < n)
    {es : List ℝ} (fit : Fits θ n es) (info : ∃ ℓ ∈ es, ℓ ≠ 0) (cancel : es.sum = 0)
    (oneSide : ∀ a, a <+: es →
      1 / 2 ≤ confidence red (forecast (replay θ n a)) ∨
      1 / 2 ≤ confidence red (bayes (forecast θ) a.sum 1)) :
    bayes (forecast θ) es.sum 1 = forecast θ ∧
      confidence red (forecast θ) < confidence red (forecast (replay θ n es)) := by
  have eq : bayes (forecast θ) es.sum 1 = forecast θ := by simp [bayes, cancel]
  have h := confidence_gt_bayes red hθ hn fit info oneSide
  rw [eq] at h
  exact ⟨eq, h⟩

/-- A formulation using only the observed R-rule forecasts. It suffices
to inspect the prior and the forecast after each complete report. -/
theorem farther_from_half (hθ : θ ∈ Ioo 0 (π / 2)) (hn : 0 < n)
    {es : List ℝ} (fit : Fits θ n es) (info : ∃ ℓ ∈ es, ℓ ≠ 0) (cancel : es.sum = 0)
    (oneSide : (∀ a, a <+: es → 1 / 2 ≤ forecast (replay θ n a)) ∨
      (∀ a, a <+: es → forecast (replay θ n a) ≤ 1 / 2)) :
    |forecast θ - 1 / 2| < |forecast (replay θ n es) - 1 / 2| := by
  have empty : [] <+: es := ⟨es, rfl⟩
  rcases oneSide with red | blue
  · have h : forecast θ < forecast (replay θ n es) :=
      (cancelling_drift true hθ hn fit info cancel (fun a ha => Or.inl (red a ha))).2
    rw [abs_of_nonneg (sub_nonneg.mpr (show 1 / 2 ≤ forecast θ from red [] empty)),
      abs_of_nonneg (sub_nonneg.mpr (red es List.prefix_rfl))]
    exact sub_lt_sub_right h _
  · have h : 1 - forecast θ < 1 - forecast (replay θ n es) :=
      (cancelling_drift false hθ hn fit info cancel (fun a ha => Or.inl
        (show 1 / 2 ≤ 1 - forecast (replay θ n a) by linarith [blue a ha]))).2
    rw [abs_of_nonpos (sub_nonpos.mpr (show forecast θ ≤ 1 / 2 from blue [] empty)),
      abs_of_nonpos (sub_nonpos.mpr (blue es List.prefix_rfl))]
    linarith

/-- An empty history or one containing only neutral signals does nothing. -/
theorem neutral_replay (θ : ℝ) (n : ℕ) {es : List ℝ}
    (neutral : ∀ ℓ ∈ es, ℓ = 0) : replay θ n es = θ := by
  have fixed (k : ℕ) : turns θ 0 n k = θ := by
    induction k with
    | zero => rfl
    | succ k ih => simp [turns, GeometricAllowance.update, target, ih]
  induction es with
  | nil => rfl
  | cons ℓ es ih =>
    change replay (turns θ ℓ n n) n es = θ
    rw [neutral ℓ (List.mem_cons_self ..), fixed]
    exact ih fun r hr => neutral r (List.mem_cons_of_mem _ hr)

end
end Equus.RRule.Drift

#print axioms Equus.RRule.Drift.below_tangent
#print axioms Equus.RRule.Drift.bayes_replay
#print axioms Equus.RRule.Drift.confidence_gt_bayes
#print axioms Equus.RRule.Drift.cancelling_drift
#print axioms Equus.RRule.Drift.farther_from_half
#print axioms Equus.RRule.Drift.neutral_replay
