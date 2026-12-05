# Assignment engine v0.0.2 / seven-command acceptance
2026-12-06 JST. Mac実機ログ・ユーザー報告に基づく。個人用.cs原本、設定、UUID、TSV原本は公開しない。
- 生成Python原本 generate_rewind_test.py をファイルライブラリから回収。SHA256 ea8a76e8503da1f7347eaab8920559e1674b37e90c546bed8e8d4397b6aa6dad。Mac側原本との照合PASS。
- Verify v0.0.1: third 96017 -> rewind 96116 bytes、629 -> 630 chunks、挿入 index 58、既存全chunk不変、ID10/CC24/ch16/UUIDv4一意、UUID正規化後に原本生成結果一致、3入力不変。実データALL PASS。
- Engine v0.0.1: 早戻し再現、5->7件一括生成、既存chunk保持、重複ID/CC・範囲/ラベル長拒否、2原本不変。Mac ALL PASS。prepare7 v0.0.1で歴史ファイル基準96317 bytes生成、Probe v0.0.3をMacでビルド成功（MIDIPacketListAddの非Optional nil比較警告1件、既知）。現行設定との差分検出で旧候補の設置停止。
- Logic終了後の現行96216 bytes、630 chunks。 VED 3件内容変化（各240 bytes）、 PMC 700->800 bytes、専用ゾーンRDAF5件の長さ/ID/CC保持。フラグは tuner 1->3、cycle 129->3、stop 1->3、play 1->3、rewind 1->131。playヘッダー46 bytesはoffset1のみ差分。フラグ意味は未確定。
- Engine v0.0.2: play flag 1/3を認識し1へ正規化、実機合格済み雛形を使用。prepare-currentでは歴史雛形と専用ゾーンヘッダー照合、5件の既知マップ照合、全現行chunk保持。新規2件はflag1。実機MacでALL PASS。baseline 96216 -> candidate 96417 bytes (+201)。現行設定の直接書込み・MIDI送信なし。出力2ファイルは排他的作成。Logic停止・現行ファイルのbaseline一致・バックアップ後の手動入替手順で実機へ。
- Probe v0.0.3でp/s/x/c/r/fをユーザーが実機合格と報告。別の試験でp/a/a/a送信、ユーザーはサイクルONでもaで停止した位置からaで再開したと報告。7命令受入。MIDIログ単独はLogic応答の証明ではない。自動追加3命令・既存4命令保持。全7件の非干渉/非フォーカス個別検査、Mac再起動後、7件状態の再保存後の再追加は未検査。
- play=3/20, stop=5/21, tuner=1299/22, cycle=15/23, rewind=10/24, forward=11/25, pause=4/26。ch16、専用ポート COMMAND SURFACE Probe Input、CC press127/release0。
- 残課題: 2176件カタログと内部IDの対応、CC空間の容量（現方式はch16で最大128 CC、衝突/予約を考慮）、オンデマンド割当/バンク等の設計は未確定。全件一括実行可能とはみなさない。現エンジンは専用ゾーン/既知アンカー/雛形に依存する研究用。追加のID意味と適切な命令型を実機確認する。URL・逆アセンブル研究は再開しない。
- 固定SOURCE e5ab2798866202494d921436a3c7434fc88d8dbb。Python 5本のGit blob SHAが元ファイルと一致、probe.swiftはprepare7内の実ビルド用Swiftと一致。今回の保存でコード変更なし、Actionsなし。
