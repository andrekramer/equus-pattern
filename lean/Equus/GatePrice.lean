import Equus.FourEquations
import Equus.ForgettingBit
import Mathlib.Data.Fin.VecNotation
import Mathlib.Tactic.FinCases
import Mathlib.Tactic.Linarith

/-!
# What is one report worth to a gate with two options?

A finite record i can select hold or reopen. Each number H i or R i
can include all future costs with a specified continuation. Erasure
forces a single choice at this node. The record weights are held fixed.
The final theorems relate prices and charges to finite control.
-/

namespace Equus.GatePrice
noncomputable section
open Equus.Gibbs Equus.FiniteHorizon
variable {I : Type*} [Fintype I]

def avg (w f : I → ℝ) : ℝ := ∑ i, w i * f i

def price (w H R : I → ℝ) : ℝ :=
  min (avg w H) (avg w R) - avg w (fun i => min (H i) (R i))

private theorem min_formula (a b : ℝ) : min a b = (a + b - |a - b|) * (2 : ℝ)⁻¹ := by
  rcases le_total a b with h | h
  · rw [min_eq_left h, abs_of_nonpos (sub_nonpos.mpr h)]
    ring
  · rw [min_eq_right h, abs_of_nonneg (sub_nonneg.mpr h)]
    ring

/-- The gap is exactly half the cancellation of signed cost differences. -/
theorem price_formula (w H R : I → ℝ) :
    price w H R =
      (avg w (fun i => |H i - R i|) - |avg w H - avg w R|) / 2 := by
  unfold price avg
  simp only [min_formula, ← mul_assoc, mul_sub, mul_add, Finset.sum_sub_distrib,
    Finset.sum_add_distrib, ← Finset.sum_mul]
  ring

/-- In the pass/miss case, let hold win on a pass and reopen on a miss.
Whichever constant action we take, one report incurs the corresponding
weighted penalty. Erasure costs the smaller of the two penalties. -/
theorem pass_miss {hp rp hm rm : ℝ} (pass : hp ≤ rp) (miss : rm ≤ hm) (p : ℝ) :
    price ![p, 1-p] ![hp, hm] ![rp, rm] =
      min (p * (rp - hp)) ((1-p) * (hm - rm)) := by
  simp [price, avg, Fin.sum_univ_two, min_eq_left pass, min_eq_right miss]
  have shift (a b c : ℝ) : min a b - c = min (b - c) (a - c) := by
    rcases le_total a b with h | h
    · rw [min_eq_left h, min_eq_right (sub_le_sub_right h _)]
    · rw [min_eq_right h, min_eq_left (sub_le_sub_right h _)]
  rw [shift]
  congr 1 <;> ring

variable {w : I → ℝ}

/-- The gate reopens with probability g i. Its two continuation costs already
include the consequences of the chosen action. -/
def gateCost (w H R g : I → ℝ) : ℝ :=
  avg w (fun i => (1 - g i) * H i + g i * R i)

private theorem mix_min (a b : ℝ) :
    IsLeast ((fun u => (1 - u) * a + u * b) '' Set.Icc (0 : ℝ) 1) (min a b) := by
  constructor
  · rcases le_total a b with h | h
    · exact ⟨0, ⟨le_rfl, zero_le_one⟩, by simp [min_eq_left h]⟩
    · exact ⟨1, ⟨zero_le_one, le_rfl⟩, by simp [min_eq_right h]⟩
  · rintro _ ⟨u, hu, rfl⟩
    calc
      min a b = (1 - u) * min a b + u * min a b := by ring
      _ ≤ _ := add_le_add
        (mul_le_mul_of_nonneg_left (min_le_left a b) (sub_nonneg.mpr hu.2))
        (mul_le_mul_of_nonneg_left (min_le_right a b) hu.1)

/-- With the report, minimise separately for every possible report. -/
theorem informed_minimum (hw : ∀ i, 0 ≤ w i) (H R : I → ℝ) :
    IsLeast (gateCost w H R '' {g | ∀ i, g i ∈ Set.Icc (0 : ℝ) 1})
      (avg w (fun i => min (H i) (R i))) := by
  constructor
  · choose g hg he using fun i => (mix_min (H i) (R i)).1
    exact ⟨g, hg, congrArg (avg w) (funext he)⟩
  · rintro _ ⟨g, hg, rfl⟩
    exact Finset.sum_le_sum fun i _ => mul_le_mul_of_nonneg_left
      ((mix_min (H i) (R i)).2 ⟨g i, hg i, rfl⟩) (hw i)

/-- A learned gate's saving can be negative. Even with randomisation
it can never exceed the price of the erased report. -/
theorem saving_le_price (hw : ∀ i, 0 ≤ w i) (H R g : I → ℝ)
    (hg : ∀ i, g i ∈ Set.Icc (0 : ℝ) 1) :
    min (avg w H) (avg w R) - gateCost w H R g ≤ price w H R :=
  sub_le_sub_left ((informed_minimum hw H R).2 ⟨g, hg, rfl⟩) _

