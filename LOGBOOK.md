# 航海日誌
## 2026-12-05 JST / v001 rev001
- 発端: Logic Remote 1.5.8 がユーザーのiPad Air第3世代で起動クラッシュ。修正版の通知タスクは別件として運用。本プロジェクトは修正配信に依存せず、個人用の代替研究として開始。
- ユーザーはキーコマンド画面のみ利用。普通のショートカットではLogicが非フォーカス時に再生停止できないとの実機所感。
- COMMAND_SURFACE リポジトリをユーザーが作成。Cloudflare Pages連携を設定。初回は public 不在とGit連携権限不足で失敗。ユーザーがCloudflare GitHub Appのアクセス対象に本リポジトリを追加し、警告が消失。
- 確認用コミット fadae413f8c58f2b9e660b76608ff3b31d7d9bd6 が本番デプロイ成功。ユーザーが管理画面の緑チェック、公開ページ 0.0.1 表示を提示して受入。
- 要求確定: 独自GUIでなく純正の位置・操作感を最大限再現。個人用。検索・割当・タイルカラー変更。最初からGUI完成形の器を確保し、実機制御は段階的に実装。
- 正式SAVEに昇格。仕様調査そのものをロードマップの起点とする。公式資料等の徹底調査は次の工程。実機制御は未検証。

## 2026-12-05 JST / v002 rev002
- GUI β0.0.2外観受入、公開β0.0.3、研究β0.0.7 dry-runまで。各工程はLIVEとresearch資料参照。
- CoreMIDI専用ポート、非フォーカス再生停止、未割当チューナー、3命令で他音源非干渉を実機確認。
- URL研究はユーザー指示で打切り。比較.csを用いた早戻し1件の外部生成・Logic読込・実行成功。5命令すべて実機合格。再ビルド後も再割当不要。
- 生成Python原本の回収が未了であり、次工程に明記。個人設定は公開しない。旧SAVE履歴保持、公開main不変、Actionsなし。

## 2026-12-06 JST / v003 rev003
- 原本生成Python回収、MacでVerify v0.0.1の実データALL PASS。Engine v0.0.1の汎用化検査合格。
- 現行.csと歴史ファイルが異なり設置を停止。Logic再保存でPMC +100 bytes、playヘッダーoffset1だけ1->3。v0.0.2で既知変化に対応し、現行5件から7件へ全chunk保持で追加。Mac機械検査合格。
- Probe v0.0.3のMacビルド成功（既知警告1）。早送りと一時停止を含む全7命令実機合格。サイクルONの一時停止位置からの再開も確認。詳細はresearch/15_ASSIGNMENT_ENGINE.md。
- 固定SOURCE e5ab2798866202494d921436a3c7434fc88d8dbb に検査済みPython5本と実ビルド用Swiftを原本一致で保全。個人.cs/TSV非公開、main不変、Actionsなし。次は内部ID対応表。

## 2026-12-06 JST / v004 rev004
- 目の前のLogicを操作する左手デバイスという用途を再確認。旧トランスポート窓をページ切替に転用、タイル上の誤ページ移動を廃止。全件検索・固定事前登録を目標にし、MIDI値を符号にする発案を記録。
- Mac内蔵Webサーバー/LANを第一候補とし、TCP58371候補、独立した複数ペア、初回認証と再接続、古いMac/iPad対応を設計課題化。詳細 research/16_PAGE_PAIR_DESIGN.md。
- 設計のみの正式SAVE。固定SOURCE e5ab2798866202494d921436a3c7434fc88d8dbb と7命令実機合格は維持。旧v003を履歴保全。main・他プロジェクト不変、Actionsなし。唯一NEXTは同一CC固定値の識別検査。

## 2026-12-06 JST / v005 rev005
- 同一CC固定値3種の独立発動・単発反復実機受入。AX読み取りを利用して5→80→132→全2176命令を取得。探索範囲1..4096、実在ID最大3911、重複2組で2174種類。元JA一覧、AXログ、JSON、TSVの全行再照合合格。詳細 research/17_FIXED_CC_VALUE_RESULT.md、research/18_FULL_ID_MAP.md。
- 原本研究コード7本と個人情報を除く数値対応表を正式SAVEへ収録。非公開復元ZIPに原本23点を保全しSHA256照合。固定受入SOURCE、main、研究GUIは維持。旧v004履歴保全。Actions未使用。唯一NEXTは実在IDのみの本番固定登録候補エンジン。全件実行未確認、Mac現行は試験設定。

