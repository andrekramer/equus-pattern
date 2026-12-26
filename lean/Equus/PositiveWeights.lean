import Equus.TwoListeners
import Mathlib.MeasureTheory.Integral.DominatedConvergence
import Mathlib.Tactic.Positivity

/-!
# When must a neuron learn opposites?

One encoder and one decoder per ε. For any fixed joint law and finite
test set, all sufficiently small positive ε give arbitrarily small mean
regret and exact test answers. A pair depending on ε still incurs the
largest possible loss even under the best common decision for that pair.
-/

namespace DecisionMemory.PositiveWeights

open Filter MeasureTheory Set
open scoped Topology
noncomputable section

/-- A neuron with bias 0 and weights 1 and ε on the two exclusive inputs. -/
def encode (ε : ℝ) := neuron 0 1 ε

/-- Estimate the original signal from the scalar record alone. -/
def decode (d ε z : ℝ) : ℝ := if z ≤ ε*d then -z/ε else z

/-- The decoder accepts if its estimate exceeds the revealed threshold.
The full-information payoff minus the attained payoff is the regret. -/
def regret (d ε : ℝ) (p : ℝ × ℝ) : ℝ :=
  max 0 (2*(p.1-p.2)) -
    (if p.2 < decode d ε (encode ε p.1) then 2*(p.1-p.2) else 0)

/-- No independence or density assumption is imposed on the signal and threshold. -/
def Admissible (d : ℝ) (p : ℝ × ℝ) : Prop :=
  p.1 ∈ Icc (-d) d ∧ (p.2 = -d/2 ∨ p.2 = d/2)

variable {d ε x : ℝ}

/-- Each test puts equal probability on two signals with the same record.
The decoder gets to choose the better common action for that particular test. -/
def pairCosts (d : ℝ) (E : ℝ → ℝ) : Set ℝ :=
  {r | ∃ x ∈ Icc (-d) d, ∃ y ∈ Icc (-d) d, E x = E y ∧
    ∃ t : ℝ, (t = -d/2 ∨ t = d/2) ∧ loss (x-t) (y-t) = r}

/-- Exact dichotomy for all weights and biases, including zero weights. -/
theorem affine_maximum (hd : 0 < d) (z a b : ℝ) :
    IsGreatest (pairCosts d (neuron z a b)) (if a*b < 0 then 0 else d/2) := by
  split
  · rename_i h
    have hz : (0 : ℝ) ∈ Icc (-d) d := ⟨by linarith, hd.le⟩
    constructor
    · refine ⟨0, hz, 0, hz, rfl, d/2, .inr rfl, ?_⟩
      exact le_antisymm (by simpa using loss_bound 0 0 (d/2)) (loss_nonneg _ _)
    · rintro _ ⟨x, _, y, _, same, t, _, rfl⟩
      have eq := neuron_injective h same
      subst y
      simpa using loss_bound x x t
  · rename_i h
    have bad : BadPair (neuron z a b) d := by
      by_contra ok
      exact h ((neuron_iff hd z a b).mp ok)
    constructor
    · obtain ⟨x, hx, y, hy, same, t, ht, high⟩ := bad
      exact ⟨x, hx, y, hy, same, t, ht, le_antisymm (two_listener_ceiling hd hx hy ht) high⟩
    · rintro _ ⟨x, hx, y, hy, _, t, ht, rfl⟩
      exact two_listener_ceiling hd hx hy ht

lemma encode_left (ε : ℝ) (hx : x ≤ 0) : encode ε x = ε*(-x) := by
  simp [encode, neuron, max_eq_right hx, max_eq_left (neg_nonneg.mpr hx)]

lemma encode_right (ε : ℝ) (hx : 0 ≤ x) : encode ε x = x := by
  simp [encode, neuron, max_eq_left hx, max_eq_right (neg_nonpos.mpr hx)]

