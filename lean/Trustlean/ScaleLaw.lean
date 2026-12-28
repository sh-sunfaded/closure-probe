import Mathlib
import Trustlean.LocationScale

/-!
# 第11節: 積の形の位置曲線と、位置の測定誤差

提案ごとの一貫性が `S = M · exp(ς Z)`(`M` は位置、`ς` は相対的な幅)に従うとき、
受理 `S < τ` は `Z < log(τ/M)/ς` と同値で、`Z ~ N(0,1)` なら受理率は `Φ(log(τ/M)/ς)` になる。
位置を誤差つきの値 `M·exp(ε)` で置き換えると、`z` の残差は `ε/ς` そのものになる。
-/

open MeasureTheory ProbabilityTheory Set
open scoped NNReal

namespace Trust

/-- Φ は狭義単調(正規分布はどの区間にも正の質量を置く)。 -/
theorem Phi_strictMono : StrictMono Phi := by
  intro x y hxy
  have hsplit : Phi y = Phi x + (gaussianReal 0 1).real (Ioc x y) := by
    unfold Phi
    rw [← Set.Iic_union_Ioc_eq_Iic hxy.le,
      measureReal_union (Set.Iic_disjoint_Ioc le_rfl) measurableSet_Ioc]
  have hpos : 0 < (gaussianReal 0 1).real (Ioc x y) := by
    rw [measureReal_def, ENNReal.toReal_pos_iff]
    refine ⟨pos_iff_ne_zero.2 fun h0 => ?_, measure_lt_top _ _⟩
    have hv := gaussianReal_absolutelyContinuous' (0 : ℝ) (v := 1) one_ne_zero h0
    rw [Real.volume_Ioc, ENNReal.ofReal_eq_zero] at hv
    linarith
  linarith

/-- 積の形の受理条件: `M·exp(ς z) < τ ⟺ z < log(τ/M)/ς`。 -/
theorem scale_accept_iff {τ M ς : ℝ} (hτ : 0 < τ) (hM : 0 < M) (hς : 0 < ς) (z : ℝ) :
    M * Real.exp (ς * z) < τ ↔ z < Real.log (τ / M) / ς := by
  rw [lt_div_iff₀ hς, mul_comm z ς, Real.lt_log_iff_exp_lt (div_pos hτ hM), lt_div_iff₀ hM,
    mul_comm]

/-- **積の形の位置曲線**: `S = M·exp(ς Z)`、`Z ~ N(0,1)` なら `P[S < τ] = Φ(log(τ/M)/ς)`。 -/
theorem scale_acceptRate {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω} [IsProbabilityMeasure P]
    {Z : Ω → ℝ} (hZ : HasLaw Z (gaussianReal 0 1) P) {τ M ς : ℝ}
    (hτ : 0 < τ) (hM : 0 < M) (hς : 0 < ς) :
    P.real {ω | M * Real.exp (ς * Z ω) < τ} = Phi (Real.log (τ / M) / ς) := by
  have hset : {ω | M * Real.exp (ς * Z ω) < τ} = Z ⁻¹' Iio (Real.log (τ / M) / ς) := by
    ext ω; simp only [mem_ofPred_eq, mem_preimage, mem_Iio]; exact scale_accept_iff hτ hM hς _
  rw [hset, ← map_measureReal_apply_of_aemeasurable hZ.aemeasurable measurableSet_Iio, hZ.map_eq]
  simpa using gaussian_Iio_eq_Phi 1 one_ne_zero (Real.log (τ / M) / ς)

/-- **符号の法則(厳密形)**: 同じ幅 `ς` の下では、受理率が上がることと位置が下がることは同値。
倍率の分布が同じなら、符号の予言が外れるのは位置を誤差つきで測ったときだけである。 -/
theorem scale_sign {τ Mf Mk ς : ℝ} (hτ : 0 < τ) (hf : 0 < Mf) (hk : 0 < Mk) (hς : 0 < ς) :
    Phi (Real.log (τ / Mf) / ς) < Phi (Real.log (τ / Mk) / ς) ↔ Mk < Mf := by
  rw [Phi_strictMono.lt_iff_lt, div_lt_div_iff_of_pos_right hς,
    Real.log_lt_log_iff (div_pos hτ hf) (div_pos hτ hk), div_lt_div_iff_of_pos_left hτ hf hk]

/-- **倍率の平均が動く場合の符号**: `log S` の平均が `log M + δ` で、`δ` が腕ごとに違うとき、
受理率が上がることは `log M + δ` が下がることと同値。`M` が下がっても `δ` がそれ以上に上がれば、受理率は下がる。
焼きなましで当てた隠れ層つきの `(κ)` で受理率が下がる主な原因は、この `δ` の上昇である。 -/
theorem scale_sign_shift {τ Mf Mk δf δk ς : ℝ} (hτ : 0 < τ) (hf : 0 < Mf) (hk : 0 < Mk)
    (hς : 0 < ς) :
    Phi ((Real.log (τ / Mf) - δf) / ς) < Phi ((Real.log (τ / Mk) - δk) / ς) ↔
      Real.log Mk + δk < Real.log Mf + δf := by
  rw [Phi_strictMono.lt_iff_lt, div_lt_div_iff_of_pos_right hς, Real.log_div hτ.ne' hf.ne',
    Real.log_div hτ.ne' hk.ne']
  constructor <;> intro h <;> linarith

