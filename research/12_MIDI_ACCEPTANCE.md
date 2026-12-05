# CoreMIDI実機結果
2026-12-05 JST
ユーザーの実機報告とスクリーンショットに基づく。probe v0.0.1、M1 Mac、専用仮想入力 COMMAND SURFACE Probe Input、ch16 CC20/21、値127で直接登録、0のreleaseも送信。専用ゾーン COMMAND SURFACE、モードなし、クラス キーコマンド、play=再生 BF 14 7F、stop=停止 BF 15 7F。Terminalからp/s Returnで再生停止成功。Learnは成功確認できず。OSCタブの存在も確認、通信仕様未検証。次は未割当のチューナー(CC22 BF 16 7F)、再起動後のポート紐付け、他音源への影響。登録自動化は未解決。既存iPad Transportに試験中追加された空名項目の整理は個別確認が必要。正式SAVE未昇格。

## チューナー追加検査
ユーザー報告: xで表示、再度xで非表示。チューナーを表示/非表示（キーボード未割当）、CC22 BF 16 7F。トグル動作合格。全機能への対応は未確定。次は同一バイナリ再起動で割当維持を検証し、必要なら安定したMIDI UniqueID設計。