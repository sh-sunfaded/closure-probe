import Mathlib

/-!
# 第2.3節: 対応測定(結合プログラム)と受理率差

同じ乱数種 ω を f と κ∘f に与える結合測度 π の下で
`Δα = α(κ∘f) - α(f) = π(0,1) - π(1,0)`。
-/

open MeasureTheory

namespace Trust

variable {Ω : Type*} [MeasurableSpace Ω]

/-- **第2.3節**: 有限測度 μ の下で、受理事象 `A₁`(f の提案が受理)と
`A₂`(κ∘f の提案が受理)について `μ A₂ - μ A₁ = μ(A₂ \ A₁) - μ(A₁ \ A₂)`。
すなわち `Δα = π(0,1) - π(1,0)`(得 - 失)。 -/
theorem delta_alpha_eq_gain_sub_loss (μ : Measure Ω) [IsFiniteMeasure μ]
    {A₁ A₂ : Set Ω} (h₁ : MeasurableSet A₁) (h₂ : MeasurableSet A₂) :
    μ.real A₂ - μ.real A₁ = μ.real (A₂ \ A₁) - μ.real (A₁ \ A₂) := by
  have e₂ := measureReal_inter_add_sdiff (μ := μ) (s := A₂) h₁
  have e₁ := measureReal_inter_add_sdiff (μ := μ) (s := A₁) h₂
  rw [Set.inter_comm] at e₁
  linarith

/-- 得と失の言い換え: `A₂ \ A₁ = {ω | ¬A(T f ω) ∧ A(T κf ω)}` が `π(0,1)`。
受理率は合成プログラムの押し出し測度で `{1}` の質量として書ける。 -/
theorem acceptRate_as_pushforward (μ : Measure Ω) (acc : Ω → Bool) (hacc : Measurable acc) :
    (μ.map acc) {true} = μ {ω | acc ω = true} := by
  rw [Measure.map_apply hacc (measurableSet_singleton _)]
  rfl

end Trust
