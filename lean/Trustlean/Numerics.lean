import Mathlib
import Trustlean.LocationScale

/-!
# 第4.3・5.4・6・7・10節の数値の検算

本文に書かれた丸めた数値が、本文の入力値から正しく出ることを区間で確かめる。
-/

namespace Trust

/-! ## 平方根の区間 -/

lemma sqrt_215_bounds : 1.4662 < Real.sqrt 2.15 ∧ Real.sqrt 2.15 < 1.4663 := by
  constructor
  · rw [Real.lt_sqrt (by norm_num)]; norm_num
  · rw [Real.sqrt_lt' (by norm_num)]; norm_num

lemma sqrt_2_bounds : 1.41421 < Real.sqrt 2 ∧ Real.sqrt 2 < 1.41422 := by
  constructor
  · rw [Real.lt_sqrt (by norm_num)]; norm_num
  · rw [Real.sqrt_lt' (by norm_num)]; norm_num

lemma sqrt_08_bounds : 0.894427 < Real.sqrt 0.8 ∧ Real.sqrt 0.8 < 0.894428 := by
  constructor
  · rw [Real.lt_sqrt (by norm_num)]; norm_num
  · rw [Real.sqrt_lt' (by norm_num)]; norm_num

lemma sqrt_03012_bounds : 0.548816 < Real.sqrt 0.3012 ∧ Real.sqrt 0.3012 < 0.548817 := by
  constructor
  · rw [Real.lt_sqrt (by norm_num)]; norm_num
  · rw [Real.sqrt_lt' (by norm_num)]; norm_num

/-! ## 凍結値(第4.1節): β = +0.00141, s = 0.01724, σ = 0.276, ρ = -0.075 -/

/-- 凍結値の分母 `s σ √(2-2ρ)`。 -/
noncomputable def den0 : ℝ := 0.01724 * 0.276 * Real.sqrt (2 - 2 * (-0.075))

lemma den0_eq : den0 = 0.01724 * 0.276 * Real.sqrt 2.15 := by
  unfold den0; norm_num

lemma den0_bounds : 0.0069763 < den0 ∧ den0 < 0.0069771 := by
  rw [den0_eq]; obtain ⟨h1, h2⟩ := sqrt_215_bounds
  constructor <;> nlinarith

/-- 第10.4節「凍結値 0.00698」。 -/
theorem den0_round : 0.006975 ≤ den0 ∧ den0 < 0.006985 := by
  obtain ⟨h1, h2⟩ := den0_bounds; constructor <;> linarith

/-- 第6節: `σ s = 0.0048`(丸め)。 -/
theorem sigma_s_round : 0.00475 ≤ (0.276 : ℝ) * 0.01724 ∧ (0.276 : ℝ) * 0.01724 < 0.00485 := by
  norm_num

/-- 第6節: 分解能 `2 s σ √(2-2ρ) = 0.014`(丸め)。 -/
theorem resolution_round : 0.0135 ≤ 2 * den0 ∧ 2 * den0 < 0.0145 := by
  obtain ⟨h1, h2⟩ := den0_bounds; constructor <;> linarith

/-- 第6節: 別々の被験体(ρ = 0)では `0.0135`(丸め)。 -/
theorem resolution_rho0_round :
    0.01345 ≤ 2 * 0.01724 * 0.276 * Real.sqrt 2 ∧ 2 * 0.01724 * 0.276 * Real.sqrt 2 < 0.01355 := by
  obtain ⟨h1, h2⟩ := sqrt_2_bounds; constructor <;> nlinarith

/-- **第6節の一般形**: 分母が正なら `D ≥ 2 ⟺ |ΔM| ≥ 2 s σ √(2-2ρ)`。 -/
theorem D_ge_two_iff (ΔM s σ ρ : ℝ) (hden : 0 < s * σ * Real.sqrt (2 - 2 * ρ)) :
    2 ≤ decisionIndex ΔM s σ ρ ↔ 2 * (s * σ * Real.sqrt (2 - 2 * ρ)) ≤ |ΔM| := by
  unfold decisionIndex; rw [le_div_iff₀ hden]

/-! ## 第4.3節の表: ΔM・吸収率・D -/

/-- 凍結値での D を、`|ΔM|` から計算する。 -/
noncomputable def D0 (ΔM : ℝ) : ℝ := decisionIndex ΔM 0.01724 0.276 (-0.075)

lemma D0_eq (ΔM : ℝ) : D0 ΔM = |ΔM| / den0 := rfl

/-- D の区間を den0 の区間から出す補題。 -/
lemma D0_between (ΔM lo hi : ℝ) (hlo : lo * 0.0069771 ≤ |ΔM|) (hhi : |ΔM| ≤ hi * 0.0069763)
    (hlo0 : 0 ≤ lo) (_hhi0 : 0 ≤ hi) : lo ≤ D0 ΔM ∧ D0 ΔM ≤ hi := by
  obtain ⟨h1, h2⟩ := den0_bounds
  have hpos : 0 < den0 := by linarith
  rw [D0_eq]
  constructor
  · rw [le_div_iff₀ hpos]; nlinarith
  · rw [div_le_iff₀ hpos]; nlinarith

/-- (width2x): ΔM = 0.147270 - 0.166747 = -0.019477、吸収率 +0.1168、D = 2.79。 -/
theorem width2x :
    (0.147270 : ℝ) - 0.166747 = -0.019477 ∧
    (0.11675 : ℝ) ≤ 0.019477 / 0.166747 ∧ (0.019477 : ℝ) / 0.166747 < 0.11685 ∧
    2.785 ≤ D0 (-0.019477) ∧ D0 (-0.019477) ≤ 2.795 := by
  refine ⟨by norm_num, by norm_num, by norm_num, ?_⟩
  exact D0_between _ _ _ (by rw [abs_neg, abs_of_pos (by norm_num)]; norm_num)
    (by rw [abs_neg, abs_of_pos (by norm_num)]; norm_num) (by norm_num) (by norm_num)

/-- (both2x): ΔM = +0.010712、吸収率 -0.085、D = 1.53。 -/
theorem both2x :
    (0.137286 : ℝ) - 0.126574 = 0.010712 ∧
    (-0.0855 : ℝ) ≤ -0.010712 / 0.126574 ∧ (-0.010712 : ℝ) / 0.126574 < -0.0845 ∧
    1.525 ≤ D0 0.010712 ∧ D0 0.010712 ≤ 1.545 := by
  refine ⟨by norm_num, by norm_num, by norm_num, ?_⟩
  exact D0_between _ _ _ (by rw [abs_of_pos (by norm_num)]; norm_num)
    (by rw [abs_of_pos (by norm_num)]; norm_num) (by norm_num) (by norm_num)

/-- (width3x): ΔM = +0.004288、吸収率 -0.031、D = 0.61。 -/
theorem width3x :
    (0.144516 : ℝ) - 0.140228 = 0.004288 ∧
    (-0.0315 : ℝ) ≤ -0.004288 / 0.140228 ∧ (-0.004288 : ℝ) / 0.140228 < -0.0305 ∧
    0.605 ≤ D0 0.004288 ∧ D0 0.004288 ≤ 0.615 := by
  refine ⟨by norm_num, by norm_num, by norm_num, ?_⟩
  exact D0_between _ _ _ (by rw [abs_of_pos (by norm_num)]; norm_num)
    (by rw [abs_of_pos (by norm_num)]; norm_num) (by norm_num) (by norm_num)

/-- (both3x): ΔM = +0.014598、吸収率 -0.170、D = 2.09。 -/
theorem both3x :
    (0.100497 : ℝ) - 0.085899 = 0.014598 ∧
    (-0.1705 : ℝ) ≤ -0.014598 / 0.085899 ∧ (-0.014598 : ℝ) / 0.085899 < -0.1695 ∧
    2.085 ≤ D0 0.014598 ∧ D0 0.014598 ≤ 2.095 := by
  refine ⟨by norm_num, by norm_num, by norm_num, ?_⟩
  exact D0_between _ _ _ (by rw [abs_of_pos (by norm_num)]; norm_num)
    (by rw [abs_of_pos (by norm_num)]; norm_num) (by norm_num) (by norm_num)

/-- (both2x_s10800): ΔM = -0.004249、吸収率 +0.0276、D = 0.61。 -/
theorem both2x_s10800 :
    (0.149597 : ℝ) - 0.153846 = -0.004249 ∧
    (0.02755 : ℝ) ≤ 0.004249 / 0.153846 ∧ (0.004249 : ℝ) / 0.153846 < 0.02765 ∧
    0.605 ≤ D0 (-0.004249) ∧ D0 (-0.004249) ≤ 0.615 := by
  refine ⟨by norm_num, by norm_num, by norm_num, ?_⟩
  exact D0_between _ _ _ (by rw [abs_neg, abs_of_pos (by norm_num)]; norm_num)
    (by rw [abs_neg, abs_of_pos (by norm_num)]; norm_num) (by norm_num) (by norm_num)

/-- (both2x_s11400): ΔM = -0.000952、吸収率 +0.0063、D = 0.14。 -/
theorem both2x_s11400 :
    (0.149223 : ℝ) - 0.150175 = -0.000952 ∧
    (0.00625 : ℝ) ≤ 0.000952 / 0.150175 ∧ (0.000952 : ℝ) / 0.150175 < 0.00635 ∧
    0.135 ≤ D0 (-0.000952) ∧ D0 (-0.000952) ≤ 0.145 := by
  refine ⟨by norm_num, by norm_num, by norm_num, ?_⟩
  exact D0_between _ _ _ (by rw [abs_neg, abs_of_pos (by norm_num)]; norm_num)
    (by rw [abs_neg, abs_of_pos (by norm_num)]; norm_num) (by norm_num) (by norm_num)

/-- **第4.3節の符号の規則の前件**: 6点のうち `D ≥ 2` は (width2x) と (both3x) だけ。 -/
theorem D_ge_two_exactly :
    2 ≤ D0 (-0.019477) ∧ 2 ≤ D0 0.014598 ∧
    D0 0.010712 < 2 ∧ D0 0.004288 < 2 ∧ D0 (-0.004249) < 2 ∧ D0 (-0.000952) < 2 := by
  refine ⟨by linarith [width2x.2.2.2.1], by linarith [both3x.2.2.2.1],
    by linarith [both2x.2.2.2.2], by linarith [width3x.2.2.2.2],
    by linarith [both2x_s10800.2.2.2.2], by linarith [both2x_s11400.2.2.2.2]⟩

/-! ## 第5.3・5.4節 -/

/-- 第5.4節: `0.157827 - 0.153846 = 0.003981`、z の差 `0.003981 / s = 0.23`(丸め)。 -/
theorem seed_shift :
    (0.157827 : ℝ) - 0.153846 = 0.003981 ∧
    (0.225 : ℝ) ≤ 0.003981 / 0.01724 ∧ (0.003981 : ℝ) / 0.01724 < 0.235 := by
  norm_num

/-- 第5.3・6節: 回復点ありの帯は `[0.000175, 0.003846]`、回復点なしは `0.007827` 以上で分離し、
帯の幅 `0.0037`(丸め)は分解能 `2·den0`(≈0.014)より細かい。 -/
theorem band_separation :
    (0.003846 : ℝ) < 0.007827 ∧
    (0.00365 : ℝ) ≤ 0.003846 - 0.000175 ∧ (0.003846 : ℝ) - 0.000175 < 0.00375 ∧
    (0.003846 : ℝ) - 0.000175 < 2 * den0 := by
  refine ⟨by norm_num, by norm_num, by norm_num, ?_⟩
  linarith [den0_bounds.1]

/-- 第6節: 予測対象2構成の `|ΔM|`(0.0018, 0.0029)と M2R の2点(0.0042, 0.0010)は分解能を下回る。 -/
theorem below_resolution :
    (0.0018 : ℝ) < 2 * den0 ∧ (0.0029 : ℝ) < 2 * den0 ∧
    (0.004249 : ℝ) < 2 * den0 ∧ (0.000952 : ℝ) < 2 * den0 ∧
    (0.014598 : ℝ) > 2 * den0 ∧ (0.019477 : ℝ) > 2 * den0 := by
  obtain ⟨h1, h2⟩ := den0_bounds
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;> linarith

/-! ## 第7節の限界4 -/

/-- 分割型の適合予測の被覆の上限 `n/(n+1)`、`n = 6` で `0.857`(丸め)。 -/
theorem split_conformal_cap : (0.8565 : ℝ) ≤ 6 / 7 ∧ (6 : ℝ) / 7 < 0.8575 := by norm_num

/-! ## 第10節(rev1・rev2) -/

/-- 第10.2節: `s = 1/b = 0.0250529`、`β = -a0/b = +0.0063189`(7桁の丸め)。 -/
theorem rev1_s_beta :
    (0.02505285 : ℝ) ≤ 1 / 39.915474 ∧ (1 : ℝ) / 39.915474 < 0.02505295 ∧
    (0.00631885 : ℝ) ≤ 0.2522227 / 39.915474 ∧ (0.2522227 : ℝ) / 39.915474 < 0.00631895 := by
  norm_num

/-- 第10.4節: rev1 の分母 `s σ √(2-2ρ)`(s = 0.0250529, σ = 0.32, ρ = 0.6)は `0.00717`(丸め)。 -/
theorem rev1_den :
    0.007165 ≤ 0.0250529 * 0.32 * Real.sqrt (2 - 2 * 0.6) ∧
    0.0250529 * 0.32 * Real.sqrt (2 - 2 * 0.6) < 0.007175 := by
  have e : (2 : ℝ) - 2 * 0.6 = 0.8 := by norm_num
  rw [e]; obtain ⟨h1, h2⟩ := sqrt_08_bounds; constructor <;> nlinarith

/-- 第10.9節: rev2 の分母(ρ = 0.8494)は `0.0043998`(丸め)。 -/
theorem rev2_den :
    0.00439975 ≤ 0.0250529 * 0.32 * Real.sqrt (2 - 2 * 0.8494) ∧
    0.0250529 * 0.32 * Real.sqrt (2 - 2 * 0.8494) < 0.00439985 := by
  have e : (2 : ℝ) - 2 * 0.8494 = 0.3012 := by norm_num
  rw [e]; obtain ⟨h1, h2⟩ := sqrt_03012_bounds; constructor <;> nlinarith

/-- 第10.3節: 41点の CV+ で名目95%の分位点は `⌈0.95·(41+1)⌉ = 40` 番目、上限は `41/42`。 -/
theorem cvplus_rank : ⌈(0.95 : ℝ) * (41 + 1)⌉₊ = 40 ∧ (0.95 : ℝ) < 41 / 42 := by
  refine ⟨?_, by norm_num⟩
  rw [Nat.ceil_eq_iff (by norm_num)]; norm_num

end Trust
