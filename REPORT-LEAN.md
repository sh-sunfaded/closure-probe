# 理論の形式検証(Lean 4)の報告 2026-12-26

(THEORY-TRUST.md)(信頼の運搬の理論)のうち、演繹で導かれている主張を (Lean 4)+(Mathlib) で証明した。新規測定はしていない。理論の文書・正本・実装はどれも書き換えていない。(Lean) のソースは付録Aに全文を載せた(2026-12-27 に (lean/) へも追加)。

## 1. 結論

- 定理42本と補題10本(計52本)を証明し、全て (sorry) なしでビルドが通った。依存する公理は (Lean) の標準の3つ((propext)(Classical.choice)(Quot.sound))だけである。
- 第2〜6節の導出(簡約1、受理率差の分解、位置尺度の分解、符号一致の確率 (Phi(D))、吸収率の符号、分類(B)の同値、帯への選別)は、本文が置いた仮定の下で全て成り立つ。
- 本文の数値(第4.3節の (Delta M)・吸収率・(D)、第5.4・6・7・10節の数値)は、本文の入力値から計算して全て本文の丸めと一致した。
- 本文との食い違いは1点だけ見つかった。第5.2節の同値の左端は、本文の (0 < M(f) - tau) ではなく (0 <= M(f) - tau) が正しい(第3.1節)。受理器が狭義の不等号 (c < tau) を使うので、(M(f) = tau) の被験体は非閉包で、(B) に入りうる。この境界の1点を除けば本文の形でも同値である(定理 (classB_iff_strict))。実測の (M) は連続値なので、既存の判定には影響しない。
- 仮定(S1)(S2)そのものや、当てはめ・区間・予測は経験的な主張なので、証明の対象にしていない(第4節)。

## 2. 環境

| 項目 | 値 |
| --- | --- |
| (Lean) | (leanprover/lean4:v4.38.0-rc2) |
| (Mathlib) | (v4.38.0-rc2)(コミット (3b556f815b813d7d43e156c4ffc2c07abb413ce0)) |
| ソース | 5ファイル・544行(付録A) |
| ビルド | `lake build` が成功(18495 jobs) |

ソースの (SHA-256):

```text
d9556af16e3ec6a2774c984fd228d692eff8363a9927099823965cc1743bf359  Trustlean/Acceptor.lean
08f01edafb7cd0a4fb58e8fcadfec2ab4d1ff91db1f5da4c17f81d91b64e0bba  Trustlean/Coupling.lean
581aca2fd7c933ff78c4460f2c313ad1303b720a30a4702498f358a757c96250  Trustlean/LocationScale.lean
b770b1090948e786e6b0cb5e54b5a4ec884ca6f467238c50e3f09e5036fdd1d1  Trustlean/Classification.lean
8640fd3b66702aae9c1ed1c81c306005b563287316f49fcb66fefee2b9cecd60  Trustlean/Numerics.lean
```

## 3. 証明した主張

### 3.1 導出(第2〜5節)

| 本文 | 主張 | 定理 | 置いた仮定 |
| --- | --- | --- | --- |
| 2.4 | (S1) の下で (A(p) = 1) と (max_theta c_theta < tau) は同値 | (accept_iff_maxCons_lt) | 掃引角の集合は有限・非空 |
| 2.4 | (S1) がほとんど確実に成り立てば (alpha(g) = P[S(g, omega) < tau]) | (acceptRate_eq) | 同上 |
| 2.3 | 受理率は合成プログラムの押し出し測度が (1) に置く質量 | (acceptRate_as_pushforward) | 受理が可測 |
| 2.3 | (Delta alpha = pi(0,1) - pi(1,0))(得 − 失) | (delta_alpha_eq_gain_sub_loss) | 有限測度、受理事象が可測 |
| 2.5 | (z(kappa∘f) - z(f) = -Delta M / s + (u_{kappa∘f} - u_f)) | (z_diff_decomp) | (s ≠ 0) |
| 2.5 | 幾何の項の分散は (sigma^2 (2 - 2 rho)) | (var_geom_term) | 2乗可積分、分散 (sigma^2)、共分散 (rho sigma^2) |
| 2.5 | (D) は「位置の項の大きさ / 幾何の項の標準偏差」 | (decisionIndex_eq_ratio) | (s, sigma > 0)、(rho <= 1) |
| 2.5 | 位置の項 (a) が正のとき (P[a + X > 0] = Phi(a / sqrt v)) | (sign_agree_prob_pos) | 幾何の項 (X ~ N(0, v))、(v > 0) |
| 2.5 | (a) が負のとき (P[a + X < 0] = Phi(-a / sqrt v)) | (sign_agree_prob_neg) | 同上 |
| 2.5 | (Phi(0) = 1/2)、(Phi) は単調、(D >= 0) なら (Phi(D) >= 1/2) | (Phi_zero)(Phi_mono)(Phi_ge_half) | なし |
| 5.1 | (Phi) は連続で、(Delta M → 0) なら一致確率 (Phi(D) → 1/2) | (Phi_continuous)(sign_agree_tendsto_half) | なし |
| 5.1 | 吸収率 (-Delta M / M(f)) と位置の項 (-Delta M / s) の符号は常に一致する(正・負・零の全て) | (absorption_sign_eq_position_sign) | (M(f) > 0)、(s > 0) |
| 5.2 | 回復点あり ⟺ (M(f) - tau < R_max(f)) | (recovered_iff) | 階梯は有限・非空 |
| 5.2 | (B(f)) ⟺ (0 <= M(f) - tau < R_max(f)) | (classB_iff) | 同上 |
| 5.2 | (M(f) ≠ tau) なら本文どおりの (0 < M(f) - tau < R_max(f)) と同値 | (classB_iff_strict) | 同上 |
| 5.2 | (B) なら回復点の段では (Delta M < 0) かつ (M(f) - tau < abs(Delta M)) | (classB_deltaM) | なし |
| 5.2 | (B) でも (abs(Delta M)) はいくらでも小さくなりうる(反例の構成) | (classB_deltaM_arbitrarily_small) | なし |
| 5.3 | 非閉包のとき、回復点なし ⟺ (R_max(f) <= M(f) - tau) | (not_recovered_iff) | 階梯は有限・非空 |
| 5.4 | (B) への所属は (M(f)) が窓 ([tau, tau + R_max)) に入るかどうかで決まる | (classB_iff_window) | 同上 |

