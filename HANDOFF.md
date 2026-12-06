# 申し送り
正式SAVE v005 / rev005
- READ_FIRST → RESTORE → LIVE → HANDOFF → LOGBOOK。唯一NEXTはLIVE先頭。固定受入SOURCE e5ab2798866202494d921436a3c7434fc88d8dbb、公開main β0.0.3 commit 2765e8cfaa062dacb0a4cc18f8dd03d18eb8bd33、研究GUI β0.0.7-dry-run。実送信未接続。
- 専用ゾーン COMMAND SURFACE、モードなし、入力 COMMAND SURFACE Probe Input、ch16。既存7命令実機合格、3件外部生成。詳細 research/15_ASSIGNMENT_ENGINE.md。固定CC27値1/64/127でチューナー/早戻し/早送り、単発連続も実機合格。research/17_FIXED_CC_VALUE_RESULT.md。
- 全2176命令行・2174 unique ID、27分類、範囲1..3911をAX v003実機ログで取得。重複1846/1858は各2カテゴリ。同名でもカテゴリ維持。research/18_FULL_ID_MAP.md、research/logic_12_4_ja_row_ids.json。再探索は不要。全命令の実行は未確認。
- 非公開復元ZIP COMMAND_SURFACE_SAVE_v005_PRIVATE_RESEARCH.zip をユーザーに提供。日本語完全表JSON/TSV、成功ログ、元一覧、研究スクリプト、marker段階の.cs、SHA256一覧を収録。再開時はZIPを必要に応じ添付してもらうか会話添付から回収。数値表はGitHubにも保存。個人原本・ユーザー設定は公開しない。Mac上の初期原本と英語一覧、4096-ID試験時の.csは別途Downloadsに保持。現行は探索用設定で原状復帰未確認。
- bridge/COMMAND_SURFACE_assign_v002.py は小規模エンジン。v002 --prepare-currentは歴史的5件状態専用。追加探索コード7本は原本一致で本SAVEに収録。batch v004 --scanは旧AX v002呼出と誤った2176 unique判定が残る。成功したのはAX v003。再実行不要。
- 次は非試験基準設定とバックアップを確認し、実在2174 IDに限定した固定登録候補を作る。安定CC/value表、既存設定保持、衝突検査。全件の発動は未検査。優先命令の実機受入、非フォーカス再生停止、他音源非干渉、再保存・Mac再起動・大量登録性能が後続。AX権限は研究用。
- 最新設計 research/16_PAGE_PAIR_DESIGN.md 必読。旧トランスポート窓をページ切替、タイル上ページスワイプ廃止、検索全件・ページ数と割当数の分離。GUI先行・自動保存。Mac内蔵Webサーバー/LAN/58371候補、独立ペア、初回認証・記憶・自動再接続、他ペア誤接続防止、旧機材対応下限未確定。GUI/実行アダプタ分離。将来他DAW等への応用は現在の完成を優先し必須範囲外。
- 正式SAVE昇格はユーザー指示時のみ。main、他3プロジェクト変更禁止。Actions節約。
