import Equus.DecisionMemory

/-!
# Two listeners force opposition, even with some error

Parameterise signals by the posterior offset x from a common belief p.
The physical belief is p+x. We work in coordinates centred at p, so
the listeners have thresholds -d/2 and d/2 and score x-t. For the
probability interpretation take 0 < d ≤ min p (1-p).

The loss is the least regret on an equally weighted pair of signals
given the same scalar code. This is a worst-case test, not mean risk
on a fixed distribution. The encoder may be nonlinear.
-/

namespace DecisionMemory
noncomputable section

def Opposes (E : ℝ → ℝ) (d : ℝ) : Prop :=
  (E (-d) < E 0 ∧ E 0 < E d) ∨ (E d < E 0 ∧ E 0 < E (-d))

def BadPair (E : ℝ → ℝ) (d : ℝ) : Prop :=
  ∃ x ∈ Set.Icc (-d) d, ∃ y ∈ Set.Icc (-d) d, E x = E y ∧
    ∃ t : ℝ, (t = -d/2 ∨ t = d/2) ∧ d/2 ≤ loss (x-t) (y-t)

/-- If the endpoints do not straddle the neutral code, one endpoint's
code occurs somewhere along the other arm, possibly at silence itself. -/
private theorem collision {E : ℝ → ℝ} {d : ℝ} (hd : 0 < d)
    (hc : ContinuousOn E (Set.Icc (-d) d)) (fail : ¬ Opposes E d) :
    E d ∈ E '' Set.Icc (-d) 0 ∨ E (-d) ∈ E '' Set.Icc 0 d := by
  have left : ContinuousOn E (Set.Icc (-d) 0) :=
    hc.mono (Set.Icc_subset_Icc le_rfl hd.le)
  have right : ContinuousOn E (Set.Icc 0 d) :=
    hc.mono (Set.Icc_subset_Icc (neg_nonpos.mpr hd.le) le_rfl)
  have cases :
      (E (-d) ≤ E d ∧ E d ≤ E 0) ∨ (E 0 ≤ E d ∧ E d ≤ E (-d)) ∨
      (E 0 ≤ E (-d) ∧ E (-d) ≤ E d) ∨ (E d ≤ E (-d) ∧ E (-d) ≤ E 0) := by
    unfold Opposes at fail
    grind
  rcases cases with h | h | h | h
  · exact .inl (intermediate_value_Icc (neg_nonpos.mpr hd.le) left h)
  · exact .inl (intermediate_value_Icc' (neg_nonpos.mpr hd.le) left h)
  · exact .inr (intermediate_value_Icc hd.le right h)
  · exact .inr (intermediate_value_Icc' hd.le right h)

/-- Sharp lower bound. The two thresholds are fixed before seeing E.
The witnessing pair and which threshold exposes it can depend on E. -/
theorem two_listeners {E : ℝ → ℝ} {d : ℝ} (hd : 0 < d)
    (hc : ContinuousOn E (Set.Icc (-d) d)) (fail : ¬ Opposes E d) :
    BadPair E d := by
  have edge : -d ≤ d := by linarith
  rcases collision hd hc fail with ⟨y, hy, eq⟩ | ⟨x, hx, eq⟩
  · refine ⟨d, ⟨edge, le_rfl⟩, y, ⟨hy.1, hy.2.trans hd.le⟩, eq.symm,
      d/2, .inr rfl, ?_⟩
    rw [loss_cross (by linarith) (by linarith [hy.2]), le_min_iff]
    constructor <;> linarith [hy.2]
  · refine ⟨x, ⟨(neg_nonpos.mpr hd.le).trans hx.1, hx.2⟩, -d, ⟨le_rfl, edge⟩, eq,
      -d/2, .inl rfl, ?_⟩
    rw [loss_cross (by linarith [hx.1]) (by linarith), le_min_iff]
    constructor <;> linarith [hx.1]

theorem small_loss_forces_opposition {E : ℝ → ℝ} {d : ℝ} (hd : 0 < d)
    (hc : ContinuousOn E (Set.Icc (-d) d)) (ok : ¬ BadPair E d) : Opposes E d :=
  of_not_not (fun fail => ok (two_listeners hd hc fail))

private theorem capped {a b c : ℝ} (hc : 0 ≤ c) (ha : a ≤ c) (hb : b ≤ c) :
    loss a b ≤ c := by
  by_contra! h
  rcases (loss_pos_iff a b).mp (hc.trans_lt h) with ⟨hp,hn⟩ | ⟨hp,hn⟩
  · rw [loss_cross hp.le hn.le] at h
    exact (not_lt.mpr ha) (lt_min_iff.mp h).1
  · rw [loss_comm, loss_cross hp.le hn.le] at h
    exact (not_lt.mpr hb) (lt_min_iff.mp h).1

/-- For these two listeners d/2 is also the largest loss of any pair,
even if all histories are merged. -/
theorem two_listener_ceiling {x y d t : ℝ} (hd : 0 < d)
    (hx : x ∈ Set.Icc (-d) d) (hy : y ∈ Set.Icc (-d) d)
    (ht : t = -d/2 ∨ t = d/2) : loss (x-t) (y-t) ≤ d/2 := by
  rcases ht with rfl | rfl
  · have flip (a b : ℝ) : loss a b = loss (-a) (-b) := by
      simp only [loss, ← neg_add, abs_neg]
    rw [flip]
    exact capped (by linarith) (by linarith [hx.1]) (by linarith [hy.1])
  · exact capped (by linarith) (by linarith [hx.2]) (by linarith [hy.2])

/-- The endpoints witness the price of retaining no information. -/
theorem constant_exact {d : ℝ} (hd : 0 < d) (z : ℝ) :
    BadPair (fun _ => z) d ∧ loss (d-d/2) (-d-d/2) = d/2 := by
  have exactCost : loss (d-d/2) (-d-d/2) = d/2 := by
    rw [loss_cross (by linarith) (by linarith), min_eq_left (by linarith)]
    ring
  exact ⟨⟨d, ⟨by linarith,le_rfl⟩, -d, ⟨le_rfl,by linarith⟩, rfl,
    d/2, .inr rfl, exactCost.ge⟩, exactCost⟩

/-- No matter which threshold is used, the pair costs at most half
its separation. The midpoint attains this by midpoint_loss. -/
theorem loss_bound (x y t : ℝ) : loss (x-t) (y-t) ≤ |x-y|/2 := by
  have u := abs_add_le (x-y) (x-t+(y-t))
  have v := abs_add_le (-(x-y)) (x-t+(y-t))
  rw [show x-y+(x-t+(y-t)) = 2*(x-t) by ring, abs_mul, abs_of_pos (by norm_num : (0:ℝ)<2)] at u
  rw [show -(x-y)+(x-t+(y-t)) = 2*(y-t) by ring, abs_mul,
    abs_of_pos (by norm_num : (0:ℝ)<2), abs_neg] at v
  unfold loss
  linarith

def clip (x : ℝ) := max x 0

/-- Using only the positive part is lossless if the only question
is which side of the neutral belief to act on, with ties free. -/
theorem one_listener : Lossless clip (fun x (_ : Unit) => x) := by
  rw [lossless_iff, Equus.canJudge_iff]
  rintro ⟨x, y, _, same, hx, hy⟩
  change 0 < x at hx
  change y < 0 at hy
  rw [clip, clip, max_eq_left hx.le, max_eq_right hy.le] at same
  exact hx.ne' same

theorem clip_upper {x y d : ℝ} (hx : x ∈ Set.Icc (-d) d)
    (hy : y ∈ Set.Icc (-d) d) (same : clip x = clip y) (t : ℝ) :
    loss (x-t) (y-t) ≤ d/2 := by
  apply (loss_bound x y t).trans
  have close : |x-y| ≤ d := by
    rw [abs_le]
    unfold clip at same
    rw [max_def, max_def] at same
    have := hx.1
    have := hx.2
    have := hy.1
    have := hy.2
    split_ifs at same <;> constructor <;> linarith
  linarith

/-- The non-opposing class attains the lower bound. -/
theorem clip_sharp {d : ℝ} (hd : 0 < d) :
    ContinuousOn clip (Set.Icc (-d) d) ∧ ¬ Opposes clip d ∧ BadPair clip d ∧
    ∀ x ∈ Set.Icc (-d) d, ∀ y ∈ Set.Icc (-d) d, clip x = clip y →
      ∀ t, loss (x-t) (y-t) ≤ d/2 := by
  have hc : ContinuousOn clip (Set.Icc (-d) d) :=
    (continuous_id.max continuous_const).continuousOn
  have fail : ¬ Opposes clip d := by
    simp [Opposes, clip, max_eq_right (neg_nonpos.mpr hd.le)]
  exact ⟨hc, fail, two_listeners hd hc fail, fun _ hx _ hy => clip_upper hx hy⟩

/-- A signed coordinate has zero pair loss for every listener. -/
theorem signed_exact (p : ℝ) :
    Lossless (fun x : ℝ => x) (fun x t : ℝ => (p+x)-t) := by
  rw [lossless_iff, Equus.canJudge_iff]
  rintro ⟨x, y, t, same, pos, neg⟩
  change x = y at same
  subst y
  exact (not_lt_of_gt pos) neg

/-- A single affine neuron. The two nonnegative input intensities are
exclusive. x is just a parametrisation of their two axes. -/
def neuron (z a b x : ℝ) := z + a * max x 0 + b * max (-x) 0

private theorem increasing {z a b : ℝ} (ha : 0 < a) (hb : b < 0) :
    StrictMono (neuron z a b) := by
  intro x y hxy
  unfold neuron
  rcases le_total y 0 with hy | hy
  · have hx := hxy.le.trans hy
    rw [max_eq_right hx, max_eq_right hy, max_eq_left (neg_nonneg.mpr hx),
      max_eq_left (neg_nonneg.mpr hy)]
    exact add_lt_add_right (mul_lt_mul_of_neg_left (neg_lt_neg hxy) hb) _
  rcases le_total 0 x with hx | hx
  · rw [max_eq_left hx, max_eq_left hy, max_eq_right (neg_nonpos.mpr hx),
      max_eq_right (neg_nonpos.mpr hy)]
    linarith [mul_lt_mul_of_pos_left hxy ha]
  · rw [max_eq_right hx, max_eq_left hy, max_eq_left (neg_nonneg.mpr hx),
      max_eq_right (neg_nonpos.mpr hy)]
    rcases lt_or_eq_of_le hx with hx' | hx'
    · linarith [mul_neg_of_neg_of_pos hb (neg_pos.mpr hx'), mul_nonneg ha.le hy]
    · subst x
      linarith [mul_pos ha hxy]

theorem neuron_injective {z a b : ℝ} (h : a*b < 0) :
    Function.Injective (neuron z a b) := by
  rcases mul_neg_iff.mp h with ⟨ha,hb⟩ | ⟨ha,hb⟩
  · exact (increasing ha hb).injective
  · intro x y eq
    apply (increasing (z := -z) (neg_pos.mpr ha) (neg_neg_of_pos hb)).injective
    unfold neuron at eq ⊢
    linarith

/-- Learning criterion. Beating the best non-opposing worst-pair loss
is equivalent to opposite signs of the two learned input weights. No
choice of polarity or relative magnitude has been imposed. -/
theorem neuron_iff {d : ℝ} (hd : 0 < d) (z a b : ℝ) :
    ¬ BadPair (neuron z a b) d ↔ a*b < 0 := by
  constructor
  · intro ok
    have hc : ContinuousOn (neuron z a b) (Set.Icc (-d) d) := by
      unfold neuron
      fun_prop
    have h := small_loss_forces_opposition hd hc ok
    unfold Opposes neuron at h
    simp only [neg_neg, neg_zero, max_self, max_eq_left hd.le,
      max_eq_right (neg_nonpos.mpr hd.le), mul_zero, add_zero] at h
    rcases h with ⟨lb,ra⟩ | ⟨la,rb⟩
    · exact mul_neg_of_pos_of_neg (by nlinarith : 0 < a) (by nlinarith : b < 0)
    · exact mul_neg_of_neg_of_pos (by nlinarith : a < 0) (by nlinarith : 0 < b)
  · rintro h ⟨x, _, y, _, eq, t, _, bad⟩
    have xy : x = y := neuron_injective h eq
    subst y
    linarith [loss_bound x x t, show |x-x| = 0 by simp]

end
end DecisionMemory
