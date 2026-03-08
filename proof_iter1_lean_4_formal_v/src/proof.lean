/-
  DCD Core Properties: Formal Verification in Lean 4
  Three properties: Sequential Contraction Loss, DCD Monotonicity, Jacobian Decay Bound
-/
import Mathlib.Tactic
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Data.Real.Sqrt
import Mathlib.Algebra.Order.BigOperators.GroupWithZero.List

open Real List

/-! ## Helper Lemmas -/

/-- Product of a list of positive reals is positive -/
lemma list_prod_pos_of_pos (l : List ℝ) (hpos : ∀ x ∈ l, (0 : ℝ) < x) :
    0 < l.prod :=
  List.prod_pos hpos

/-- Product of a nonempty list of reals in (0,1) is strictly less than 1 -/
lemma list_prod_lt_one (l : List ℝ) (hpos : ∀ x ∈ l, (0 : ℝ) < x)
    (hlt1 : ∀ x ∈ l, x < 1) (hne : l ≠ []) :
    l.prod < 1 := by
  induction l with
  | nil => contradiction
  | cons a t ih =>
    simp only [List.prod_cons]
    by_cases ht : t = []
    · subst ht
      simp only [List.prod_nil, mul_one]
      exact hlt1 a (List.mem_cons_self a [])
    · have ha_pos : 0 < a := hpos a (List.mem_cons_self a t)
      have ha_lt1 : a < 1 := hlt1 a (List.mem_cons_self a t)
      have ht_pos : ∀ x ∈ t, 0 < x := fun x hx => hpos x (List.mem_cons_of_mem a hx)
      have ht_lt1 : ∀ x ∈ t, x < 1 := fun x hx => hlt1 x (List.mem_cons_of_mem a hx)
      have ht_prod_lt1 : t.prod < 1 := ih ht_pos ht_lt1 ht
      calc a * t.prod < a * 1 := mul_lt_mul_of_pos_left ht_prod_lt1 ha_pos
        _ = a := mul_one a
        _ < 1 := ha_lt1

/-- Product of (0,1)-list with length ≥ 2 is less than every element in the list.
    This is the key lemma for sequential contraction loss. -/
lemma list_prod_lt_mem (l : List ℝ) (hpos : ∀ x ∈ l, (0 : ℝ) < x)
    (hlt1 : ∀ x ∈ l, x < 1) (hlen : 2 ≤ l.length)
    (a : ℝ) (ha : a ∈ l) :
    l.prod < a := by
  obtain ⟨s, t, rfl⟩ := List.append_of_mem ha
  have ha_pos : 0 < a := hpos a (by simp)
  have hs_pos : ∀ x ∈ s, 0 < x := fun x hx => hpos x (by simp [hx])
  have ht_pos : ∀ x ∈ t, 0 < x := fun x hx => hpos x (by simp [hx])
  have hs_lt1 : ∀ x ∈ s, x < 1 := fun x hx => hlt1 x (by simp [hx])
  have ht_lt1 : ∀ x ∈ t, x < 1 := fun x hx => hlt1 x (by simp [hx])
  have hst_ne : s ++ t ≠ [] := by
    intro h
    simp at h
    obtain ⟨rfl, rfl⟩ := h
    simp at hlen
  have hst_pos : ∀ x ∈ s ++ t, 0 < x := by
    intro x hx; rw [List.mem_append] at hx
    rcases hx with hx | hx
    · exact hs_pos x hx
    · exact ht_pos x hx
  have hst_lt1 : ∀ x ∈ s ++ t, x < 1 := by
    intro x hx; rw [List.mem_append] at hx
    rcases hx with hx | hx
    · exact hs_lt1 x hx
    · exact ht_lt1 x hx
  have hst_prod_lt1 : (s ++ t).prod < 1 := list_prod_lt_one _ hst_pos hst_lt1 hst_ne
  rw [List.prod_append, List.prod_cons]
  have key : s.prod * (a * t.prod) = a * (s.prod * t.prod) := by ring
  rw [key, ← List.prod_append]
  exact mul_lt_of_lt_one_right ha_pos hst_prod_lt1

/-! ## Property 1: Sequential Contraction Loss -/

