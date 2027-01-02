import Equus.ConfidenceDrift
import Equus.UniformBayesianCost

/-!
# Six reports of each colour, in any order

The 55% sensor gives log likelihood ratios ±log(11/9). Certify the targets
for every history of twelve reports, including twelve identical ones.
Then specialise the drift theorem to all balanced orders. The number of
turns per report can be any positive integer.
-/

namespace Equus.RRule.Drift.Check
noncomputable section

open Real Set
open GeometricAllowance (forecast)
open Urn (start)

variable {x ℓ : ℝ} {n : ℕ} {es : List ℝ}

private theorem start_mem : start ∈ Ioo 0 (π / 2) :=
  ⟨arctan_pos.mpr (by norm_num), arctan_lt_pi_div_two _⟩

private theorem start_odds : halfLogOdds start = -log 2 := by
  rw [halfLogOdds, Urn.start, tan_arctan, one_div, log_inv]

/-- If the posterior odds are between 1/64 and 64, each amplitude is
at least 1/9. This leaves room for either sign of the sensor. -/
private theorem room (hx : x ∈ Ioo 0 (π / 2)) (odds : |halfLogOdds x| ≤ log 8)
    (small : |ℓ| / 2 ≤ 103 / 1000) : ℓ ∈ evidenceRange (forecast x) := by
  have ht := tan_pos_of_pos_of_lt_pi_div_two hx.1 hx.2
  have hc : 0 < cos x := cos_pos_of_mem_Ioo ⟨by linarith [hx.1, pi_pos], hx.2⟩
  have hs := sin_pos_of_pos_of_lt_pi hx.1 (by linarith [hx.2, pi_pos])
  obtain ⟨a, b⟩ := abs_le.mp odds
  have top := (log_le_log_iff ht (by norm_num : (0 : ℝ) < 8)).mp b
  have low : (8 : ℝ)⁻¹ ≤ tan x := by
    rw [← log_le_log_iff (by norm_num : (0 : ℝ) < 8⁻¹) ht, log_inv]
    exact a
  rw [tan_eq_sin_div_cos, div_le_iff₀ hc] at top
  rw [tan_eq_sin_div_cos, le_div_iff₀ hc] at low
  have sb : 1 / 9 ≤ sin x := by
    have h := pow_le_pow_left₀ hc.le (show cos x ≤ 8 * sin x by linarith) 2
    apply le_of_sq_le_sq _ hs.le
    linarith only [h, sin_sq_add_cos_sq x]
  have cb : 1 / 9 ≤ cos x := by
    have h := pow_le_pow_left₀ hs.le top 2
    apply le_of_sq_le_sq _ hc.le
    linarith only [h, sin_sq_add_cos_sq x]
  rw [evidenceRange_angle hx]
  constructor <;> linarith [le_abs_self ℓ, neg_le_abs ℓ]

/-- Bound the half log odds after k reports by log 2 + 0.115 k.
The 0.115 includes both the nominal increment and the worst local error. -/
private def budget (k : ℕ) : ℝ := log 2 + k * (115 / 1000)

private theorem next_report (hx : x ∈ Ioo 0 (π / 2)) (hn : 0 < n)
    {k : ℕ} (hk : k < 12) (old : |halfLogOdds x| ≤ budget k)
    (small : |ℓ| / 2 ≤ 103 / 1000) :
    TargetsFit x ℓ n ∧ |halfLogOdds (turns x ℓ n n)| ≤ budget (k + 1) := by
  have pred : |halfLogOdds (bayesAngle x ℓ 1)| ≤ budget k + 103 / 1000 := by
    rw [halfLogOdds_bayes hx]
    apply (abs_add_le _ _).trans
    rw [abs_div, abs_neg, abs_of_pos (by norm_num : (0 : ℝ) < 2)]
    exact add_le_add old small
  have cap : budget k + 103 / 1000 ≤ log 8 := by
    have h : (k : ℝ) ≤ 11 := by exact_mod_cast (show k ≤ 11 by omega)
    rw [budget, show (8 : ℝ) = 2^3 by norm_num, log_pow]
    push_cast
    linarith [log_two_gt_d9]
  have fit : TargetsFit x ℓ n := by
    apply targetsFit_of_posterior hx hn
    rw [← forecast_bayesAngle hx]
    exact room (bayesAngle_interior hx ℓ 1) (pred.trans cap) small
  have err := (halfLogOdds_error hx hn fit).trans
    (div_le_self (sq_nonneg _) (by linarith [Nat.one_le_cast (α := ℝ) |>.mpr hn]))
  have limit := err.trans (pow_le_pow_left₀ (by positivity) small 2)
  refine ⟨fit, ?_⟩
  have bound := (abs_sub_le (halfLogOdds (turns x ℓ n n))
    (halfLogOdds (bayesAngle x ℓ 1)) 0)
  rw [sub_zero, sub_zero] at bound
  unfold budget at *
  rw [Nat.cast_succ]
  linarith only [pred, limit, bound]

