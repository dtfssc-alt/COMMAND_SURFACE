# 復活の呪文 / 運用ルール
## 復元
- https://github.com/dtfssc-alt/COMMAND_SURFACE/tree/save-current を正本として確認。save-latest と照合。
- 固定SOURCE（v003実機受入、v005も維持）: e5ab2798866202494d921436a3c7434fc88d8dbb。生成原本・Verify v0.0.1・Engine v0.0.1/v0.0.2・prepare7・Probe v0.0.3を収録。公開GUI受入SOURCE: be1cb5e303dee20ee89371379eca3898114fd953（β0.0.6）。本SAVEのpublic/にも同一blobを収録。旧公開β0.0.3は履歴に保全。研究GUI β0.0.7-dry-runは従来のまま。
- https://command-surface.pages.dev/ は β0.0.6 の受入済みGUI試作。Logic制御機能なし。
- Cloudflare Pages は main / build command なし / output public。GitHub App に本リポジトリの権限追加済み。ユーザーはGUI β0.0.6を受入（「GUIはこれで良いと思います」）。Cloudflare配信状態の独立確認は未実施。
## 開発原則
- 個人使用。配布製品にしない。排他的なページにすること自体は目的ではない。公開ページからMacの制御口を無認証でアクセス可能にしない。アカウント情報、トークン、個人用アサインセットは公開リポジトリに保存しない。
- Logic Remote のiPadキーコマンド画面を、身体で覚えた位置と操作感が維持されるよう最大限忠実に再現する。独自の外観・配置や機能追加を先行させない。既存Appleコードや画像をコピーせず、自前の実装・描画で再現する。
- 機能は段階的でも、GUIは資料に基づく完成形のプレースホルダーを先に確保する。未接続の操作を成功と表示しない。
- GUI、コマンドカタログ、割当、通信、Logic実行を分離する。通信の選択により盤面を再設計しない。
- 実装変更時はバージョンを更新。調査記録は根拠URL・版・対象環境・確認済み/推定/未確認を区別する。
- Actionsは必要最小限。費用発生の操作や有料プランの契約は個別の明示承認が必要。今回Actionsは使わない。
## 正式SAVE運用（初版）
- save-current が正本。save-latest は同じ最新正式SAVEを参照する。main は配布物を管理し、SAVE文書のためだけには更新しない。
- READ_FIRST、RESTORE、LIVE、LOGBOOK、HANDOFF を保存。LIVEに唯一NEXTと現役タスクを置く。LOGBOOKは履歴を継承し、他文書に履歴全文を重複させない。
- 固定SOURCEのコミットを明示し、復元できるようにする。更新時は版/revを進め、既存履歴の断絶や破壊的な強制更新を避ける。正本/最新の参照先・文書・SOURCEを照合してから昇格完了と報告する。
- 旧v001は履歴 bfe6a2f7d41e23cdd23c49fa7b6757d348e702b7 に保全。破壊的更新なし。
- 旧v002は履歴 1ce65ac0702e372d0f288b04cbe4587ccdef121f に保全。個人用.cs原本はMacのDownloadsに保持し、GitHubへ掲載しない。
- 旧v003は履歴 6640137a60b1cba49689a3e07975265d1b0fe50a に保全。v004は設計更新のみ。最新設計 research/16_PAGE_PAIR_DESIGN.md を優先し、旧資料のトランスポート状態取得・ページ仕様・通信候補との矛盾は最新設計を採用。
- 旧v004は履歴 0b9ffec0810c355a8ea952535a6f4328c01d31c7 に保全。v005は研究成果昇格、既存実機受入SOURCEと公開GUIを変更しない。追加研究コード7本と派生数値表は本SAVEに収録。詳細 research/18_FULL_ID_MAP.md。個人資料は非公開ZIPとMacに保管し、公開リポへのアップロード禁止。名前付き表はZIPから復元し、数値表はGitHubから取得可。

- 旧v005は履歴 d3e1212c6d1477ab9a9f155f588ffec10b30304f に保全。v006は受入済みGUIと固定エンジンv002原本、Mac本体設計を収録。研究成果・個人原本を破壊しない。最新仕様 research/22_MAC_HOST_NEXT.md を優先。名前付きカタログおよび個人.csは非公開ZIP/Macで保持。固定登録の再実行は通常の起動条件にしない。実機の既存mapping.jsonを読み、信号・版・ID整合性検査のみを先行する。

