import Mathlib

/-!
# 第2.5節・第5.1節: 位置尺度の模型、決定指数、符号一致の確率

`z(g) = (τ - β - M(g)) / s + u_g`。κ を付けたときの z の差は
位置の項 `-ΔM/s` と幾何の項 `u_{κ∘f} - u_f` に分かれる。
幾何の項が `N(0, σ²(2-2ρ))` に従うとき、z の差の符号が位置の項の符号と一致する
確率は `Φ(D)`、`D = |ΔM| / (s σ √(2-2ρ))`。
-/

open MeasureTheory ProbabilityTheory Set
open scoped NNReal

namespace Trust

/-- 位置尺度の z 値。 -/
noncomputable def zval (τ β s M u : ℝ) : ℝ := (τ - β - M) / s + u

/-- **第2.5節の分解**: `z(κ∘f) - z(f) = -ΔM/s + (u_{κ∘f} - u_f)`。 -/
theorem z_diff_decomp (τ β s Mf Mk uf uk : ℝ) (hs : s ≠ 0) :
    zval τ β s Mk uk - zval τ β s Mf uf = -(Mk - Mf) / s + (uk - uf) := by
  unfold zval; field_simp; ring

/-- 決定指数。 -/
noncomputable def decisionIndex (ΔM s σ ρ : ℝ) : ℝ := |ΔM| / (s * σ * Real.sqrt (2 - 2 * ρ))

/-- 決定指数は「位置の項の大きさ / 幾何の項の標準偏差」である:
`D = |ΔM/s| / √(σ²(2-2ρ))`(`s, σ > 0`, `ρ ≤ 1`)。 -/
theorem decisionIndex_eq_ratio (ΔM s σ ρ : ℝ) (hs : 0 < s) (hσ : 0 < σ) (hρ : ρ ≤ 1) :
    decisionIndex ΔM s σ ρ = |-ΔM / s| / Real.sqrt (σ ^ 2 * (2 - 2 * ρ)) := by
  unfold decisionIndex
  rw [Real.sqrt_mul (sq_nonneg σ), Real.sqrt_sq hσ.le, abs_div, abs_neg, abs_of_pos hs]
  have : 0 ≤ 2 - 2 * ρ := by linarith
  field_simp

/-- 幾何の項の分散: `Var(u_{κ∘f}) = Var(u_f) = σ²`、相関 ρ(共分散 `ρσ²`)なら
`Var(u_{κ∘f} - u_f) = σ²(2-2ρ)`。 -/
theorem var_geom_term {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω} [IsFiniteMeasure P]
    {uf uk : Ω → ℝ} (hf : MemLp uf 2 P) (hk : MemLp uk 2 P) (σ ρ : ℝ)
    (hvf : variance uf P = σ ^ 2) (hvk : variance uk P = σ ^ 2)
    (hcov : covariance uk uf P = ρ * σ ^ 2) :
    variance (uk - uf) P = σ ^ 2 * (2 - 2 * ρ) := by
  rw [variance_sub hk hf, hvf, hvk, hcov]; ring

/-- 標準正規分布の累積分布関数 Φ。 -/
noncomputable def Phi (x : ℝ) : ℝ := (gaussianReal 0 1).real (Iic x)

/-- `N(0,v)` の下での `Iio a` の質量は `Φ(a/√v)`。 -/
lemma gaussian_Iio_eq_Phi (v : ℝ≥0) (hv : v ≠ 0) (a : ℝ) :
    (gaussianReal 0 v).real (Iio a) = Phi (a / Real.sqrt v) := by
  have hsv : 0 < Real.sqrt v := Real.sqrt_pos.2 (by positivity)
  -- N(0,v) = (√v · ·)_* N(0,1)
  have hmap : (gaussianReal 0 1).map (Real.sqrt v * ·) = gaussianReal 0 v := by
    rw [gaussianReal_map_const_mul]
    congr 1
    · simp
    · ext; simp [Real.sq_sqrt (NNReal.coe_nonneg v)]
  rw [← hmap, map_measureReal_apply (by fun_prop) measurableSet_Iio]
  have hpre : (Real.sqrt v * ·) ⁻¹' Iio a = Iio (a / Real.sqrt v) := by
    ext x; simp [lt_div_iff₀ hsv, mul_comm]
  rw [hpre, Phi]
  -- Iio と Iic の差は原子で、正規分布に原子はない
  have hIic : Iic (a / Real.sqrt v) = Iio (a / Real.sqrt v) ∪ {a / Real.sqrt v} :=
    (Set.Iio_union_right).symm
  have := nullSingletonClass_gaussianReal (μ := (0:ℝ)) (v := 1) one_ne_zero
  rw [hIic, measureReal_union (by simp) (measurableSet_singleton _)]
  simp [measureReal_def, measure_singleton]