補足:

- 第2.5節の「符号が一致する確率は (Phi(D))」は、(sign_agree_prob_pos)・(sign_agree_prob_neg) と (decisionIndex_eq_ratio) を合わせたものである。幾何の項が正規分布 (N(0, sigma^2 (2 - 2 rho))) に従うことは仮定(S2)の一部として仮定し、証明していない。二項のばらつきを無視する点も本文と同じである。
- (Phi) は (Mathlib) の (gaussianReal 0 1) の (Iic x) の質量として定義した。
- (classB_deltaM_arbitrarily_small) は、第5.2節の「(B) の被験体に (kappa) を付けたときの受理率の変化の符号は理論の上で決まらない」の根拠(帯の中では (abs(Delta M)) も小さくなりうる)を、存在の形で示したものである。

### 3.2 数値の検算(第4.3・5.3・5.4・6・7・10節)

本文の入力値から区間で計算し、本文の丸めの範囲に入ることを証明した。平方根は (sqrt 2.15 ∈ (1.4662, 1.4663)) のような有理数の区間で挟んだ。

| 本文 | 本文の値 | 証明した範囲 | 定理 |
| --- | --- | --- | --- |
| 6 | (sigma s = 0.0048) | ([0.00475, 0.00485)) | (sigma_s_round) |
| 6・10.4 | 凍結値の分母 (s sigma sqrt(2 - 2 rho) = 0.00698) | ((0.0069763, 0.0069771)) | (den0_bounds)(den0_round) |
| 6 | 分解能 (2 s sigma sqrt(2 - 2 rho) = 0.014) | ([0.0135, 0.0145)) | (resolution_round) |
| 6 | (rho = 0) での分解能 0.0135 | ([0.01345, 0.01355)) | (resolution_rho0_round) |
| 6 | 一般形: (D >= 2) ⟺ (abs(Delta M) >= 2 s sigma sqrt(2 - 2 rho)) | 等式の同値 | (D_ge_two_iff) |
| 4.3 | (width2x): (Delta M = -0.019477)、吸収率 +0.1168、(D = 2.79) | 全て丸めの範囲内 | (width2x) |
| 4.3 | (both2x): +0.010712、-0.085、1.53 | 同上 | (both2x) |
| 4.3 | (width3x): +0.004288、-0.031、0.61 | 同上 | (width3x) |
| 4.3 | (both3x): +0.014598、-0.170、2.09 | 同上 | (both3x) |
| 4.3 | (both2x_s10800): -0.004249、+0.0276、0.61 | 同上 | (both2x_s10800) |
| 4.3 | (both2x_s11400): -0.000952、+0.0063、0.14 | 同上 | (both2x_s11400) |
| 4.3 | 6点のうち (D >= 2) は (width2x) と (both3x) だけ | 6個の不等式 | (D_ge_two_exactly) |
| 5.4 | (M) の差 0.003981、(z) の差 0.23 | ([0.225, 0.235)) | (seed_shift) |
| 5.3・6 | 回復点ありの帯(0.000175〜0.003846)と回復点なし(0.007827〜)は分離し、帯の幅 0.0037 は分解能より細かい | 不等式 | (band_separation) |
| 6 | (abs(Delta M)) が 0.0018・0.0029・0.0042・0.0010 は分解能未満、0.0146・0.0195 は分解能超 | 不等式 | (below_resolution) |
| 7.4 | 分割型の適合予測の被覆の上限 (6/7 = 0.857) | ([0.8565, 0.8575)) | (split_conformal_cap) |
| 10.2 | (s = 1/b = 0.0250529)、(beta = -a0/b = +0.0063189) | 7桁の丸めの範囲内 | (rev1_s_beta) |
| 10.4 | rev1 の分母 0.00717 | ([0.007165, 0.007175)) | (rev1_den) |
| 10.9 | rev2 の分母 0.0043998 | ([0.00439975, 0.00439985)) | (rev2_den) |
| 10.3 | 41点の CV+ の分位点は (ceil(0.95 × 42) = 40) 番目、上限 (41/42 > 0.95) | 等式と不等式 | (cvplus_rank) |

