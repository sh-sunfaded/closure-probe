# 改名・再封印の記録(2026-12-27)

## 確定した対応

GitHubのrepo名を`nichika`から`closure-probe`、`nichika-scorer`から`closure-scorer`へ変更した。本人採決どおり、互換shimは作らず、現行の運用識別子を次の対応へ統一する。

| 区分 | 旧名 | 新名 |
| --- | --- | --- |
| repo | `nichika` / `nichika-scorer` | `closure-probe` / `closure-scorer` |
| Python配布名 | `nichika` / `nichika-scorer` | `closure-probe` / `closure-scorer` |
| import名 | `nichika` / `nichika_scorer` | `closure_probe` / `closure_scorer` |
| CLI | `nichika` | `closure-probe` |
| 表示名 | `Nichika` | `Closure Probe` |
| 環境変数 | `NICHIKA_PATH` / `NICHIKA_REV` / `NICHIKA_SCORER_FULL` | `CLOSURE_PROBE_PATH` / `CLOSURE_PROBE_REV` / `CLOSURE_SCORER_FULL` |
| scorerのアダプタ | `nichika_adapter.py` | `closure_probe_adapter.py` |

測定値・乱数種・区間・凍結した結果・package版は変えない。日付付きの作業指示書・決定・公開実績は当時の旧名のまま保持し、旧名の残存はこの履歴範囲に限定する。mainへ直接commitせず、`rename/closure-probe`と`rename/closure-scorer`のdraft PRで検証する。merge・tag push・PyPI公開は別の本人承認が必要。

## 登録ブロックの再封印

モジュールパスが変わった(T2)(T3)(T4)(T5)の登録本文を現行名へ直し、対応するcodeの`block_sha256`とFREEZE側の登録hashを更新した。(T1)(rev1)(T6)の登録本文と、全7件の`file_sha256_at_seal`は保持した。

| module | 旧登録block SHA-256 | 新登録block SHA-256 | 本文 |
| --- | --- | --- | --- |
| t1 | `5548e6cc2bec3c4d919887495d9ce0f96e8a98ca86bb4d66ec9f860a993afb41` | `5548e6cc2bec3c4d919887495d9ce0f96e8a98ca86bb4d66ec9f860a993afb41` | 不変 |
| t2 | `4e2bd088e3cadf4ad7d4a2f74c7343143e646142b6bca35afa420f354b63ba8e` | `e01b70c6cc381eea82d6663d6e252a8beb83b7ad2a406256b89cbbabbc12de86` | 変化 |
| t3 | `bbbc0dd87eb7bb40c63eab063b102f6af13d468231bec58230e84103bf865cd2` | `a8f9ad4919a8504cf12fdfc2418bd504a90eb5822e5c4becb2f48c10b353da0e` | 変化 |
| t4 | `f839099f72800984d975a077d525ceb1af88308e58a535e9523507f7e5e94f3c` | `3b76fb0edb1f46e90d20bbd431a614683ff80a706fec387a848330f01b2afb18` | 変化 |
| rev1 | `b82fb1da12e61ce658f10fc2d500030f1770adaf9008455cd775fee0070eddde` | `b82fb1da12e61ce658f10fc2d500030f1770adaf9008455cd775fee0070eddde` | 不変 |
| t5 | `559b9d06735e7fed3275d0e91f28d1be15cab808ada4356d4a70f0c23153a0e3` | `fbcaa9638834058ba6a209faa7e6def120ddd6c55e272615350507fce7f99b93` | 変化 |
| t6 | `8cf8396bf9ffeb8da36ba2395571fb4f3e98223a35cea68d26c44a2bd5fb51e8` | `8cf8396bf9ffeb8da36ba2395571fb4f3e98223a35cea68d26c44a2bd5fb51e8` | 不変 |

`analysis_files`の42件は、改名後の実ファイルからSHA-256を再計算した。旧path・新path・旧hash・新hashの全件は[機械可読な証跡](docs/rename-reseal-evidence-2026-12-27.json)に置く。過去の実測値そのものを再計算して置き換えたものではない。

## T5の例外

`FREEZE-T5.md`のmain blockには、凍結時の`tests/test_t5.py` SHA-256 `002d3374f3989fc32f06bf5eb3644fdb554fd1b5e0bb81ecdb469c06c8af903d`をそのまま残す。2026-12-18の追記にある`current`だけを、改名後の実ファイルSHA-256 `636f001c584d8ac3e25015463972ea7b2c32b0938f2a6dd233202b9a8df2ca42`へ更新した。凍結値と現行値を混同しないための既存の`replaced_files`方式を維持する。

## 検証範囲と未検証

- 静的検査では94個のPythonファイルをparseし、7件の登録と42件の`analysis_files`、T5の例外を照合した。現行側の旧識別子は0件で、旧名が残る75行は日付付き履歴とこの証跡に限定した。
- 新設の改名試験は、改名前の基線では配布名不一致とimport欠如でREDを確認した。改名後はprobeの3件と、scorerのmetadata・親repo探索の2件がGREEN。scorerのpackage・adapter・C++拡張のimportは、この実行環境では未検証。
- probeの局部実行は294件中261件が成功。残り32件の`FileNotFoundError`と1件のladder assertionは、この実行環境に結果JSONを全件取得していないことによるもので、全緑とは主張しない。
- scorerの`scripts/kensa.py`は25ファイル・違反0。C++ compilerとsetuptoolsが無いこの実行環境では、C++ビルド・拡張import・全結果の(bit)同一を実行していない。
- 2026-12-27時点で`closure-probe`と`closure-scorer`のPyPIページは404。既存の公開物は旧名`nichika-scorer` 0.1.0で、新名の公開済みとは書かない。probe側のCIは、新配布名を公開するまで依存取得で止まる見込み。

## 履歴の扱い

`TASK-SCORER.md`などの日付付きの作業記録と、この記録・証跡JSON・scorerの日付付きの決定・更新履歴には旧名が残る。現行のcode・設定・導入手順・登録blockには互換目的の旧識別子を残さない。過去の公開実績を新名の実績へ書き換えない。
