# 理論の形式検証(Lean 4)の報告 2026-12-26

(THEORY-TRUST.md)(信頼の運搬の理論)のうち、演繹で導かれている主張を (Lean 4)+(Mathlib) で証明した。新規測定はしていない。(Lean) のソースは付録Aに全文を載せた(2026-12-27 に (lean/) へも追加)。

2026-12-28 追記: 理論の検証((THEORY-TRUST.md) 第11節、(verification/))で見つかった誤りの反例と、訂正版の理論の導出を3つのモジュール((ScaleLaw)(Transport)(Procedures)、計31本)として追加した。下の結論・環境・第3.3節・第4節・付録Aはこの追加を含む。

## 1. 結論

- 定理71本と補題12本(計83本)を証明し、全て (sorry) なしでビルドが通った(2026-12-26 の時点では定理42本と補題10本)。依存する公理は (Lean) の標準の3つ((propext)(Classical.choice)(Quot.sound))だけである。
- 第2〜6節の導出(簡約1、受理率差の分解、位置尺度の分解、符号一致の確率 (Phi(D))、吸収率の符号、分類(B)の同値、帯への選別)は、本文が置いた仮定の下で全て成り立つ。
- 本文の主張のうち3つは誤りで、反例を証明した(第3.3節): 「位置の項は吸収率で決まる」(差の形では吸収率だけでは決まらない)、「(Wilson) 区間は有限サンプルの保証を与える」(被覆が0.84未満になる受理率がある)、「第10.3節の区間の理論保証は 1-2alpha」(分布によらない保証はない)。
- 本文の数値(第4.3節の (Delta M)・吸収率・(D)、第5.4・6・7・10節の数値)は、本文の入力値から計算して全て本文の丸めと一致した。
- 導出の検証で見つかった本文との食い違いは1点だった(2026-12-27 に本文を訂正済み)。第5.2節の同値の左端は、本文の (0 < M(f) - tau) ではなく (0 <= M(f) - tau) が正しい(第3.1節)。受理器が狭義の不等号 (c < tau) を使うので、(M(f) = tau) の被験体は非閉包で、(B) に入りうる。この境界の1点を除けば本文の形でも同値である(定理 (classB_iff_strict))。記録のある腕に (M) がちょうど 0.150000 のものはないので、既存の判定には影響しない(2026-12-28 理由を直した。元は「(M) は連続値なので」だったが、(M) は小数6桁に丸めて記録される)。
- 仮定(S1)(S2)そのものや、当てはめ・区間・予測は経験的な主張なので、証明の対象にしていない(第4節)。これらを測定で確かめた結果は (THEORY-TRUST.md) 第11節にある。

## 2. 環境

| 項目 | 値 |
| --- | --- |
| (Lean) | (leanprover/lean4:v4.38.0-rc2) |
| (Mathlib) | (v4.38.0-rc2)(コミット (3b556f815b813d7d43e156c4ffc2c07abb413ce0)) |
| ソース | 8ファイル・952行(付録A) |
| ビルド | `lake build` が成功(18501 jobs) |

ソースの (SHA-256):

