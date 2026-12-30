import Equus.GatePrice
import Equus.ExtendedGeometry
import Equus.Observation

/-!
# The decision value of a finer record

A history ω carries weight w ω. Holding and reopening cost H ω and R ω,
including any fixed continuation. A gate can act only on a record of ω.
A short record is obtained by applying a map to a finer one.

We sum weighted costs before taking a minimum. The sums need no division by
cell probabilities, so inaccessible records are harmless. For probability
weights the values below are expected costs and savings.
-/

namespace Equus.NestedRecords
noncomputable section
open GatePrice

variable {Ω I J K : Type*} [Fintype Ω]
  [Fintype I] [DecidableEq I] [Fintype J] [DecidableEq J] [Fintype K] [DecidableEq K]

/-- Membership in a record class, as a weight for the one-report theorem. -/
def cell (r : Ω → I) (i : I) (ω : Ω) : ℝ := if r ω = i then 1 else 0

omit [Fintype Ω] [Fintype I] in
theorem cell_nonneg (r : Ω → I) (i : I) (ω : Ω) : 0 ≤ cell r i ω := by
  unfold cell
  split <;> norm_num

/-- Sum a quantity over histories leaving the same record. -/
def pool (r : Ω → I) (a : Ω → ℝ) (i : I) : ℝ := avg (cell r i) a

theorem sum_pool (r : Ω → I) (a : Ω → ℝ) : ∑ i, pool r a i = ∑ ω, a ω := by
  unfold pool avg
  rw [Finset.sum_comm]
  simp [cell]

/-- Every decision based on r is constant on each of its classes. -/
theorem sum_by_record (r : Ω → I) (a : Ω → ℝ) (g : I → ℝ) :
    ∑ i, g i * pool r a i = ∑ ω, g (r ω) * a ω := by
  simp only [pool, avg, Finset.mul_sum]
  rw [Finset.sum_comm]
  simp [cell]

omit [Fintype J] in
theorem pool_comp (r : Ω → I) (d : I → J) (a : Ω → ℝ) :
    pool (d ∘ r) a = pool d (pool r a) := by
  funext j
  exact (sum_by_record r a (cell d j)).symm

omit [Fintype I] in
theorem pool_sub (r : Ω → I) (a b : Ω → ℝ) :
    pool r (a - b) = pool r a - pool r b := by
  funext i
  simp [pool, avg, mul_sub, Finset.sum_sub_distrib]

/-- g i is the probability of reopening after record i. -/
def cost (r : Ω → I) (w H R : Ω → ℝ) (g : I → ℝ) : ℝ :=
  gateCost w H R (g ∘ r)

/-- The best attainable cost using just r. Multiplication is pointwise. -/
def best (r : Ω → I) (w H R : Ω → ℝ) : ℝ :=
  ∑ i, min (pool r (w * H) i) (pool r (w * R) i)

