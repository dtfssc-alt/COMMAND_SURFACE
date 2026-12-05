# R04 第5次研究 — キーコマンド限定の妥協経路
2026-12-05 JST
## 目的
純正の全プロトコルを再現する必要はない。タイル編集はiPad側だけで完結、通常の操作時にLogicのフォーカスを奪わない、キーコマンドを実行できることを優先。ユーザーはキーコマンド限定なら妥協経路があると考えている。利用者の既存アサインを壊さない。
## 根拠
- https://support.apple.com/en-eg/guide/logicpro/ctls71c31487/10.7/mac/11.0 : Apple旧版公式。コントローラ割当と設定は ~/Library/Preferences/com.apple.logic.pro.cs に保存、終了時に保存される。現行版の形式/位置は未確認。
- https://support.apple.com/en-gu/guide/logicpro/lgcp41ff6979/mac : Apple公式、キーコマンドにコントロールサーフェスメッセージを割当可能、Learnの動作。
- https://support.apple.com/guide/logicpro/assign-buttons-to-key-commands-ctls71c31056/10.7/mac/11.0 : 押下と解放を別に学習可能。
- https://support.apple.com/en-gb/101940 : Logic RemoteとTouchOSCはコントロールサーフェス設定に現れる。
- https://support.apple.com/da-dk/guide/logicpro/ctlsf67f4bdc/10.7/mac/11.0 : 旧版OSC設定、UDP/IPv4。
- https://hexler.net/touchosc/manual/setup-logic : 既存LogicPad/LogicTouchの経路。任意のOSC learnとカスタムレイアウトに制限ありとの説明。
- https://github.com/garageband-mcp/garageband-mcp : 第三者のGarageBand内Logic Remote.bundleの読み取り専用調査。/cs/transport/play 等の文字列が報告される。Logic Pro現行版での存在、任意命令ID、通信フレーミング、認証は未確認。
- https://www.logicprohelp.com/forums/topic/109856-logic-amp-lemur-bidirectional/ : 2020年第三者報告。OSCに似るが梱包が異なるとの観察。仕様とはみなさない。
- https://github.com/rosasynthesiz/logic-pro-mcp および https://github.com/koltyj/logic-pro-mcp : 第三者の複数経路制御。MCU、OSC、AX、CGEvent等を組み合わせるという自己申告。任意キーコマンドの非フォーカス実行を保証しない。コード流用なし。
## 候補順序
A 純正専用制御の必要最小限: 自分のMacで正規に接続したiPhoneが利用可能になった際、許可済み接続と対象のコマンドのみ観察。Mac側のバンドルの存在・文字列の読み取り専用確認を先に行う。認証回避、保護無効化、バイナリ改変は行わない。文字列は実行可能性の証明ではない。
B 一度だけ登録する共通MIDIコマンドマップ: タイル位置とMIDIアドレスを独立。対象命令を一度登録した後は、iPad側の再配置や色変更・重複配置にLogic側作業が不要。16ch×128 CC等は理論上の番地数で、Logicの対応や競合は別問題。専用ポート/既存割当との共存/解放イベント/コンテキストを確認。全命令を一括登録できる公開APIは未確認。.cs は公式の保存先情報であって安全な書込APIではない。まず実機で試験割当を比較・読取のみ。既存設定を直接書き換えない。必要に応じて明示承認のもと実験環境で検証。
C 複数方式: transportはMCU等、その他はMIDI Learn済み割当。各コマンドの可否をGUIに通知。AXは候補だがフォーカスを奪わないことを個別検証。通常キーボード入力を主要経路にしない。
## 合格条件
Finder最前面でもLogicの再生/停止・ナビゲーション・編集コマンドが対象プロジェクトで期待通り動作。フォーカスを切替えない、重複実行なし、タイル移動で再割当不要、既存MIDI機器やショートカットを壊さない。コンテキスト依存コマンドは純正同様実行条件があり、実機で判定。全件対応を保証しない。
## 次
実機を求めず進めるため、読み取り専用のバンドル調査スクリプトを追加した。MIDI Probeも維持。次は両方の試験を実施できるときに実施。外出中のユーザーにスクショ/テストは要求しない。Web GUI beta0.0.3を維持。