/-- The product of contractions in (0,1) with at least two factors is strictly
    less than any individual contraction factor. This is the core mathematical
    reason why cascading compressions lose more information. -/
theorem sequential_contraction_loss (l : List ℝ)
    (hpos : ∀ x ∈ l, (0 : ℝ) < x) (hlt1 : ∀ x ∈ l, x < 1) (hlen : 2 ≤ l.length) :
    ∀ a ∈ l, l.prod < a :=
  fun a ha => list_prod_lt_mem l hpos hlt1 hlen a ha

/-! ## Property 2: DCD Monotonicity -/

/-- Appending a compression stage with condition number κ > 1 strictly increases
    the DCD value (sum of logs). This ensures DCD is a well-ordered difficulty metric. -/
theorem dcd_monotonicity (kappas : List ℝ) (κ : ℝ) (hκ : 1 < κ) :
    (kappas.map Real.log).sum < ((kappas ++ [κ]).map Real.log).sum := by
  simp only [List.map_append, List.map_cons, List.map_nil,
             List.sum_append, List.sum_cons, List.sum_nil, add_zero]
  linarith [Real.log_pos hκ]

/-! ## Property 3: Jacobian Decay Bound -/

/-- For κ > 1, we have 1 < √κ -/
lemma one_lt_sqrt_of_one_lt (κ : ℝ) (hκ : 1 < κ) : 1 < Real.sqrt κ := by
  rw [show (1 : ℝ) = Real.sqrt 1 from Real.sqrt_one.symm]
  exact Real.sqrt_lt_sqrt (by norm_num) hκ

/-- For κ > 1, 1/√κ is in (0,1) -/
lemma inv_sqrt_pos_lt_one (κ : ℝ) (hκ : 1 < κ) :
    0 < 1 / Real.sqrt κ ∧ 1 / Real.sqrt κ < 1 := by
  refine ⟨by positivity, ?_⟩
  rw [div_lt_one (Real.sqrt_pos_of_pos (by linarith))]
  exact one_lt_sqrt_of_one_lt κ hκ

/-- The Jacobian decay product ∏(1/√κ_i) is strictly less than 1
    for any nonempty list of condition numbers > 1. -/
theorem jacobian_decay_lt_one (kappas : List ℝ)
    (hκ : ∀ κ ∈ kappas, 1 < κ) (hne : kappas ≠ []) :
    (kappas.map (fun κ => 1 / Real.sqrt κ)).prod < 1 := by
  apply list_prod_lt_one
  · intro x hx
    rw [List.mem_map] at hx
    obtain ⟨κ', hκ', rfl⟩ := hx
    exact (inv_sqrt_pos_lt_one κ' (hκ κ' hκ')).1
  · intro x hx
    rw [List.mem_map] at hx
    obtain ⟨κ', hκ', rfl⟩ := hx
    exact (inv_sqrt_pos_lt_one κ' (hκ κ' hκ')).2
  · intro h; simp at h; exact hne h

/-- Appending another condition number κ > 1 makes the Jacobian decay product
    strictly smaller — signal degradation increases with path length. -/
theorem jacobian_decay_decreasing (kappas : List ℝ) (κ : ℝ)
    (hκs : ∀ κ' ∈ kappas, 1 < κ') (hκ : 1 < κ) (_hne : kappas ≠ []) :
    (((kappas ++ [κ]).map (fun κ => 1 / Real.sqrt κ)).prod) <
    ((kappas.map (fun κ => 1 / Real.sqrt κ)).prod) := by
  simp only [List.map_append, List.map_cons, List.map_nil,
             List.prod_append, List.prod_cons, List.prod_nil, mul_one]
  have hprod_pos : 0 < (kappas.map (fun κ => 1 / Real.sqrt κ)).prod := by
    apply List.prod_pos
    intro x hx
    rw [List.mem_map] at hx
    obtain ⟨κ', hκ', rfl⟩ := hx
    exact (inv_sqrt_pos_lt_one κ' (hκs κ' hκ')).1
  exact mul_lt_of_lt_one_right hprod_pos (inv_sqrt_pos_lt_one κ hκ).2
