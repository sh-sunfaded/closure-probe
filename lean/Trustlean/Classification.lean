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