/-- `N(0,v)` の対称性: `Ioi (-a)` の質量は `Iio a` の質量に等しい。 -/
lemma gaussian_Ioi_neg (v : ℝ≥0) (a : ℝ) :
    (gaussianReal 0 v).real (Ioi (-a)) = (gaussianReal 0 v).real (Iio a) := by
  have h := gaussianReal_map_neg (μ := 0) (v := v)
  rw [neg_zero] at h
  conv_rhs => rw [← h]
  rw [map_measureReal_apply (by fun_prop) measurableSet_Iio]
  congr 1
  ext x; simp

/-- **符号一致の確率(第2.5節)**: 幾何の項 `X = u_{κ∘f} - u_f` が `N(0, v)` に従い
(`v = σ²(2-2ρ) > 0`)、位置の項 `a = -ΔM/s` が正のとき、
`P[a + X > 0] = Φ(a/√v)`。 -/
theorem sign_agree_prob_pos {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω}
    [IsProbabilityMeasure P] {X : Ω → ℝ} (v : ℝ≥0) (hv : v ≠ 0)
    (hX : HasLaw X (gaussianReal 0 v) P) (a : ℝ) :
    P.real {ω | 0 < a + X ω} = Phi (a / Real.sqrt v) := by
  have hset : {ω | 0 < a + X ω} = X ⁻¹' Ioi (-a) := by
    ext ω; simp only [mem_ofPred_eq, mem_preimage, mem_Ioi]; constructor <;> intro h <;> linarith
  rw [hset, ← map_measureReal_apply_of_aemeasurable hX.aemeasurable measurableSet_Ioi, hX.map_eq,
    gaussian_Ioi_neg, gaussian_Iio_eq_Phi v hv]

/-- 位置の項が負のときも同じ: `P[a + X < 0] = Φ(|a|/√v)`。
したがって符号の一致確率は(a ≠ 0 なら)`Φ(|a|/√v) = Φ(D)`。 -/
theorem sign_agree_prob_neg {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω}
    [IsProbabilityMeasure P] {X : Ω → ℝ} (v : ℝ≥0) (hv : v ≠ 0)
    (hX : HasLaw X (gaussianReal 0 v) P) (a : ℝ) :
    P.real {ω | a + X ω < 0} = Phi (-a / Real.sqrt v) := by
  have hset : {ω | a + X ω < 0} = X ⁻¹' Iio (-a) := by
    ext ω; simp only [mem_ofPred_eq, mem_preimage, mem_Iio]; constructor <;> intro h <;> linarith
  rw [hset, ← map_measureReal_apply_of_aemeasurable hX.aemeasurable measurableSet_Iio, hX.map_eq,
    gaussian_Iio_eq_Phi v hv]

