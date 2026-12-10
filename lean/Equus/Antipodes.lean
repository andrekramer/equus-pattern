import Equus.Memory
import HamSandwich.SphereOddDegree.BorsukUlam

namespace Equus

/-- A continuous encoder from m+1 real coordinates to m identifies some
nonzero input with its negative. This restates Borsuk–Ulam in register notation. -/
theorem antipodal_collision {m : ℕ} {f : Coords (m + 1) → Coords m}
    (hf : Continuous f) : ∃ x ≠ 0, f x = f (-x) := by
  cases m with
  | zero =>
    refine ⟨fun _ => 1, ?_, Subsingleton.elim _ _⟩
    intro h
    have := congrFun h (0 : Fin 1)
    norm_num at this
  | succ n =>
    let g : C(SphereOddDegree.Sphere (n + 1), EuclideanSpace ℝ (Fin (n + 1))) :=
      ⟨fun p => WithLp.toLp 2 (f (WithLp.ofLp p.val)),
        (PiLp.continuous_toLp ..).comp
          (hf.comp ((PiLp.continuous_ofLp ..).comp continuous_subtype_val))⟩
    obtain ⟨p, same⟩ := SphereOddDegree.borsuk_ulam g
    refine ⟨WithLp.ofLp p.val, ?_, ?_⟩
    · intro h
      have hp : p.val = 0 := (WithLp.equiv 2 _).injective h
      have unit := Metric.mem_sphere.mp p.property
      simp [hp] at unit
    · exact congrArg WithLp.ofLp same

end Equus