```text
d9556af16e3ec6a2774c984fd228d692eff8363a9927099823965cc1743bf359  Trustlean/Acceptor.lean
08f01edafb7cd0a4fb58e8fcadfec2ab4d1ff91db1f5da4c17f81d91b64e0bba  Trustlean/Coupling.lean
581aca2fd7c933ff78c4460f2c313ad1303b720a30a4702498f358a757c96250  Trustlean/LocationScale.lean
b770b1090948e786e6b0cb5e54b5a4ec884ca6f467238c50e3f09e5036fdd1d1  Trustlean/Classification.lean
8640fd3b66702aae9c1ed1c81c306005b563287316f49fcb66fefee2b9cecd60  Trustlean/Numerics.lean
79d574d76596fa862cbe3f62b37312db91fc9ffa84892d65d03e17eca29f597b  Trustlean/ScaleLaw.lean
787a300fee52e9dda8c65bd8e2eb7c60418dfd700a177af455a42b1194d9526f  Trustlean/Transport.lean
538e05e79e74ad9a423e3ed82ea80b6b0f72cd93e6afe61a7f8ce8f1eb22b994  Trustlean/Procedures.lean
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

### 3.3 訂正と反例(2026-12-28 追加)

| 本文 | 主張 | 定理 | 置いた仮定 |
| --- | --- | --- | --- |
| 2.4 の背景 | 輸送は常にコサイクルで、一貫性が完全なら準同型になる | (transport_cocycle)(consistent_imp_hom) | 群の作用 |
| 2.4 の背景 | 一様な一貫性の誤差から準同型性の誤差の上界が出る。ただし一貫性の閾値0.15では上界は0.353で、準同型性の閾値0.10を保証しない((S1) は定理ではなく測定で確かめる仮定である) | (hom_error_le)(hom_ratio_le)(hom_bound_at_thresholds) | 両側不変な距離 |
| 11.3 | (S = M exp(ς Z))、(Z ~ N(0,1)) なら受理率は (Phi(log(tau/M)/ς)) | (scale_accept_iff)(scale_acceptRate) | (tau, M, ς > 0) |
| 11.3 | 幅 (ς) が同じなら、受理率が上がることと位置が下がることは同値 | (Phi_strictMono)(scale_sign) | 同上 |
| 11.3 | 倍率 (S/M) の分布が共通なら、受理率は比 (tau/M) だけで決まり、位置が下がって受理率が下がることはない。2つの境目 (tau/M) の間に質量があれば必ず上がる(分布の形は仮定しない) | (lawRate_eq)(lawRate_antitone)(lawRate_strict) | (S = M ξ)、(ξ) の分布は共通の有限測度、(tau, M > 0) |
| 11.3 | 倍率の対数の平均が腕ごとに違うとき、受理率が上がることは「位置の対数 + その平均」が下がることと同値 | (scale_sign_shift) | (tau, M, ς > 0)、幅は同じ |
| 11.3 | 幅が広がると、位置が下がっても受理率が下がることがある(条件と例) | (scale_sign_fails_of_wider)(scale_sign_fails_example) | 同上 |
| 11.3 | 積の形では、位置の項は吸収率 (a) だけで決まる: (-log(1 - a)/ς) | (scale_position_term) | (tau, M > 0) |
| 2.5 の訂正 | 差の形では、位置の項は吸収率だけでは決まらない(反例)。正しくは吸収率 × (M(f)/s) | (additive_position_term_not_function_of_absorption)(additive_position_term) | (s ≠ 0)、(M(f) ≠ 0) |
| 11.2 | 位置を (M exp(ε)) と誤って測ると、(z) の残差はちょうど (ε/ς) になり、分散は (Var ε/ς^2) | (surplus_eq_measurement_error)(surplus_variance) | (tau, M > 0) |
| 11.2 | 誤差つきの位置に回帰すると傾きは (λ = Var x/(Var x + Var e)) 倍に浅くなり、平均の位置が違う2族の間に見かけの差 ((1-λ) b (μ1-μ2)) が出る | (attenuated_slope)(spurious_family_offset) | 2乗可積分、誤差が位置と無相関 |
| 2.3 の訂正 | (n = 500)、(z = 1.959964) の (Wilson) 区間の被覆は、受理率0.00035 で0.84未満 | (lt_wilsonLo)(wilson_no_guarantee) | なし |
| 10.3 の訂正 | 全点の当てはめに1点抜き残差の分位点を足し引きする区間には、分布によらない被覆の保証がない(被覆0の例) | (jackknife_no_guarantee) | なし |
| 10.5 の訂正 | 較正点を共有する32本で外れ5点以上の確率は0.0538(二項分布では0.0204)、8本で外れ3点以上は0.0112 | (missProb_sum)(p9_level)(p9_level_binomial)(p13_level) | 交換可能で同順位なし(数え上げの式は定義として置いた) |

## 4. 証明していないもの

次は演繹ではなく経験的な主張か、統計手続きの性質なので、本書の対象外とした。

1. 仮定(S1)(提案ごとにも準同型性と非自明性が拘束しない)と仮定(S2)(位置尺度族と正規の余剰)そのもの。本書の定理は、これらを仮定として受け取ったときに本文の導出が正しいことだけを示す。測定での確かめは (THEORY-TRUST.md) 第11節にある((S1) は全提案で成立、(S2) は余剰・族の項・差の形に誤りがあり訂正)。
2. 最尤の当てはめの値((beta)(s)(sigma)(rho)、第4.1・10.2節)と、その不確かさ。
3. (Wilson) 区間の被覆の最小値(反例1点の上界だけを証明した。最小値の数値は (verification/check_procedures.py) が二項分布の和で計算する)と、対応ブートストラップの被覆。
4. 較正点を共有する区間の外れの数の分布の導出(第3.3節の (missProb) は定義として置いた。乱数での照合は同じスクリプトにある)。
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
import Trustlean.ScaleLaw
import Trustlean.Transport
import Trustlean.Procedures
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

### Trustlean/ScaleLaw.lean

```lean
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
```

### Trustlean/Transport.lean

```lean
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
```

### Trustlean/Procedures.lean

```lean
import Mathlib

