import Mathlib

/-!
# 仮定 (S1) の背景: 輸送のコサイクルと準同型性

`δ^g(x) = f(g·x) f(x)⁻¹` は常にコサイクル `δ^{gh}(x) = δ^g(h·x) δ^h(x)` を満たす。
したがって輸送が `x` に依らなければ(一貫性が 0 なら)`T` は準同型になり、
一貫性の誤差が一様に小さければ準同型性の誤差も小さい。ただし受理器が使うのは一様な上界ではなく中央値で、
上界の大きさも閾値に届かない。(S1) は定理ではなく、測定で確かめる仮定である(第11節)。
-/

namespace Trust

variable {G X H : Type*} [Group G] [MulAction G X] [Group H]

/-- 輸送 `δ^g(x) = f(g·x) f(x)⁻¹`。 -/
def transport (f : X → H) (g : G) (x : X) : H := f (g • x) * (f x)⁻¹

/-- **自明コサイクル**: 任意の `f` で `δ^{gh}(x) = δ^g(h·x) δ^h(x)`。 -/
theorem transport_cocycle (f : X → H) (g h : G) (x : X) :
    transport f (g * h) x = transport f g (h • x) * transport f h x := by
  unfold transport; rw [mul_smul]; group

/-- **一貫性が完全なら準同型**: `δ^g(x) = T g`(全ての `x`)なら `T (gh) = T g · T h`。 -/
theorem consistent_imp_hom [Nonempty X] (f : X → H) (T : G → H)
    (hT : ∀ g x, transport f g x = T g) (g h : G) : T (g * h) = T g * T h := by
  obtain ⟨x⟩ := ‹Nonempty X›
  rw [← hT (g * h) x, transport_cocycle, hT, hT]

variable [PseudoMetricSpace H] [IsIsometricSMul H H] [IsIsometricSMul Hᵐᵒᵖ H]

/-- **一様な一貫性の誤差から準同型性の誤差へ**: 距離が両側不変(単位四元数の弦距離はこれを満たす)で、
全ての `x` で `dist (δ^g x) (T g) ≤ η g` なら `dist (T (gh)) (T g · T h) ≤ η (gh) + η g + η h`。 -/
theorem hom_error_le [Nonempty X] (f : X → H) (T : G → H) (η : G → ℝ)
    (hT : ∀ g x, dist (transport f g x) (T g) ≤ η g) (g h : G) :
    dist (T (g * h)) (T g * T h) ≤ η (g * h) + η g + η h := by
  obtain ⟨x⟩ := ‹Nonempty X›
  have h1 : dist (T (g * h)) (transport f (g * h) x) ≤ η (g * h) := by
    rw [dist_comm]; exact hT _ _
  have h2 : dist (transport f (g * h) x) (T g * transport f h x) ≤ η g := by
    rw [transport_cocycle, dist_mul_right]; exact hT _ _
  have h3 : dist (T g * transport f h x) (T g * T h) ≤ η h := by
    rw [dist_mul_left]; exact hT _ _
  calc dist (T (g * h)) (T g * T h)
      ≤ dist (T (g * h)) (transport f (g * h) x)
          + dist (transport f (g * h) x) (T g * transport f h x)
          + dist (T g * transport f h x) (T g * T h) := dist_triangle4 _ _ _ _
    _ ≤ η (g * h) + η g + η h := by linarith

omit [IsIsometricSMul Hᵐᵒᵖ H] in
/-- 相対値の形: 一様な一貫性の比 `c < 1` の下で、受理器の準同型性の比は `2c/(1-c)` 以下になる。 -/
theorem hom_ratio_le (T : G → H) {c : ℝ} (hc0 : 0 ≤ c) (hc1 : c < 1) (g h : G)
    (hpos : 0 < dist (T g) 1 + dist (T h) 1)
    (herr : dist (T (g * h)) (T g * T h)
      ≤ c * dist (T (g * h)) 1 + c * dist (T g) 1 + c * dist (T h) 1) :
    dist (T (g * h)) (T g * T h) / (dist (T g) 1 + dist (T h) 1) ≤ 2 * c / (1 - c) := by
  set e := dist (T (g * h)) (T g * T h) with he
  have h1 : dist (T g * T h) 1 ≤ dist (T g) 1 + dist (T h) 1 := by
    calc dist (T g * T h) 1 ≤ dist (T g * T h) (T g * 1) + dist (T g * 1) 1 := dist_triangle _ _ _
      _ = dist (T g) 1 + dist (T h) 1 := by rw [dist_mul_left, mul_one]; ring
  have h2 : dist (T (g * h)) 1 ≤ e + (dist (T g) 1 + dist (T h) 1) :=
    (dist_triangle _ (T g * T h) _).trans (by linarith)
  have h3 : e * (1 - c) ≤ 2 * c * (dist (T g) 1 + dist (T h) 1) := by nlinarith
  rw [div_le_div_iff₀ hpos (by linarith)]
  exact h3

/-- 上の上界が受理器の準同型性の閾値 0.10 を下回るのは一様な一貫性が `1/21`(約 0.048)未満のときで、
一貫性の閾値 0.15 では上界は 0.353 になり、0.10 を保証しない。(S1) はこの上界からは出てこないので、
測定で確かめる仮定として残る。 -/
theorem hom_bound_at_thresholds :
    (∀ c : ℝ, 0 ≤ c → c < 1 / 21 → 2 * c / (1 - c) < 0.10) ∧
      (0.10 : ℝ) < 2 * 0.15 / (1 - 0.15) := by
  refine ⟨fun c h0 h1 => ?_, by norm_num⟩
  rw [div_lt_iff₀ (by linarith)]; linarith

end Trust