/-- **幅が広がる場合も符号の法則は崩れる**: 位置が下がっても(`Mk < Mf < τ`)、幅の比 `ςk/ςf` が
`log(τ/Mk)/log(τ/Mf)` を超えれば、受理率は下がる。 -/
theorem scale_sign_fails_of_wider {τ Mf Mk ςf ςk : ℝ} (hk : 0 < Mk) (hkf : Mk < Mf) (hf : Mf < τ)
    (hςf : 0 < ςf) (hςk : 0 < ςk) (hw : Real.log (τ / Mk) / Real.log (τ / Mf) < ςk / ςf) :
    Phi (Real.log (τ / Mk) / ςk) < Phi (Real.log (τ / Mf) / ςf) := by
  have hMf : 0 < Mf := hk.trans hkf
  have hL : 0 < Real.log (τ / Mf) := Real.log_pos ((one_lt_div hMf).2 hf)
  apply Phi_strictMono
  rw [div_lt_div_iff₀ hL hςf] at hw
  rw [div_lt_div_iff₀ hςk hςf]
  linarith

/-- 上の条件を満たす例(`τ = 0.15`、位置は 0.14 → 0.139、幅は 0.138 → 0.18)。 -/
theorem scale_sign_fails_example :
    Phi (Real.log (0.15 / 0.139) / 0.18) < Phi (Real.log (0.15 / 0.14) / 0.138) := by
  have h14 : 0 < Real.log (0.15 / 0.14 : ℝ) := Real.log_pos (by norm_num)
  refine scale_sign_fails_of_wider (by norm_num) (by norm_num) (by norm_num) (by norm_num)
    (by norm_num) ?_
  rw [div_lt_div_iff₀ h14 (by norm_num)]
  have h : Real.log ((0.15 / 0.139 : ℝ) ^ 9) < Real.log ((0.15 / 0.14 : ℝ) ^ 11) :=
    Real.log_lt_log (by norm_num) (by norm_num)
  rw [Real.log_pow, Real.log_pow] at h
  push_cast at h
  linarith

/-- 吸収率 `a = (M(f) - M(κ∘f)) / M(f)`。 -/
noncomputable def absorption (Mf Mk : ℝ) : ℝ := (Mf - Mk) / Mf

/-- **積の形では、位置の項は吸収率だけで決まる**: `Δz = -log(1 - a)/ς`。 -/
theorem scale_position_term {τ Mf Mk ς : ℝ} (hτ : 0 < τ) (hf : 0 < Mf) (hk : 0 < Mk) :
    Real.log (τ / Mk) / ς - Real.log (τ / Mf) / ς = -Real.log (1 - absorption Mf Mk) / ς := by
  have h1 : 1 - absorption Mf Mk = Mk / Mf := by unfold absorption; field_simp; ring
  rw [h1, Real.log_div hτ.ne' hk.ne', Real.log_div hτ.ne' hf.ne', Real.log_div hk.ne' hf.ne']
  ring

/-- **差の形(第2.5節)では、吸収率だけでは決まらない**: 吸収率が同じで位置の項 `-ΔM/s` が違う2組がある。
第2.5節の「位置の項は吸収率で決まる」は差の形では正しくない(正しくは吸収率 × `M(f)/s`)。 -/
theorem additive_position_term_not_function_of_absorption (s : ℝ) (hs : s ≠ 0) :
    ∃ Mf Mk Mf' Mk' : ℝ, 0 < Mf ∧ 0 < Mk ∧ 0 < Mf' ∧ 0 < Mk' ∧
      absorption Mf Mk = absorption Mf' Mk' ∧ -(Mk - Mf) / s ≠ -(Mk' - Mf') / s := by
  refine ⟨2, 1, 4, 2, by norm_num, by norm_num, by norm_num, by norm_num, ?_, ?_⟩
  · unfold absorption; norm_num
  · intro h; rw [div_left_inj₀ hs] at h; norm_num at h

/-- 差の形での正しい関係: 位置の項 = 吸収率 × `M(f)/s`。 -/
theorem additive_position_term (Mf Mk s : ℝ) (hf : Mf ≠ 0) :
    -(Mk - Mf) / s = absorption Mf Mk * (Mf / s) := by
  unfold absorption; field_simp; ring

/-! ## 分布の形を仮定しない版

`S = M · ξ`(`ξ` の分布は被験体によらず共通)だけを仮定する。正規分布(`ξ = exp(ς Z)`)は1つの近似である。 -/

/-- `ξ` の分布が `μ` のときの受理率 `P[M ξ < τ]`。 -/
noncomputable def lawRate (μ : Measure ℝ) (τ M : ℝ) : ℝ := μ.real {ξ | M * ξ < τ}

