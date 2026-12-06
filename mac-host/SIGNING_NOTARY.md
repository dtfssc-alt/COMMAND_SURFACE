# macOS署名・公証 — 実機成功手順
2026-12-06 JST、COMMAND SURFACE 1.0.0 arm64、Mac M1 / Command Line Tools。Xcode IDE不要だった。既存Developer ID Application証明書と秘密鍵を収録したPKCS#12、Apple G2中間証明書、rcodesign 0.29.0を使用。純正codesignのidentity検索は0件のまま、修復不要で署名できた。証明書再発行・キーチェーン初期化・秘密鍵取り出し不要。
## 資産と入力
- 実機の署名資産フォルダ ~/INSERT-MIX-Signing。Application.p12、DeveloperIDG2CA.cer。原本は非公開で保管。rcodesign は ~/.local/bin/rcodesign。開発元 https://github.com/indygreg/apple-platform-rs/releases/tag/apple-codesign%2F0.29.0 から取得、配布SHA256照合済み。
- .p12パスワードはrcodesign自身の入力プロンプトに入力する。Appleアプリ用パスワードはnotarytoolの対話認証。Mac管理者パスワードはsudoのみ。パスワード待ちに後続コマンドを貼らない。秘密鍵・認証情報はログ/チャット/GitHubに入れない。
## 再現
1. 固定SOURCEからビルド。受入済みアプリを直接署名せず、別フォルダにdittoでコピーする。
2. 下記は署名用コピーのあるディレクトリで、1コマンドずつ実行する。
```sh
openssl pkcs12 -in "$HOME/INSERT-MIX-Signing/Application.p12" -noout
"$HOME/.local/bin/rcodesign" sign --p12-file "$HOME/INSERT-MIX-Signing/Application.p12" --certificate-der-file "$HOME/INSERT-MIX-Signing/DeveloperIDG2CA.cer" --code-signature-flags runtime "COMMAND SURFACE.app"
codesign --verify --deep --strict --verbose=4 "COMMAND SURFACE.app"
codesign -dv --verbose=4 "COMMAND SURFACE.app"
ditto -c -k --keepParent "COMMAND SURFACE.app" "COMMAND_SURFACE_1.0.0_SUBMIT.zip"
xcrun notarytool submit "COMMAND_SURFACE_1.0.0_SUBMIT.zip" --apple-id "YOUR_APPLE_ID" --team-id "YOUR_TEAM_ID" --wait
```
署名結果のAuthority、TeamIdentifier、runtime、Timestampを確認。Apple ID/team IDは本人の値に置換。Apple公証がAcceptedになるまで再申請不要。In Progressの間に端末を切ってもアップロード済み申請は継続。
3. Accepted後に実行。
```sh
xcrun stapler staple "COMMAND SURFACE.app"
xcrun stapler validate "COMMAND SURFACE.app"
codesign --verify --deep --strict --verbose=4 "COMMAND SURFACE.app"
spctl --assess --type execute --verbose=4 "COMMAND SURFACE.app"
ditto -c -k --keepParent "COMMAND SURFACE.app" "COMMAND_SURFACE_1.0.0_NOTARIZED.zip"
shasum -a 256 "COMMAND_SURFACE_1.0.0_NOTARIZED.zip"
```
4. Gatekeeper accepted / source=Notarized Developer ID を確認し、常駐アプリを終了、旧アプリを退避して /Applications に設置。設置後にもGatekeeper確認。Mac/iPad操作・配置保持・同期を実機確認。
## 適用範囲
この手順で単体.appの署名・公証に実機成功。AU/VST3や.pkgへの応用は別途検証（Installer署名は異なる証明書）。公証済み完成品の再配布を意味しない。個人用データや秘密情報は保存対象外。