theorem pooled_cost (r : Ω → I) (w H R : Ω → ℝ) (g : I → ℝ) :
    cost r w H R g = gateCost (fun _ => 1) (pool r (w * H)) (pool r (w * R)) g := by
  simp only [cost, gateCost, avg, one_mul, Finset.sum_add_distrib]
  rw [sum_by_record r (w * H) (fun i => 1 - g i), sum_by_record r (w * R) g,
    ← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun ω _ => ?_
  simp only [Function.comp_apply, Pi.mul_apply]
  ring

/-- The minimum is attained even when gates may randomise. Apply the
earlier result to the two weighted costs of each observable record. -/
theorem best_isLeast (r : Ω → I) (w H R : Ω → ℝ) :
    IsLeast (cost r w H R '' {g | ∀ i, g i ∈ Set.Icc (0 : ℝ) 1}) (best r w H R) := by
  have e := funext (pooled_cost r w H R)
  rw [e]
  simpa only [best, avg, one_mul] using
    (informed_minimum (fun _ : I => zero_le_one) (pool r (w * H)) (pool r (w * R)))

/-- The saving when the gate may use the fine record instead of the short one.
The comparisons below assume the short record can be read from the fine one. -/
def value (short : Ω → J) (fine : Ω → I) (w H R : Ω → ℝ) : ℝ :=
  best short w H R - best fine w H R

/-- A learned gate can realise at most the available saving. -/
theorem saving_le_value (short : Ω → J) (fine : Ω → I) (w H R : Ω → ℝ)
    {g : I → ℝ} (hg : ∀ i, g i ∈ Set.Icc (0 : ℝ) 1) :
    best short w H R - cost fine w H R g ≤ value short fine w H R :=
  sub_le_sub_left ((best_isLeast fine w H R).2 ⟨g, hg, rfl⟩) _

/-- Each short record contributes its own one-report price. Its fine costs
already include the weights of their histories. -/
theorem value_eq_sum (r : Ω → I) (d : I → J) (w H R : Ω → ℝ) :
    value (d ∘ r) r w H R =
      ∑ j, price (cell d j) (pool r (w * H)) (pool r (w * R)) := by
  unfold value best
  rw [pool_comp, pool_comp, ← sum_pool d (fun i => min (pool r (w * H) i) (pool r (w * R) i)),
    ← Finset.sum_sub_distrib]
  rfl

/-- Weighted cost of holding minus weighted cost of reopening. A negative
margin favours holding. An impossible label always has margin zero. -/
def margin (r : Ω → I) (w H R : Ω → ℝ) : I → ℝ :=
  pool r (w * H) - pool r (w * R)

/-- Additional memory is worth half the increase in the sum of absolute
margins, with the same histories and the same action costs on both sides. -/
theorem value_formula (r : Ω → I) (d : I → J) (w H R : Ω → ℝ) :
    value (d ∘ r) r w H R =
      ((∑ i, |margin r w H R i|) - ∑ j, |margin (d ∘ r) w H R j|) / 2 := by
  rw [value_eq_sum]
  simp only [price_formula, ← Finset.sum_div, Finset.sum_sub_distrib]
  rw [← sum_pool d (fun i => |margin r w H R i|)]
  simp only [margin, Pi.sub_apply, pool_comp]
  rfl

omit [DecidableEq I] [Fintype J] in
private theorem local_nonneg (d : I → J) (A B : I → ℝ) (j : J) :
    0 ≤ price (cell d j) A B :=
  (price_nonneg_and_free_iff (cell_nonneg d j) A B).1

/-- Reading the longer record can only lower the minimum cost. -/
theorem value_nonneg (r : Ω → I) (d : I → J) (w H R : Ω → ℝ) :
    0 ≤ value (d ∘ r) r w H R := by
  rw [value_eq_sum]
  exact Finset.sum_nonneg fun j _ => local_nonneg d _ _ j

omit [DecidableEq I] [Fintype I] [Fintype J] in
private theorem cell_pos (d : I → J) (j : J) (i : I) :
    0 < cell d j i ↔ d i = j := by
  by_cases h : d i = j <;> simp [cell, h]

/-- Free forgetting allows the preferred action to vary between short
records. Within each one, a single action must be best throughout. -/
theorem value_zero_iff (r : Ω → I) (d : I → J) (w H R : Ω → ℝ) :
    value (d ∘ r) r w H R = 0 ↔ ∀ j,
      (∀ i, d i = j → margin r w H R i ≤ 0) ∨
      (∀ i, d i = j → 0 ≤ margin r w H R i) := by
  rw [value_eq_sum, Finset.sum_eq_zero_iff_of_nonneg (fun j _ => local_nonneg d _ _ j)]
  simp only [Finset.mem_univ, forall_true_left, margin, Pi.sub_apply,
    sub_nonpos, sub_nonneg, (price_nonneg_and_free_iff (cell_nonneg d _) _ _).2, cell_pos]

/-- The strict reversal must occur between two finer labels that the same
short record merges. Opposite preferences in unrelated classes do not count. -/
theorem value_pos_iff (r : Ω → I) (d : I → J) (w H R : Ω → ℝ) :
    0 < value (d ∘ r) r w H R ↔
      ∃ i k, d i = d k ∧ margin r w H R i < 0 ∧ 0 < margin r w H R k := by
  rw [value_eq_sum, Finset.sum_pos_iff_of_nonneg (fun j _ => local_nonneg d _ _ j)]
  simp only [Finset.mem_univ, true_and, price_pos_iff (cell_nonneg d _), cell_pos,
    margin, Pi.sub_apply, sub_neg, sub_pos]
  constructor
  · rintro ⟨j, ⟨i, hi, ih⟩, ⟨k, hk, kr⟩⟩
    exact ⟨i, k, hi.trans hk.symm, ih, kr⟩
  · rintro ⟨i, k, eq, ih, kr⟩
    exact ⟨d k, ⟨i, eq, ih⟩, ⟨k, rfl, kr⟩⟩

/-- The general memory theorem applies to a single question on the fine
labels. Its score is the pooled margin, not a hidden history's cost gap. -/
theorem free_iff_canJudge (r : Ω → I) (d : I → J) (w H R : Ω → ℝ) :
    value (d ∘ r) r w H R = 0 ↔ CanJudge d (fun i (_ : Unit) => margin r w H R i) := by
  have hz : value (d ∘ r) r w H R = 0 ↔ ¬ 0 < value (d ∘ r) r w H R :=
    ⟨fun h => not_lt.mpr h.le, fun h => le_antisymm (not_lt.mp h) (value_nonneg r d w H R)⟩
  rw [canJudge_iff, hz, value_pos_iff]
  apply not_congr
  constructor
  · rintro ⟨i, k, same, neg, pos⟩
    exact ⟨k, i, (), same.symm, pos, neg⟩
  · rintro ⟨k, i, _, same, pos, neg⟩
    exact ⟨i, k, same.symm, neg, pos⟩

/-- A sequence of refinements splits the price exactly. Neither the
distribution nor the continuation changes at the intermediate record. -/
theorem value_chain (r : Ω → I) (d : I → J) (e : J → K) (w H R : Ω → ℝ) :
    value (e ∘ d ∘ r) r w H R =
      value (e ∘ d ∘ r) (d ∘ r) w H R + value (d ∘ r) r w H R := by
  unfold value
  ring

/-- A decision-specific bit. It is computed from the finer record and the
known cost table. Ties are assigned to hold. -/
def reopenBit (r : Ω → I) (w H R : Ω → ℝ) (i : I) : Bool :=
  decide (0 < margin r w H R i)

/-- For this single binary decision the short record plus one recommendation
retains the entire saving. Computing the recommendation may itself require
the full history. Nothing here guarantees a one-bit online update. -/
theorem one_bit_suffices (r : Ω → I) (d : I → J) (w H R : Ω → ℝ) :
    value (d ∘ r) (fun ω => (d (r ω), reopenBit r w H R (r ω))) w H R =
      value (d ∘ r) r w H R := by
  let keep := fun i => (d i, reopenBit r w H R i)
  have h : value (keep ∘ r) r w H R = 0 := by
    apply (value_zero_iff r keep w H R).2
    rintro ⟨j, b⟩
    cases b
    · left
      intro i hi
      have hbit : reopenBit r w H R i = false := congrArg Prod.snd hi
      simpa [reopenBit] using hbit
    · right
      intro i hi
      have hbit : reopenBit r w H R i = true := congrArg Prod.snd hi
      exact le_of_lt (of_decide_eq_true hbit)
  exact congrArg (best (d ∘ r) w H R - ·) (sub_eq_zero.mp h)

/-- An extra field computed entirely from the existing record is free to erase. -/
theorem redundant (r : Ω → I) (f : I → J) (w H R : Ω → ℝ) :
    value r (fun ω => (r ω, f (r ω))) w H R = 0 := by
  have a := value_nonneg r (fun i => (i, f i)) w H R
  have b := value_nonneg (fun ω => (r ω, f (r ω))) Prod.fst w H R
  exact le_antisymm (sub_nonpos.mpr (sub_nonneg.mp a)) b

theorem best_id [DecidableEq Ω] {w : Ω → ℝ} (hw : ∀ ω, 0 ≤ w ω) (H R : Ω → ℝ) :
    best id w H R = avg w (fun ω => min (H ω) (R ω)) := by
  unfold best avg
  refine Finset.sum_congr rfl fun ω _ => ?_
  simp [pool, avg, cell, mul_min_of_nonneg _ _ (hw ω)]

/-- With the full history and the constant record as the two extremes,
we recover the original price of a report exactly. -/
theorem full_erasure [DecidableEq Ω] {w : Ω → ℝ} (hw : ∀ ω, 0 ≤ w ω) (H R : Ω → ℝ) :
    value (fun _ => ()) id w H R = price w H R := by
  rw [value, best_id hw]
  simp [best, pool, cell, price, avg]

/-! ## Probabilities and conditional costs -/

private theorem restore_weight {v : Ω → ℝ} (hv : ∀ ω, 0 ≤ v ω) (i : Ω) :
    (∑ ω, v ω) * (v i / ∑ ω, v ω) = v i := by
  by_cases h : ∑ ω, v ω = 0
  · have hi := (Finset.sum_eq_zero_iff_of_nonneg (fun ω _ => hv ω)).mp h i (Finset.mem_univ i)
    rw [h, zero_mul, hi]
  · exact mul_div_cancel₀ _ h

/-- Conditioning gives the zero vector for a class of zero mass. Its
conditional costs carry no weight in the price. -/
def given (r : Ω → I) (w : Ω → ℝ) (i : I) (ω : Ω) : ℝ :=
  cell r i ω * w ω / pool r w i

def mean (r : Ω → I) (w H : Ω → ℝ) (i : I) : ℝ := avg (given r w i) H

omit [Fintype I] in
theorem pool_nonneg (r : Ω → I) {w : Ω → ℝ} (hw : ∀ ω, 0 ≤ w ω) (i : I) :
    0 ≤ pool r w i :=
  Finset.sum_nonneg fun ω _ => mul_nonneg (cell_nonneg r i ω) (hw ω)

omit [Fintype I] in
theorem given_probability (r : Ω → I) {w : Ω → ℝ} (hw : ∀ ω, 0 ≤ w ω)
    {i : I} (hi : 0 < pool r w i) : given r w i ∈ stdSimplex ℝ Ω := by
  refine ⟨fun ω => div_nonneg (mul_nonneg (cell_nonneg r i ω) (hw ω)) hi.le, ?_⟩
  unfold given
  rw [← Finset.sum_div]
  exact div_self hi.ne'

omit [Fintype I] in
theorem pool_eq_mass_mean (r : Ω → I) {w : Ω → ℝ} (hw : ∀ ω, 0 ≤ w ω) (H : Ω → ℝ) :
    pool r (w * H) = pool r w * mean r w H := by
  funext i
  simp only [Pi.mul_apply, mean, avg, Finset.mul_sum, given]
  unfold pool avg
  refine Finset.sum_congr rfl fun ω _ => ?_
  rw [Pi.mul_apply, ← mul_assoc, ← mul_assoc]
  exact congrArg (· * H ω)
    (restore_weight (fun a => mul_nonneg (cell_nonneg r i a) (hw a)) ω).symm

omit [Fintype I] in
theorem margin_eq_mass_diff (r : Ω → I) {w : Ω → ℝ} (hw : ∀ ω, 0 ≤ w ω) (H R : Ω → ℝ) :
    margin r w H R = pool r w * (mean r w H - mean r w R) := by
  rw [margin, pool_eq_mass_mean r hw H, pool_eq_mass_mean r hw R, mul_sub]

private theorem reweight {v : Ω → ℝ} (hv : ∀ ω, 0 ≤ v ω) (u A B : Ω → ℝ) :
    price u (v * A) (v * B) = price (u * v) A B := by
  simp only [price, avg, Pi.mul_apply, ← mul_min_of_nonneg _ _ (hv _), mul_assoc]

private theorem normalize_price {v : Ω → ℝ} (hv : ∀ ω, 0 ≤ v ω) (A B : Ω → ℝ) :
    price v A B = (∑ ω, v ω) * price (fun ω => v ω / ∑ k, v k) A B := by
  have ha (f : Ω → ℝ) :
      (∑ ω, v ω) * avg (fun ω => v ω / ∑ k, v k) f = avg v f := by
    simp only [avg, Finset.mul_sum, ← mul_assoc, restore_weight hv]
  rw [price, price, mul_sub, mul_min_of_nonneg _ _ (Finset.sum_nonneg (fun ω _ => hv ω)),
    ha, ha, ha]

/-- The price within each short record is the original gate price with
conditional probabilities and conditional costs. Weight it by the chance
of reaching the short record. No full-support hypothesis is needed. -/
theorem conditional_price (r : Ω → I) (d : I → J) {w : Ω → ℝ} (hw : ∀ ω, 0 ≤ w ω)
    (H R : Ω → ℝ) :
    value (d ∘ r) r w H R = avg (pool (d ∘ r) w) (fun j =>
      price (given d (pool r w) j) (mean r w H) (mean r w R)) := by
  rw [value_eq_sum, pool_comp, pool_eq_mass_mean r hw H, pool_eq_mass_mean r hw R]
  refine Finset.sum_congr rfl fun j _ => ?_
  rw [reweight (pool_nonneg r hw)]
  exact normalize_price (fun i => mul_nonneg (cell_nonneg d j i) (pool_nonneg r hw i)) _ _

/-- A record partitions the original price into the saving already available
and the part a gate with this record is still forced to pay. -/
theorem price_split [DecidableEq Ω] (r : Ω → I) {w : Ω → ℝ} (hw : ∀ ω, 0 ≤ w ω)
    (H R : Ω → ℝ) :
    price w H R = value (fun _ => ()) r w H R + value r id w H R := by
  rw [← full_erasure hw]
  exact value_chain id r (fun _ => ()) w H R

/-! ## Additional fields in the Norm experiment -/

/-- The old record is kept alongside a new field. Both witnesses must have
the same old label. The margin already accounts for the mass of the label. -/
theorem extra_field_pos_iff (r : Ω → I) (field : Ω → J) (w H R : Ω → ℝ) :
    let fine := fun ω => (r ω, field ω)
    0 < value r fine w H R ↔
      ∃ i a b, margin fine w H R (i, a) < 0 ∧ 0 < margin fine w H R (i, b) := by
  intro fine
  change 0 < value (Prod.fst ∘ fine) fine w H R ↔ _
  rw [value_pos_iff]
  constructor
  · rintro ⟨⟨i, a⟩, ⟨j, b⟩, eq, ha, hb⟩
    change i = j at eq
    subst j
    exact ⟨i, a, b, ha, hb⟩
  · rintro ⟨i, a, b, ha, hb⟩
    exact ⟨(i, a), (i, b), rfl, ha, hb⟩

/-- One report per hold, starting empty and using a fixed positive multiplier.
If the record already gives age, adding any finite readout of exact discounted
total support cannot improve the decision. The balance need not be redundant. -/
theorem clock_redundant (r : Ω → I) (reports : Ω → List Bool) (age : I → ℕ)
    (ha : ∀ ω, (reports ω).length = age (r ω))
    {ρ : ℝ} (hρ : 0 < ρ) (readout : ℝ → J) (w H R : Ω → ℝ) :
    value r (fun ω => (r ω, readout
      ((reports ω).foldl (fun x b => x.observe hρ b) Support.empty).total)) w H R = 0 := by
  simp_rw [Support.clock, ha]
  exact redundant r (fun i => readout (∑ t ∈ Finset.range (age i), ρ ^ t)) w H R

/-- A one-bit readout. Compare the current balance with the contribution
of the latest report alone. True denotes a pass. -/
def earlierPass (latest : Bool) (balance : ℝ) : Bool :=
  decide (2 * Support.bit latest - 1 < balance)

/-- After exactly two reports from empty, the residual is plus or minus ρ.
This statement assumes exact arithmetic, before the gate rounds the score. -/
theorem decode_two {ρ : ℝ} (hρ : 0 < ρ) (first last : Bool) :
    earlierPass last ((Support.empty.observe hρ first).observe hρ last).balance = first := by
  rw [Support.balance_observe, Support.balance_observe]
  cases first <;> norm_num [earlierPass, Support.bit, Support.balance, Support.empty] <;> linarith

/-- With the latest report available, one threshold on the balance is worth
exactly as much as keeping the previous report, for any costs and weights. -/
theorem two_report_value (r : Ω → I) (first : Ω → Bool) (last : I → Bool)
    {ρ : ℝ} (hρ : 0 < ρ) (w H R : Ω → ℝ) :
    let balance := fun ω =>
      ((Support.empty.observe hρ (first ω)).observe hρ (last (r ω))).balance
    value r (fun ω => (r ω, earlierPass (last (r ω)) (balance ω))) w H R =
      value r (fun ω => (r ω, first ω)) w H R := by
  intro balance
  simp only [balance, decode_two]

/-! ## Four Equations and the cost of a replay -/

private theorem best_offset (r : Ω → I) (w H R c : Ω → ℝ) :
    best r w (H - c) (R - c) = best r w H R - avg w c := by
  simp only [best, mul_sub, pool_sub, Pi.sub_apply, min_sub_sub_right,
    Finset.sum_sub_distrib, sum_pool]
  rfl

/-- A reference may even depend on the underlying history. It must be the
same for both actions and both information sets. -/
theorem value_offset (short : Ω → J) (fine : Ω → I) (w H R c : Ω → ℝ) :
    value short fine w (H - c) (R - c) = value short fine w H R := by
  rw [value, best_offset, best_offset, sub_sub_sub_cancel_right, value]

open Gibbs FiniteHorizon

/-- Use total control costs or path divergences from the optimal Doob law.
The common optimal value cancels even if the gate cannot observe the start. -/
theorem control_value {S : Type*} [Fintype S] [DecidableEq S]
    {P : Matrix S S ℝ} (hp : Stochastic P) (pos : ∀ x y, 0 < P x y)
    {n : ℕ} {A B : Policy S} (hA : Valid n A) (hB : Valid n B) (c : S → ℝ)
    (short : Ω → J) (fine : Ω → I) (w : Ω → ℝ) (x : Ω → S) :
    value short fine w (fun ω => controlCost P c n (x ω) A) (fun ω => controlCost P c n (x ω) B) =
    value short fine w
      (fun ω => klSum (law n A (x ω)) (law n (doob P c) (x ω)))
      (fun ω => klSum (law n B (x ω)) (law n (doob P c) (x ω))) := by
  simp_rw [← (excess hp pos hA c _).1, ← (excess hp pos hB c _).1]
  exact (value_offset short fine w _ _ (fun ω => FiniteHorizon.value P c n (x ω))).symm

/-- The Norm scorer may average each action over its own hidden jobs and
subsequent histories. As in GatePrice.replay_price, the paths are auxiliary
scoring draws. They do not feed back into the gate. -/
theorem replay_value {T : Type*} [Fintype T] {n : ℕ}
    (short : Ω → J) (fine : Ω → I) (w : Ω → ℝ)
    (mass : Bool → Ω → T → ℝ) (q : Ω → T → ℝ) (k : Bool → Ω → T → ℕ → ℝ)
    (hq : ∀ ω t, q ω t ∈ Set.Ioo (0 : ℝ) 1)
    (hk : ∀ a ω t, ∀ m < n, k a ω t m ∈ Set.Icc (0 : ℝ) 1) (x : Fin 2) :
    let rows := fun a ω => avg (mass a ω) fun t =>
      ∑ j : Fin n, ForgettingBit.kl (k a ω t (remaining j)) (q ω t)
    let paths := fun a ω => avg (mass a ω) fun t =>
      klSum (law n (script (k a ω t)) x) (law n (passive (target (q ω t))) x)
    value short fine w (rows false) (rows true) =
      value short fine w (paths false) (paths true) := by
  intro rows paths
  have agree : paths = rows := by
    funext a ω
    exact congrArg (avg (mass a ω)) (funext fun t => (replay_charge (hq ω t) (hk a ω t) x).2)
  rw [agree]

end
end Equus.NestedRecords

#print axioms Equus.NestedRecords.best_isLeast
#print axioms Equus.NestedRecords.saving_le_value
#print axioms Equus.NestedRecords.value_eq_sum
#print axioms Equus.NestedRecords.value_formula
#print axioms Equus.NestedRecords.value_nonneg
#print axioms Equus.NestedRecords.value_zero_iff
#print axioms Equus.NestedRecords.value_pos_iff
#print axioms Equus.NestedRecords.free_iff_canJudge
#print axioms Equus.NestedRecords.value_chain
#print axioms Equus.NestedRecords.one_bit_suffices
#print axioms Equus.NestedRecords.redundant
#print axioms Equus.NestedRecords.full_erasure
#print axioms Equus.NestedRecords.margin_eq_mass_diff
#print axioms Equus.NestedRecords.conditional_price
#print axioms Equus.NestedRecords.price_split
#print axioms Equus.NestedRecords.extra_field_pos_iff
#print axioms Equus.NestedRecords.clock_redundant
#print axioms Equus.NestedRecords.decode_two
#print axioms Equus.NestedRecords.two_report_value
#print axioms Equus.NestedRecords.value_offset
#print axioms Equus.NestedRecords.control_value
#print axioms Equus.NestedRecords.replay_value
