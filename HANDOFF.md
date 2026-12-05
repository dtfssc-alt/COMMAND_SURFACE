# 申し送り
正式SAVE v002 / rev002
- READ_FIRST → RESTORE → LIVE → HANDOFF → LOGBOOK。唯一NEXTはLIVE先頭。現在の実機成果を壊さない。
- 研究基点 141c0e275714640d0b58c7a89007f0887cfce564、公開main β0.0.3 commit 2765e8cfaa062dacb0a4cc18f8dd03d18eb8bd33。研究GUI β0.0.7-dry-run。実送信未接続。
- Mac側の専用ゾーン COMMAND SURFACE、モードなし、入力 COMMAND SURFACE Probe Input。5命令の実機成功は research/14_CS_ACCEPTANCE.md。
- ユーザーのDownloadsに Logic_CS_original.cs / Logic_CS_second.cs / Logic_CS_third.cs / Logic_CS_rewind_test.cs と generate_rewind_test.py（ダウンロード済みかは未確認）がある候補。生成コードは回収できていないので現時点のGitHubに含まれない。原本や個人設定をコミットしない。ユーザー側の実機合格状態を尊重し、設定の上書き・再Learnを不用意に行わない。
- 逆アセンブル/URL調査は打切り。巨大ファイルを再解析しない。全件ID取得は未解決。CoreMIDI主軸、GUIと実行アダプタ分離、自動保存、非フォーカス再生停止を優先。
- 正式SAVE昇格はユーザー指示時のみ。mainと他プロジェクトを変更しない。Actions節約。