/-!
# 統計手続きの保証についての反例と訂正(第2.3節・第10.3節・第10.5節)

1. Wilson 区間は有限標本の保証を与えない(R = 500 での反例)。
2. 全点の当てはめのまわりに1点抜き残差の分位点を取る区間(jackknife)には、
   分布によらない被覆の保証がない(被覆 0 の例)。
3. 同じ較正点から作った区間の外れの数は `Bin(N, 0.05)` ではない。N = 32 で外れ5点以上の確率は
   0.0204 ではなく 0.0538 である。
-/

open Finset

namespace Trust

/-! ## 1. Wilson 区間 -/

/-- Wilson 区間の下端(repo の `m2.wilson_interval` と同じ式)。 -/
noncomputable def wilsonLo (z n k : ℝ) : ℝ :=
  ((k / n + z ^ 2 / (2 * n)) / (1 + z ^ 2 / n)) -
    z * Real.sqrt (k / n * (1 - k / n) / n + z ^ 2 / (4 * n ^ 2)) / (1 + z ^ 2 / n)

/-- Wilson 区間の上端。 -/
noncomputable def wilsonHi (z n k : ℝ) : ℝ :=
  ((k / n + z ^ 2 / (2 * n)) / (1 + z ^ 2 / n)) +
    z * Real.sqrt (k / n * (1 - k / n) / n + z ^ 2 / (4 * n ^ 2)) / (1 + z ^ 2 / n)

