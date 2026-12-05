# カタログ・操作研究 第3次
2026-12-05 JST / 作業版 β0.0.3
## 公式資料
- Logic Pro 日本語グローバルコマンド表 https://support.apple.com/ja-jp/guide/logicpro/lgcp02bf31b6/mac — 版選択あり、Web表は全実機機能や識別IDの完全な供給源とはみなさない。
- Logic Pro 現行キーコマンド操作 https://support.apple.com/ja-jp/101929 — 編集ウインドウの「すべて」および検索。
- Logic Pro 10.7の一覧コピー https://support.apple.com/en-ae/guide/logicpro/lgcpeabb4c40/10.7/mac/11.0 — Actionsメニューからクリップボードへ。旧Logic 9ガイドでは表示中の項目のみコピーと明記。現行版の出力形式・未割当の含有は未確認。
- Logic Remote 編集 https://support.apple.com/ja-jp/guide/logicremote-logicpro-ipad/chsa5c12f6c3/ipados — タップで置換、空セルへの長押し移動、既存セルへの交換、色指定、Remoteの割当とLogicの割当は別。
- Logic Remote 概要 https://support.apple.com/en-bh/guide/logicremote-logicpro-ipad/chs4f08a922c/ipados — 1本指、編集時2本指、長押し。
- Logic Pro MIDI割当 https://support.apple.com/ja-jp/guide/logicpro/lgcp41ff6979/mac — MIDI/コントロールサーフェスメッセージをキーコマンドに学習可能。
- TouchOSC公式 https://hexler.net/touchosc/manual/setup-logic — Logic用OSCの固定レイアウト経路にカスタムやOSC learnの制約との記述。任意キーコマンドの直接実行経路としては未確認。
## 実装
main 2765e8cfaa062dacb0a4cc18f8dd03d18eb8bd33。24セルと以前のID/配置保存キーを維持。105件の機能名候補を手動追加し149件/11分類。候補は完全・正確なLogic名称やカテゴリではない。hostId未割当で送信不可。設定の「コマンド一覧を追加」は1行1名称、分類名または[0]〜[10]の見出し対応、ローカル保存。生のLogicクリップボード形式を解析する機能ではない。カタログ追加項目をJSON配置ファイルに含める。検索NFKC/複数語、現割当マーク、通常長押し反復の暫定対象、編集時同セル2本指の解放時判定、キャンセル・フォーカス喪失・非表示で反復停止。送信境界hostAdapterは未接続を返す。
## 検査と次
GitHub読み戻しで149 IDの重複なし・24セル・全hostId未割当を確認。ブラウザ動作は未検証。旧配置復元は終了。実機の一覧をコピーしてテキスト形式を確認、正確な一覧の取り込み方式を構築する。名称を実行IDと同一視しない。非フォーカス制御の試験は別工程。