/-- Without the report, even a random gate must use the same odds every time. -/
theorem erased_minimum (w H R : I → ℝ) :
    IsLeast ((fun u => gateCost w H R (fun _ => u)) '' Set.Icc (0 : ℝ) 1)
      (min (avg w H) (avg w R)) := by
  have h (u : ℝ) : gateCost w H R (fun _ => u) = (1 - u) * avg w H + u * avg w R := by
    simp only [gateCost, avg, mul_add, Finset.sum_add_distrib, Finset.mul_sum]
    simp only [mul_left_comm (1 - u), mul_left_comm u]
  simp_rw [h]
  exact mix_min _ _

private theorem comparison (hw : ∀ i, 0 ≤ w i) (a b : I → ℝ) (hab : ∀ i, a i ≤ b i) :
    avg w a ≤ avg w b ∧
    (avg w a = avg w b ↔ ∀ i, 0 < w i → b i ≤ a i) := by
  have hn (i : I) : 0 ≤ w i * (b i - a i) :=
    mul_nonneg (hw i) (sub_nonneg.mpr (hab i))
  refine ⟨Finset.sum_le_sum (fun i _ => mul_le_mul_of_nonneg_left (hab i) (hw i)), ?_⟩
  constructor
  · intro e
    have h : ∑ i, w i * (b i - a i) = 0 := by
      simp only [mul_sub, Finset.sum_sub_distrib]
      exact sub_eq_zero.mpr e.symm
    intro i hi
    have z := (Finset.sum_eq_zero_iff_of_nonneg (fun j _ => hn j)).mp h i (Finset.mem_univ i)
    exact le_of_eq (sub_eq_zero.mp ((mul_eq_zero.mp z).resolve_left hi.ne'))
  · intro same
    refine Finset.sum_congr rfl fun i _ => ?_
    rcases (hw i).eq_or_lt with h | h
    · simp [← h]
    · rw [le_antisymm (hab i) (same i h)]

/-- Free erasure requires a common best option on the support. Ties are allowed. -/
theorem price_nonneg_and_free_iff (hw : ∀ i, 0 ≤ w i) (H R : I → ℝ) :
    0 ≤ price w H R ∧ (price w H R = 0 ↔
      (∀ i, 0 < w i → H i ≤ R i) ∨ (∀ i, 0 < w i → R i ≤ H i)) := by
  let M := fun i => min (H i) (R i)
  obtain ⟨lh, eh⟩ := comparison hw M H (fun _ => min_le_left _ _)
  obtain ⟨lr, er⟩ := comparison hw M R (fun _ => min_le_right _ _)
  simp only [M, le_min_iff, le_refl, true_and, and_true] at eh er
  refine ⟨sub_nonneg.mpr (le_min lh lr), ?_⟩
  rw [price, sub_eq_zero, ← eh, ← er]
  constructor
  · intro h
    rcases le_total (avg w H) (avg w R) with l | r
    · exact Or.inl (h.symm.trans (min_eq_left l))
    · exact Or.inr (h.symm.trans (min_eq_right r))
  · rintro (e | e)
    · exact le_antisymm ((min_le_left _ _).trans e.ge) (le_min lh lr)
    · exact le_antisymm ((min_le_right _ _).trans e.ge) (le_min lh lr)

/-- The report earns its keep exactly when two possible reports give
opposite strict preferences. The two witnesses can have different weights. -/
theorem price_pos_iff (hw : ∀ i, 0 ≤ w i) (H R : I → ℝ) :
    0 < price w H R ↔
      (∃ i, 0 < w i ∧ H i < R i) ∧ (∃ j, 0 < w j ∧ R j < H j) := by
  obtain ⟨hn, he⟩ := price_nonneg_and_free_iff hw H R
  rw [lt_iff_le_and_ne, and_iff_right hn, ne_comm, Ne, he, not_or, and_comm]
  push Not
  rfl

/-- Subtracting a record-dependent reference from both options leaves the price unchanged. -/
theorem common_offset (w H R c : I → ℝ) :
    price w (fun i => H i - c i) (fun i => R i - c i) = price w H R := by
  rw [price_formula, price_formula]
  simp only [sub_sub_sub_cancel_right]
  simp only [avg, mul_sub, Finset.sum_sub_distrib, sub_sub_sub_cancel_right]

variable {S : Type*} [Fintype S] [DecidableEq S] {n : ℕ} {P : Matrix S S ℝ}
  {K L : Policy S}

/-- Choose one of two whole policies before starting the walk. Given record i
the start is x i. Both policies still act on the visited states. By the
four-equations excess theorem, pricing the choice by total cost or by path KL
to the Doob law gives exactly the same value to the record. -/
theorem control_price (hp : Stochastic P) (pos : ∀ x y, 0 < P x y)
    (hK : Valid n K) (hL : Valid n L) (c : S → ℝ) (w : I → ℝ) (x : I → S) :
    price w (fun i => controlCost P c n (x i) K) (fun i => controlCost P c n (x i) L) =
    price w (fun i => klSum (law n K (x i)) (law n (doob P c) (x i)))
            (fun i => klSum (law n L (x i)) (law n (doob P c) (x i))) := by
  simp_rw [← (excess hp pos hK c _).1, ← (excess hp pos hL c _).1]
  exact (common_offset w _ _ (fun i => value P c n (x i))).symm

/-- Auxiliary scoring draws for a fixed replay. The draws never enter
the learner's history. The script is indexed by steps remaining after
the current decision, following the finite-horizon convention. -/
def script (k : ℕ → ℝ) : Policy (Fin 2) := fun m _ => ![k m, 1 - k m]

def target (q : ℝ) : Matrix (Fin 2) (Fin 2) ℝ := Matrix.of fun _ => ![q, 1 - q]

private theorem row_mem {a : ℝ} (ha : a ∈ Set.Icc (0 : ℝ) 1) :
    ![a, 1 - a] ∈ stdSimplex ℝ (Fin 2) := by
  refine ⟨?_, ?_⟩
  · intro i
    fin_cases i
    · exact ha.1
    · exact sub_nonneg.mpr ha.2
  · simp [Fin.sum_univ_two]

/-- On each fixed sequence of red probabilities, the sum charged by Norm's
scorer is exactly the excess control cost and the path KL on scoring draws.
The hidden target stays constant. Issued rows may be deterministic. -/
theorem replay_charge {q : ℝ} (hq : q ∈ Set.Ioo (0 : ℝ) 1)
    {k : ℕ → ℝ} (hk : ∀ m < n, k m ∈ Set.Icc (0 : ℝ) 1) (x : Fin 2) :
    controlCost (target q) (fun _ => 0) n x (script k) - value (target q) (fun _ => 0) n x =
      klSum (law n (script k) x) (law n (passive (target q)) x) ∧
    klSum (law n (script k) x) (law n (passive (target q)) x) =
      ∑ t : Fin n, ForgettingBit.kl (k (remaining t)) q := by
  have hp : Stochastic (target q) := fun _ => row_mem ⟨hq.1.le, hq.2.le⟩
  have pos (i j : Fin 2) : 0 < target q i j := by
    fin_cases j
    · exact hq.1
    · exact sub_pos.mpr hq.2
  have hK : Valid n (script k) := fun m hm _ => row_mem (hk m hm)
  have hz (m : ℕ) (s : Fin 2) : Z (target q) (fun _ => 0) m s = 1 := by
    rw [Z_eq_partition]
    simpa [partition] using (law_mem (passive_valid hp m) s).2
  have hd : doob (target q) (fun _ => 0) = passive (target q) := by
    funext m s y
    rw [doob, hz, hz, mul_one, div_one]
    rfl
  have row (m : ℕ) (s : Fin 2) :
      klSum (script k m s) (passive (target q) m s) = ForgettingBit.kl (k m) q := by
    simp [klSum, script, passive, target, Fin.sum_univ_two, ForgettingBit.kl]
  have h := excess hp pos hK (fun _ => 0) x
  simpa only [hd, row, ← Finset.sum_mul, (law_mem hK x).2, one_mul] using h

/-- Average over hidden jobs and subsequent histories j, then price the
decision with or without report i. False means hold and true means reopen.
The two actions may induce different history weights. Each action is scored
under its own law, both for the row charges and for the scoring paths. -/
theorem replay_price {J : Type*} [Fintype J] (w : I → ℝ)
    (mass : Bool → I → J → ℝ) (q : I → J → ℝ) (k : Bool → I → J → ℕ → ℝ)
    (hq : ∀ i j, q i j ∈ Set.Ioo (0 : ℝ) 1)
    (hk : ∀ a i j, ∀ m < n, k a i j m ∈ Set.Icc (0 : ℝ) 1) (x : Fin 2) :
    let rows := fun a i => avg (mass a i) fun j =>
      ∑ t : Fin n, ForgettingBit.kl (k a i j (remaining t)) (q i j)
    let paths := fun a i => avg (mass a i) fun j =>
      klSum (law n (script (k a i j)) x) (law n (passive (target (q i j))) x)
    price w (rows false) (rows true) = price w (paths false) (paths true) := by
  intro rows paths
  have agree : paths = rows := by
    funext a i
    exact congrArg (avg (mass a i)) (funext fun j => (replay_charge (hq i j) (hk a i j) x).2)
  rw [agree]

end
end Equus.GatePrice

#print axioms Equus.GatePrice.price_formula
#print axioms Equus.GatePrice.pass_miss
#print axioms Equus.GatePrice.informed_minimum
#print axioms Equus.GatePrice.saving_le_price
#print axioms Equus.GatePrice.erased_minimum
#print axioms Equus.GatePrice.price_nonneg_and_free_iff
#print axioms Equus.GatePrice.price_pos_iff
#print axioms Equus.GatePrice.common_offset
#print axioms Equus.GatePrice.control_price
#print axioms Equus.GatePrice.replay_charge
#print axioms Equus.GatePrice.replay_price
