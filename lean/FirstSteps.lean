/-!
Two pitch changes arrive. Can a listener who retains just their sum always
say whether the second change was greater? Test the histories (0, 1) and (1, 0).
This small example uses integers and Lean's built-in tactics.
-/

example : ¬ ∃ answer : Int → Bool,
    ∀ a b : Int, answer (a + b) = decide (a < b) := by
  intro possible
  obtain ⟨answer, correct⟩ := possible
  -- Both histories leave the same total, 1. Look at the goals after each line.
  have rising : answer 1 = true := correct 0 1
  have falling : answer 1 = false := correct 1 0
  rw [rising] at falling
  contradiction