/-- スコア検定で棄却される `p₀ < k/n` は、Wilson 区間の下端より小さい(区間に入らない)。 -/
theorem lt_wilsonLo {z n k p₀ : ℝ} (hz : 0 < z) (hn : 0 < n) (h1 : p₀ < k / n) (h2 : p₀ ≤ 1 / 2)
    (hrej : z ^ 2 / n * (p₀ * (1 - p₀)) < (k / n - p₀) ^ 2) : p₀ < wilsonLo z n k := by
  set p := k / n
  set w := z ^ 2 / n with hw
  have hw0 : 0 < w := by positivity
  have hd : 0 < 1 + w := by linarith
  have hroot : z * Real.sqrt (p * (1 - p) / n + z ^ 2 / (4 * n ^ 2))
      = Real.sqrt (w * (p * (1 - p)) + w ^ 2 / 4) := by
    rw [show w * (p * (1 - p)) + w ^ 2 / 4 = z ^ 2 * (p * (1 - p) / n + z ^ 2 / (4 * n ^ 2)) by
      rw [hw]; field_simp, Real.sqrt_mul (sq_nonneg z), Real.sqrt_sq hz.le]
  have hhalf : z ^ 2 / (2 * n) = w / 2 := by rw [hw]; field_simp
  have hlt : Real.sqrt (w * (p * (1 - p)) + w ^ 2 / 4) < p + w / 2 - p₀ * (1 + w) := by
    rw [Real.sqrt_lt' (by nlinarith)]
    nlinarith [mul_pos hd (sub_pos.2 hrej)]
  unfold wilsonLo
  rw [hroot, hhalf, ← hw, ← sub_div, lt_div_iff₀ hd]
  linarith

/-- 受理数 `k` の区間が `p₀` を含む。 -/
def covers (z : ℝ) (n : ℕ) (p₀ : ℝ) (k : ℕ) : Prop :=
  wilsonLo z n k ≤ p₀ ∧ p₀ ≤ wilsonHi z n k

open Classical in
/-- 真の受理率が `p₀` のときの被覆確率(二項分布で `p₀` を含む `k` の確率の和)。 -/
noncomputable def coverage (z : ℝ) (n : ℕ) (p₀ : ℝ) : ℝ :=
  ∑ k ∈ range (n + 1),
    if covers z n p₀ k then (n.choose k : ℝ) * p₀ ^ k * (1 - p₀) ^ (n - k) else 0

/-- `p₀` を含むのが `k = 0` の区間だけなら、被覆確率は `(1-p₀)ⁿ` 以下。 -/
lemma coverage_le_of_only_zero (z : ℝ) (n : ℕ) (p₀ : ℝ) (hp : p₀ ≤ 1)
    (h : ∀ k ∈ range (n + 1), k ≠ 0 → ¬ covers z n p₀ k) : coverage z n p₀ ≤ (1 - p₀) ^ n := by
  unfold coverage
  rw [Finset.sum_eq_single_of_mem 0 (Finset.mem_range.2 (Nat.succ_pos _))
    (fun k hk h0 => ite_eq_right (h k hk h0))]
  split_ifs
  · simp
  · exact pow_nonneg (by linarith) _

-- 以下では定義を展開しない(501項の和を型の検査で展開させないため)
attribute [irreducible] coverage

/-- 数値の補題: `0.99965⁵⁰⁰ < 0.84`(指数を変数にしておくのは、型の検査で冪が展開されるのを避けるため)。 -/
lemma pow_500_lt (n : ℕ) (hn : n = 500) : (1 - 0.00035 : ℝ) ^ n < 0.84 := by
  have h5 : (1 - 0.00035 : ℝ) ^ 5 ≤ 0.998252 := by norm_num
  have h100 : ((1 - 0.00035 : ℝ) ^ 5) ^ 100 ≤ 0.998252 ^ 100 := by gcongr
  have h2 : (0.998252 : ℝ) ^ 100 < 0.84 := by norm_num
  have h : (1 - 0.00035 : ℝ) ^ n = ((1 - 0.00035 : ℝ) ^ 5) ^ 100 := by rw [hn, ← pow_mul]
  rw [h]
  generalize (0.998252 : ℝ) ^ 100 = c at h100 h2
  generalize ((1 - 0.00035 : ℝ) ^ 5) ^ 100 = d at h100 ⊢
  linarith

/-- **Wilson 区間の反例**: 登録と同じ `R = 500`・`z = 1.959964` で、真の受理率が 0.00035 のとき
被覆確率は 0.84 未満で、名目の 0.95 を保証しない。 -/
theorem wilson_no_guarantee : coverage 1.959964 500 0.00035 < 0.84 := by
  suffices key : ∀ n : ℕ, n = 500 → coverage 1.959964 n 0.00035 < 0.84 from key 500 rfl
  intro n hn
  have hnot : ∀ k ∈ range (n + 1), k ≠ 0 → ¬ covers 1.959964 n 0.00035 k := by
    intro k _ hk h
    have hnr : (n : ℝ) = 500 := by rw [hn]; norm_num
    have hk1 : (1 : ℝ) ≤ k := by exact_mod_cast Nat.one_le_iff_ne_zero.2 hk
    have hdiv : (1 : ℝ) / 500 ≤ (k : ℝ) / n := by rw [hnr]; gcongr
    refine absurd h.1 (not_le.2
      (lt_wilsonLo (by norm_num) (by rw [hnr]; norm_num) ?_ (by norm_num) ?_))
    · refine lt_of_lt_of_le ?_ hdiv; norm_num
    · have h3 : ((1 : ℝ) / 500 - 0.00035) ^ 2 ≤ ((k : ℝ) / n - 0.00035) ^ 2 := by
        apply pow_le_pow_left₀ (by norm_num); linarith
      refine lt_of_lt_of_le ?_ h3; rw [hnr]; norm_num
  exact (coverage_le_of_only_zero _ _ _ (by norm_num) hnot).trans_lt (pow_500_lt n hn)

/-! ## 2. jackknife -/

/-- **jackknife に分布によらない保証はない**: 訓練点を対称に扱う当てはめの規則で、1点抜き残差が全て 0
(したがってどの分位点を取っても半幅 0)なのに、新しい点が必ず区間の外に出るものがある。
第10.3節の区間(全点の当てはめ ± 1点抜き残差の40番目)はこの形なので、「理論保証は 1-2alpha」とは言えない。
その保証は、1点抜きの予測値も使う jackknife+ / CV+ のものである。 -/
theorem jackknife_no_guarantee (n : ℕ) (hn : 0 < n) :
    ∃ A : Multiset (ℝ × ℝ) → ℝ → ℝ, ∀ x : Fin n → ℝ, ∀ xnew : ℝ,
      let D : Multiset (ℝ × ℝ) := Finset.univ.val.map fun i => (x i, 0)
      (∀ i, |0 - A (D.erase (x i, 0)) (x i)| = 0) ∧ ∀ q : ℝ, q = 0 → ¬ |0 - A D xnew| ≤ q := by
  refine ⟨fun D _ => if Multiset.card D = n then 1 else 0, fun x xnew => ⟨fun i => ?_, ?_⟩⟩
  · have hmem : (x i, (0 : ℝ)) ∈ (Finset.univ.val.map fun i => (x i, (0 : ℝ))) :=
      Multiset.mem_map.2 ⟨i, by simp, rfl⟩
    have hcard : Multiset.card
        ((Finset.univ.val.map fun i => (x i, (0 : ℝ))).erase (x i, 0)) ≠ n := by
      rw [Multiset.card_erase_of_mem hmem]; simp; omega
    simp only [ite_eq_right hcard]; norm_num
  · rintro q rfl
    simp

/-! ## 3. 較正点を共有する区間の外れの数 -/

/-- 較正点41・新しい点 `N` が交換可能で同順位がないとき、41点の40番目を半幅にした区間から
`x` 点が外れる確率。41点の順位の置き方 `C(41+N, 41)` 通りのうち、較正の最大の1点と新しい `x` 点が上に並ぶ
`(x+1)` 通りと、残りの並べ方 `C(39+N-x, 39)` 通りの積。(この数え上げの式は定義として置いており、
導出は形式化していない。`verification/check_procedures.py` が乱数で照合する。) -/
def missProb (N x : ℕ) : ℚ := (x + 1) * (39 + N - x).choose 39 / (41 + N).choose 41

/-- 確率の和は 1(N = 32)。 -/
theorem missProb_sum : ∑ x ∈ range 33, missProb 32 x = 1 := by
  simp only [missProb]; decide +kernel

/-- **第10.5節の訂正**: 外れ5点以上の確率は 0.05 を超える(0.0538)。`Bin(32, 0.05)` での値は 0.0204 で、
登録の「片側5%の棄却点」は、較正点の共有を入れると水準 5% をわずかに超える。 -/
theorem p9_level :
    (0.0537 : ℚ) < ∑ x ∈ Ico 5 33, missProb 32 x ∧ ∑ x ∈ Ico 5 33, missProb 32 x < 0.0539 := by
  simp only [missProb]; constructor <;> decide +kernel

/-- `Bin(32, 0.05)` で外れ5点以上の確率は 0.0204(本文の 0.020)。 -/
theorem p9_level_binomial :
    (0.0203 : ℚ) < ∑ x ∈ Ico 5 33, (32).choose x * (0.05 : ℚ) ^ x * 0.95 ^ (32 - x) ∧
      ∑ x ∈ Ico 5 33, (32).choose x * (0.05 : ℚ) ^ x * 0.95 ^ (32 - x) < 0.0205 := by
  constructor <;> decide +kernel

/-- 第8.12節 (P13) の棄却点3(N = 8)は、共有を入れても 0.0112 で水準 5% を守る。 -/
theorem p13_level :
    (0.0111 : ℚ) < ∑ x ∈ Ico 3 9, missProb 8 x ∧ ∑ x ∈ Ico 3 9, missProb 8 x < 0.0113 := by
  simp only [missProb]; constructor <;> decide +kernel

end Trust
```
