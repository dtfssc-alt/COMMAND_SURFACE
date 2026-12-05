# 第2次仕様調査とGUI試作 β0.0.2
2026-12-05 JST。正式SAVE未昇格。
## 根拠
- Apple公式 Logic Remote 1.5.7日本語 概要 https://support.apple.com/ja-jp/guide/logicremote-logicpro-ipad/chs4f08a922c/1.5.7/ipados/26
- 原画像 https://help.apple.com/assets/685C7EC11382156EBD02E81B/685C7EC61382156EBD02E827/ja_JP/4394c48bdb3fe29de0179b323c50ce5e.png （確認済み、18+6、通常画面）
- Apple公式 1.5.7日本語 編集 https://support.apple.com/ja-jp/guide/logicremote-logicpro-ipad/chsa5c12f6c3/1.5.7/ipados/26 （検索本文で確認）
- Apple公式 1.5.6英語 編集 https://support.apple.com/en-in/guide/logicremote-logicpro-ipad/chsa5c12f6c3/ipados （旧版の参考画像を目視）
  - 空セル https://help.apple.com/assets/6672126E8C630CABF60329F0/667212718C630CABF6032A02/en_GB/b16d37149dc19993d6905b5394242486.png
  - 削除 https://help.apple.com/assets/6672126E8C630CABF60329F0/667212718C630CABF6032A02/en_GB/49ac1e7fc6526b4a8d3a771a88adefe5.png
  - 色 https://help.apple.com/assets/6672126E8C630CABF60329F0/667212718C630CABF6032A02/en_GB/766229e9600c308e713d5f5866ede489.png
- Logic Pro公式キーコマンド表 https://support.apple.com/ja-jp/guide/logicpro/lgcp02bf31b6/mac 、https://support.apple.com/ja-jp/guide/logicpro/lgcp665bbccc/mac 、https://support.apple.com/ja-jp/guide/logicpro/lgcpe8314fe2/mac （米国初期プリセットの表であり完全一覧ではない）
- Logic Pro公式コントローラ割当 https://support.apple.com/ja-jp/guide/logicpro/ctls71c31056/mac
## 確認事項
旧版英語画像では白色の吹き出し、上部検索窓、削除行、カテゴリの縦リスト、下部丸い7色（赤/黄/緑/水色/青/紫/灰）。編集時の空セルは点線。編集バーは白系。色は目視近似値、実機一致未検証。画像のカテゴリは11個確認できたが、それが全分類とは限らない。上部バーは参照画像に合わせた未接続プレースホルダー。
## 実装
main: 8ad7f930af9cb56f9e78a3b1596e45c9d8a7e8e1
public/index.html / surface.css / catalog.js / surface.js。依存ライブラリなし。1ページ限定。初期配置は1.5.7の説明画像の24セル（ユーザーの元の配置や製品初期値を保証するものではない）。盤面とコマンドカタログ分離。初期44件（参考盤面24件と追加20件）、カテゴリ11個の器、コマンドIDは独自の仮ID。参考画像の見た目をCSSで自前再現。
実装: 編集モード、検索、カテゴリ、追加/置換/削除、7色、長押しドラッグ交換/移動、ローカル保存、JSON書出/読込、参考配置復帰、未接続メッセージと押下反応。2本指の反応は試作で、正確なタップ判定は要検査。通常の長押し反復や実DAW状態反映・通信は未実装。上部操作子も未接続。多ページは要件外のためドット1個。色や文字寸法・余白・ポップオーバー位置は推定であり、実機画面との比較で洗練する。
## 確認
GitHub再取得で24セル、44件（ID重複なし）、11カテゴリを確認。Cloudflareビルド起動をGitHub check-runsで確認。ブラウザ操作/タッチ/保存復元はまだ実機未検証。Actions未使用。
## 次
iPadでGUI受入・洗練。Logic Pro全コマンド一覧の取得/分類（ユーザー配置の救出とは無関係）。非フォーカス時の実行検証と自動割当研究。