第4.3節の (D) は (abs(Delta M)) を凍結値の分母で割った値として計算した。第4.3節の表の「位置の項」の列(受理率の単位)と (Phi(D)) の列は (Phi) の数値を要するので検算していない。

## 4. 証明していないもの

次は演繹ではなく経験的な主張か、統計手続きの性質なので、本書の対象外とした。

1. 仮定(S1)(提案ごとにも準同型性と非自明性が拘束しない)と仮定(S2)(位置尺度族と正規の余剰)そのもの。本書の定理は、これらを仮定として受け取ったときに本文の導出が正しいことだけを示す。
2. 最尤の当てはめの値((beta)(s)(sigma)(rho)、第4.1・10.2節)と、その不確かさ。
3. (Wilson) 区間と対応ブートストラップの被覆。
4. CV+ の理論保証 (1 - 2 alpha)(第10.3節)。分位点の番号と上限の数値だけを検算した。
5. 第4.2節の予測区間、第8節の予測と登録した数値、各実験の判定。

## 5. 再現

ソースは (lean/) にある(2026-12-27 に追加。付録Aと同じ内容で、第2節の (SHA-256) とも一致する)。

```sh
curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --default-toolchain none
cd lean
lake exe cache get
lake build
```

(CI) の (lean) ワークフロー((.github/workflows/lean.yml)、2026-12-27 に追加)は、(lean/) が変わったときにこのビルドと公理の監査((Trustlean) の全モジュールの宣言が標準の3つ以外の公理((sorry) を含む)に依存していれば失敗)を走らせる。

公理の確認には、次を書いたファイルを `lake env lean` で読む。

```lean
import Trustlean
open Trust
#print axioms classB_iff
#print axioms sign_agree_prob_pos
-- 他の定理も同様
```

## 付録A (Lean) のソース全文

### Trustlean.lean

```lean
import Trustlean.Acceptor
import Trustlean.Coupling
import Trustlean.LocationScale
import Trustlean.Classification
import Trustlean.Numerics
```

### Trustlean/Acceptor.lean

```lean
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
```

### Trustlean/Coupling.lean

```lean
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
```

### Trustlean/LocationScale.lean

```lean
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
```

### Trustlean/Classification.lean

