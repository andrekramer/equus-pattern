import Equus.NestedRecords
import Mathlib.Tactic.NormNum

/-!
# What is the first touch worth?

Fix the final display and call its closed doors 0 and 1, the open door 2.
A history is (first touch, car). Before seeing the opening all nine pairs
are equiprobable. The opening depends on the host. The observer only plays
on after a goat reveal. The two actions point to display doors 0 and 1.
-/

namespace Equus.MontyHall
noncomputable section
open NestedRecords GatePrice

abbrev Door := Fin 3
abbrev History := Door × Door

/-- True for an informed host. The random host can expose the car. -/
def opens (knows : Bool) (d : Door) (h : History) : ℝ :=
  if d = h.1 then 0
  else if knows then
    if d = h.2 then 0 else if h.1 = h.2 then 1/2 else 1
  else 1/2

theorem host_law (knows : Bool) (h : History) :
    (fun d => opens knows d h) ∈ stdSimplex ℝ Door := by
  constructor
  · intro d
    by_cases a : d = h.1 <;> by_cases b : d = h.2 <;> cases knows <;>
      simp [opens, a, b] <;> split <;> norm_num
  · obtain ⟨i, j⟩ := h
    cases knows <;> fin_cases i <;> fin_cases j <;>
      norm_num (config := { decide := true }) [opens, Fin.sum_univ_succ]

/-- Joint probability of the history and the host revealing a goat at d. -/
def joint (knows : Bool) (d : Door) (h : History) : ℝ :=
  if d = h.2 then 0 else (1/9) * opens knows d h

/-- Renaming every door together preserves the evidence. -/
theorem rename (e : Door ≃ Door) (knows : Bool) (d : Door) (h : History) :
    joint knows (e d) (e h.1, e h.2) = joint knows d h := by
  simp [joint, opens]

def mass (knows : Bool) (d : Door) : ℝ := ∑ h, joint knows d h

theorem view_mass (knows : Bool) (d : Door) :
    mass knows d = if knows then 1/3 else 2/9 := by
  cases knows <;> fin_cases d <;>
    norm_num (config := { decide := true }) [mass, joint, opens,
      Fintype.sum_prod_type, Fin.sum_univ_succ]

theorem retained (knows : Bool) :
    ∑ d, mass knows d = if knows then 1 else 2/3 := by
  cases knows <;> norm_num (config := { decide := true }) [view_mass, Fin.sum_univ_succ]

/-- Condition on the actual observation, including that door 2 showed a goat. -/
def posterior (knows : Bool) (h : History) : ℝ := joint knows 2 h / mass knows 2

theorem distribution (knows : Bool) : posterior knows ∈ stdSimplex ℝ History := by
  constructor
  · intro h
    apply div_nonneg
    · unfold joint
      split
      · exact le_rfl
      · exact mul_nonneg (by norm_num) ((host_law knows h).1 2)
    · rw [view_mass]
      cases knows <;> norm_num
  · unfold posterior
    rw [← Finset.sum_div, show ∑ h, joint knows 2 h = mass knows 2 from rfl, view_mass]
    cases knows <;> norm_num

def erased (_ : History) := ()
def touch : History → Door := Prod.fst
def lose (d : Door) (h : History) : ℝ := if d = h.2 then 0 else 1

/-- Compute the two best achievable loss rates from the host rule, without
putting stick/switch probabilities into the model. -/
theorem minima (knows : Bool) :
    best erased (posterior knows) (lose 0) (lose 1) = 1/2 ∧
    best touch (posterior knows) (lose 0) (lose 1) = if knows then 1/3 else 1/2 := by
  cases knows <;>
    norm_num (config := { decide := true }) [best, pool, avg, cell, erased, touch, lose, posterior,
      view_mass, joint, opens, Fintype.sum_prod_type, Fin.sum_univ_succ, min_def]

/-- The first touch is a refinement of the identical final view. -/
theorem first_touch_price (knows : Bool) :
    value erased touch (posterior knows) (lose 0) (lose 1) =
      if knows then 1/6 else 0 := by
  rw [value, (minima knows).1, (minima knows).2]
  cases knows <;> norm_num

/-- The probability of pointing to door 1 when choosing the other mark. -/
def other (d : Door) : ℝ := if d = 0 then 1 else 0

theorem other_optimal (knows : Bool) :
    cost touch (posterior knows) (lose 0) (lose 1) other =
      best touch (posterior knows) (lose 0) (lose 1) := by
  rw [(minima knows).2]
  cases knows <;>
    norm_num (config := { decide := true }) [cost, gateCost, avg, other, touch, lose, posterior,
      view_mass, joint, opens, Fintype.sum_prod_type, Fin.sum_univ_succ]

/-- Even a randomised decision based on the first mark cannot save more. -/
theorem saving_bound (knows : Bool) {g : Door → ℝ} (hg : ∀ i, g i ∈ Set.Icc (0 : ℝ) 1) :
    1/2 - cost touch (posterior knows) (lose 0) (lose 1) g ≤
      if knows then 1/6 else 0 := by
  have h := saving_le_value erased touch (posterior knows) (lose 0) (lose 1) hg
  rwa [(minima knows).1, first_touch_price] at h

end
end Equus.MontyHall

#print axioms Equus.MontyHall.first_touch_price
#print axioms Equus.MontyHall.other_optimal
#print axioms Equus.MontyHall.saving_bound
