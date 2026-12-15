import Equus.Observation
import Equus.TriangleValue
import Equus.OppositeCodes

/-!
# Equus, the price of a merged pair, and the one-coordinate result

Two equally likely histories give the same record. In history x the
two actions pay 2 * score(x,i) or 0. The index i arrives after encoding.
This is a family of two-point tests, not a claim about the frequency of
histories in a training set. All scores are allowed, including ties.
-/

namespace DecisionMemory

open Equus
noncomputable section

/-- Expected payoff lost when two equally likely cases must share an action. -/
def loss (a b : ℝ) := (|a| + |b| - |a + b|) / 2

theorem loss_payoff (a b : ℝ) :
    loss a b = (max 0 (2*a) + max 0 (2*b))/2 - max 0 (a+b) := by
  have mx (x : ℝ) : max 0 (2*x) = x + |x| := by
    rcases le_total 0 x with h | h
    · rw [abs_of_nonneg h, max_eq_right (by linarith)]
      ring
    · rw [abs_of_nonpos h, max_eq_left (by linarith)]
      ring
  have pooled : max 0 (a+b) = (a+b+|a+b|)/2 := by
    rcases le_total 0 (a+b) with h | h
    · rw [abs_of_nonneg h, max_eq_right h]
      ring
    · rw [abs_of_nonpos h, max_eq_left h]
      ring
  rw [loss, mx, mx, pooled]
  ring

/-- A height of the earlier triangle, with neither history privileged. -/
theorem loss_triangle (q r t : ℝ) :
    loss (q-t) (r-t) = TriangleValue.gain q ((q+r)/2) r (1/2) t := by
  simp only [loss, TriangleValue.gain, TriangleValue.area_eq]
  rw [show (q+r)/2-t = (q-t+(r-t))/2 by ring, abs_div, abs_of_pos (by norm_num : (0:ℝ)<2)]
  ring

theorem loss_nonneg (a b : ℝ) : 0 ≤ loss a b := by
  unfold loss
  linarith [abs_add_le a b]

theorem loss_comm (a b : ℝ) : loss a b = loss b a := by
  unfold loss
  rw [add_comm a b, add_comm |a| |b|]

theorem loss_cross {a b : ℝ} (ha : 0 ≤ a) (hb : b ≤ 0) :
    loss a b = min a (-b) := by
  rw [loss, abs_of_nonneg ha, abs_of_nonpos hb]
  rcases le_total (a+b) 0 with h | h
  · rw [abs_of_nonpos h, min_eq_left (by linarith)]
    ring
  · rw [abs_of_nonneg h, min_eq_right (by linarith)]
    ring

theorem loss_pos_iff (a b : ℝ) :
    0 < loss a b ↔ (0 < a ∧ b < 0) ∨ (0 < b ∧ a < 0) := by
  rcases le_total 0 a with ha | ha <;> rcases le_total 0 b with hb | hb
  · rw [loss, abs_of_nonneg ha, abs_of_nonneg hb, abs_of_nonneg (add_nonneg ha hb)]
    simp [not_lt.mpr ha, not_lt.mpr hb]
  · rw [loss_cross ha hb, lt_min_iff]
    simp [not_lt.mpr ha]
  · rw [loss_comm, loss_cross hb ha, lt_min_iff]
    simp [not_lt.mpr hb]
  · rw [loss, abs_of_nonpos ha, abs_of_nonpos hb, abs_of_nonpos (add_nonpos ha hb)]
    simp [not_lt.mpr ha, not_lt.mpr hb]

variable {X Y I : Type*}

/-- All two-point tests on a common record have zero decision cost. -/
def Lossless (record : X → Y) (score : X → I → ℝ) : Prop :=
  ∀ x y, record x = record y → ∀ i, loss (score x i) (score y i) = 0

theorem lossless_iff (record : X → Y) (score : X → I → ℝ) :
    Lossless record score ↔ CanJudge record score := by
  rw [canJudge_iff]
  constructor
  · rintro h ⟨x, y, i, same, pos, neg⟩
    exact (ne_of_gt ((loss_pos_iff _ _).mpr (.inl ⟨pos, neg⟩))) (h x y same i)
  · intro no x y same i
    apply le_antisymm _ (loss_nonneg _ _)
    by_contra! pos
    rcases (loss_pos_iff _ _).mp pos with h | h
    · exact no ⟨x, y, i, same, h.1, h.2⟩
    · exact no ⟨y, x, i, same.symm, h.1, h.2⟩

variable {k a b o : ℕ}

/-- Equus's original minimum now prices the elimination of all pair losses. -/
theorem rank_cost (B : Cues b k) (m : ℕ) :
    (∃ E : Coords k → Coords m, Continuous E ∧ Lossless E B.mulVecLin) ↔
      B.rank ≤ m := by
  simp only [lossless_iff]
  rw [← canRetain_iff_rank_le]
  constructor
  · rintro ⟨E, hc, act, ok⟩
    exact ⟨E, act, hc, ok⟩
  · rintro ⟨E, act, hc, ok⟩
    exact ⟨E, hc, act, ok⟩