/-- 受理率は比 `τ/M` だけで決まる。 -/
theorem lawRate_eq (μ : Measure ℝ) {τ M : ℝ} (hM : 0 < M) :
    lawRate μ τ M = μ.real (Iio (τ / M)) := by
  unfold lawRate
  congr 1
  ext ξ
  rw [mem_ofPred_eq, mem_Iio, lt_div_iff₀ hM, mul_comm]

/-- **符号の法則(分布の形によらない)**: `ξ` の分布が共通なら、位置が下がって受理率が下がることはない。 -/
theorem lawRate_antitone (μ : Measure ℝ) [IsFiniteMeasure μ] {τ Mf Mk : ℝ} (hτ : 0 < τ)
    (hk : 0 < Mk) (hkf : Mk ≤ Mf) : lawRate μ τ Mf ≤ lawRate μ τ Mk := by
  rw [lawRate_eq μ (hk.trans_le hkf), lawRate_eq μ hk]
  exact measureReal_mono (Iio_subset_Iio (div_le_div_of_nonneg_left hτ.le hk hkf))

/-- 2つの境目 `τ/M(f)` と `τ/M(κ∘f)` の間に `ξ` の質量があれば、位置が下がると受理率は必ず上がる。 -/
theorem lawRate_strict (μ : Measure ℝ) [IsFiniteMeasure μ] {τ Mf Mk : ℝ} (hτ : 0 < τ)
    (hk : 0 < Mk) (hkf : Mk ≤ Mf) (hmass : 0 < μ.real (Ico (τ / Mf) (τ / Mk))) :
    lawRate μ τ Mf < lawRate μ τ Mk := by
  have hle : τ / Mf ≤ τ / Mk := div_le_div_of_nonneg_left hτ.le hk hkf
  have hsplit : μ.real (Iio (τ / Mk)) = μ.real (Iio (τ / Mf)) + μ.real (Ico (τ / Mf) (τ / Mk)) := by
    have hd : Disjoint (Iio (τ / Mf)) (Ico (τ / Mf) (τ / Mk)) :=
      disjoint_left.2 fun _ h1 h2 => not_lt_of_ge h2.1 h1
    rw [← Iio_union_Ico_eq_Iio hle]
    exact measureReal_union hd measurableSet_Ico
  rw [lawRate_eq μ (hk.trans_le hkf), lawRate_eq μ hk, hsplit]
  linarith

/-! ## 位置の測定誤差 -/

/-- **余剰は測定誤差である**: 真の位置 `M` に対し受理率の `z` が `c + log(τ/M)/ς` のとき、
誤差つきの位置 `M·exp(ε)` から計算した残差は、ちょうど `ε/ς` になる。 -/
theorem surplus_eq_measurement_error {τ M ς : ℝ} (hτ : 0 < τ) (hM : 0 < M) (c ε : ℝ) :
    (c + Real.log (τ / M) / ς) - (c + Real.log (τ / (M * Real.exp ε)) / ς) = ε / ς := by
  rw [Real.log_div hτ.ne' hM.ne', Real.log_div hτ.ne' (by positivity),
    Real.log_mul hM.ne' (Real.exp_pos ε).ne', Real.log_exp]
  ring

/-- 余剰の分散は `Var(ε)/ς²`。 -/
theorem surplus_variance {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω} (ε : Ω → ℝ) (ς : ℝ) :
    variance (fun ω => ε ω / ς) P = variance ε P / ς ^ 2 := by
  simp_rw [div_eq_inv_mul]
  rw [variance_const_mul]; ring

/-- **回帰の希薄化**: `z = a + b x`(厳密)でも、誤差つきの `X = x + e`(`Cov(x,e) = 0`)に回帰すると、
傾きは `b` ではなく `λ b`、`λ = Var x/(Var x + Var e)` になる。 -/
theorem attenuated_slope {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω} [IsProbabilityMeasure P]
    {x e : Ω → ℝ} (hx : MemLp x 2 P) (he : MemLp e 2 P) (hxe : covariance x e P = 0) (a b : ℝ) :
    covariance (fun ω => a + b * x ω) (x + e) P / variance (x + e) P
      = variance x P / (variance x P + variance e P) * b := by
  have hc : covariance (fun ω => a + b * x ω) (x + e) P = b * variance x P := by
    rw [covariance_const_add_left (hx.integrable one_le_two |>.const_mul b),
      covariance_const_mul_left, covariance_add_right hx hx he, hxe, add_zero,
      covariance_self hx.aemeasurable]
  rw [hc, variance_add hx he, hxe]; ring

/-- **見かけの族の項**: 2つの族が同じ直線 `z = a + b x` に厳密に従っていても、族の平均位置 `μ₁, μ₂` が違えば、
誤差つきの位置への族ごとの回帰直線(傾き `λ b`)の切片は `(1-λ) b (μ₁ - μ₂)` だけずれる。 -/
theorem spurious_family_offset (a b lam μ₁ μ₂ : ℝ) :
    ((a + b * μ₁) - lam * b * μ₁) - ((a + b * μ₂) - lam * b * μ₂) = (1 - lam) * b * (μ₁ - μ₂) := by
  ring

end Trust
