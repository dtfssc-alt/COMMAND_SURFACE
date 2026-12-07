# 申し送り
v009 / rev009 — 最新情報を先に参照、旧記述は履歴
- READ_FIRST → RESTORE → LIVE → HANDOFF → LOGBOOK。開発完了、新規NEXTなし。GUIは受入済み、見た目や操作を再設計しない。
- 公開GUI β0.0.6 SOURCE be1cb5e303dee20ee89371379eca3898114fd953。本SAVE public/ に同一blob全9点（HTML/CSS/JS/catalog、manifest、SVG、PNG3）を収録。Cloudflare main/public。研究GUI β0.0.7-dry-runは別候補。research-current bda2262b59cbdca2342caedf24d693a5be3ac657 の最新研究記録19〜21を本SAVEにも収録。旧固定受入SOURCE e5ab2798866202494d921436a3c7434fc88d8dbb 保持。
- 固定エンジン原本 bridge/COMMAND_SURFACE_fixed_v002.py（blob 220caffd2e12be274a0384e23c0096c78ee3287d）、bridge/COMMAND_SURFACE_fixed_probe.swift（blob 380ca257a6dc73b94a4235c2764df13eec8420d9）。原本ZIPからバイト一致確認済み。依存 assign_v002.py と AX v003は既存本SAVE。歴史的試験用のコードを本番起動経路に混ぜない。
- Mac側に展開済み COMMAND_SURFACE_FIXED_v002 と LAST_INSTALLED_FOLDER.txt、実機mapping.json。現在の実機マップ ~/Library/Application Support/COMMAND SURFACE/COMMAND_SURFACE_FIXED_1834au2x/mapping.json（v009で移設）。旧Downloadsフォルダは歴史情報。schema_version=1、signals辞書はID文字列→3byte配列、commandsに2176行。ポート COMMAND SURFACE Probe Input、ch16、0xBF、1..127、1メッセージ、0 release不要。18 CCは実機ファイルを読み、勝手に再計算・再登録しない。旧probeは終了してから同名ポートを一つだけ生成。
- 2176行/2174 ID/27分類、重複1846/1858（カテゴリ違い）は表示上保持。数値表 research/logic_12_4_ja_row_ids.json。全命令の実行保証なし。実機10命令送信とユーザー「大丈夫そうです」を暫定受入、Logic再保存VERIFY未提示。詳細 research/23_FIXED_V002_RESULT.md。
- 非公開復元ZIP2点: COMMAND_SURFACE_SAVE_v005_PRIVATE_RESEARCH.zip SHA256 1932437bdbaf629a053749bc0d68a65f4f1f1037509e2e78ca1574a31205cc33、COMMAND_SURFACE_FIXED_v002.zip SHA256 8c8f37f9b47cd7dd90ce6f66ca4b9e3633eccfd3a73ea6f37141a8c3b5c6a4f2。今回実ファイル確認。前者は23原本＋manifest、後者は7点（名前付き全表、固定エンジン、probe、依存、手順、当時検査結果）。ユーザーのMacに保持し公開禁止。必要時会話添付から回収、なければユーザーにZIP添付依頼。最終実機mapping.jsonと.csはMacにのみ存在、今回未回収。再生成より既存mapping読込優先。
- Mac本体設計 research/22_MAC_HOST_NEXT.md 必読。メニューバー常駐、起動時非表示、GUI任意表示、接続URLとコピー・IP代替、手動再接続、Mac正本、双方向同期、表示ページは独立。非フォーカス再生停止の既存成功を活用。通信の実装前はloopback限定。
- 正式SAVEは指示時のみ、mainは公開GUIの実装時のみ。Actions節約。個人設定や認証情報の公開禁止。他3プロジェクト変更禁止。

