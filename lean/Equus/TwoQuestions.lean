import Equus.Pitch

/-!
# What does it take to predict a learner's response?

An extension of Equus for one fixed cell. There are two banks, fast and slow.
Each has a signed evidence margin and a nonnegative mass at least as large as
the absolute margin. The two prior counts are both 1. No intervening reviews.

Coordinates are (fast margin, slow margin, K - fast mass, K - slow mass).
K > 0 is a reference mass per bank. The origin is an *interior* balanced cell.
The encoder is continuous on ambient coordinates, with correctness required
only for admissible states. Its values away from these states are never used.
-/
namespace Equus.TwoQuestions

def Valid (K : ℝ) (x : Coords 4) : Prop :=
  |x 0| ≤ K - x 2 ∧ |x 1| ≤ K - x 3

/-- The four cues ask for direction at each of two times, then for the
response to a label relative to the reference cell at those same times. -/
def tests (r t : ℝ) : Cues 4 4 :=
  !![1, 1, 0, 0; r, t, 0, 0; 0, 0, 1, 1; 0, 0, r, t]

theorem scores (r t : ℝ) (x : Coords 4) :
    (tests r t).mulVecLin x =
      ![x 0 + x 1, r*x 0 + t*x 1, x 2 + x 3, r*x 2 + t*x 3] := by
  ext i
  fin_cases i <;> simp [tests, Matrix.mulVec, dotProduct, Fin.sum_univ_four]

/-- Pre-label probability and immediate post-label probability at fixed mass.
The signed margin is M, the mass B. -/
noncomputable def pre (M B : ℝ) : ℝ := (1 + (B + M)/2)/(2+B)
noncomputable def post (M B y : ℝ) : ℝ := (1 + (B + M)/2 + y)/(3+B)

theorem direction (M B : ℝ) (h : 0 ≤ B) :
    (1/2 < pre M B ↔ 0 < M) ∧ (pre M B < 1/2 ↔ M < 0) := by
  unfold pre
  rw [div_lt_div_iff₀ (by norm_num) (by linarith),
      div_lt_div_iff₀ (by linarith) (by norm_num)]
  constructor <;> constructor <;> intro <;> linarith

theorem gap (M B : ℝ) : post M B 1 - post M B 0 = 1/(3+B) := by
  unfold post
  rw [← sub_div]
  ring

/-- Positive response score means a wider gap between the two posteriors.
Use a=b=1 for the present, a=r and b=t for the delayed reading. -/
theorem response (K a b F S M : ℝ) (hK : 0 < K) (ha : 0 ≤ a) (hb : 0 ≤ b)
    (hF : 0 ≤ F) (hS : 0 ≤ S) :
    let B := a*F + b*S
    let G := post M B 1 - post M B 0
    let refGap := 1/(3+(a+b)*K)
    let score := a*(K-F) + b*(K-S)
    (refGap < G ↔ 0 < score) ∧ (G < refGap ↔ score < 0) := by
  dsimp only
  rw [gap, div_lt_div_iff₀ (by positivity) (by positivity),
      div_lt_div_iff₀ (by positivity) (by positivity)]
  constructor <;> constructor <;> intro <;> linarith

/-- Either answer is permitted at equality. The cue arrives after encoding. -/
def CanRecord (K r t : ℝ) (m : ℕ) : Prop :=
  ∃ (encode : Coords 4 → Coords m) (act : Coords m → Fin 4 → Bool),
    Continuous encode ∧ ∀ x, Valid K x → ∀ i,
    (0 < (tests r t).mulVecLin x i → act (encode x) i = true) ∧
    ((tests r t).mulVecLin x i < 0 → act (encode x) i = false)

/-- Shrink any input into a neighbourhood of the balanced reference.
A common positive scale preserves all signs. -/
private theorem unrestricted (K r t : ℝ) (hK : 0 < K) (m : ℕ) :
    CanRecord K r t m ↔ CanRetain (tests r t) m := by
  constructor
  · rintro ⟨E, act, hc, ok⟩
    let s : Coords 4 → ℝ := fun x => K / (2 * (1 + ‖x‖))
    have hs : ∀ x, 0 < s x := by intro x; dsimp [s]; positivity
    have cont : Continuous s := by
      unfold s
      exact continuous_const.div (by fun_prop) (fun x => by positivity)
    refine ⟨fun x => E (s x • x), act, hc.comp (cont.smul continuous_id), ?_⟩
    intro x i
    have bound (j : Fin 4) : |(s x • x) j| < K/2 := by
      have hj : |x j| ≤ ‖x‖ := by simpa [Real.norm_eq_abs] using norm_le_pi_norm x j
      rw [Pi.smul_apply, smul_eq_mul, abs_mul, abs_of_pos (hs x)]
      unfold s
      rw [div_mul_eq_mul_div, div_lt_div_iff₀ (by positivity) (by norm_num)]
      nlinarith [mul_le_mul_of_nonneg_left hj hK.le]
    have inside : Valid K (s x • x) := by
      constructor
      · linarith [bound 0, bound 2, le_abs_self ((s x • x) 2)]
      · linarith [bound 1, bound 3, le_abs_self ((s x • x) 3)]
    have hi := ok _ inside i
    rw [map_smul, Pi.smul_apply, smul_eq_mul] at hi
    exact ⟨fun h => hi.1 (mul_pos (hs x) h), fun h => hi.2 (mul_neg_of_pos_of_neg (hs x) h)⟩
  · rintro ⟨E, act, hc, ok⟩
    exact ⟨E, act, hc, fun x _ => ok x⟩

