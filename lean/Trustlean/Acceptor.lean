import Mathlib

/-!
# 第2.2〜2.4節: 受理器と簡約1(仮定 S1)

受理器 `A` はプロファイル(掃引角ごとの一貫性 `c`・準同型性 `h`・非自明性比 `ntr`)
に対する決定的な述語。仮定 S1 の下で受理は「一貫性の掃引角最大 < τ」と同値になる。
-/

open MeasureTheory

namespace Trust

/-- 掃引角ごとの輸送プロファイル。 -/
structure Profile (ι : Type*) where
  c : ι → ℝ
  h : ι → ℝ
  ntr : ι → ℝ   -- nt_θ / calib(θ)

variable {ι : Type*}

/-- 受理器(凍結ブロック1)。`med` は較正比の中央値を与える関数(具体形は問わない)。 -/
def accept (Θ : Finset ι) (τ : ℝ) (med : (ι → ℝ) → ℝ) (p : Profile ι) : Prop :=
  0.05 ≤ med p.ntr ∧ ∀ θ ∈ Θ, p.c θ < τ ∧ p.h θ < 0.10

/-- 仮定 S1: 準同型性と非自明性の条件が拘束しない。 -/
def S1 (Θ : Finset ι) (med : (ι → ℝ) → ℝ) (p : Profile ι) : Prop :=
  0.05 ≤ med p.ntr ∧ ∀ θ ∈ Θ, p.h θ < 0.10

/-- 一貫性の掃引角最大 `S = max_θ c_θ`。 -/
def maxCons (Θ : Finset ι) (hΘ : Θ.Nonempty) (p : Profile ι) : ℝ := Θ.sup' hΘ p.c

/-- **簡約1(第2.4節)**: S1 の下で `A(p) = 1 ⟺ max_θ c_θ < τ`。 -/
theorem accept_iff_maxCons_lt (Θ : Finset ι) (hΘ : Θ.Nonempty) (τ : ℝ)
    (med : (ι → ℝ) → ℝ) (p : Profile ι) (hS1 : S1 Θ med p) :
    accept Θ τ med p ↔ maxCons Θ hΘ p < τ := by
  unfold accept maxCons
  rw [Finset.sup'_lt_iff]
  constructor
  · rintro ⟨_, h⟩ θ hθ; exact (h θ hθ).1
  · intro h; exact ⟨hS1.1, fun θ hθ => ⟨h θ hθ, hS1.2 θ hθ⟩⟩

/-- 受理率の版: S1 がほとんど確実に成り立つなら
`α(g) = P_ω[A(T(g,ω))] = P_ω[S(g,ω) < τ]`。 -/
theorem acceptRate_eq {Ω : Type*} [MeasurableSpace Ω] (μ : Measure Ω)
    (Θ : Finset ι) (hΘ : Θ.Nonempty) (τ : ℝ) (med : (ι → ℝ) → ℝ)
    (T : Ω → Profile ι) (hS1 : ∀ᵐ ω ∂μ, S1 Θ med (T ω)) :
    μ {ω | accept Θ τ med (T ω)} = μ {ω | maxCons Θ hΘ (T ω) < τ} := by
  apply measure_congr
  filter_upwards [hS1] with ω hω
  exact accept_iff_maxCons_lt Θ hΘ τ med (T ω) hω

end Trust