/-- Only signals in the shrinking interval (0, εd] can be misread. -/
theorem decode_exact (he : 0 < ε) (hx : -d ≤ x)
    (ok : x ≤ 0 ∨ ε*d < x) : decode d ε (encode ε x) = x := by
  rcases ok with hn | hp
  · have le : ε*(-x) ≤ ε*d := mul_le_mul_of_nonneg_left (by linarith) he.le
    rw [encode_left ε hn, decode, if_pos le, neg_mul_eq_mul_neg, neg_neg,
      mul_comm, mul_div_cancel_right₀ _ he.ne']
  · have pos : 0 ≤ x := by
      by_contra! neg
      have : 0 < d := by linarith
      exact (not_lt_of_ge (mul_pos he this).le) (hp.trans neg)
    rw [encode_right ε pos, decode, if_neg (not_le.mpr hp)]

theorem pointwise_exact (hd : 0 < d) (hx : -d ≤ x) :
    ∀ᶠ ε in 𝓝[>] (0 : ℝ), decode d ε (encode ε x) = x := by
  rcases le_or_gt x 0 with hn | hp
  · filter_upwards [Ioo_mem_nhdsGT (zero_lt_one : (0 : ℝ) < 1)] with ε he
    exact decode_exact he.1 hx (.inl hn)
  · filter_upwards [Ioo_mem_nhdsGT (div_pos hp hd)] with ε he
    exact decode_exact he.1 hx (.inr ((lt_div_iff₀ hd).mp he.2))

/-- Simultaneous exact reconstruction on a fixed finite test set, before
the threshold is known. This implies correct decisions at both thresholds. -/
theorem finite_exact (hd : 0 < d) (S : Finset ℝ) (hS : ∀ x ∈ S, x ∈ Icc (-d) d) :
    ∀ᶠ ε in 𝓝[>] (0 : ℝ), ∀ x ∈ S, decode d ε (encode ε x) = x :=
  (eventually_all_finset S).mpr fun x hx => pointwise_exact hd (hS x hx).1

/-- An explicit pair attaining the ceiling for every ε in (0,1]. -/
theorem worst_pair (hd : 0 < d) (he : 0 < ε) (h1 : ε ≤ 1) :
    -d ∈ Icc (-d) d ∧ ε*d ∈ Icc (-d) d ∧
    encode ε (-d) = encode ε (ε*d) ∧
    loss ((-d)-(-d/2)) (ε*d-(-d/2)) = d/2 := by
  have hp := mul_pos he hd
  refine ⟨⟨le_rfl, by linarith⟩, ⟨by linarith, mul_le_of_le_one_left hd.le h1⟩, ?_, ?_⟩
  · rw [encode_left ε (neg_nonpos.mpr hd.le), neg_neg, encode_right ε hp.le]
  · rw [loss_comm, loss_cross (by linarith) (by linarith), min_eq_right (by linarith)]
    ring

lemma no_regret {p : ℝ × ℝ} (h : decode d ε (encode ε p.1) = p.1) :
    regret d ε p = 0 := by
  rw [regret, h]
  split
  · rw [max_eq_right (by linarith), sub_self]
  · rw [max_eq_left (by linarith), sub_self]

lemma regret_bound (ε : ℝ) {p : ℝ × ℝ} (h : Admissible d p) :
    0 ≤ regret d ε p ∧ ‖regret d ε p‖ ≤ 3*d := by
  obtain ⟨⟨lo, hi⟩, ht⟩ := h
  have lo' : -(3*d) ≤ 2*(p.1-p.2) := by rcases ht with h | h <;> linarith
  have hi' : 2*(p.1-p.2) ≤ 3*d := by rcases ht with h | h <;> linarith
  rw [Real.norm_eq_abs, abs_le]
  unfold regret
  rw [max_def]
  split_ifs <;> constructor <;> try constructor
  all_goals linarith

lemma measurable_regret (d ε : ℝ) : Measurable (regret d ε) := by
  have code : Measurable (fun p : ℝ × ℝ => encode ε p.1) := by
    unfold encode neuron
    fun_prop
  have read : Measurable (fun p : ℝ × ℝ => decode d ε (encode ε p.1)) :=
    Measurable.ite (measurableSet_le code measurable_const)
      (code.neg.div_const ε) code
  have pay : Measurable (fun p : ℝ × ℝ => 2*(p.1-p.2)) :=
    measurable_const.mul (measurable_fst.sub measurable_snd)
  exact (measurable_const.max pay).sub
    (Measurable.ite (measurableSet_lt measurable_snd read) pay measurable_const)

variable (μ : Measure (ℝ × ℝ)) [IsProbabilityMeasure μ]

theorem integrable_regret (ε : ℝ) (hμ : ∀ᵐ p ∂μ, Admissible d p) :
    Integrable (regret d ε) μ :=
  (integrable_const (3*d)).mono' (measurable_regret d ε).aestronglyMeasurable
    (hμ.mono fun _ hp => (regret_bound ε hp).2)

/-- Every fixed joint distribution allows mean regret tending to zero.
The order of the quantifiers matters. The test pair above moves with ε. -/
theorem mean_tends_zero (hd : 0 < d) (hμ : ∀ᵐ p ∂μ, Admissible d p) :
    Tendsto (fun ε => ∫ p, regret d ε p ∂μ) (𝓝[>] (0 : ℝ)) (𝓝 0) := by
  have lim : ∀ᵐ p ∂μ, Tendsto (fun ε => regret d ε p) (𝓝[>] (0 : ℝ)) (𝓝 0) := by
    filter_upwards [hμ] with p hp
    exact tendsto_const_nhds.congr' ((pointwise_exact hd hp.1.1).mono
      fun _ hx => (no_regret (p := p) hx).symm)
  have bound : ∀ᶠ ε in 𝓝[>] (0 : ℝ), ∀ᵐ p ∂μ, ‖regret d ε p‖ ≤ 3*d :=
    Eventually.of_forall fun ε => hμ.mono fun _ hp => (regret_bound ε hp).2
  simpa only [integral_zero] using
    (tendsto_integral_filter_of_dominated_convergence (μ := μ)
      (F := fun ε => regret d ε) (f := fun _ => (0 : ℝ)) (fun _ => 3*d)
      (Eventually.of_forall fun ε => (measurable_regret d ε).aestronglyMeasurable)
      bound (integrable_const _) lim)

