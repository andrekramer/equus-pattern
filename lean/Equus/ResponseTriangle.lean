import Equus.DecisionMemory
import Equus.TwoQuestions

/-!
# How much of the uncertainty can one label resolve?

Here p is the model's own predictive probability, B its evidence mass
and M its margin. The two possible updates are the existing count rule.
The area uses predictive weights 1-p and p. The final comparison uses
a different experiment, two independent labels at a fixed true rate q.
-/

namespace DecisionMemory
noncomputable section
open Equus Equus.TwoQuestions

def ResponseSafe (K r s : ℝ) (m : ℕ) : Prop :=
  ∃ E : Coords 4 → Coords m, Continuous E ∧
    Lossless (fun x : {v // Valid K v} => E x.val)
      (fun x => (tests r s).mulVecLin x.val)

theorem response_safe_iff (K r s : ℝ) (m : ℕ) :
    ResponseSafe K r s m ↔ CanRecord K r s m := by
  simp only [ResponseSafe, lossless_iff]
  constructor
  · rintro ⟨E, hc, act, ok⟩
    exact ⟨E, act, hc, fun x hx => ok ⟨x,hx⟩⟩
  · rintro ⟨E, act, hc, ok⟩
    exact ⟨E, hc, act, fun x => ok x.val x.property⟩

/-- Direction and response now and later, allowing ties. -/
theorem response_dimensions (K r s : ℝ) (hK : 0 < K) (m : ℕ) :
    ResponseSafe K r s m ↔ (if r = s then 2 else 4) ≤ m := by
  rw [response_safe_iff]
  split_ifs with h
  · subst s
    exact two_coordinates K r hK m
  · exact four_coordinates K r s hK h m

theorem label_step (M B y : ℝ) (hb : 0 ≤ B) :
    post M B y = pre M B + (y-pre M B)*(1/(3+B)) := by
  unfold post pre
  have h₂ : 2+B ≠ 0 := by linarith
  have h₃ : 3+B ≠ 0 := by linarith
  field_simp
  ring

def labelArea (M B : ℝ) : ℝ :=
  let p := pre M B
  let l := post M B 0
  let h := post M B 1
  (h-l) * TriangleValue.gain l p h p p / 2

/-- The model's one-label value area is the perfect area times the
square of the model's response to a label. -/
theorem label_area (M B : ℝ) (valid : |M| ≤ B) :
    labelArea M B = pre M B * (1-pre M B) * (1/(3+B))^2 := by
  have hb : 0 ≤ B := (abs_nonneg _).trans valid
  obtain ⟨mn,mp⟩ := abs_le.mp valid
  have hp : 0 ≤ pre M B := div_nonneg (by linarith) (by linarith)
  have hp' : pre M B ≤ 1 := by
    unfold pre
    rw [div_le_iff₀ (by linarith)]
    linarith
  have hg : 0 ≤ 1/(3+B) := by positivity
  have l : post M B 0 ≤ pre M B := by
    rw [label_step M B 0 hb]
    exact add_le_of_nonpos_right (mul_nonpos_of_nonpos_of_nonneg (by linarith) hg)
  have h : pre M B ≤ post M B 1 := by
    rw [label_step M B 1 hb]
    exact le_add_of_nonneg_right (mul_nonneg (sub_nonneg.mpr hp') hg)
  have mean : pre M B = (1-pre M B)*post M B 0 + pre M B*post M B 1 := by
    rw [label_step M B 0 hb, label_step M B 1 hb]
    ring
  unfold labelArea
  dsimp only
  rw [TriangleValue.triangle_area mean l h, label_step M B 0 hb, label_step M B 1 hb]
  ring

theorem balanced_area (B : ℝ) (hb : 0 ≤ B) :
    labelArea 0 B = (1/(3+B))^2 / 4 := by
  have p : pre 0 B = 1/2 := by
    unfold pre
    rw [div_eq_iff (by linarith)]
    ring
  rw [label_area 0 B (by simpa using hb), p]
  ring

/-- With independent labels at fixed true rate q, model-implied triangle
area and actual Brier improvement are different quantities. -/
theorem assessed_gain (B q : ℝ) (hb : 0 ≤ B) :
    gain (1/(3+B)) q = 2*(1/(3+B))*(q-1/2)^2 - labelArea 0 B := by
  rw [gain_formula, balanced_area B hb]
  ring

/-- Fast evidence halves and slow evidence is retained. Masses 38+2
and 2+38 become 21 and 39. The larger triangle goes with a worse update. -/
theorem larger_area_can_hurt (q : ℝ) (hq : q = 7/16 ∨ q = 9/16) :
    labelArea 0 39 < labelArea 0 21 ∧
    gain (1/(3+21)) q < 0 ∧ 0 < gain (1/(3+39)) q := by
  constructor
  · rw [balanced_area 39 (by norm_num), balanced_area 21 (by norm_num)]
    norm_num
  · have h := opposite_choices 1 q (by norm_num) le_rfl hq
    norm_num at h ⊢
    exact h

end
end DecisionMemory
