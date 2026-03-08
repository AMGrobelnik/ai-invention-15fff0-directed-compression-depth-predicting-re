# Lean 4 Formal Verification of DCD Core Properties: Sequential Contraction, Monotonicity, and Jacobian Decay

> **[Run in Lean Playground](https://live.lean-lang.org/#codez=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)**

[![Open in Lean](https://img.shields.io/badge/Lean_4-Verify_Proof-blue?logo=data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI+PHBhdGggZmlsbD0id2hpdGUiIGQ9Ik0xMiAyTDIgMTloMjBMMTIgMnoiLz48L3N2Zz4=)](https://live.lean-lang.org/#codez=PQWgUABBAiDC0VgewE4FMIAUVIA5pQBcBLNAZwC4IAxVAWwEMAbCANQOIDNiBjBkpADsIxYQBk0DYQBZIEACoALdBlw58RUpQgBlNAEcArmkElmiIYRQMeA8UjJkANDHgQAskKSEhvYoQBPFwApGyQAI2IpGDQ+AIgAISRDQQATMBBgMGI6XFRCD35FJmJwgDp5GxIebNz8wsJi0rKAQUFmALJiMjKdfB4opmoU22IhHrEkAHMyhIYumpy8ogam8uh+BjKAJUkmXv0iWuWC9yKS8pamKbRw6zKAeRRUglniKYeNflQegHEcQy4ADq/kUAC0CEgymJuoQwGA8CYILtzDCyHCwKAAIQQADEuIgAAk0EwNBAJHRGGQIJl4aAQFgcKlDLYIEhOBAGBASui2Ry8l0SAA3DDoZjU7oQAX+YgimlZJhoSlcnmEAD6aiQqQ1DjV7J11IAFCwqGiCoBcQgAlBBDYoBRAqIAAIggAA8IIAIIm5LkNAAYHRArRAADyu60UORQP0h/aa1IOgC8cjNZVjBogdocdJADOwWpZBXZnIggiEStwgW5sL5EDFTAlwl9TgAjNbJeiULxCEx4orHBBGtEm/KwIrlZX0RqmWqmOrSzaTeSq4Hbfana6PV6bX6qIGQy7LRGbcVCEO127PUwXG6Qy2j4IMFQWIADIggAG0ALphw8xpnBiCn+MIHCAI5FEZlRiEbkIAAd1BOQAB9i2IFh4wAPggHhLGsVJOzGQQEIw8YiwKYhFAgNDDy6XI2UEbs32TVNMMEMh30PYC1T4MhyHTAoqAKQCP0PAB2iAyEMcJeUUOEoBk0SlhoujXwYqdBGQlw6EMJg9XvVjZKgNAXSqdMZyHLlDWTOglQ48Y1S4pgOS5D8D1kkTFAYOU3LTKgoyLChAIzakzIsqymLIWySQc/tnL0tyPIYacT39LkbwTYzEqC2EyksuhrOY8L7OI6LZNijApK8iBnXPfsXB8t0/IgTgUnXRQ3TQ9N7TdczMuy3Kwv1bKixaoqZJKniEtPCr109Qgrz/ACGqat0WvI9DjyHTrgpy0K9U4NUBq5IbDygUaytTEz/UIFNfxS+rSLG+0yvOqSjow5geCLAAqfsrq1P8uS++aNK0mc9s0naDWnNBOAKU6pye+KBReqA1XI3zAKB7SMAYJGIBRm7/PikysxzJl82rRsWxAVUYNBbkTCmRoIEAUyIIAAJhEale2pAdhDQEUUHiEklRMEjhEaDBVTKQ8lElSVxYgABrNAeyVRgGtQUSDGMUxBkI0xrAg4QmAcHph1HNXVUnLUEr2pV539M0A2tFcHH9SqN0vLd/V3UND1tc6zw92ab2d4okSodnABMibkykVQQGcUYbDS5HdQ5TosLy/WSf1+kMU8A4C5AiQgGFECBAAvyZxqprTgmEAS/JUuTBhcHwNJwYGty5BOhHXe8v7UoCotDWAuTcmik6wtXSaqqr2rUsa4Qlta1aOptEeqNwN8Ws/Lv3NK9Up/d6aar/OrAIX5rl/a13OvX+TX238e9/TMKA+njcq+vf958W9Mr7W9cw94gby3i6Hex1n6PUSoHY+658YLUXn/FaaV1pr2AffR+u8PITnvP6akABqfB/YIAvg/KlQuslRBWCQOmSi8l+C0NksXUuwhy4oFri4dh9cB50OogwsO+EIHYIPr3d+noCFEJmhAOe9UKEySoTgS+ABuGs0F6LdSss3VuqR3ychhi6Q8KBOLcWWrBRmy1EItWEhAAyRlFCTxvn/axtjWSnUcVYoRpUJxvyPqJCAhDq5f3mnIqACiaFLxUSgNRSkNE5S0SYHReinGySMfMExbozFkQsckmSIkXEw1folJezjDKuPVOdYpniX4HzhtAm0Eioo/TjPAy2Z1Zy4JRvYkR1IunjWqWqe8cgonqPRE0tU8S0guGUtbUKul0zPyVvEKgPRYwQC+snNZ31YzWkAv9epTTNmXW2eQ+IHZ45DOiYslwgAEwkXKM1MEydFyHyRADGIN9TvPvGqDsUwpLzLTL0tpTYsw4nxIyRERB4hNioHoIwItdbIH1lUPC5ITbDkxNmBQihVCk1ZIWJiVhkVETLhTa0mSkmKnmAUQg0EaGcCqD8DmokrCdm7N+cg3M3LCCkPEMCspiDMnMASg2dgGoMpQGULFstOUYEwugV5RQlT8F4MwQxkgyCQWgooeInE+A4XjoRXI6BHB4U5g4DAdBUAYFEJwegyqhCStpOLK1dBNZwp1swXKhLDbTjRcaB2S4k6DxgZuX03trR7lDj4qam4glRvDmzCA0d9hxwTlnGSzouQXhcDnZpaM5AXwOlyNqrTam21dSwQeACBGDWxhi0FBJcwaArKzKgcAECeBLD4VSAwKy0gxQyFoLcEmiCmEWTCRqOUovRAwG4NNGZMRwqKwQhg6DhAIBAQAXcAQHQkOdsrLeWCB4GKLiZBDzy3bRAIUzBjD1NXdWY2UwyCWklTLakJgxLGtcAgSUXJoIkiYCAVALx0BxhwpwbgPBNIVksiyngjqsjOvQK61IPBtSWq7b4Xt8RDQKy0fMANvJlzbtTkeEj38QybvTVAXD+GeiME3iiFN0wX1iVdSGQ0tGW4EYCa+Tdn4srN2RHsWOLGyhsZOXIEBQhFIWWbuM4dky7mXQY71KZ3V5OqUvDjPSyY2MKe0ep0Z+nQpGcuvprTLgGCpG1AAL0hHMko7QOyM1fEx0TUwAX8ZBXiRt6gCAVgAMxUFCJhSI0RoCxAYPEJIKQ4z9vpDQDW27d0uH/fMuUQ4QyACwibdtJzZclLDbMghxZy7SKzOG05HlyKHI1lrdYYKPCeYOJ0rW7JNQGGa+MgigkBqMNBNQMgF3MlZWEOTgOBXUjdK5jcTARKRzJedNogxW2tAOLPQAZq7rS1eJkllA7XUv/mALlplJKfTNmtPl1WXJRBClsjNgUNs5yGmq6HOrf4qMOkPD5IcwBmv7FGwUbdgByIm/v95bwO5odZrFDUQGBy4j2lMKfwQQIAAH41R1wuW+HC93PkYENJDiG+p7TracwwFzidLSLdKQWL5IMgfgwq1D3bA6sUYFCxEKIwgXhxClLigogB4IgGydzdapiCtmpPu2wdEub9i5f+Q8tqDs8o2/eXIFZqb4qEEulFK610EGpLuhDYAkN2wAFZhHC4INUfPovPdwVx3ABHTSBr9rVt27XPR4e41XerX3bS4KoL7l31JSGfm+7JZ38xBOb0NBfbdbU/sA9aysKjL7VnwLkVouXsIrbagJ3IESYTL6GOiZtPazddH8IMUw8IJcy7l03QAchcLVtvNduH1Q8TJF5ho7sPZW09gnW6W9kbH+mVvloX3AqgCX/W4ScmdYr7EqvuAa/6MPMwpvrf29767w3Hvde+905tIPpnI/2kYFbxP2/HeZ9lFZsXkQi/0wqJAfwlRLzFC4MUHtodbRUdTkLtbFA7RdGUSCA3ddA7FLb+RgJWGVCALnG3CAe3eIWMfMSiODLsYBRgJgRUA7QAFAI5Iph2gWAXgphsJ7VhBRBj11VuJyUXdGZU1GhTdzdXUrcwsec7cosAheD6D5hgCY9qQ3ciNnY3sPdN1RDJpb8fc6MXAA8W93t/QA9nY1Rf8HxFY6MSE3xI9wxo9ONQ8eMiE+MBMGMbRE9kEU9IcGtM8mQI0/YRC49LCmok9d0IAIcRMgc7CmkwwC4QIoBpNaJ4gYlRlVNHkzM481NlNojLMdNZJpltRIjYjGJxgojUxLNXkwZSw5kTpUwp4fJnCLCE83DrDPDU8fCM8DlZFAiZJc94gkiDRDxS9KkZIutK8GNN9l82QG8WEK4D8O9OFa4j9/IT99Iz8B9BB7tL9dRR9b9bRpDJ8H9Z9nkz83kytHc0Bvl3g/k7QpwycL9Hs5jr92tasX1n8gA)

---

## Summary

Lean 4 + Mathlib formal proofs of three DCD core properties, all verified (verified=true, has_sorries=false, no errors/warnings). (1) Sequential Contraction Loss: product of (0,1)-list with ≥2 elements is strictly less than every element — proved via List.append_of_mem decomposition and mul_lt_of_lt_one_right. (2) DCD Monotonicity: appending log(κ) with κ>1 strictly increases the sum — proved via simp+linarith with Real.log_pos. (3) Jacobian Decay Bound: product of 1/√κ_i is <1 and strictly decreasing when appending — proved via one_lt_sqrt_of_one_lt, inv_sqrt_pos_lt_one, and delegation to list_prod_lt_one. Nine lemmas/theorems total, all compiler-verified.

## Lean Code

```lean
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

```

---
*Generated by AI Inventor Pipeline*
