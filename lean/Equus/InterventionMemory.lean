import Equus.Observability
import Equus.Observation
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Tactic.NormNum.NatLog

/-!
# Memory for a quarter turn and a choice of interventions

Save one record of (q,p) before the question is known. Ask for the sign
of q now, or of -p + u after the turn, with u supplied to the decoder.
The k allowed offsets are 0,...,k-1. Thus k = 0 asks only about today,
k = 1 adds the passive turn and k = 2 also allows a unit intervention.

Both models use CanJudge, so either reply is allowed at zero. Only the
real-coordinate model requires continuity of the encoder.
-/

namespace Equus.InterventionMemory
noncomputable section

open Observability

/-- The present question is none. A later question specifies the offset. -/
def score (k : ℕ) (s : Coords 2) : Option (Fin k) → ℝ
  | none => s 0
  | some u => (u.val : ℝ) - s 1

/-- The offset acts on the position read out after the same quarter turn
as in Equus.Observability. -/
theorem after_turn (k : ℕ) (s : Coords 2) (u : Fin k) :
    score k s (some u) = reading turn position s 1 0 + (u.val : ℝ) := by
  simp [score, reading, state, turn, position, Matrix.mulVec, dotProduct,
    Fin.sum_univ_two, sub_eq_add_neg, add_comm]

def ContinuousRecord (k m : ℕ) : Prop :=
  ∃ save : Coords 2 → Coords m, Continuous save ∧ CanJudge save (score k)

/-- Any finite alphabet, with an unrestricted encoder. -/
def FiniteRecord (k : ℕ) (R : Type) : Prop :=
  ∃ save : Coords 2 → R, CanJudge save (score k)

/-- A record is a word of exactly b bits. -/
def BitRecord (k b : ℕ) : Prop := FiniteRecord k (Fin b → Bool)

/-- The zero-offset questions already require both coordinates. Adding
further known offsets costs no extra continuous coordinates. -/
theorem dimensions (k m : ℕ) :
    ContinuousRecord k m ↔ (if k = 0 then 1 else 2) ≤ m := by
  constructor
  · rintro ⟨save, hc, act, good⟩
    split
    · apply (one_beat m).mp
      refine ⟨save, hc, fun r _ _ => act r none, ?_⟩
      intro s t i
      fin_cases t
      fin_cases i
      simpa [score, reading, state, position, Matrix.mulVec, dotProduct, Fin.sum_univ_two]
        using good s none
    · rename_i hk
      let zero : Fin k := ⟨0, Nat.pos_of_ne_zero hk⟩
      apply (two_or_more 2 m le_rfl).mp
      refine ⟨save, hc, fun r t _ => act r (if t.val = 0 then none else some zero), ?_⟩
      intro s t i
      fin_cases i
      fin_cases t
      · simpa [score, reading, state, position, Matrix.mulVec, dotProduct, Fin.sum_univ_two]
          using good s none
      · simpa [score, zero, reading, state, turn, position, Matrix.mulVec, dotProduct,
          Fin.sum_univ_two] using good s (some zero)
  · intro hm
    let save : Coords 2 → Coords m := fun s j => if j.val = 0 then s 0 else s 1
    refine ⟨save, continuous_pi fun j => ?_, (canJudge_iff _ _).mpr ?_⟩
    · by_cases h : j.val = 0
      · simpa [save, h] using (continuous_apply (0 : Fin 2) : Continuous fun s : Coords 2 => s 0)
      · simpa [save, h] using (continuous_apply (1 : Fin 2) : Continuous fun s : Coords 2 => s 1)
    · rintro ⟨x, y, q, same, pos, neg⟩
      cases q with
      | none =>
        have eq : x 0 = y 0 := congrFun same ⟨0, by split at hm <;> omega⟩
        simp only [score] at pos neg
        exact (not_lt_of_ge eq.le) (neg.trans pos)
      | some u =>
        have hk : k ≠ 0 := (lt_of_le_of_lt (Nat.zero_le u.val) u.isLt).ne'
        rw [if_neg hk] at hm
        have eq : x 1 = y 1 := congrFun same ⟨1, hm⟩
        simp only [score, eq] at pos neg
        exact (lt_asymm pos neg)

/-! ## How many distinct records? -/

/-- Count the thresholds strictly below p. This breaks ties consistently. -/
private def below (k : ℕ) (p : ℝ) : Finset (Fin k) :=
  Finset.univ.filter fun u => (u.val : ℝ) < p

private def code (k : ℕ) (s : Coords 2) : Bool × Fin (k + 1) :=
  (decide (0 < s 0), ⟨(below k (s 1)).card, Nat.lt_succ_of_le (card_finset_fin_le _)⟩)

