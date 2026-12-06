# 全命令内部ID取得 — Logic Pro 12.4 日本語
2026-12-06 JST / 正式SAVE v005 rev005。取得・照合と実行検査を区別する。

## 研究の経緯
- 同一CC27 ch16 の値1/64/127でチューナー/早戻し/早送りを独立発動、連続単発送信もユーザー受入。0/2は未割当で無反応。詳細 research/17_FIXED_CC_VALUE_RESULT.md。
- .csおよび標準プリセットの読取、ローカライズ資料調査は全ID表を得られなかった。Localizable.stringsは英語キーと日本語値でIDではない。逆アセンブル/URL研究は打切り。
- AX v001でキーコマンドウインドウのAXOutline 2203行（2176命令+27カテゴリ）、idCommand/idKey/idTouchBar/idMIDIを確認。AX権限はTerminalに許可、Logic最前面が必要。通常の一覧コピーはMIDI列を欠く。
- marker v001でCSID_0003/0007/0010/0014/1299の5件を表示し、ID7=録音、14=先頭から再生を確定。batch v001=80件、v002=132件（1..64の追加、1番号は表示対象でない）。v003=65..512候補（実行報告なし）。ユーザー指示でv004は1..4096一括探索。MIDIは送信しない。
- v004 --scan は内部10秒待機、AX v002呼出。2回はウインドウ未検出。AX v003は出現待ち（最大90秒）で成功。旧v004 --scanの完全判定は2176個のunique IDを要求するため、正しい重複2組を不完全と誤判定する。修正せず歴史原本として保持。本番には使用しない。
- 実機ログ COMMAND_SURFACE_ID_ALL_v003.txt の末尾 Readable command rows: 2176, marker rows: 2176。全行を実データで再照合。日本語リスト（27分類、2176件）との順序・分類・名前、JSON/TSV全列、AX行番号・ラベル・ID、元ファイルSHA256一致。最小1、最大3911、2174 unique ID。重複は1846（リージョンアンカーを再生ヘッドに設定）と1858（リージョンアンカーをリージョン開始に設定）、各2行、メインウインドウのトラックとオーディオファイルエディタ。GUIは2176行維持、送信は2174 IDを共有候補。カテゴリによる実行文脈は要検証。
- 公開GitHubには個人のキー割当、UUID、.cs、個人TSVを置かない。派生した数値のみの research/logic_12_4_ja_row_ids.json は [AX行番号, Logic内部ID] の2176組、原本ログから独立生成したblob一致確認。名前付き完全表は非公開ZIPとユーザーのDownloadsに保全。別言語・別Logic版のID同一性は未検証。行順を勝手に他版へ適用しない。

## 復元資産
- 固定受入SOURCE e5ab2798866202494d921436a3c7434fc88d8dbb は維持。正式SAVEに bridge/COMMAND_SURFACE_ID_marker_v001.py、ID_batch_v001〜004.py、AX_scan_v002/v003.swift（各COMMAND_SURFACE_接頭辞）を元ファイルGit blob一致で収録。原本コードであり本番インストーラではない。assign_v002.py依存。過去状態限定の引数を無条件に再実行しない。
- 非公開復元用ZIP: COMMAND_SURFACE_SAVE_v005_PRIVATE_RESEARCH.zip（ユーザーへダウンロード提供）。SHA256 1932437bdbaf629a053749bc0d68a65f4f1f1037509e2e78ca1574a31205cc33。23原本+SHA256SUMS+README、ZIP全内容再読込一致。value_test v001/v002、ID_scan v001〜003、AX v001〜003、marker/batch、assign/prepare7/verify、元の日本語一覧、成功AXログ、名前付き対応表JSON/TSV、marker段階baseline/candidateを収録。個人設定入りなので公開禁止。Mac上の最初の原本・英語一覧・全件試験時の.csはこのZIPにない。Macに保持。ZIPの.csは最初の原本でも4096試験後の現行でもない。
- 成功ログSHA256 679ab3d2a0cd3309c44fedd173b6ade7fa33aa268f4e9ad65a94733a54e76e4f。元JA一覧 1da5f26345e96a69a03492523f91020a68fd85e3c5d6d37988026a7b2dedbd5a。JSON dc8a303e4c66a2e6302486b15d4347e2436ef38fa3a547de2b5d4d0bb5c9cb57。TSV b5cbc333717f4e1eb23e93945b574cdd7763aadc5c8e7261f7a4e04833c5c699。数値表SHA256 44a48362b922f215e74b77845b63e38450868ef442a20afac58ebdf9c53fb0cd。
- Python原本AST構文検査合格、今回Mac実行再検査なし。Swift実機成功はユーザー報告。GitHub Actions使用なし。

## 次工程
全件試験用設定はMacに導入済み（復元未確認）。Logic終了後、最初の非試験原本と現行バックアップを確認し、専用ゾーン以外を保持して、実在2174 IDのみの本番候補を生成する。全2176 GUI項目の表示とID対応を維持。CC固定値1..127、0予約、ch16、18×127=2286理論容量。ただし実際の使用CC番号と既存ゾーン衝突を検査し、必要に応じ別の空きCCを選ぶ。安定した決定的な対応表を実装しタイル再配置でLogicの再登録不要とする。信号の重複/専用ポート/既存設定保持、Logic再保存・再起動、実用優先命令・非フォーカス再生停止・他音源非干渉・大量登録性能を検査。全件の命令実行は未検査、全件取得を実行合格と誤認しない。Mac再起動未検査。GUIページ改修、LAN bridge/認証/iPad接続は後続。研究のためのAX権限は本番CoreMIDIの必要条件ではない。
