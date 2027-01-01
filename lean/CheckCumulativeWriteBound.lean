import Equus.CumulativeWriteBound

/-!
# 693 writes or 14?

Run `lake env lean CheckCumulativeWriteBound.lean` after `lake build Equus.CumulativeWriteBound`.
Both slots start at zero, the input is always one and the rate is 1/10.
-/

namespace Equus.Chevron.Check
noncomputable section
open Finset
open Set (Icc)

def equalRow : Fin 2 → ℝ := fun _ => 1/2
def gate : Fin 2 → ℝ := fun _ => 1/50

theorem two_slots (i : Fin 2) :
    equalRow ∈ stdSimplex ℝ (Fin 2) ∧ (∀ j, gate j ∈ Icc (0 : ℝ) 1) ∧
    mass equalRow gate = 1/50 ∧ route equalRow gate none = 49/50 ∧
    route equalRow gate (some i) = 1/100 ∧ conditional equalRow gate i = 1/2 := by
  norm_num [stdSimplex, Set.mem_Icc, conditional, route, mass, equalRow, gate, Fin.sum_univ_two]

/-- The adjacent powers suffice because the retained fraction decreases.
Prove strict inequalities on both sides, ruling out ties at half. -/
private theorem crossing {a : ℝ} {m : ℕ} (ha : a ∈ Icc (0 : ℝ) 1)
    (before : 1/2 < a ^ m) (after : a ^ (m + 1) < 1/2) (n : ℕ) :
    (n < m + 1 → 1 - a ^ n < 1/2) ∧ (m + 1 ≤ n → 1/2 < 1 - a ^ n) := by
  constructor
  · intro hn
    have h := pow_le_pow_of_le_one ha.1 ha.2 (Nat.le_of_lt_succ hn)
    linarith
  · intro hn
    have h := pow_le_pow_of_le_one ha.1 ha.2 hn
    linarith

-- Allow norm_num to evaluate both rational powers exactly in this proof.
set_option exponentiation.threshold 700 in
/-- Keep the gate's total. The slot gets 1/100 and retains 999/1000. -/
theorem admitted_crossing (i : Fin 2) (n : ℕ) :
    let value := memory (1/10) (fun _ => route equalRow gate (some i)) (fun _ => (1 : ℝ)) 0 n
    (n < 693 → value < 1/2) ∧ (693 ≤ n → 1/2 < value) := by
  dsimp only
  obtain ⟨_, _, _, _, hadmit, _⟩ := two_slots i
  rw [unit_writes, hadmit,
    show (1 : ℝ) - 1/10 * (1/100) = 999/1000 by norm_num]
  exact crossing (m := 692) (by norm_num [Set.mem_Icc]) (by norm_num) (by norm_num) n

/-- Renormalise the vote. The slot gets 1/2 and retains 19/20. -/
theorem conditional_crossing (i : Fin 2) (n : ℕ) :
    let value := memory (1/10) (fun _ => conditional equalRow gate i) (fun _ => (1 : ℝ)) 0 n
    (n < 14 → value < 1/2) ∧ (14 ≤ n → 1/2 < value) := by
  dsimp only
  obtain ⟨_, _, _, _, _, hvote⟩ := two_slots i
  rw [unit_writes, hvote,
    show (1 : ℝ) - 1/10 * (1/2) = 19/20 by norm_num]
  exact crossing (m := 13) (by norm_num [Set.mem_Icc]) (by norm_num) (by norm_num) n

/-- At rate 1/10, spending strictly less than five units of actual slot
weight keeps every exit within half a unit of zero. -/
theorem below_five {w : ℕ → ℝ} {n k : ℕ} (hw : ∀ t < n, w t ∈ Icc (0 : ℝ) 1)
    (hB : (∑ t ∈ range n, w t) < 5) (hk : k ≤ n) :
    memory (1/10) w (fun _ => (1 : ℝ)) 0 k < 1/2 := by
  have h := budget_at_exit (ρ := 1/10) (D := 1) (v := fun _ => (1 : ℝ)) (x := 0)
    (by norm_num [Set.mem_Icc]) hw (by norm_num) (by intros; norm_num) le_rfl hk
  rw [sub_zero, Real.norm_eq_abs] at h
  exact (le_abs_self _).trans_lt (h.trans_lt (by linarith))

/-- At 14 passes the conditional write exceeds the bound one would get
by charging it only the mass actually admitted by the gate. -/
theorem conditional_exceeds_mass_bound (i : Fin 2) :
    let admitted := ∑ _t ∈ range 14, mass equalRow gate
    let written := ∑ _t ∈ range 14, conditional equalRow gate i
    let value := memory (1/10) (fun _ => conditional equalRow gate i) (fun _ => (1 : ℝ)) 0 14
    admitted = 7/25 ∧ written = 7 ∧ 1 * (1/10) * admitted < ‖value - 0‖ := by
  obtain ⟨_, _, hz, _, _, hq⟩ := two_slots i
  dsimp only
  rw [hz, hq, sum_const, sum_const, card_range, sub_zero, Real.norm_eq_abs]
  have h := (conditional_crossing i 14).2 le_rfl
  rw [hq] at h
  refine ⟨by norm_num, by norm_num, ?_⟩
  exact lt_of_lt_of_le (lt_trans (by norm_num) h) (le_abs_self _)

end
end Equus.Chevron.Check

#print axioms Equus.Chevron.Check.two_slots
#print axioms Equus.Chevron.Check.admitted_crossing
#print axioms Equus.Chevron.Check.conditional_crossing
#print axioms Equus.Chevron.Check.below_five
#print axioms Equus.Chevron.Check.conditional_exceeds_mass_bound
