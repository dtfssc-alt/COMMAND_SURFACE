# 申し送り
正式SAVE v003 / rev003
- READ_FIRST → RESTORE → LIVE → HANDOFF → LOGBOOK。唯一NEXTはLIVE先頭。現在の実機成果を壊さない。
- 固定SOURCE e5ab2798866202494d921436a3c7434fc88d8dbb。公開main β0.0.3 commit 2765e8cfaa062dacb0a4cc18f8dd03d18eb8bd33。研究GUI β0.0.7-dry-run。実送信未接続。
- 専用ゾーン COMMAND SURFACE、モードなし、入力 COMMAND SURFACE Probe Input、ch16。7命令実機合格、うち早戻し/早送り/一時停止は外部生成。詳細 research/15_ASSIGNMENT_ENGINE.md。
- bridge/COMMAND_SURFACE_assign_v002.py が最新エンジン。原本 generate_rewind_test.py、Verify v0.0.1、Engine v0.0.1、prepare7 v0.0.1（歴史的ビルド再現用）、probe.swift v0.0.3を保全。全6 blob一致確認。prepare7はv001を参照する旧検査手順。v002 --prepare-currentは5件状態専用なので現在の7件状態で無条件に再実行しない。
- Mac Downloadsに Logic_CS_original.cs / Logic_CS_second.cs / Logic_CS_third.cs / Logic_CS_rewind_test.cs / generate_rewind_test.py / COMMAND_SURFACE_baseline_v002.cs / COMMAND_SURFACE_seven_candidate_v002.cs / COMMAND_SURFACE_probe_v003 が保管された経緯。個人設定は公開禁止。日英キーコマンド一覧のファイル名は必要時ローカルで確認。現行.csを読み取り専用で扱い、上書き・再Learnを不用意にしない。
- 次は既存ID抽出と日英カタログ照合。2176件の全ID取得は未解決、ch16 CC有限。推測IDを実機合格に昇格しない。URL/逆アセンブル打切り。GUI/実行アダプタ分離、自動保存、非フォーカス再生停止を維持。
- Mac再起動、全7件の他音源非干渉、7件再保存後の追加は未検証。Swift警告1件残存。
- 正式SAVE昇格はユーザー指示時のみ。main、他3プロジェクトを変更しない。Actions節約。