## v007の最新復元規則（旧記述より優先）
- 旧v006は f3ed123591f3c755a4b72ed341ae9a19979a0c09 に履歴保全。β0.0.9の原本を実機受入基準として保存、1.0.0は機能不変の昇格。旧SOURCE・研究・publicは保持。
- 完成SOURCE保管先: mac-host/COMMAND_SURFACE_MAC_HOST_SAVE_v007.zip。外側SHA256 ed312adc1c2a246161dc66337021257cfcede258bb9bf802b95de90d56abd3e3、Git blob 386c18d21a9741056bd9344f0f3f6df7bebe1e87。
- 内包する受入原本 COMMAND_SURFACE_MAC_HOST_0.0.9.zip SHA256 ed3dba81c1aeb456266e81abd7476465274861a4b15facd387dc05c274603e21。
- 内包する完成版 COMMAND_SURFACE_MAC_HOST_1.0.0.zip SHA256 5766ca5d4b8a057b6bb79d7d2ac1585c5ca84b6b6882f2a0e32b5f068a5f4323。
- GUIの固定原本は be1cb5e303dee20ee89371379eca3898114fd953、数値表は旧正式SAVE f3ed123591f3c755a4b72ed341ae9a19979a0c09。SOURCE ZIPのビルドはこれらからハッシュ照合して資産を取得。
- GitHub上で上記アーカイブのGit blob・内容照合が成立し、save-current/save-latestが同一コミットへ進んだときにのみv007正式SAVE成立。候補ブランチだけでは正式SAVE扱いにしない。
- 保存アーカイブを展開して1.0.0の内側ZIPをDownloadsへ展開。旧常駐アプリをメニュー終了し、`cd "$HOME/Downloads/COMMAND_SURFACE_MAC_HOST_1.0.0" && /bin/bash build_and_run.sh`。/Applicationsへ設置する。旧バンドルはバックアップ保持。配置・認証・MIDIマップを消さない。Mac実機のmapping.jsonは既存パスを使う。
- 1.0.0はDeveloper ID Application署名＋Hardened Runtime＋notarytool＋staple＋Mac/iPad確認まで合格。秘密鍵/認証情報をチャット・GitHub・SOURCEへ含めない。公証前の署名・設置で実用環境を壊さない。Actionsなし。

## v008 完成品の復元（優先）
- v007正本 6603de18b39ef303a654dab70907c7202880ce11 を履歴保全。SOURCE・公開GUIは変更なし。通常の復元はユーザーが保管する COMMAND_SURFACE_1.0.0_NOTARIZED.zip（生成時は ~/Downloads/COMMAND_SURFACE_NOTARY_1.0.0/、整理後の保管先は未確認）を別フォルダへ展開し、codesign --verify --deep --strict、xcrun stapler validate、spctl --assess --type execute --verbose=4 で検査してから既存アプリを退避・設置する。復元時に再署名しない。既存mapping、Logic設定、配置、ペアリング保持。アプリZIPだけでLogicの設定は復元されない。
- 完成品ZIPはMacで生成済み、別媒体保全および展開後検証は未確認。個人用のため公開GitHubには格納しない。必要なら非公開バックアップ。ビルドから再現するときは mac-host/SIGNING_NOTARY.md を参照し、新しい署名・公証を行う。

## v009 固定マップ復元（最優先）
- 固定マップ正式参照先: ~/Library/Application Support/COMMAND SURFACE/COMMAND_SURFACE_FIXED_1834au2x/mapping.json。設定は defaults のドメイン jp.dtfs.command-surface.host、キー FixedMappingPath（絶対パス文字列）。旧DownloadsのパスやLAST_INSTALLED_FOLDER.txtは歴史的な初期探索先に過ぎず、現役運用では不要。
- 2026-12-07 JST、フォルダ全体をApplication Supportへコピーしdiff -qrで一致、設定書込・読戻し一致、アプリ再起動。ユーザーがMac/iPad両方の再生停止、旧Downloads整理後の再起動・動作に問題なしと報告。公証済みアプリのバイナリ・Logic設定・配置・ペアリングを変更せず完了。ログ出力のDownloads使用は動作依存ではない。
- 非公開バックアップ対象: 公証済みNOTARIZED.zip、Application Support/COMMAND SURFACE全体（固定マップ、配置、認証情報を含むため非公開）、現在のLogic側のキーコマンド/MIDIアサインメント設定。新Mac復元時は固定マップを復元して絶対パスを再設定する。署名済みアプリだけではLogic操作環境は復元されない。別媒体へのバックアップ実施は未確認。
- アプリ停止後、復元済みのマップを確認し、次のコマンドで参照先を設定して起動する。Logic側の登録は変更しない。
```sh
MAP="$HOME/Library/Application Support/COMMAND SURFACE/COMMAND_SURFACE_FIXED_1834au2x/mapping.json"
test -s "$MAP" && defaults write jp.dtfs.command-surface.host FixedMappingPath -string "$MAP" && open "/Applications/COMMAND SURFACE.app"
```
- 既存の公証済みアプリを利用する場合、再ビルド・再署名・再公証不要。v008の署名手順は保全。