private theorem independent {r t : ℝ} (hne : r ≠ t) :
    (tests r t).rank = 4 := by
  have pair {a b c d : ℝ} (u : a+b = c+d) (v : r*a+t*b = r*c+t*d) :
      a = c ∧ b = d := by
    have h : (r-t)*(a-c) = 0 := by linear_combination v - t * u
    have eq := sub_eq_zero.mp ((mul_eq_zero.mp h).resolve_left (sub_ne_zero.mpr hne))
    exact ⟨eq, by linarith⟩
  have inj : Function.Injective (tests r t).mulVecLin := by
    intro x y h
    rw [scores, scores] at h
    have a := pair (congrFun h 0) (congrFun h 1)
    have b := pair (congrFun h 2) (congrFun h 3)
    ext i
    fin_cases i
    · exact a.1
    · exact a.2
    · exact b.1
    · exact b.2
  rw [Matrix.rank, LinearMap.finrank_range_of_inj inj]
  simp

/-- Main result. Retaining enough to answer whichever of the four binary
questions arrives requires and suffices to have four continuous coordinates. -/
theorem four_coordinates (K r t : ℝ) (hK : 0 < K) (hne : r ≠ t) (m : ℕ) :
    CanRecord K r t m ↔ 4 ≤ m := by
  rw [unrestricted K r t hK, canRetain_iff_rank_le, independent hne]

/-- Control. Equal rates make both delayed rows redundant. -/
theorem two_coordinates (K r : ℝ) (hK : 0 < K) (m : ℕ) :
    CanRecord K r r m ↔ 2 ≤ m := by
  let pool : Cues 2 4 := !![1, 1, 0, 0; 0, 0, 1, 1]
  let read : Cues 4 2 := !![1, 0; r, 0; 0, 1; 0, r]
  let put : Cues 4 2 := !![1, 0; 0, 0; 0, 1; 0, 0]
  let pick : Cues 2 4 := !![1, 0, 0, 0; 0, 0, 1, 0]
  have factor : tests r r = read * pool := by
    ext i j
    fin_cases i <;> fin_cases j <;>
      simp [tests, read, pool, Matrix.mul_apply, Fin.sum_univ_two]
  have recover : pick * tests r r * put = (1 : Cues 2 2) := by
    ext i j
    fin_cases i <;> fin_cases j <;>
      simp [pick, put, tests, Matrix.mul_apply, Fin.sum_univ_four]
  have rank : (tests r r).rank = 2 := by
    apply le_antisymm
    · rw [factor]
      exact (Matrix.rank_mul_le_left _ _).trans read.rank_le_width
    · have h := (Matrix.rank_mul_le_left (pick * tests r r) put).trans
          (Matrix.rank_mul_le_right pick (tests r r))
      rw [recover, Matrix.rank_one, Fintype.card_fin] at h
      exact h
  rw [unrestricted K r r hK, canRetain_iff_rank_le, rank]

/-- A separate decision problem. Forecast with probability p against a fresh
Bernoulli(q) label, using the binary Brier convention (p - y)^2. -/
noncomputable def risk (p q : ℝ) := q * (p - 1)^2 + (1-q) * p^2

/-- At a balanced forecast, accept one training label and apply the prescribed
update, or skip it. Training and assessment labels are independent given q. -/
noncomputable def gain (g q : ℝ) :=
  risk (1/2) q - (q * risk (1/2 + g/2) q + (1-q) * risk (1/2 - g/2) q)

theorem balanced_update (B : ℝ) (h : 0 ≤ B) (y : ℝ) :
    post 0 B y = 1/2 + (y-1/2) * (1/(3+B)) := by
  unfold post
  have hn : 3 + B ≠ 0 := by linarith
  field_simp
  ring

theorem gain_formula (g q : ℝ) : gain g q = g * (2*(q-1/2)^2 - g/4) := by
  unfold gain risk
  ring

/-- Both possible hidden biases give the same decision. -/
theorem update_choice (g q : ℝ) (hg : 0 < g) (hq : q = 7/16 ∨ q = 9/16) :
    (0 < gain g q ↔ g < 1/32) ∧ (gain g q < 0 ↔ 1/32 < g) := by
  have neg (x : ℝ) : g*x < 0 ↔ x < 0 := by
    constructor
    · intro h
      by_contra! hx
      exact (not_lt_of_ge (mul_nonneg hg.le hx)) h
    · exact mul_neg_of_pos_of_neg hg
  rw [gain_formula, mul_pos_iff_of_pos_left hg, neg]
  rcases hq with rfl | rfl <;> constructor <;> constructor <;> intro <;> linarith

/-- After a delay that halves fast evidence and retains at least 90% of slow
evidence, the prescribed update hurts one balanced cell and helps the other. -/
theorem opposite_choices (t q : ℝ) (lo : 9/10 ≤ t) (hi : t ≤ 1)
    (hq : q = 7/16 ∨ q = 9/16) :
    gain (1/(3+38/2+2*t)) q < 0 ∧ 0 < gain (1/(3+2/2+38*t)) q := by
  have ht : 0 < t := by linarith
  constructor
  · apply (update_choice _ _ (by positivity) hq).2.mpr
    rw [div_lt_div_iff₀ (by norm_num) (by positivity)]
    linarith
  · apply (update_choice _ _ (by positivity) hq).1.mpr
    rw [div_lt_div_iff₀ (by positivity) (by norm_num)]
    linarith

end Equus.TwoQuestions