/-- Crossing a threshold strictly increases the count, hence changes the code. -/
private theorem code_works (k : ℕ) : CanJudge (code k) (score k) := by
  apply (canJudge_iff _ _).mpr
  rintro ⟨x, y, q, same, pos, neg⟩
  cases q with
  | none =>
    have eq := congrArg Prod.fst same
    simp only [score] at pos neg
    simp [code, pos, not_lt_of_gt neg] at eq
  | some u =>
    have hx : x 1 < (u.val : ℝ) := sub_pos.mp pos
    have hy : (u.val : ℝ) < y 1 := sub_neg.mp neg
    have ss : below k (x 1) ⊂ below k (y 1) := by
      constructor
      · intro v hv
        simp only [below, Finset.mem_filter, Finset.mem_univ, true_and] at hv ⊢
        exact hv.trans (hx.trans hy)
      · intro back
        have bad := back (show u ∈ below k (y 1) by simp [below, hy])
        exact (not_lt_of_gt hx) (by simpa [below] using bad)
    exact (Finset.card_lt_card ss).ne (congrArg (fun r => r.2.val) same)

/-- Pick one point in each open region, avoiding ties on every question. -/
private def sample {k : ℕ} (a : Bool × Fin (k + 1)) : Coords 2 :=
  ![if a.1 then 1 else -1, (a.2.val : ℝ) - 1/2]

/-- Any correct encoder must separate the samples, even if its decoder
resolves the ties differently from the explicit code above. -/
private theorem separate {k : ℕ} {R : Type} {save : Coords 2 → R}
    (works : CanJudge save (score k)) :
    Function.Injective (fun a : Bool × Fin (k + 1) => save (sample a)) := by
  have noConflict := (canJudge_iff _ _).mp works
  have distinct {a b : Bool × Fin (k + 1)} (lt : a.2.val < b.2.val)
      (same : save (sample a) = save (sample b)) : False := by
    let u : Fin k := ⟨a.2.val, by omega⟩
    have gap : (a.2.val : ℝ) + 1 ≤ (b.2.val : ℝ) := by
      exact_mod_cast (show a.2.val + 1 ≤ b.2.val from lt)
    apply noConflict
    refine ⟨sample a, sample b, some u, same, ?_, ?_⟩
    · simp [score, sample, u]
    · simp [score, sample, u]
      linarith
  obtain ⟨act, good⟩ := works
  have first (a : Bool × Fin (k + 1)) : act (save (sample a)) none = a.1 := by
    rcases a with ⟨b, i⟩
    cases b
    · exact (good _ none).2 (by norm_num [score, sample])
    · exact (good _ none).1 (by norm_num [score, sample])
  intro a b same
  change save (sample a) = save (sample b) at same
  apply Prod.ext
  · exact (first a).symm.trans ((congrArg (fun z => act z none) same).trans (first b))
  · apply Fin.ext
    exact le_antisymm (le_of_not_gt fun h => distinct h same.symm)
      (le_of_not_gt fun h => distinct h same)

/-- Two present signs and k+1 possible regions for the tendency. -/
theorem records (k : ℕ) (R : Type) [Fintype R] :
    FiniteRecord k R ↔ 2 * (k + 1) ≤ Fintype.card R := by
  constructor
  · rintro ⟨save, works⟩
    simpa using Fintype.card_le_of_injective _ (separate works)
  · intro enough
    obtain ⟨e⟩ : Nonempty ((Bool × Fin (k + 1)) ↪ R) :=
      Function.Embedding.nonempty_of_card_le (by simpa using enough)
    refine ⟨e ∘ code k, (canJudge_iff _ _).mpr ?_⟩
    rintro ⟨x, y, i, same, pos, neg⟩
    exact (canJudge_iff _ _).mp (code_works k) ⟨x, y, i, e.injective same, pos, neg⟩

theorem bits (k b : ℕ) : BitRecord k b ↔ Nat.clog 2 (2 * (k + 1)) ≤ b := by
  rw [BitRecord, records, Nat.clog_le_iff_le_pow (by decide : 1 < 2)]
  simp

/-- Exact thresholds for the three tasks in the essay, in the order
present only, passive turn, and turn with optional unit intervention. -/
theorem quarter_turn (m b : ℕ) :
    ((ContinuousRecord 0 m ↔ 1 ≤ m) ∧ (BitRecord 0 b ↔ 1 ≤ b)) ∧
    ((ContinuousRecord 1 m ↔ 2 ≤ m) ∧ (BitRecord 1 b ↔ 2 ≤ b)) ∧
    ((ContinuousRecord 2 m ↔ 2 ≤ m) ∧ (BitRecord 2 b ↔ 3 ≤ b)) := by
  norm_num [dimensions, bits]

/-- If the offset stays hidden even when the next sign is requested,
the complete initial pair is insufficient. Both cases have p = 1/2. -/
theorem hidden_offset :
    ¬ CanJudge (Prod.fst : Coords 2 × Fin 2 → Coords 2)
      (fun x (_ : Unit) => score 2 x.1 (some x.2)) := by
  rw [canJudge_iff, not_not]
  refine ⟨(![1, 1/2], 1), (![1, 1/2], 0), (), rfl, ?_, ?_⟩ <;> norm_num [score]

end
end Equus.InterventionMemory

#print axioms Equus.InterventionMemory.after_turn
#print axioms Equus.InterventionMemory.dimensions
#print axioms Equus.InterventionMemory.records
#print axioms Equus.InterventionMemory.bits
#print axioms Equus.InterventionMemory.quarter_turn
#print axioms Equus.InterventionMemory.hidden_offset
