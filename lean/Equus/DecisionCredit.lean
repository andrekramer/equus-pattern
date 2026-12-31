import Equus.GatePrice

/-!
# Credit for decisions on a single observed path

Fix the job, cues and report coins. Each cap can consult its own past, but
the environment sees only the previous history and the current answer.
We average over one draw of a cap at the start of the job.

The scoring function takes the observed history. It has no access to the
report function. Replays of other caps occur only in the proof and target.
-/

namespace Equus.DecisionCredit
noncomputable section
open GatePrice

variable {I A : Type*}

/-- Newest decision first. True means a miss. -/
abbrev History (A : Type*) := List (A × Bool)

/-- The fixed cue sequence and starting hand can be parameters of the policy.
The length of the available history gives the current decision number. -/
abbrev Policy (I A : Type*) := I → History A → A

/-- A fixed tape can depend on past decisions and reports, but equal
histories followed by the same answer give the same report. -/
abbrev Tape (A : Type*) := History A → A → Bool

def replay (π : Policy I A) (bill : Tape A) (a : I) : ℕ → History A
  | 0 => []
  | n + 1 =>
    let h := replay π bill a n
    let x := π a h
    (x, bill h x) :: h

def miss (y : Bool) : ℝ := if y then 1 else 0

def total : History A → ℝ
  | [] => 0
  | (_, y) :: h => total h + miss y

variable [Fintype I] [DecidableEq A]

/-- Filter the previous survivors using the issued answer, before reading
the new report. A cap that disagrees can never rejoin during this job. -/
def survivors (π : Policy I A) : History A → Finset I
  | [] => Finset.univ
  | (x, _) :: h => (survivors π h).filter fun i => π i h = x

theorem survivors_shrink (π : Policy I A) (x : A) (y : Bool) (h : History A) :
    survivors π ((x, y) :: h) ⊆ survivors π h := by
  rw [survivors]
  exact Finset.filter_subset _ _

/-- Testing the caps on the chosen history is exact, even when earlier
reports can change later decisions. No unobserved report is needed. -/
theorem survives_iff (π : Policy I A) (bill : Tape A) (a i : I) (n : ℕ) :
    i ∈ survivors π (replay π bill a n) ↔ replay π bill i n = replay π bill a n := by
  induction n with
  | zero => simp [replay, survivors]
  | succ n ih =>
    simp only [replay, survivors, Finset.mem_filter, ih, List.cons.injEq, Prod.mk.injEq]
    constructor
    · rintro ⟨h, e⟩
      rw [h, e]
      exact ⟨⟨rfl, rfl⟩, rfl⟩
    · rintro ⟨⟨e, -⟩, h⟩
      exact ⟨h, h ▸ e⟩

inductive Rule
  | whole
  | split
  | shared

variable [DecidableEq I]

/-- Whole charges the drawn cap. Split removes the common beginning.
Shared continues to pool caps until they actually separate. -/
def group (rule : Rule) (a : I) (s : Finset I) : Finset I :=
  match rule with
  | .whole => {a}
  | .split => if s = Finset.univ then s else {a}
  | .shared => s

private theorem own (rule : Rule) {a : I} {s : Finset I} (ha : a ∈ s) :
    a ∈ group rule a s := by
  cases rule with
  | whole => simp [group]
  | shared => exact ha
  | split => by_cases h : s = Finset.univ <;> simp [group, h]

private theorem member (rule : Rule) {a i : I} {s : Finset I} (ha : a ∈ s)
    (hi : i ∈ group rule a s) : i ∈ s ∧ group rule i s = group rule a s := by
  cases rule with
  | shared => exact ⟨hi, rfl⟩
  | whole =>
    simp only [group, Finset.mem_singleton] at hi
    exact hi.symm ▸ ⟨ha, rfl⟩
  | split =>
    by_cases h : s = Finset.univ
    · simp [group, h]
    · simp only [group, if_neg h, Finset.mem_singleton] at hi
      exact hi.symm ▸ ⟨ha, rfl⟩

/-- The probability of the observed group is the sum of the original
lottery probabilities of its members. -/
def charge (p : I → ℝ) (g : Finset I) (z : ℝ) (i : I) : ℝ :=
  if i ∈ g then z / ∑ k ∈ g, p k else 0