/-- `Φ(0) = 1/2`(対称性)。 -/
theorem Phi_zero : Phi 0 = 1 / 2 := by
  have h1 : (gaussianReal 0 1).real (Iio 0) = (gaussianReal 0 1).real (Ioi 0) := by
    have := gaussian_Ioi_neg 1 0
    rw [neg_zero] at this; exact this.symm
  have h2 : (gaussianReal 0 1).real (Iio 0) + (gaussianReal 0 1).real (Ici 0) = 1 := by
    rw [← measureReal_union (Set.disjoint_left.2 fun x hx hx' => absurd hx' (not_le.2 hx))
      measurableSet_Ici, Set.Iio_union_Ici, probReal_univ]
  have h3 : (gaussianReal 0 1).real (Ici 0) = (gaussianReal 0 1).real (Ioi 0) := by
    have := nullSingletonClass_gaussianReal (μ := (0:ℝ)) (v := 1) one_ne_zero
    rw [← Set.Ioi_union_left, measureReal_union (by simp) (measurableSet_singleton _)]
    simp [measureReal_def, measure_singleton]
  have h4 : Phi 0 = (gaussianReal 0 1).real (Iio 0) := by
    have := gaussian_Iio_eq_Phi 1 one_ne_zero 0
    simpa using this.symm
  linarith

/-- Φ は単調。 -/
theorem Phi_mono : Monotone Phi := by
  intro x y hxy
  exact measureReal_mono (Iic_subset_Iic.2 hxy)

/-- `D ≥ 0` なら一致確率 `Φ(D) ≥ 1/2`。 -/
theorem Phi_ge_half {D : ℝ} (hD : 0 ≤ D) : 1 / 2 ≤ Phi D := Phi_zero ▸ Phi_mono hD

/-- Φ は連続(正規分布は原子を持たない)。 -/
theorem Phi_continuous : Continuous Phi := by
  have hP : Phi = cdf (gaussianReal 0 1) := funext fun x => (cdf_eq_real _ x).symm
  have := nullSingletonClass_gaussianReal (μ := (0:ℝ)) (v := 1) one_ne_zero
  rw [hP, continuous_iff_continuousAt]
  intro x
  set F := cdf (gaussianReal 0 1)
  rw [F.mono.continuousAt_iff_leftLim_eq_rightLim, F.rightLim_eq]
  have h1 := F.measure_singleton x
  rw [measure_cdf, measure_singleton] at h1
  have h2 := F.mono.leftLim_le (le_refl x)
  have h3 : F x - Function.leftLim F x ≤ 0 := ENNReal.ofReal_eq_zero.1 h1.symm
  linarith

/-- **第5.1節**: `ΔM → 0` なら `D → 0` で、一致確率 `Φ(D) → 1/2`。 -/
theorem sign_agree_tendsto_half (s σ ρ : ℝ) :
    Filter.Tendsto (fun ΔM => Phi (decisionIndex ΔM s σ ρ)) (nhds 0) (nhds (1 / 2)) := by
  rw [← Phi_zero]
  have hc : Continuous fun ΔM => decisionIndex ΔM s σ ρ := by
    unfold decisionIndex; fun_prop
  have h0 : decisionIndex 0 s σ ρ = 0 := by simp [decisionIndex]
  have := (Phi_continuous.comp hc).tendsto 0
  rw [Function.comp_apply, h0] at this
  exact this

/-- **第5.1節**: 吸収率 `-ΔM/M(f)` の符号は位置の項 `-ΔM/s` の符号と常に一致する
(`M(f) > 0`, `s > 0`)。正・負・零の3通りすべてで同値。 -/
theorem absorption_sign_eq_position_sign (ΔM Mf s : ℝ) (hM : 0 < Mf) (hs : 0 < s) :
    (0 < -ΔM / Mf ↔ 0 < -ΔM / s) ∧ (-ΔM / Mf < 0 ↔ -ΔM / s < 0) ∧
      (-ΔM / Mf = 0 ↔ -ΔM / s = 0) := by
  refine ⟨?_, ?_, ?_⟩
  · rw [div_pos_iff_of_pos_right hM, div_pos_iff_of_pos_right hs]
  · constructor <;> intro h
    · have := (div_neg_iff.1 h); exact div_neg_of_neg_of_pos (by rcases this with ⟨_, h'⟩ | ⟨h', _⟩ <;> linarith) hs
    · have := (div_neg_iff.1 h); exact div_neg_of_neg_of_pos (by rcases this with ⟨_, h'⟩ | ⟨h', _⟩ <;> linarith) hM
  · rw [div_eq_zero_iff, div_eq_zero_iff]; simp [hM.ne', hs.ne']

end Trust