```lean
import Mathlib

/-!
# 第5.2〜5.4節: 分類 (B) の同値な言い換え

仮定 S1 の下で「閉包」= 掃引角最大の一貫性 `M < τ`。
容量階梯 `L`(有限・非空)の段 `k` の一貫性を `Mk k` とする。
修正定義の (B): 恒等段が非閉包、かつ階梯のどこかの段で閉包(回復点あり)。
-/

namespace Trust

variable {K : Type*}

/-- 恒等段が閉包。 -/
def closed (τ Mf : ℝ) : Prop := Mf < τ

/-- 回復点あり。 -/
def recovered (L : Finset K) (Mk : K → ℝ) (τ : ℝ) : Prop := ∃ k ∈ L, Mk k < τ

/-- 修正定義の分類 (B)。 -/
def classB (L : Finset K) (Mk : K → ℝ) (τ Mf : ℝ) : Prop :=
  ¬ closed τ Mf ∧ recovered L Mk τ

/-- 最大の引き下げ幅 `R_max(f) = max_k (M(f) - M_k)`。 -/
noncomputable def Rmax (L : Finset K) (hL : L.Nonempty) (Mk : K → ℝ) (Mf : ℝ) : ℝ :=
  L.sup' hL (fun k => Mf - Mk k)

/-- 回復点あり ⟺ `M(f) - τ < R_max(f)`。 -/
theorem recovered_iff (L : Finset K) (hL : L.Nonempty) (Mk : K → ℝ) (τ Mf : ℝ) :
    recovered L Mk τ ↔ Mf - τ < Rmax L hL Mk Mf := by
  unfold recovered Rmax
  rw [Finset.lt_sup'_iff]
  constructor
  · rintro ⟨k, hk, h⟩; exact ⟨k, hk, by linarith⟩
  · rintro ⟨k, hk, h⟩; exact ⟨k, hk, by linarith⟩

/-- **第5.2節の同値**: `B(f) ⟺ 0 ≤ M(f) - τ < R_max(f)`。

注: 本文は `0 < M(f) - τ` と書いているが、受理器は `c < τ`(狭義)なので
`M(f) = τ` の点は非閉包であり (B) に入りうる。正確な左端は `≤`。 -/
theorem classB_iff (L : Finset K) (hL : L.Nonempty) (Mk : K → ℝ) (τ Mf : ℝ) :
    classB L Mk τ Mf ↔ 0 ≤ Mf - τ ∧ Mf - τ < Rmax L hL Mk Mf := by
  unfold classB closed
  rw [recovered_iff L hL Mk τ Mf, not_lt, sub_nonneg]

/-- 本文どおりの狭義の形(境界 `M(f) = τ` を除けば同値)。 -/
theorem classB_iff_strict (L : Finset K) (hL : L.Nonempty) (Mk : K → ℝ) (τ Mf : ℝ)
    (hne : Mf ≠ τ) :
    classB L Mk τ Mf ↔ 0 < Mf - τ ∧ Mf - τ < Rmax L hL Mk Mf := by
  rw [classB_iff L hL Mk τ Mf]
  constructor
  · rintro ⟨h1, h2⟩; exact ⟨lt_of_le_of_ne h1 (sub_ne_zero.2 hne).symm, h2⟩
  · rintro ⟨h1, h2⟩; exact ⟨h1.le, h2⟩

/-- (B) は ΔM の符号(負)を決めるが、大きさは `M(f) - τ` を超えるとしか言わない:
回復点の段 k では `ΔM_k = M_k - M(f) < 0` かつ `M(f) - τ < |ΔM_k|`。 -/
theorem classB_deltaM (L : Finset K) (Mk : K → ℝ) (τ Mf : ℝ)
    (hB : classB L Mk τ Mf) {k : K} (hk : Mk k < τ) :
    Mk k - Mf < 0 ∧ Mf - τ < |Mk k - Mf| := by
  have h0 : τ ≤ Mf := not_lt.1 hB.1
  have hneg : Mk k - Mf < 0 := by linarith
  refine ⟨hneg, ?_⟩
  rw [abs_of_neg hneg]; linarith

/-- (B) が `|ΔM|` を下から押さえるのは `M(f) - τ` だけ: 任意の `ε > 0` に対し、
(B) でありながら `|ΔM| < ε` となる例がある(階梯1段の例)。 -/
theorem classB_deltaM_arbitrarily_small (τ ε : ℝ) (hε : 0 < ε) :
    ∃ Mf Mk1 : ℝ, classB ({()} : Finset Unit) (fun _ => Mk1) τ Mf ∧ |Mk1 - Mf| < ε := by
  refine ⟨τ, τ - ε / 2, ⟨by simp [closed], ⟨(), by simp, by linarith⟩⟩, ?_⟩
  rw [show τ - ε / 2 - τ = -(ε / 2) by ring, abs_neg, abs_of_pos (by linarith)]
  linarith

/-- **第5.3節**: 非閉包の被験体について、回復点なし ⟺ `M(f) - τ ≥ R_max(f)`。
(B) は閾値の直上の幅 `R_max` の帯への選別になる。 -/
theorem not_recovered_iff (L : Finset K) (hL : L.Nonempty) (Mk : K → ℝ) (τ Mf : ℝ) :
    ¬ recovered L Mk τ ↔ Rmax L hL Mk Mf ≤ Mf - τ := by
  rw [recovered_iff L hL Mk τ Mf, not_lt]

/-- **第5.4節**: (B) への所属は窓 `[τ, τ + R_max)` に M(f) が入るかどうか。 -/
theorem classB_iff_window (L : Finset K) (hL : L.Nonempty) (Mk : K → ℝ) (τ Mf : ℝ) :
    classB L Mk τ Mf ↔ Mf ∈ Set.Ico τ (τ + Rmax L hL Mk Mf) := by
  rw [classB_iff L hL Mk τ Mf, Set.mem_Ico]
  constructor
  · rintro ⟨h1, h2⟩; constructor <;> linarith
  · rintro ⟨h1, h2⟩; constructor <;> linarith

end Trust
```

### Trustlean/Numerics.lean

```lean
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
```