/-- One decision. Every draw in a group must give the same group and
centred report. Only the group being estimated needs positive mass. -/
theorem expected_charge (p : I → ℝ) (g : I → Finset I) (z : I → ℝ)
    (self : ∀ a, a ∈ g a)
    (agree : ∀ a i, i ∈ g a → g i = g a ∧ z i = z a)
    (i : I) (covered : 0 < ∑ k ∈ g i, p k) :
    avg p (fun a => charge p (g a) (z a) i) = z i := by
  calc
    _ = ∑ a ∈ g i, p a * charge p (g a) (z a) i := by
      symm
      apply Finset.sum_subset (Finset.subset_univ _)
      intro a _ ha
      have h : i ∉ g a := fun hi => ha ((agree a i hi).1.symm ▸ self a)
      simp [charge, h]
    _ = ∑ a ∈ g i, p a * (z i / ∑ k ∈ g i, p k) := by
      refine Finset.sum_congr rfl fun a ha => ?_
      obtain ⟨e, f⟩ := agree i a ha
      rw [e, f, charge, if_pos (self i)]
    _ = z i := by rw [← Finset.sum_mul, mul_div_cancel₀ _ covered.ne']

/-- Drop a unanimous charge, just as the simulator does. -/
def increment (p : I → ℝ) (g : Finset I) (z : ℝ) (i : I) : ℝ :=
  if g = Finset.univ then 0 else charge p g z i

theorem increment_difference (p : I → ℝ) (g : Finset I) (z : ℝ) (i j : I) :
    increment p g z i - increment p g z j = charge p g z i - charge p g z j := by
  by_cases h : g = Finset.univ
  · simp [increment, h, charge]
  · simp [increment, h]

/-- Score cap i using draw a, known lottery p, baseline b and just the
observed answers and reports. There is no tape argument. -/
def score (rule : Rule) (π : Policy I A) (p : I → ℝ) (b : ℝ) (a i : I) :
    History A → ℝ
  | [] => 0
  | (x, y) :: h =>
    score rule π p b a i h +
      increment p (group rule a (survivors π ((x, y) :: h))) (miss y - b) i

/-- On the fixed tape, some positive-probability draw still represents
cap i after n decisions. In the shared rule this can be another cap. -/
def Covered (rule : Rule) (π : Policy I A) (bill : Tape A) (p : I → ℝ) (n : ℕ) (i : I) : Prop :=
  ∃ a ∈ group rule i (survivors π (replay π bill i n)), 0 < p a

theorem shared_covered_iff (π : Policy I A) (bill : Tape A) (p : I → ℝ) (n : ℕ) (i : I) :
    Covered .shared π bill p n i ↔
      ∃ a, replay π bill a n = replay π bill i n ∧ 0 < p a := by
  simp only [Covered, group, survives_iff]

private theorem group_mono (rule : Rule) (a : I) {s t : Finset I} (h : s ⊆ t) :
    group rule a s ⊆ group rule a t := by
  cases rule with
  | whole => exact Finset.Subset.refl _
  | shared => exact h
  | split =>
    by_cases ht : t = Finset.univ
    · simp [group, ht]
    · have hs : s ≠ Finset.univ := by
        rintro rfl
        exact ht (Finset.Subset.antisymm (Finset.subset_univ _) h)
      simp [group, ht, hs]

theorem Covered.prev {rule : Rule} {π : Policy I A} {bill : Tape A} {p : I → ℝ}
    {n : ℕ} {i : I} (h : Covered rule π bill p (n+1) i) : Covered rule π bill p n i := by
  obtain ⟨a, ha, pos⟩ := h
  rw [replay] at ha
  exact ⟨a, group_mono rule i (survivors_shrink π _ _ _) ha, pos⟩

private theorem expected_increment_difference {p : I → ℝ} (hp : ∀ a, 0 ≤ p a)
    (g : I → Finset I) (z : I → ℝ) (self : ∀ a, a ∈ g a)
    (agree : ∀ a i, i ∈ g a → g i = g a ∧ z i = z a) (i j : I)
    (hi : ∃ a ∈ g i, 0 < p a) (hj : ∃ a ∈ g j, 0 < p a) :
    avg p (fun a => increment p (g a) (z a) i - increment p (g a) (z a) j) =
      z i - z j := by
  have h (k : I) (hk : ∃ a ∈ g k, 0 < p a) := expected_charge p g z self agree k
    (Finset.sum_pos' (fun a _ => hp a) hk)
  simp only [increment_difference, avg, mul_sub, Finset.sum_sub_distrib]
  exact congrArg₂ (· - ·) (h i hi) (h j hj)

private def latest : History A → ℝ
  | [] => 0
  | (_, y) :: _ => miss y

/-- Coverage of the two final groups suffices. Their earlier groups can
only have been larger. No assumption about unrelated groups is needed. -/
theorem expected_difference_of_covered (rule : Rule) (π : Policy I A) (bill : Tape A)
    {p : I → ℝ} (hp : ∀ a, 0 ≤ p a) (b : ℝ) (n : ℕ) (i j : I)
    (hi : Covered rule π bill p n i) (hj : Covered rule π bill p n j) :
    avg p (fun a => score rule π p b a i (replay π bill a n) -
                    score rule π p b a j (replay π bill a n)) =
      total (replay π bill i n) - total (replay π bill j n) := by
  induction n with
  | zero => simp [avg, replay, score, total]
  | succ n ih =>
    let g := fun a => group rule a (survivors π (replay π bill a (n+1)))
    let z := fun a => latest (replay π bill a (n+1)) - b
    have live (a : I) := (survives_iff π bill a a (n+1)).2 rfl
    have self : ∀ a, a ∈ g a := fun a => own rule (live a)
    have agree (a k : I) (hk : k ∈ g a) : g k = g a ∧ z k = z a := by
      obtain ⟨belongs, same⟩ := member rule (live a) hk
      have e := (survives_iff π bill a k (n+1)).1 belongs
      dsimp only [g, z]
      rw [e]
      exact ⟨same, rfl⟩
    have step := expected_increment_difference hp g z self agree i j hi hj
    simpa only [g, z, avg, replay, latest, score, total, add_sub_add_comm,
      mul_add, Finset.sum_add_distrib, sub_sub_sub_cancel_right] using
      congrArg₂ (· + ·) (ih hi.prev hj.prev) step

/-- Unbiased decision credit for any finite number of alternatives and any
finite horizon. The same draw controls the entire job. The baseline and
unanimous charges cancel, including on paths that never split. -/
theorem expected_difference (rule : Rule) (π : Policy I A) (bill : Tape A)
    {p : I → ℝ} (hp : ∀ a, 0 < p a) (b : ℝ) (n : ℕ) (i j : I) :
    avg p (fun a => score rule π p b a i (replay π bill a n) -
                    score rule π p b a j (replay π bill a n)) =
      total (replay π bill i n) - total (replay π bill j n) := by
  have covered (k : I) : Covered rule π bill p n k :=
    ⟨k, own rule ((survives_iff π bill k k n).2 rfl), hp k⟩
  exact expected_difference_of_covered rule π bill (fun a => (hp a).le)
    b n i j (covered i) (covered j)

/-- Norm's shared rule, three caps, twelve decisions and one expected miss
per job as the reference level. The positive lottery may depend on earlier jobs. -/
theorem norm_shared (π : Policy (Fin 3) A) (bill : Tape A)
    (p : stdSimplex ℝ (Fin 3)) (hp : ∀ a, 0 < p.val a) (i j : Fin 3) :
    avg p.val (fun a => score .shared π p.val (1/12) a i (replay π bill a 12) -
                        score .shared π p.val (1/12) a j (replay π bill a 12)) =
      total (replay π bill i 12) - total (replay π bill j 12) :=
  expected_difference .shared π bill hp (1/12) 12 i j

end
end Equus.DecisionCredit

#print axioms Equus.DecisionCredit.survives_iff
#print axioms Equus.DecisionCredit.expected_charge
#print axioms Equus.DecisionCredit.increment_difference
#print axioms Equus.DecisionCredit.shared_covered_iff
#print axioms Equus.DecisionCredit.expected_difference_of_covered
#print axioms Equus.DecisionCredit.expected_difference
#print axioms Equus.DecisionCredit.norm_shared
