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