/-- With a fixed record, adding a supplement costs the rank increment. -/
theorem supplement_cost (A : Cues a k) (B : Cues b k) (d : ℕ) :
    (∃ E : Coords k → Coords d, Continuous E ∧
      Lossless (fun x => (A.mulVecLin x, E x)) B.mulVecLin) ↔
      (A.fromRows B).rank - A.rank ≤ d := by
  simp only [lossless_iff]
  rw [← canSupplement_iff]
  constructor
  · rintro ⟨E, hc, act, ok⟩
    exact ⟨E, fun a e => act (a, e), hc, ok⟩
  · rintro ⟨E, act, hc, ok⟩
    exact ⟨E, hc, fun z => act z.1 z.2, ok⟩

/-- An observation-only supplement can eliminate every loss precisely
when the questions were observable and the forgotten dimensions fit. -/
theorem observation_cost {O : Cues o k} {A : Cues a k} (B : Cues b k) (d : ℕ)
    (h : LinearMap.ker O.mulVecLin ≤ LinearMap.ker A.mulVecLin) :
    (∃ E : Coords o → Coords d, Continuous E ∧
      Lossless (fun x => (A.mulVecLin x, E (O.mulVecLin x))) B.mulVecLin) ↔
      missingDim O B = 0 ∧ forgottenDim O A B ≤ d := by
  simp only [lossless_iff]
  exact canSaveFrom_iff B d h

/-- With unrestricted later probability thresholds, each pair's peak
loss is half the posterior separation. -/
theorem midpoint_loss (q r : ℝ) :
    loss (q - (q+r)/2) (r - (q+r)/2) = |q-r|/2 := by
  have h : r - (q+r)/2 = -(q - (q+r)/2) := by ring
  rw [loss, h, abs_neg, add_neg_cancel, abs_zero,
    show q - (q+r)/2 = (q-r)/2 by ring, abs_div, abs_of_pos (by norm_num : (0:ℝ)<2)]
  ring

abbrev Threshold := Set.Icc (0 : ℝ) 1
def margins (q : X → ℝ) (x : X) (t : Threshold) : ℝ := q x - t.val

theorem all_thresholds (record : X → Y) (q : X → ℝ) (hq : ∀ x, q x ∈ Set.Icc (0:ℝ) 1) :
    Lossless record (margins q) ↔ ∀ x y, record x = record y → q x = q y := by
  constructor
  · intro h x y same
    let t : Threshold := ⟨(q x + q y)/2,
      by constructor <;> linarith [(hq x).1, (hq y).1, (hq x).2, (hq y).2]⟩
    have eq := h x y same t
    change loss (q x - (q x+q y)/2) (q y - (q x+q y)/2) = 0 at eq
    rw [midpoint_loss] at eq
    exact sub_eq_zero.mp (abs_eq_zero.mp (by linarith : |q x-q y| = 0))
  · intro h x y same t
    unfold margins
    rw [h x y same]
    exact le_antisymm (not_lt.mp (by rw [loss_pos_iff]; grind)) (loss_nonneg _ _)

/-- The three labels required by OppositeCodes are now derived from the
decision problems. No task explicitly asks the reader to identify silence. -/
theorem lossless_opposition (record q : X → ℝ) (hq : ∀ x, q x ∈ Set.Icc (0:ℝ) 1)
    (ok : Lossless record (margins q)) (L R : ℝ → X) (same : L 0 = R 0)
    (cl : ContinuousOn (record ∘ L) (Set.Ici 0))
    (cr : ContinuousOn (record ∘ R) (Set.Ici 0))
    (down : ∀ x, 0 < x → q (L x) < q (L 0))
    (up : ∀ x, 0 < x → q (L 0) < q (R x))
    {x y : ℝ} (hx : 0 < x) (hy : 0 < y) :
    (record (L x) < record (L 0) ∧ record (L 0) < record (R y)) ∨
    (record (R y) < record (L 0) ∧ record (L 0) < record (L x)) := by
  have recover : q.FactorsThrough record := fun a b =>
    (all_thresholds record q hq).mp ok a b
  let f := Function.extend record q (fun _ => 0)
  have back (a : X) : f (record a) = q a := recover.extend_apply _ _
  let read : ℝ → ℤ := fun z =>
    if f z < q (L 0) then -1 else if q (L 0) < f z then 1 else 0
  have neutral : read (record (L 0)) = 0 := by simp [read, back]
  let low : OppositeCodes.Signal read (record (L 0)) (-1) :=
    { code := record ∘ L
      at_zero := rfl
      cont := cl
      active := by intro u hu; simp [read, back, down u hu]
      distinct := by rw [neutral]; norm_num }
  let high : OppositeCodes.Signal read (record (L 0)) 1 :=
    { code := record ∘ R
      at_zero := congrArg record same.symm
      cont := cr
      active := by intro u hu; simp [read, back, up u hu, not_lt.mpr (up u hu).le]
      distinct := by rw [neutral]; norm_num }
  exact OppositeCodes.opposite low high (by norm_num) hx hy

end
end DecisionMemory