/-- A single positive-weight neuron and a single decoder achieve all three
properties simultaneously, for every sufficiently small positive ε. -/
theorem separation (hd : 0 < d) (hμ : ∀ᵐ p ∂μ, Admissible d p)
    (S : Finset ℝ) (hS : ∀ x ∈ S, x ∈ Icc (-d) d) {δ : ℝ} (hδ : 0 < δ) :
    ∀ᶠ ε in 𝓝[>] (0 : ℝ), 0 < ε ∧ ε < 1 ∧
      (∀ x ∈ S, decode d ε (encode ε x) = x) ∧
      (∫ p, regret d ε p ∂μ) ∈ Ico 0 δ ∧ BadPair (encode ε) d := by
  filter_upwards [Ioo_mem_nhdsGT (zero_lt_one : (0 : ℝ) < 1),
    finite_exact hd S hS, (mean_tends_zero μ hd hμ).eventually (gt_mem_nhds hδ)]
    with ε he exactS avg
  obtain ⟨hx, hy, same, cost⟩ := worst_pair hd he.1 he.2.le
  have lower : 0 ≤ ∫ p, regret d ε p ∂μ :=
    integral_nonneg_of_ae (hμ.mono fun _ hp => (regret_bound ε hp).1)
  exact ⟨he.1, he.2, exactS, ⟨lower, avg⟩, -d, hx, ε*d, hy, same, -d/2, .inl rfl, cost.ge⟩

end
end DecisionMemory.PositiveWeights