## v007 最新申し送り（先に読む。旧H01 NEXTの記述を上書き）
- β0.0.9最終検査: /Applications設置・アイコン正常、起動時GUIなし/LAN自動開始、iPadからLogic操作、アプリ終了/再起動後コード不要、配置・相互同期維持、Mac再起動後ログイン常駐の6/6をユーザーが実機合格と報告。ビルドログ BUILD PASS /Applications/COMMAND SURFACE.app、固定資産9/9、各パッチ、アイコン、実機ビルド合格。runtimeログはN02 initialized=true、2176行/2174信号、専用MIDIポート、LAN待機開始。ログ単独ではLogic発動を保証しない。
- β0.0.8でN02 9/9受入。Mac正本 ~/Library/Application Support/COMMAND SURFACE/layout-v1.json、認証は同配下 Private/pairing-v1.json（非公開）、mappingはv009でApplication Supportの固定パスへ移設済み。単一ペア、90日。Mac/iPad表示ページ独立。旧仮命令IDは正式カタログから再割当すると実機で動作。初期仮名称全部の自動移行は未完。アイコン復活済み。IPコピーは実装、Safariのユニバーサルクリップボード問題は未確定。Chrome経由接続可能。IP接続受入、.local未解決。
- 1.0.0: CFBundleShortVersionString 1.0.0、CFBundleVersion 10、ホスト・ローカルGUIの版表示と診断ログ名変更のみ。元GUI β0.0.6と固定表・MIDI・LAN・認証・同期エンジン不変。機械検査LAN/auth29/29、Layout15/15、固定マップ9/9、JS同期/adapter/paste4、Swift構文、ZIP合格。Mac実機ビルドおよび公証後の実機検査合格。ビルド時ad-hoc、完成品はDeveloper ID署名・公証済み。
- 完成SOURCE保管先: mac-host/COMMAND_SURFACE_MAC_HOST_SAVE_v007.zip。外側SHA256 ed312adc1c2a246161dc66337021257cfcede258bb9bf802b95de90d56abd3e3、Git blob 386c18d21a9741056bd9344f0f3f6df7bebe1e87。
- 内包する受入原本 COMMAND_SURFACE_MAC_HOST_0.0.9.zip SHA256 ed3dba81c1aeb456266e81abd7476465274861a4b15facd387dc05c274603e21。
- 内包する完成版 COMMAND_SURFACE_MAC_HOST_1.0.0.zip SHA256 5766ca5d4b8a057b6bb79d7d2ac1585c5ca84b6b6882f2a0e32b5f068a5f4323。
- GUIの固定原本は be1cb5e303dee20ee89371379eca3898114fd953、数値表は旧正式SAVE f3ed123591f3c755a4b72ed341ae9a19979a0c09。SOURCE ZIPのビルドはこれらからハッシュ照合して資産を取得。
- GitHub上で上記アーカイブのGit blob・内容照合が成立し、save-current/save-latestが同一コミットへ進んだときにのみv007正式SAVE成立。候補ブランチだけでは正式SAVE扱いにしない。
- v007はコミット 6603de18b39ef303a654dab70907c7202880ce11 で成立。SOURCE ZIPはGit blob一致、正本・最新ともに同一コミットへ昇格済み。

## v008 最終受入（2026-12-06 JST）
- 1.0.0 Mac実ビルド成功、arm64。固定GUI9/9、各パッチ、固定表、アイコン、版表示合格。Developer ID Application署名はrcodesign 0.29.0 + 既存Application.p12の対話パスワード入力で成功。macOS純正codesign厳格検証、Hardened Runtime、Appleタイムスタンプ、署名済みリソース13点を確認。Apple公証Accepted、stapler staple/validate、spctl accepted/source=Notarized Developer ID。
- /Applications/COMMAND SURFACE.app に公証済みバンドルを設置、旧バンドル退避。最終実機5/5（常駐、Mac Logic操作、iPad Logic操作、アサイン色配置保持、双方向同期）をユーザー報告で受入。v009ではなくMac Host 1.0.0の完成。機能SOURCE変更なし。
- 完成品の生成時の場所（整理後の保管先は未確認）: ~/Downloads/COMMAND_SURFACE_NOTARY_1.0.0/COMMAND_SURFACE_1.0.0_NOTARIZED.zip をユーザーMacで生成しSHA256表示済み。ZIP原本はチャット/GitHubへ未転送、外部バックアップ・ZIP再展開検証は未確認。個人利用のため公開配布しない。公証済みアプリから再ビルド不要で復元可（個人mapping等は別途保持）。
- 署名の再現手順 mac-host/SIGNING_NOTARY.md。キーチェーンidentity検索は未修復だが署名経路確立済み。署名資産・パスワード・個人設定は非公開。main、research-current、他プロジェクト不変、Actionsなし。開発完了。

## v009 正式運用配置（最優先）
- 固定マップ正式参照先: ~/Library/Application Support/COMMAND SURFACE/COMMAND_SURFACE_FIXED_1834au2x/mapping.json。設定は defaults のドメイン jp.dtfs.command-surface.host、キー FixedMappingPath（絶対パス文字列）。旧DownloadsのパスやLAST_INSTALLED_FOLDER.txtは歴史的な初期探索先に過ぎず、現役運用では不要。
- 2026-12-07 JST、フォルダ全体をApplication Supportへコピーしdiff -qrで一致、設定書込・読戻し一致、アプリ再起動。ユーザーがMac/iPad両方の再生停止、旧Downloads整理後の再起動・動作に問題なしと報告。公証済みアプリのバイナリ・Logic設定・配置・ペアリングを変更せず完了。ログ出力のDownloads使用は動作依存ではない。
- 非公開バックアップ対象: 公証済みNOTARIZED.zip、Application Support/COMMAND SURFACE全体（固定マップ、配置、認証情報を含むため非公開）、現在のLogic側のキーコマンド/MIDIアサインメント設定。新Mac復元時は固定マップを復元して絶対パスを再設定する。署名済みアプリだけではLogic操作環境は復元されない。別媒体へのバックアップ実施は未確認。
- v008正本 3d80ab1b25c2c3773d0f789a8e07cd35fe1ef1a8 を履歴保全。SOURCE、署名・公証済み1.0.0、main、research-current不変。追加開発NEXTなし。
