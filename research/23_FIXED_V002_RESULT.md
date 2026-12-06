# 固定登録エンジン v002 実機結果
2026-12-06 JST。原本 COMMAND_SURFACE_FIXED_v002.zip SHA256 8c8f37f9b47cd7dd90ce6f66ca4b9e3633eccfd3a73ea6f37141a8c3b5c6a4f2。engine/probe原本Git blob照合済み（HANDOFF）。ZIP内TEST_RESULTSは当時の機械試験結果、以下が後続実機結果。
- v001 FAIL: original already has COMMAND SURFACE zone。v002は歴史原本を証拠扱いにして現行専用ゾーン外の全chunkを維持。実機PREPARE PASS — 2174 IDs / 2176 GUI rows; removed 1922 non-catalog IDs; outside zone unchanged。Historical reference has COMMAND SURFACE zone: True、outside-zone identical: False。現行側保持。CC bank [29,30,31,33,34,35,36,37,40,41,42,43,44,46,47,48,49,50]。
- ユーザーのMac実機フォルダ Downloads/COMMAND_SURFACE_FIXED_1834au2x。インストール後のprobe送信ログが提示され、「大丈夫そうです」。INSTALL PASS行は別途提示なし。実送信ログはLogic反応を機械検証していないため暫定受入とする。
| alias | ID | CC | value |
|---|---:|---:|---:|
| p | 3 | 29 | 3 |
| s | 5 | 29 | 5 |
| a | 4 | 29 | 4 |
| r | 10 | 29 | 10 |
| f | 11 | 29 | 11 |
| c | 15 | 29 | 15 |
| b | 14 | 29 | 14 |
| x | 1299 | 37 | 113 |
| m | 474 | 33 | 37 |
| g | 1291 | 37 | 105 |
単一命令反復送信確認、rb/ggはUnknown input（単一キー仕様）。qで終了。全件実行や再保存VERIFY・Mac再起動は未確認。
- mapping.json schema_version=1、engine_version=0.0.2、logic_version=12.4、catalog_sha256 dc8a303e4c66a2e6302486b15d4347e2436ef38fa3a547de2b5d4d0bb5c9cb57、port COMMAND SURFACE Probe Input、channel=16、cc_bank、encoding sorted_unique_id_rank_v1、release_value_reserved=0、signals（ID文字列→[191,CC,value]）、commands（全行）。固定値はソート済unique IDの順位で、IDそのものの算術変換ではない。実機mappingを正本として読み、bankを勝手に変えない。
- 原本ZIP内エンジンは4096探索用レコードの実在ID限定変換。すでに実機固定登録候補が動作しているので再探索・再登録不要。Logic終了時のみ明示的prepare/install/verify。バックアップ保持。配布用初回インストールを一般化する場合は別工程。
- 旧研究7命令実機合格、3命令の非フォーカス/他音源非干渉、固定値3種独立発動は従来成果。最新10件の全非干渉・全命令実行を保証しない。