private theorem replay_budget (hn : 0 < n) (len : es.length ≤ 12)
    (small : ∀ ℓ ∈ es, |ℓ| / 2 ≤ 103 / 1000) :
    |halfLogOdds (replay start n es)| ≤ budget es.length := by
  induction es using List.reverseRecOn with
  | nil =>
    change |halfLogOdds start| ≤ budget 0
    simp [start_odds, budget, abs_of_pos (log_pos (by norm_num : (1 : ℝ) < 2))]
  | append_singleton a ℓ ih =>
    simp only [List.length_append, List.length_singleton] at len ⊢
    rw [replay_snoc]
    have prev := ih (by omega) (fun r hr => small r (List.mem_append_left _ hr))
    exact (next_report (replay_interior start_mem hn a) hn len prev (small ℓ (by simp))).2

/-- Every report fits at its own carried prior, for all subdivisions. -/
theorem twelve_fit (hn : 0 < n) (len : es.length ≤ 12)
    (small : ∀ ℓ ∈ es, |ℓ| / 2 ≤ 103 / 1000) : Fits start n es := by
  intro a ℓ ha
  have k := ha.length_le.trans len
  simp only [List.length_append, List.length_singleton] at k
  have prev := replay_budget hn (by omega : a.length ≤ 12)
    (fun r hr => small r (ha.subset (List.mem_append_left _ hr)))
  exact (next_report (replay_interior start_mem hn a) hn k prev (small ℓ (ha.subset (by simp)))).1

/-- For a cancelling history, a prefix and its suffix have opposite sums.
The shorter part contains at most six reports. -/
private theorem red_at_prefix (len : es.length ≤ 12)
    (small : ∀ ℓ ∈ es, |ℓ| / 2 ≤ 103 / 1000) (cancel : es.sum = 0)
    {a : List ℝ} (ha : a <+: es) : 1 / 2 ≤ bayes (forecast start) a.sum 1 := by
  obtain ⟨b, rfl⟩ := ha
  have lower := a.card_nsmul_le_sum (-206 / 1000) (fun ℓ h => by
    linarith [small ℓ (List.mem_append_left _ h), neg_le_abs ℓ])
  have upper := b.sum_le_card_nsmul (206 / 1000) (fun ℓ h => by
    linarith [small ℓ (List.mem_append_right _ h), le_abs_self ℓ])
  rw [List.sum_append] at cancel
  rw [List.length_append] at len
  have total : (a.length : ℝ) + b.length ≤ 12 := by exact_mod_cast len
  rw [nsmul_eq_mul] at lower upper
  have odds : -(log 4) ≤ a.sum := by
    rw [show (4 : ℝ) = 2^2 by norm_num, log_pow]
    push_cast
    linarith only [total, cancel, lower, upper, log_two_gt_d9]
  have mult := exp_le_exp.mpr odds
  rw [exp_neg, exp_log (by norm_num : (0 : ℝ) < 4)] at mult
  rw [Urn.prior, bayes, one_mul, le_div_iff₀ (by linarith)]
  linarith

/-- The log likelihood ratio of a red report from the 55% sensor. -/
def cue : ℝ := log (11 / 9)

theorem cue_small : |cue| / 2 ≤ 103 / 1000 := by
  rw [cue, abs_of_pos (log_pos (by norm_num : (1 : ℝ) < 11 / 9))]
  have h : log (11 / 9) ≤ 206 / 1000 :=
    (log_le_iff_le_exp (by norm_num : (0 : ℝ) < 11 / 9)).mpr
      (le_trans (by norm_num) (quadratic_le_exp_of_nonneg
        (by norm_num : (0 : ℝ) ≤ 206 / 1000)))
  linarith

/-- All balanced orders from the experiment. No assumption about fitted
targets, where the approximate path goes, or which colour arrives first. -/
theorem six_each (hn : 0 < n)
    (order : es.Perm (List.replicate 6 cue ++ List.replicate 6 (-cue))) :
    Fits start n es ∧ bayes (4 / 5) es.sum 1 = 4 / 5 ∧
      4 / 5 < forecast (replay start n es) := by
  have len : es.length ≤ 12 := by rw [order.length_eq]; simp
  have small : ∀ ℓ ∈ es, |ℓ| / 2 ≤ 103 / 1000 := by
    intro ℓ h
    have eq := order.mem_iff.mp h
    simp only [List.mem_append, List.mem_replicate] at eq
    rcases eq with ⟨_, rfl⟩ | ⟨_, rfl⟩
    · exact cue_small
    · rw [abs_neg]; exact cue_small
  have cancel : es.sum = 0 := by
    rw [order.sum_eq, List.sum_append, List.sum_replicate, List.sum_replicate]
    simp
  have info : ∃ ℓ ∈ es, ℓ ≠ 0 :=
    ⟨cue, order.mem_iff.mpr (by simp), (log_pos (by norm_num : (1 : ℝ) < 11 / 9)).ne'⟩
  have fit := twelve_fit hn len small
  have drift := cancelling_drift true start_mem hn fit info cancel
    (fun _ ha => Or.inr (red_at_prefix len small cancel ha))
  exact ⟨fit, by simpa only [confidence, ↓reduceIte, Urn.prior] using drift⟩

end
end Equus.RRule.Drift.Check

#print axioms Equus.RRule.Drift.Check.twelve_fit
#print axioms Equus.RRule.Drift.Check.six_each