## 2026-12-06 JST / v006 rev006
- 固定登録v001は歴史原本に専用ゾーンが存在し停止。v002は現行専用ゾーン外を保持、Mac PREPARE PASS 2174 ID/2176行、1922非カタログID除去、18 CC。ユーザーの実用10命令送信と「大丈夫そうです」を暫定受入。全件実行・Logic再保存VERIFY・Mac再起動は未確認。原本ZIP回収、engine/probe blob一致で本SAVEに保全。
- Cloudflare GUI β0.0.4→0.0.5→0.0.6。最小3ページ、追加末尾/最終ページのみ削除、重複許可、自動保存、指追従、アイコン、早戻しの重心調整、270ms矢印・削除アニメーション、感度調整。β0.0.6 DOM/Storageスタブ16/16合格。ユーザー「GUIはこれで良いと思います」で受入。公開SOURCE be1cb5e303dee20ee89371379eca3898114fd953、本SAVEに同一blob。Cloudflare独立配信確認なし。
- Macメニューバー常駐本体、共通GUI表示/非表示、Macで検索編集、iPad相互同期、Mac正本、接続URL表示/コピー/代替IP、再接続仕様を確定。GUI先行工程終了。次はMac骨格。詳細 research/19〜23。
- 旧v005・個人原本保持。main/research-current変更なし。Actions手動実行なし。唯一NEXT H01。

## 2026-12-06 JST / v007 rev007
- Mac Host β0.0.1常駐骨格、0.0.2アイコン/ページモーション修繕受入。0.0.3固定マップ/専用MIDI/全カタログ接続。実機初期盤面の仮命令を正式カタログで再アサインし全て動作確認。0.0.4 Mac検索欄のペースト修繕受入。
- 0.0.5 LAN/iPad認証とLogic操作、0.0.6 IP代替URLコピー・アイコン修繕。0.0.7コピー改善（単独実機検査省略）、0.0.8双方向同期/正本保存・表示ページ独立を9/9実機受入。
- 0.0.9永続ペアリング90日、自動LAN、ログイン起動、/Applications正式設置の実機6/6合格。ユーザー「はい問題ないと思います」。β0.0.9実機ログにビルド/固定マップ/専用MIDI/LAN待機PASS。ユーザーは1.0.0正式SAVE・Apple公証を希望。
- 1.0.0は表記/版番号/ログ名のみ変更。MIDI、通信、認証、同期、配置、GUI挙動は不変。LAN/auth29/29、Layout15/15、固定マップ9/9、JS模擬試験・Swift構文・ZIP検査合格。1.0.0実機ビルド・公証未了。SOURCEハッシュはHANDOFF。旧v006履歴、公開main、他プロジェクト維持、Actions未使用。

## 2026-12-06 JST / v008 rev008
- 1.0.0 Mac実機ビルド合格。キーチェーン上のidentity検索は0件、直接APIでは秘密鍵の署名・検証成功、証明書チェーン検証成功。純正codesignによる署名は失敗。秘密鍵書き出し失敗。既存Application.p12を対話で正しいパスワード入力してMAC verified OK、rcodesign 0.29.0でテストMach-O署名成功。既存証明書を再発行せず成功。
- 1.0.0 arm64本体を複製しrcodesign署名、純正codesign厳格検証合格。Hardened Runtime/Appleタイムスタンプ確認。notarytool Accepted、staple/validate、Gatekeeper Notarized Developer ID。ローカル公証済みZIP生成。/Applications正式設置、Gatekeeper再合格。最終実機5/5受入。開発完了。
- 署名手順をmac-host/SIGNING_NOTARY.mdへ記録。SOURCE原本・旧資産・公開main保持。ZIP実体はユーザーMacのみ、外部保全未確認。Actions未使用。

## 2026-12-07 JST / v009 rev009
- 固定マップ正式参照先: ~/Library/Application Support/COMMAND SURFACE/COMMAND_SURFACE_FIXED_1834au2x/mapping.json。設定は defaults のドメイン jp.dtfs.command-surface.host、キー FixedMappingPath（絶対パス文字列）。旧DownloadsのパスやLAST_INSTALLED_FOLDER.txtは歴史的な初期探索先に過ぎず、現役運用では不要。
- 2026-12-07 JST、フォルダ全体をApplication Supportへコピーしdiff -qrで一致、設定書込・読戻し一致、アプリ再起動。ユーザーがMac/iPad両方の再生停止、旧Downloads整理後の再起動・動作に問題なしと報告。公証済みアプリのバイナリ・Logic設定・配置・ペアリングを変更せず完了。ログ出力のDownloads使用は動作依存ではない。
- 非公開バックアップ対象: 公証済みNOTARIZED.zip、Application Support/COMMAND SURFACE全体（固定マップ、配置、認証情報を含むため非公開）、現在のLogic側のキーコマンド/MIDIアサインメント設定。新Mac復元時は固定マップを復元して絶対パスを再設定する。署名済みアプリだけではLogic操作環境は復元されない。別媒体へのバックアップ実施は未確認。
- SOURCE・アプリ版1.0.0不変。開発完了状態を維持。公開main・研究・他プロジェクト変更なし、Actions未使用。
