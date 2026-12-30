import Equus.CliffordBoost
import Equus.BoostControl
import Equus.BayesianConvergence
import Equus.TwoDrawUrn

/-!
# Exact examples for the extended geometry

Run `lake env lean CheckExtendedGeometry.lean` after `lake build Equus`.
-/

namespace Equus.Support.Check
noncomputable section
open Real Set

-- The empty record displays half but cannot absorb multiplicative evidence.
example (ℓ : ℝ) : empty.boost ℓ = empty ∧ empty.prob = 1/2 := by
  refine ⟨?_, prob_empty⟩
  ext <;> simp [boost, empty]

-- A pure red record is null. Finite boosts leave it certain. An opposite
-- count can take it away from certainty and give it positive length.
example (ℓ : ℝ) :
    let red := empty.count true
    red.mu = 0 ∧ (red.boost ℓ).prob = 1 ∧ (red.count false).mu = 2 := by
  intro red
  have h : 0 < red.total := by norm_num [red, total, count, bit, empty]
  have p : red.prob = 1 := by norm_num [red, prob, total, count, bit, empty]
  rw [mu_zero_iff, prob_boost _ h, p, (red.count false).mu_eq_total_iff.mpr
    (by norm_num [red, count, bit, empty])]
  norm_num [RRule.bayes, red, count, bit, empty, total, exp_ne_zero]

def fresh : Support := ⟨1, 1, by norm_num, by norm_num⟩
def long : Support := ⟨100, 100, by norm_num, by norm_num⟩

-- A count distinguishes these halves. The same likelihood ratio cannot.
example (ℓ : ℝ) :
    fresh.prob = 1/2 ∧ long.prob = 1/2 ∧
    (fresh.count true).prob = 2/3 ∧ (long.count true).prob = 101/201 ∧
    (fresh.boost ℓ).prob = (long.boost ℓ).prob := by
  rw [prob_boost fresh (by norm_num [fresh, total]), prob_boost long (by norm_num [long, total])]
  norm_num [prob_count, prob, fresh, long, total, bit, count]

-- Two holds and the same latest pass. The clock agrees but the balances differ.
example {r : ℝ} (hr : 0 < r) :
    let pp := (empty.observe hr true).observe hr true
    let mp := (empty.observe hr false).observe hr true
    pp.total = mp.total ∧ pp.balance - mp.balance = 2 * r ∧ mp.balance < pp.balance := by
  intro pp mp
  simp only [pp, mp, total_observe, balance_observe]
  norm_num [bit]
  constructor <;> linarith

-- At discount 1/2 an old vote counts half as much as the current one.
example :
    let h : (0 : ℝ) < 1/2 := by norm_num
    ((empty.observe h true).observe h false).prob = 1/3 ∧
    ((empty.observe h false).observe h true).prob = 2/3 := by
  norm_num [observe, count, bit, scale, prob, total, empty]

-- The same continuous Bayesian path as the angular construction.
example (x : Support) (hs : 0 < x.total) {θ : ℝ} (hθ : θ ∈ Ioo 0 (π/2))
    (hp : x.prob = GeometricAllowance.forecast θ) (ℓ t : ℝ) :
    (x.boost (t * ℓ)).prob = GeometricAllowance.forecast (RRule.bayesAngle θ ℓ t) := by
  rw [prob_tempered _ hs, hp, RRule.forecast_bayesAngle hθ]

def fourOne : Support := ⟨4, 1, by norm_num, by norm_num⟩

-- The 80/20 urn. The previous flash has likelihood ratio 1/4. Starting
-- at (4,1), it takes us to (2,2), preserving length 4 as total falls to 4.
theorem flash :
    let after := fourOne.boost RRule.Urn.evidence
    fourOne.total = 5 ∧ fourOne.mu = 4 ∧ after.red = 2 ∧ after.blue = 2 ∧
      after.mu = 4 ∧ after.prob = 1/2 := by
  intro after
  have hs : 0 < fourOne.total := by norm_num [fourOne, total]
  have hp : fourOne.prob = 4/5 := by norm_num [prob, fourOne, total]
  have he : after.prob = 1/2 := by
    unfold after
    rw [prob_boost _ hs, hp, RRule.Urn.posterior]
  have hm : fourOne.mu = 4 := by
    rw [mu, interval_eq, show 4 * fourOne.red * fourOne.blue = (4 : ℝ) ^ 2 by
      norm_num [fourOne], sqrt_sq (by norm_num)]
  have ha : after.mu = 4 := (fourOne.mu_boost _).trans hm
  have heq : after.red = after.blue := by
    have h := after.balance_eq
    rw [he, balance] at h
    linarith
  have ht := (after.mu_eq_total_iff.mpr heq).symm.trans ha
  unfold total at ht
  exact ⟨by norm_num [fourOne, total], hm, by linarith, by linarith, ha, he⟩

open TwoDrawUrn in
example : log (fourOne.total / fourOne.mu) =
    policyCost fair (fun _ => fair) - policyCost urn (fun _ => fair) := by
  rw [penalty, flash.1, flash.2.1]

end
end Equus.Support.Check

#print axioms Equus.Support.Check.flash
