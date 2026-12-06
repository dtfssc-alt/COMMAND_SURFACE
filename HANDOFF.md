# 申し送り
正式SAVE v006 / rev006
- READ_FIRST → RESTORE → LIVE → HANDOFF → LOGBOOK。唯一NEXTはMac常駐アプリの骨格（LIVE H01）。GUIは受入済み、見た目や操作を再設計しない。
- 公開GUI β0.0.6 SOURCE be1cb5e303dee20ee89371379eca3898114fd953。本SAVE public/ に同一blob全9点（HTML/CSS/JS/catalog、manifest、SVG、PNG3）を収録。Cloudflare main/public。研究GUI β0.0.7-dry-runは別候補。research-current bda2262b59cbdca2342caedf24d693a5be3ac657 の最新研究記録19〜21を本SAVEにも収録。旧固定受入SOURCE e5ab2798866202494d921436a3c7434fc88d8dbb 保持。
- 固定エンジン原本 bridge/COMMAND_SURFACE_fixed_v002.py（blob 220caffd2e12be274a0384e23c0096c78ee3287d）、bridge/COMMAND_SURFACE_fixed_probe.swift（blob 380ca257a6dc73b94a4235c2764df13eec8420d9）。原本ZIPからバイト一致確認済み。依存 assign_v002.py と AX v003は既存本SAVE。歴史的試験用のコードを本番起動経路に混ぜない。
- Mac側に展開済み COMMAND_SURFACE_FIXED_v002 と LAST_INSTALLED_FOLDER.txt、実機mapping.json。ユーザーの実機フォルダ Downloads/COMMAND_SURFACE_FIXED_1834au2x。実際のフォルダはLAST_INSTALLED_FOLDER.txtを優先。schema_version=1、signals辞書はID文字列→3byte配列、commandsに2176行。ポート COMMAND SURFACE Probe Input、ch16、0xBF、1..127、1メッセージ、0 release不要。18 CCは実機ファイルを読み、勝手に再計算・再登録しない。旧probeは終了してから同名ポートを一つだけ生成。
- 2176行/2174 ID/27分類、重複1846/1858（カテゴリ違い）は表示上保持。数値表 research/logic_12_4_ja_row_ids.json。全命令の実行保証なし。実機10命令送信とユーザー「大丈夫そうです」を暫定受入、Logic再保存VERIFY未提示。詳細 research/23_FIXED_V002_RESULT.md。
- 非公開復元ZIP2点: COMMAND_SURFACE_SAVE_v005_PRIVATE_RESEARCH.zip SHA256 1932437bdbaf629a053749bc0d68a65f4f1f1037509e2e78ca1574a31205cc33、COMMAND_SURFACE_FIXED_v002.zip SHA256 8c8f37f9b47cd7dd90ce6f66ca4b9e3633eccfd3a73ea6f37141a8c3b5c6a4f2。今回実ファイル確認。前者は23原本＋manifest、後者は7点（名前付き全表、固定エンジン、probe、依存、手順、当時検査結果）。ユーザーのMacに保持し公開禁止。必要時会話添付から回収、なければユーザーにZIP添付依頼。最終実機mapping.jsonと.csはMacにのみ存在、今回未回収。再生成より既存mapping読込優先。
- Mac本体設計 research/22_MAC_HOST_NEXT.md 必読。メニューバー常駐、起動時非表示、GUI任意表示、接続URLとコピー・IP代替、手動再接続、Mac正本、双方向同期、表示ページは独立。非フォーカス再生停止の既存成功を活用。通信の実装前はloopback限定。
- 正式SAVEは指示時のみ、mainは公開GUIの実装時のみ。Actions節約。個人設定や認証情報の公開禁止。他3プロジェクト変更禁止。
