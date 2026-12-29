# NAS調査台帳（調査継続用・正式ナレッジとは分離）

最終更新: 2026-12-28（JST）
目的: NAS障害情報の調査経緯・出典・既存データ照合・未解決事項を会話外に残し、会話が切り替わっても序盤の調査を失わないようにする。

## 重要な運用ルール
- このファイルは調査記録であり、アプリが参照する正式ナレッジではない。
- 正式データ `data/nas/knowledge.json` と下書き `data/nas/knowledge-drafts.json` は、ユーザーの明示承認なしに変更しない。
- 調査候補・推定・未確認は正式情報として扱わない。根拠不足や機種差がある場合はその旨を残す。
- 公式メーカー資料を優先し、出典URL・メーカー・対象機種・確認日を記録する。一般的なNAS解説や汎用サポート/ダウンロード案内は障害ナレッジ候補にしない。
- 既存コードと同じコードでも対象シリーズや意味が異なる場合があるため、コード文字列だけで重複排除しない。
- 今後の各調査区切りで本台帳を更新し、調査テーマ・結果・照合数・出典・未解決事項・次テーマを追記する。
- 過去会話から復元できない出典URLや細部は推測で補わず「未復元」と明記する。

## データセットの基準点（2026-12-28にGitHubから再取得）
- 正式NASデータ: 560件
- メーカー別: BUFFALO 61件、I-O DATA 499件
- 下書き: 56件（BUFFALO）
- QNAP / Synology / ASUSTOR の正式データ登録は各0件と過去の照合で確認。
- 注意: 正式データの既存レコードは `type: windows_issue`、下書きは `type: nas_issue` となっている分類差を確認済み。これは既知の不整合として記録するだけで、今回修正していない。
- この台帳作成時点で正式データ・下書きの内容は変更していない。

## 序盤からの調査の復元（会話記憶からの再構成）
この節は、過去の調査内容を可能な限り復元したもの。全ての初期調査ログ・検索語・URLが現在参照できるわけではないため、完全な逐語記録ではない。

### 1. 既存データのメーカー分布・内容確認
- BUFFALO 61件、I-O DATA 499件という偏りを確認。QNAP、Synology、ASUSTORは正式登録0件。
- 既存データにはBUFFALOのTeraStationエラー/インフォメーションコード、I-O DATAのRAID異常・HDDスロット別イベント・LANリンク関連コードが多数含まれる。
- BUFFALO既存例: E14（RAIDアレイをマウントできない）、E16（ドライブ未接続）、E22（ドライブマウント失敗）、E30（ドライブ故障）、I11（不良セクタ頻発）、I33（レプリケーション失敗）、I13～I18（RAID関連処理）、I32（修復待ち）、E13（RAIDアレイエラー）、E23（HDD故障）、TS5010 I19（セキュアイレース）。
- BUFFALOの既存FAQ URL例: https://www.buffalo.jp/support/faq/detail/124165788.html 、https://www.buffalo.jp/support/faq/detail/10192.html 、https://www.buffalo.jp/support/faq/detail/16031.html
- BUFFALO I61について、既存 `NAS-BUF-I61` は「ドライブセットアップモード」・FAQ 124165788。別下書き `DRAFT-TS3030-I61` はTS3030固有のFAQ 124161806。同一コードでも機種別の適用範囲が違うため、単純重複扱いしない。
- I-O DATA既存例: RAID異常ログ、2108-0211/-0221/-0251/-0261（USB RAID崩壊関連）、1104-0003（RAID崩壊時の使用制限）、2108-0010系（内蔵ディスク異常・容量不足・RAID異常時の取り外し制限）、1800-0002（RAID状態復旧）、508-0000 / 608-0000（LANリンク）。
- I-O DATA既存レコード `NAS-IODATA-RAID-ABNORMAL-LOG` がRAID異常ログ説明を含む。既存データに「RAID強制復帰」の完全一致は見つからなかったが、RAID崩壊コード・説明は既に複数あるため、新規候補は意味・機種・操作リスクを照合する。

### 2. 重複・誤検出の初期確認
- 広い `disk_drop` 正規表現で48件の誤検出を確認。I-O DATAの一般的なバックアップ/共有項目が混入していた。
- `RAID_degraded` 0件、ASUSTOR/Synology語句0件という初期文字列照合結果を確認。
- 文字列一致0件は概念情報が存在しないことの証明ではない。別表現・別フィールドを見落とす可能性を明記する。

### 3. QNAP調査
- 公式FAQでディスク切断/ドロップの初期診断と詳細解析を調査。公式資料の更新日として2026-10-02のページを確認した履歴あり。
- ログ検索語: `Failed to access the installed drive`、`reset failed, giving up`、`Medium error`、`Unrecovered read error`、`UNC`、`Command timeout`、`Host: Disk X: Disconnected`、`ATA bus error`。
- これらは診断の手掛かりであり、単独でHDD故障と断定しない。イベントログ/カーネルログの時刻、対象ディスク/ベイ、SMART/不良ブロック、ディスクとベイの切り分けを組み合わせる。
- 診断ログ取得前の再起動、ディスクの反復抜き差し、RAIDメンバーの無計画な入れ替え、別メンバー異常時の強制再構築、縮退RAIDへの長時間テストを避けるべきという注意点を確認。
- 複数ディスク異常、プール非アクティブ、データアクセス不能、ドロップ再発、再構築失敗、バックアップ未確認の場合は作業を止めてサポート/データ復旧相談を優先。
- QNAPのBad Blockログ例: `[Bad Block Log]: Invalid data found on Disk {x}`。SMART・ログ・拡張筐体/ケーブルを合わせて確認。
- QNAPの警告例: `Host: Disk X: Medium error`、`[Disk S.M.A.R.T.] Host: Disk x still has warning/error condition`、縮退読み取り専用状態。読み取り専用化した縮退状態ではバックアップを最優先し、安易なディスク交換を避ける。
- RAID耐障害台数はRAID方式ごとに異なる。RAID1/5=1、RAID6=2、RAID10=ミラー組ごとに1、RAID50/60=サブグループ単位等。構成依存であり一律の台数として表示しない。
- TS-1635AXのLED表示は機種固有の資料として確認。赤点灯/点滅がドライブ異常、容量、ファン、I/Oエラー、縮退読み取り専用など複数要因を指し得る。機種を限定せず一般化しない。

### 4. ASUSTOR調査
- 公式資料で、`Buffer I/O error on dev mmcblkXpX` が必ずしもeMMCハード故障を意味しないことを確認。eMMCは主にADM更新用途で、Docker/アプリ操作に伴う書込み拒否ログの場合もある。ADM更新失敗やシステム全体の不安定さと合わせて判断。
- HDD交換: RAID方式とモデルのホットスワップ対応を確認。AS10/AS11/AS31/AS32/FS67/FS68の一部シリーズはホットスワップ非対応。M.2スロット搭載モデルのM.2 SSDもホットスワップ非対応。機種ごとに電源OFFが必要。
- RAID1/5/6/10の対応条件下では1台ずつ交換し、同期中は交換しない。単体/JBOD/RAID0はデータ退避を優先。SSDキャッシュがある場合は交換前にアンマウントを確認。
- 読み取り専用ファイルシステムはファイルシステム異常を保護するための状態であり、直ちにバックアップを優先。初期化/リセットをデータ保護の標準手順として案内しない。
- 互換性リストで対応ドライブを確認。古いシリーズの容量上限などは機種限定であり全機種に一般化しない。

### 5. Synology調査
- DSMのドライブ状態とストレージプール状態を分ける。Warning/Critical/Failing/Access Error/System Partition Failed/Crashed等のラベルは同じ階層の状態ではない。
- `Degraded` と `Crashed`、システムパーティション障害は区別する。状態名をそのままメーカーエラーコードとして登録しない。
- Active Backup for Business（ABB）のWindowsクライアント用エラーコード一覧はDSM/NAS本体のエラーコードと混同しない。
- ABB復元時の0x45DはABB復元処理に関するエラーとして、NAS本体の汎用エラーに分類しない。

### 6. I-O DATA調査
- RAID崩壊は共有フォルダーにアクセスできず、一部または全部のデータを失う可能性がある。バックアップがなくデータが必要ならデータ復旧相談を優先。
- 強制RAID復帰はデータアクセスを一部/全部回復できる場合があるが保証されない。失敗すると専門業者による復旧可能性を損なう場合があるため、安易に案内しない。
- HDD交換は型番指定の交換用HDDを使い、使用済みHDDを代替にしない。交換前バックアップを確認し、再構築完了まで電源を切らない。再構築中はRAID保護が無効/低下しアクセスも遅くなり得る。
- Lシリーズの例として6TB RAID1の再構築目安約6時間30分という機種/条件付き情報を確認。所要時間を全機種へ一般化しない。
- HDL-AAXWなど個別モデルの交換手順、LED、ビープ完了音の記述は型番固有。カートリッジ式モデルは一度に1本のみ抜く等の制約を確認。2本以上の同時取り外しはRAID崩壊につながり得る。

### 7. BUFFALO調査
- HDD故障時のドライブ状態LED、交換後の `I31 New disk x ready` / `I31 Push Func to Use New Drive x` 表示、Functionボタン操作によるRAID再構築開始の資料を確認。
- 冗長RAIDでは故障したディスクだけを取り外す。正常ディスクを外さない。JBOD/RAID0は機種固有手順を確認。
- WSSモデルの一部ではRAID Builder/EFIパーティションなど固有の交換作業がある。全TeraStation共通手順にしない。

### 8. LED・ビープ・表示パネル調査（2026-12-28）
- ASUSTOR: シリーズによりシステムLEDの色/点滅意味が異なる。起動中の緑点滅、異常時の赤/断続点滅など。ドライブLEDは緑点灯=準備完了、緑点滅=アクセス、赤点灯=異常という説明を確認したが、対象シリーズを必ず明記する。
- ASUSTOR: 起動完了/シャットダウン時のブザー、RAIDメンバーHDD故障等の警告ブザー、ADMでのブザー設定を確認。回数やパターンはモデル/ADMバージョンの公式表で再確認が必要。
- Synology: 電源LED点滅が長時間継続する場合の起動/ハードウェア切り分け、電源ボタン長押し時のビープとシャットダウン反応を調査。シリーズ依存のため一般化しない。
- I-O DATA: STATUSランプ/ブザーと設定画面のお知らせ・システムログを照合する必要。機種別表が必要。
- BUFFALO: INFO/ERROR LED、液晶表示、DISPLAY操作等は機種別に確認する。
- このテーマでは文字列一致で既存560件に「ビープ音」0、「システムLED」0、「赤点灯」0、「ブザー」1等の不足が見られた。表記ゆれを含む完全な意味検索ではない。

## 既存データ照合で確認した不足語句（文字列一致）
- QNAP系: `Host: Disk` 0、`reset failed, giving up` 0、`Medium Error` 0、`Unrecovered read error` 0、`ATA bus error` 0、`Command timeout` 0。
- Synology系: `System Partition Failed` 0、`Access Error` 0、`Incompatible` 0、`Unrecognized` 0、`degrade mode` 0。
- 表示系: `System Status LED` 0、`beeper` 0、`ブザー` 1、`ホットスワップ` 6。
- 以前の確認で、QNAP/Synology/ASUSTORの正式レコードは0件。既存正式データの560件はBUFFALO/I-O DATAのみ。

## 出典管理の欠落・注意
- 過去の会話要約には検索結果ID（例: turn697301search1、turn294208search10、turn164085search6、turn565577search2等）が残るが、これらはGitHub上で再利用できるURLではない。
- 上記の一部出典は公式ページのURLまで復元できていない。**出典URL未復元**として扱い、正式候補へ昇格する前にメーカー公式ページを再検索してURL・対象機種・更新日を確定する。
- URLを記憶やタイトルから推測して作らない。

## 未解決・次の調査
1. Synology DSMのドライブ/ストレージプール/ボリューム/System Partitionの状態定義を公式資料で再取得し、階層ごとに整理。
2. 各社のLED色・点灯/点滅・ビープ回数/長さ・液晶表示を機種シリーズ別の公式表で確認。
3. QNAPのログキーワードをモデル横断で使える診断指標と機種依存の警告に分ける。
4. BUFFALO/I-O DATA既存のコードを、型番・RAID方式・操作の危険性・完了条件で補足。
5. 過去の検索結果IDからURLを回収できる場合は追記し、回収できないものは未復元のまま残す。
6. 候補ごとに既存560件との意味重複を確認。新規登録候補と既存情報の補足候補を分離。
7. ユーザーが明示承認するまで正式NASデータ・下書きファイルには登録しない。

## 次回の作業開始点
次はSynology DSMのストレージ状態の公式定義を調べ直す。状態表示を「ドライブ」「ストレージプール」「ボリューム」「システムパーティション」の4階層に分類し、既存データ560件との重複を確認する。各レコードに公式URLを再確認してから調査台帳へ追記する。


## 追加調査：Synology DSMストレージ状態の階層別整理（2026-12-28）

### 既存データとの照合
- GitHubから `data/nas/knowledge.json` を再取得。正式データは560件。
- Synology、Degraded、Crashed、System Partition Failed、Access Error、Warning、Critical、Failing、Healthy、Storage Pool の各文字列は全て0件（レコード全体を対象とした大文字小文字を無視する部分一致）。
- よってSynology固有状態を体系的に扱う正式データは未確認。文字列一致なので概念的な同義記載まで否定するものではない。

### 公式資料で確認した状態の分類

#### A. ドライブ健康状態（Drive health status）
- Healthy: ドライブが良好、または警告が抑制/無効化されている。
- Warning: 問題または不良セクタ増加を検出。動作中でも健康状態・不良セクタ数を継続監視。
- Critical: 1つ以上の重大問題を検出。交換とストレージプール修復を検討。
- Failing: 深刻な問題。ドライブ完全性が保証できない。
- Access Error: 通信異常で切断された、または深刻な読み書き障害が発生した可能性。
- 公式出典: https://kb.synology.com/en-us/DSM/tutorial/Drive_in_abnormal_statuses
- 補足公式資料: https://kb.synology.com/en-us/DSM/help/DSM/StorageManager/disk?version=6

#### B. ドライブ割り当て状態（Allocation status）
- Not Initialized: DSM未インストール。
- Initialized: DSMインストール済み、ストレージプール未割当。
- Normal: DSMインストール済みでストレージプールに割当済み。
- Hot Spare: ホットスペアとして割当。
- Detected: DSM 7以降で、ストレージプール情報を検出したが未割当。
- System Partition Failed: 当該ドライブのシステムパーティションにアクセスできない。
- Crashed: 当該ドライブがストレージプールから除外された状態。
- Deactivated: ドライブが無効化された状態。
- 注意: ここでの `Crashed` はドライブの割り当て状態の語であり、ストレージプール全体の `Crashed` と混同しない。
- 公式出典: https://kb.synology.com/en-us/DSM/tutorial/Drive_in_abnormal_statuses

#### C. ストレージプール/ストレージ空間の状態
- Degraded: 1台以上のドライブが故障したが、データ損失が発生しておらずプールにはアクセス可能な状態。故障ドライブを正常なものに交換した後、Repairで修復する。
- Crashed: ストレージプールがクラッシュした状態。Degradedの通常修復手順と混同しない。
- DSM 6のStorage Health概要では、Healthy=全ストレージ空間正常、Attention=ストレージ空間Degraded/SSD Cache crashed/System partition failed、Danger=ストレージ空間Crashedという総合表示。DSMバージョンでUI差があるためバージョンを記録する。
- 公式出典: https://kb.synology.com/index.php/en-us/DSM/help/DSM/StorageManager/storage_pool_repair
- 旧DSM概要の公式資料: https://kb.synology.com/en-br/DSM/help/DSM/StorageManager/overview?version=6

#### D. システムパーティション状態
- System partition degraded: 一部ドライブ上のシステムパーティションにアクセスできないが、少なくとも1台は正常。システムパーティションはRAID 1ミラーで保護される。NASは継続利用可能な場合があるが、早期修復を推奨。
- System partition crashed: 全ドライブ上のシステムパーティションにアクセスできず修復不能。DSMへアクセスできなくなる可能性。
- degraded時はStorage ManagerのRepairを実行し、残存するSystem Partition Failedドライブを一台ずつ調査・交換する手順。
- crashed時のDSM再インストール/reset手順はデータバックアップが先。初期化・再インストールを軽々しく案内しない。
- 公式出典（最終更新 2026-09-18）: https://kb.synology.com/en-ca/DSM/tutorial/What_to_do_when_system_partition_failed

#### E. ボリュームがRead-onlyになった状態
- 原因候補に、移行元NAS由来の非対応機能（WriteOnce/immutable snapshots等）とハードウェア障害がある。
- ハードウェア障害ではドライブ/ファイルシステム異常やボリュームクラッシュを伴う場合がある。
- 公式はデータを別ボリュームまたは外部ストレージへバックアップすることを先に推奨。ボリューム削除・再作成はバックアップ後の解決手順であり、最初の対処として提示しない。
- 公式出典（最終更新 2026-09-30）: https://kb.synology.com/en-ca/DSM/tutorial/What_to_do_when_volume_is_read-only

### 登録・分類上の判断
- 上記はDSMの状態表示・診断カテゴリであり、単独でメーカーのエラーコードとして扱わない。
- 同じ `Crashed` でも「ドライブ割り当て状態」と「ストレージプール状態」で意味が異なるため、データ項目では必ず画面階層・対象オブジェクトを保持する。
- `Warning/Critical/Failing/Access Error` はドライブ健康状態。ストレージプール状態やボリューム状態と混在させない。
- DSMバージョン、NASモデル、RAID/SHR構成、ドライブベイ、表示画面、発生ログを記録し、状態名だけでディスク故障と断定しない。
- この時点では調査台帳のみ更新。正式データ560件・下書き56件には追加していない。

### 次の調査開始点
- Synology公式の「ドライブ/スロットどちらが原因か」切り分け手順を確認。通信・バックプレーン・ベイ・ドライブを区別する。
- QNAPのログ診断語句も既存照合済み候補を機種/ログ層別に整理する。


## 追加調査：Synology HDD本体とドライブスロットの切り分け（2026-12-28）

### 公式資料・症状
- Synology公式FAQ「Drive errors occurred, but I am not sure if they resulted from the drives or the drive slots. How do I check?」は2026-09-30更新。
- 症状例: ドライブ状態が `Drive slot disabled` / `Cannot be detected by controller`、ユーザー操作なしにI/O error・drive plugged in/outが頻発、I/O command timeout・drive reconnection・drive access error通知。
- 原因はドライブ本体かスロットのどちらか、または接続経路の不安定さ。エラー表示だけでHDD故障と断定しない。
- 公式出典: https://kb.synology.com/en-global/DSM/tutorial/How_do_I_know_whether_the_problem_is_with_my_Synology_NAS_or_drive_when_drive_errors_occur

### 切り分けの考え方
- 拡張ユニットの場合、NAS/拡張ユニットの互換性と拡張ケーブルの確実な接続を確認。
- マルチベイモデルでは、疑わしいドライブを正常な空きスロットへ移し、正常なドライブを疑わしいスロットへ入れることで、問題がドライブについて移動するか、スロットに残るかを観察する。
- エラーが疑わしいドライブについて移動する場合はドライブ本体の異常が疑われる。
- 正常なドライブでも同じスロットでエラーになる場合はスロット/NAS側の異常が疑われる。バックアップしSynologyサポートへ相談し、システム修理/交換を検討。
- 作業条件: ストレージプール・ボリュームなど全ストレージ項目がHealthyであることを先に確認し、NASをシャットダウンしてからドライブ移動/交換する。空きスロットがない場合は同一筐体内の正常ドライブと交換して比較する公式手順がある。
- HAクラスタ、1ベイモデル、複数ベイモデル、DSM Enterprise GS/PASでは手順が異なる。特にクラスタ構成ではノード間でドライブを移動しないなどの制約がある。
- 1ベイモデル向け手順にはバックアップ後のOS再インストール・ストレージプール再作成が含まれるため、一般的な簡易テストとして案内しない。
- 公式出典: https://kb.synology.com/en-global/DSM/tutorial/How_do_I_know_whether_the_problem_is_with_my_Synology_NAS_or_drive_when_drive_errors_occur

### Drive slot disabled
- コントローラーが3回接続できないとドライブスロットを無効化し、反復エラーや追加問題を防ぐ場合がある。
- DSM Enterprise PAS公式資料では、正常ドライブと疑わしいドライブを入れ替え、Enable Drive Slot後にエラーがドライブに追従するかスロットに残るかで判断する方法を記載。
- 公式出典: https://kb.synology.com/index.php/en-eu/PAS/help/PAS/StorageManager/drive_enable_slot?version=1_0
- この資料はPAS向けのUI/機能説明であり、一般DSMの全機種で同じボタン/画面があると断定しない。

### ログ確認場所
- DSM 7.2以降: Log Center > Logs、ログタイプ Drives。
- DSM 7.1以前: Storage Manager > HDD/SSD > Logs。
- I/O errors、drive plugged in/out、I/O command timeout、reconnectionの時刻と対象ドライブ/スロットを対応づける。
- 公式出典: https://kb.synology.com/en-global/DSM/tutorial/How_do_I_know_whether_the_problem_is_with_my_Synology_NAS_or_drive_when_drive_errors_occur

### 不良セクタの扱い
- 不良セクタ数が0でないことだけで即故障とはしない。増加が急激か、Warning/Critical等の状態か、履歴推移を合わせて確認する。
- SMART/Health Infoの履歴グラフを確認し、増加が安定している場合は監視、急増やCriticalでは交換を検討。
- RAID保護がない構成ではバックアップ後に電源を切って交換し、ストレージプール再作成・データ復元が必要になる場合がある。保護あり構成でも一台ずつ交換し、交換ごとに修復完了を確認する。
- 公式出典: https://kb.synology.com/en-af/DSM/tutorial/How_to_diagnose_drives_health_status_when_receiving_bad_sector_warning

### 既存データとの関係・登録判断
- 既存NAS正式データ560件にSynologyレコードはなく、Synology固有の「ドライブ対スロット」切り分け手順も確認できなかった（過去の文字列照合と今回の資料確認）。
- これは単純なエラーコードではなく、複数のエラー通知を診断するメーカー固有トラブルシューティング情報として候補化する価値がある。
- 安全上、ユーザー向け手順ではRAID/プール状態がHealthyでない場合のドライブ移動を勧めない。縮退/再構築中は操作を止め、先にバックアップと画面指示・サポート確認を優先。
- 正式NASデータ560件・下書き56件への追加は行っていない。調査台帳のみ更新。

### 次の調査開始点
- QNAPのディスク切断・I/Oエラーを、HDD本体・ベイ・拡張筐体/ケーブル・電源/接続経路の観点で公式資料と照合する。
- Synologyの公式互換性リスト、ドライブファームウェア、モデル別対応条件を補足し、交換判断の前提条件を明確にする。


## 追加調査：QNAP ディスク切断・I/Oエラーの切り分け（2026-12-28）

### 公式資料
- QNAP「How do I perform initial troubleshooting when a disk drops from a NAS?」最終更新 2026-10-02。
  URL: https://www.qnap.com/en/how-to/faq/article/how-do-i-perform-initial-troubleshooting-when-a-disk-drops-from-a-nas
- QNAP「How do I perform advanced analysis of disk drop issues?」
  URL: https://www.qnap.com/ja-jp/how-to/faq/article/how-do-i-perform-advanced-analysis-of-disk-drop-issues
- 対象はQNAP NASおよび必要に応じてQNAP拡張筐体。HDD/SSDが突然未検出、切断、Disk I/O Error、Disk Plugged Out、RAID Degradedとなる症状。

### 重要な診断原則
- Disk dropはHDD/SSD自体の故障を意味しない。トレイ、ベイ、バックプレーン、SATA/SAS/NVMe接続、コントローラー/HBA、拡張筐体、電源、ドライブ互換性/ファームウェアも原因候補。
- 既にRAIDがDegradedで、同一RAIDグループの別メンバーも異常、複数ディスクが異常、プール非アクティブ、データアクセス不能の場合は、ディスク交換・RAID再構築・高負荷テストを止め、データ保護とQNAP Supportへの相談を優先。
- ドライブファームウェア更新をDisk dropの単独対処として実行しない。
- 公式初期調査資料: 上記initial troubleshooting URL。

### 症状パターンと調査方向（断定ではない）
- 同じディスクが複数ベイで問題を再現、メーカー診断/SMART/Bad Block Testも異常: ディスク本体を優先調査。
- 異なるディスクが同じベイで同様に発生: トレイ/ベイ/バックプレーン/I/O経路を優先調査。
- トレイ交換後に再発しない: トレイの可能性。
- ディスクが一度切断後に復帰しSMART正常: トレイ/接続/I/O経路も調査。
- 複数ベイで時間をずらして発生: 複数HDD同時故障と決めつけず共有ハードウェア経路を調査。
- 複数ディスクが同時に切断: バックプレーン/コントローラー/電源/拡張経路を優先調査。
- 拡張筐体の複数ディスクが同時消失: 拡張筐体/接続/電源/共有経路を調査。
- Disk dropとシステムクラッシュが同時: システム/Kernel/ハードウェアの追加解析をサポートへ依頼。

### ログキーワードの読み方
- Link failed: `Failed to access the installed drive` / `reset failed, giving up`。SATAリンクのリセット/回復に失敗した可能性。ディスク/リンク/コントローラー/接続経路を調査。
- Unrecoverable read: `Medium error` / `Unrecovered read error` / `UNC`。ディスク媒体・不良セクタ・読み取りエラーを優先調査。ただし単独ログだけで故障確定しない。
- Command timeout: コマンド応答が所定時間内に戻らない。ディスク/接続/SATAコントローラー/ソフトウェアを調査。複数ディスクが同時刻に起きるなら共有経路/コントローラー/システム要因。
- Hardware/ATA path: `Host: Disk X: Disconnected` と `ATA bus error`。ATA通信経路の異常を示すが、ディスク、コネクタ/トレイ、ベイ、SATA経路、バックプレーン、コントローラーのいずれかは単独では決められない。
- 同一ディスクでベイを変えても再現する場合はディスク側の可能性が上がる。異なるディスクが同じベイで繰り返す場合はベイ/バックプレーン/経路側の可能性が上がる。
- Event LogだけのDisk disconnectedでは観測された切断しか分からない。同時刻のKernel Logに `ataX: ATA bus error`、`hard resetting link` 等があれば通信経路の調査に進む。時刻・ATAデバイス番号・ベイを照合。
- QNAP公式はこれらをPossible Cause / Investigation Directionと位置づけ、確定故障部品としない。最終判断は完全な診断ログ、システム状態、分離試験を用いたQNAP Supportの解析に委ねる。
- 公式詳細資料: 上記advanced analysis URL。

### 調査時に記録すべき情報
- NASモデル、QTS/QuTS heroのバージョン/ビルド、RAID方式/RAIDグループ状態、対象ベイ、ディスク型番/容量/ファームウェア/シリアル、発生時刻、自然復帰の有無、他ディスク同時発生の有無、発生時の処理。
- QuLog Center > System Event LogでDisk disconnected、Disk I/O error、RAID degraded、SMART warning、Expansion enclosure disconnectedを確認。
- Storage & Snapshots > Disks/VJBODでSMART、温度、Reallocated/Pending/Uncorrectable Sector値を確認。
- 再起動前にHelpdesk > Diagnostic Tool > Download Logsで診断ZIPを取得。イベント時刻を正確に記録。
- SMART完全テスト/Bad Block ScanはRAIDが安定し、他メンバー異常がなく、重要データのバックアップがある場合に限る。Degradedや別メンバー異常時に長時間テストをしない。
- ディスク/ベイ分離試験は安全に実施できる場合のみ。移動前にシリアル、元のベイ/スロット、RAIDグループを記録。RAIDメンバーを無作為に交換しない。安全性に確信がなければ停止してサポートへ。
- すぐに再起動しない、同じディスクを何度も抜き差ししない、複数変数（ディスク/トレイ/ファームウェア）を同時変更しない。

### 既存NASデータとの照合（GitHubから再取得）
- 正式NASデータ: 560件。
- 文字列一致件数: {"QNAP":0,"Host: Disk":0,"reset failed, giving up":0,"Medium Error":0,"Unrecovered read error":0,"ATA bus error":0,"Command timeout":0,"Disk Plugged Out":0,"Expansion enclosure disconnected":0}。
- QNAPメーカー名および今回の主要な英語ログ語句は既存正式データに一致なし。今回の調査は、既存BUFFALO/I-O DATA 560件と異なるメーカーの診断手順を補うもの。
- 文字列一致0は意味的な同一情報がないことの証明ではない。日本語表現・別フィールド・類似説明も個別照合する。
- 今回も調査台帳のみ更新。正式データ560件、下書き56件には追加していない。

### 次の調査開始点
- QNAPの拡張筐体接続・電源・互換性/ファームウェアの公式情報を追加確認し、複数ディスク同時消失パターンを深掘りする。
- その後、Synologyの互換性リスト/ドライブファームウェアとモデル固有の注意を補足する。


## 追加調査：QNAP拡張エンクロージャーの切断・復旧・構成リスク（2026-12-28）

### 公式資料と確認事項

#### 1. NASが拡張エンクロージャーを認識しない場合
- QNAP公式FAQ（2020-03-16更新）: https://www.qnap.com/en-us/how-to/faq/article/what-should-i-do-if-a-nas-or-computer-does-not-detect-a-connected-raid-or-jbod-expansion-enclosure
- USB/Thunderbolt/miniSAS接続で認識しない場合、電源コードとデータケーブルの接続、筐体の電源、ステータスLEDを確認。電源を切り、電源/データケーブルを外して10秒待ってから再接続し、別ケーブルや別機器でケーブルを検証する。解消しなければQNAP Helpdeskへ。
- これは接続不良時の初期確認であり、ストレージプール/RAIDが存在する筐体の稼働中ケーブル抜去を指示するものではない。

#### 2. 拡張筐体が誤って切断された場合の状態変化と復旧
- QTS 6.1公式: https://docs.qnap.com/operating-system/qts/6.1.x/en-us/expansion-unit-recovery-1A08D640.html
- QuTS hero 6.0公式: https://docs.qnap.com/operating-system/quts-hero/6.0.x/en-us/expansion-unit-recovery-B5046343.html
- 予定外シャットダウン/ケーブル切断などで拡張筐体が切断されると、筐体上の全ストレージプールが `Error` となり、RAIDグループはQTS 6.1では `Not Active`、QuTS hero 6.0では `Failed` と表示される。
- 再接続後、OSが復旧フローを案内する。手動復旧はStorage & Snapshots/Storage ManagerのDisks/VJBOD > Recoverから行う場合がある。
- `Reinitialize Enclosure IDs` はエンクロージャーIDを物理接続順に振り直す操作。`Attach and Recover Storage Pool` はNASと接続済み拡張筐体上の既存ボリューム/LUN/ストレージプールをスキャンする操作。
- この2つは目的が違う。データ構成や画面の状態を確認せずに実行を勧めない。画面指示とバックアップを確認し、必要ならQNAPサポートへ。
- QTS/QuTS heroのバージョンでRAID状態ラベルとメニューが異なる。異なるOS版の表示を一つの共通エラーコードに統合しない。

#### 3. 複数エンクロージャー構成の設計上のリスク
- QNAP公式FAQ（最終更新 2025-10-01）: https://www.qnap.com/ja-jp/how-to/faq/article/how-do-i-use-multiple-qnap-expansion-enclosures-with-my-nas
- SAS/PCIe拡張筐体（TL-RXXXXSep-RP / TL-RXXXXPES-RP）に関する説明。USB/SATA拡張筐体には適用しない旨の注記あり。
- 複数エンクロージャーのドライブを1つのRAIDグループにまたがって構成することは非対応。
- 別筐体内で完結する新しいRAIDグループを既存ストレージプールに追加し、プールを複数筐体にまたがらせることは可能。ただし1筐体の切断でプール全体と全ボリュームが利用不能になる単一障害点が生じ得る。
- QNAPは各エンクロージャーを独立したストレージプールとして管理することを推奨。拡張筐体ごとにRAIDグループを閉じ、必要性がある場合だけプールをまたがせる。
- SAS拡張筐体TL-RXXXXSep-RPシリーズではデュアルパスに対応する構成があり、ケーブル/ポート片系障害時にもう一方の経路を利用できる。対応シリーズ限定であり、全筐体に一般化しない。

#### 4. JBODの安全な取り外し
- QNAP TL-RXXXXPES-RPシリーズ公式ユーザーガイド: https://download.qnap.com/TechnicalDocument/Storage/Expansion%20Unit/TL%20Series/tl-rxx00pes-rp-ug-en-us.pdf
- JBOD上にストレージプールまたはRAIDグループがある場合、Safe Detachを行わずホット切断するとデータ損失/損傷につながる。QTS/QuTS heroのDisks/VJBOD > NAS and Enclosureから筐体を選択し、Action > Safely Detachを実行してからケーブルを外す。
- 複数JBOD筐体を切断する場合は最後段から順に、電源ケーブルと指定接続ケーブルを切断するようガイドに記載。型番/接続方式に依存するため対象ガイドを照合。
- 稼働中にケーブルを抜く、または電源を切ることを一般的なトラブルシューティングとして案内しない。

### 既存データ照合（GitHub正式データを再取得）
- 正式NASデータは 560件。
- 文字列一致: {"QNAP":0,"Expansion enclosure":0,"expansion unit":0,"JBOD":0,"Dual path":0,"Not Active":0,"Enclosure disconnected":0}。
- QNAP/拡張エンクロージャーの復旧状態や複数筐体構成の注意は、既存正式データでは文字列一致を確認できなかった。文字列一致0は同義記載がないことの完全証明ではない。
- 今回の追加価値は単なるディスク故障コードではなく、拡張筐体切断時に筐体内のプール/RAID状態が一括して変化すること、OS版による状態表示差、Safe DetachとRecover操作の区別、複数筐体にまたがるプールの単一障害点を説明する点にある。
- 正式データ560件・下書き56件には追加していない。調査台帳のみ更新。

### 次の調査開始点
- Synologyの互換性リスト/ドライブファームウェア/モデル別サポート条件を確認し、交換前チェック項目を整理。
- QNAPについてはUSB/SATA接続のTRシリーズとSAS/PCIe TLシリーズの手順差、各シリーズのLED/ビープコードを型番限定で調査。


## 追加確認：QNAP拡張筐体のOS別復旧・安全な取り外し（2026-12-28）

### QTS 6.1とQuTS hero 6.0の復旧表示差（公式マニュアルで再確認）
- QTS 6.1: 拡張ユニットが予期せず切断されると、筐体上の全ストレージプールが `Error`、RAIDグループが `Not Active`。再接続後はQTSが復旧を案内。手動は Storage & Snapshots > Storage > Disks/VJBOD > Recover。
  URL: https://docs.qnap.com/operating-system/qts/6.1.x/en-us/expansion-unit-recovery-1A08D640.html
- QuTS hero 6.0: 同様に全プールが `Error`、RAIDグループは `Failed`。再接続後はQuTS heroが復旧を案内。手動は Storage Manager > Disks > Recover。
  URL: https://docs.qnap.com/operating-system/quts-hero/6.0.x/en-us/expansion-unit-recovery-B5046343.html
- `Reinitialize Enclosure IDs`: 物理接続順にエンクロージャーIDを振り直す操作。
- `Attach and Recover Storage Pool`: NAS本体と接続済み拡張筐体の空きディスクを走査し、既存のボリューム/LUN/ストレージプールを検出する操作。
- 表示状態とメニューはOS系統/バージョンに依存。QTSの `Not Active` とQuTS heroの `Failed` を同一の固定コードとして統合しない。

### 複数拡張筐体構成のリスク（対象シリーズを限定）
- QNAP公式FAQ（最終更新 2025-10-01）:
  https://www.qnap.com/ja-jp/how-to/faq/article/how-do-i-use-multiple-qnap-expansion-enclosures-with-my-nas
- 対象はQTS/QuTS heroとSAS/PCIe拡張筐体 TL-RXXXXSep-RP / TL-RXXXXPES-RP。USB/SATA拡張筐体には適用しない。
- 複数筐体のドライブを単一RAIDグループに混在させることは非対応。各RAIDグループは一つの筐体内に閉じる。
- 別筐体のRAIDグループを既存ストレージプールに追加して、プールを複数筐体にまたがらせる構成は可能だが、1筐体の切断でプール全体と全ボリュームが利用不能になる可能性がある。再構築の遅延/信頼性低下、接続帯域の性能制約もある。
- QNAP推奨は各拡張筐体を独立ストレージプールとして管理。
- デュアルパスはSAS拡張筐体のうちTL-RXXXXSep-RPシリーズ限定。ケーブルまたはポート片系故障時に別経路で接続を維持する。全機種に一般化しない。

### Safely Detachの区別
- QTS 6.1 NAS Storage modeの外部RAID筐体移行:
  https://docs.qnap.com/operating-system/qts/6.1.x/en-us/migrating-an-external-raid-enclosure-in-nas-storage-mode-07A449FC.html
- QTSでは Disks/VJBOD > NAS and Enclosure > Action > Safely Detach を実行し、完了するまで筐体を切断/電源OFFしない。その後、対象筐体を移動し、接続先NASでRecover > Attach Storage Poolを実行。
- QuTS heroの外部RAID管理では、NAS Storage modeの `Safely Detach` とExternal Storage modeの `Eject Enclosure` は別操作。
  URL: https://docs.qnap.com/operating-system/quts-hero/6.0.x/en-us/quts-hero-external-raid-management-3633C762.html
- JBOD/RAID筐体にストレージプール/RAIDグループが存在する場合、Safe Detachなしのホット切断はデータ損失/破損につながる。操作名称はモード/OS版を確認し、単に「ケーブルを抜く」と案内しない。

### 初期接続不認識の手順に関する注意
- QNAP FAQ「What should I do if a NAS or computer does not detect a connected RAID or JBOD expansion enclosure?」:
  https://www.qnap.com/en-us/how-to/faq/article/what-should-i-do-if-a-nas-or-computer-does-not-detect-a-connected-raid-or-jbod-expansion-enclosure
- 電源/データケーブル、電源、ステータスLED、ケーブル不良の確認は「接続しても認識しない」初期診断用。稼働中のデータ格納筐体で、ストレージ状態確認なしに電源/ケーブルを抜く手順として転用しない。

### 既存データ照合
- 前回GitHubから取得した正式NASデータ560件に対し、QNAP、Expansion enclosure、expansion unit、JBOD、Dual path、Not Active、Enclosure disconnected の各文字列一致は0件。
- 既存データはBUFFALO/I-O DATAのみで、QNAPのOS別復旧状態や拡張筐体構成の注意を補完する候補として価値がある。
- ただし文字列一致0は意味的な重複なしの完全証明ではない。候補化前に個別の説明文・対象型番・OS版を比較する。
- 正式NASデータ560件・下書き56件は変更なし。調査台帳のみ追記。

### 次の調査開始点
- Synologyの互換性リスト、ドライブファームウェア、モデル別対応条件と交換前チェックを調べる。
- QNAPはTR USB/SATAとTL SAS/PCIeの機種別LED・ブザー・ケーブル仕様の違いを調査する。


## 追加調査：Synologyドライブ互換性・交換条件・DB/ファームウェア（2026-12-28）

### 1. 互換性はNASモデル・ドライブ型番・ファームウェアの組み合わせで確認
- 公式互換性リスト: https://www.synology.com/en-global/compatibility?category=hdds
- リストはSynology製品モデルを選択して検索する。メーカー、ドライブクラス、型番、ファームウェア、容量、機能/注記を確認する。
- 互換性リスト掲載品でも、ファームウェア/ハードウェア変更で互換性・安定性が変わり得る。非掲載品ではサポートが限定され、ドライブ本体/ファームウェア起因の問題はサポート対象外となる場合がある。
- 4Knドライブは別管理が必要。FS/HD/SA/UC/XS+/XSシリーズではエンタープライズクラスのドライブ利用を推奨/要求する注記がある。モデル固有のリストと注記を優先。
- 公式互換性リストの掲載だけを恒久的な保証とみなさない。現行モデル・DSM版・最新リストを照合する。

### 2. DSM 7.3以降、2025年発売モデルのポリシー差
- 公式FAQ（最終更新 2026-05-27）: https://kb.synology.com/en-global/DSM/tutorial/Drive_compatibility_policies
- 2025年以降モデル向けポリシーであり、旧モデル全体に一律適用しない。
- FS/HD/SA/UC/XS+/XS/DP/DVA/NVRシリーズでは、HDD非掲載品は既存Synologyからの移行用途に限り扱いが認められるケースがあるが、新規ストレージプール作成/キャッシュ用途は不可。非互換リスト品は新規作成・キャッシュ・移行が不可。
- 2025 DiskStation PlusシリーズはDSM 7.3で第三者製HDDおよび2.5インチSATA SSDの柔軟性を拡大し、非掲載ドライブでも新規プール作成等を許容する範囲がある。互換性リスト掲載品を推奨する。
- RS Plus等は別表・別条件。ドライブ種類とシリーズごとにポリシーが違うので「Synologyは非純正HDDを一律拒否」と説明しない。

### 3. Incompatible / Unverified / Unrecognizedの違いと初期対応
- 公式FAQ（最終更新 2026-09-30）: https://kb.synology.com/en-global/DSM/tutorial/Replace_incompatible_unverified_drives_v7
- Incompatible: Synologyのストレージシステムに非互換と試験確認されたドライブ。
- Unverified: 互換性が検証されていないドライブ。
- Unrecognized: システムがドライブを認識/使用できない状態。単なる互換性警告と同義にしない。
- 非掲載ドライブでこれらの状態が表示される場合、安定性・データ損失リスク、サポート範囲の制限があり得る。
- 最初にDrive Databaseを更新し、互換性リスト掲載品が認識されない場合もデータベース更新を確認する。次に対象ドライブとAllocation Roleを特定し、該当ストレージをバックアップしてから交換を検討する。
- Drive Databaseは互換性リスト、Synologyドライブのファームウェア情報、温度/S.M.A.R.T.属性等を含む。自動定期更新のほか、Storage ManagerからUpdate Now、またはDownload CenterのOffline Update PackでManual Updateが可能。
- 公式ヘルプ: https://kb.synology.com/en-us/DSM/help/DSM/StorageManager/disk?version=6
- DB更新はディスク性能を変える操作ではない。非掲載品の物理故障を直す操作でもない。

### 4. ドライブ交換・Repairの条件
- Replace Drive公式ヘルプ: https://kb.synology.com/en-global/DSM/help/DSM/StorageManager/storage_pool_expand_replace_disk
- Replace Drive機能は、未使用ドライブがあり、SHR/SHR-2/RAID 1/5/6/10/RAID F1等の対応プールで、少なくとも2台構成など条件を満たす場合に限られる。全モデル対応ではない。
- 交換対象と同じ種類が必要（SATA→SATA、SAS→SAS、HDD→HDD、SSD→SSD、4Kn→4Kn等）。同時に複数台交換せず、一台ずつ。
- 容量条件はRAID/SHR構成で異なる。Repairでは通常、RAID 1/5/6/10/RAID F1はプール内最小ドライブ以上、SHR-1は構成に応じた条件。単純に「元と同容量以上」だけで説明しない。
- Repair公式: https://kb.synology.com/index.php/en-us/DSM/help/DSM/StorageManager/storage_pool_repair
- 非ホットスワップ対応モデルは、ドライブの抜き差し前にNASの電源を切る。交換用ドライブ上の既存データは消去される。データ保護のないBasic/JBOD/RAID0/単一ドライブSHRを冗長RAIDと同じ手順で扱わない。
- M.2 NVMe SSDの追加/取り外しはNASを完全にシャットダウンするよう公式注記あり。モデルの製品マニュアルも確認。

### 5. 大容量化の誤解防止
- 公式FAQ: https://kb.synology.com/en-ca/DSM/tutorial/Why_doesnt_available_capacity_increase_replace_drives
- 同容量構成のSHRでは容量拡張に少なくとも2台の交換が必要となるケースがある。RAID 5等は全ドライブ交換が必要な場合がある。
- 異容量構成では最小容量ドライブから交換するなど、RAID方式別の順序条件がある。交換後すぐ容量が増えないのは故障とは限らない。

### 既存NASデータ照合
- GitHub正式データ件数: 560。
- キーワード文字列一致件数: {"Synology":0,"Incompatible":0,"Unverified":0,"Unrecognized":0,"Drive Database":0,"SHR-2":0,"RAID F1":0}。
- 既存560件のメーカー内訳はBUFFALO 61 / I-O DATA 499（既存ベースライン）。Synology関連の型番別互換性・DB状態・Replace Drive条件を扱うデータは、単純な文字列一致では見つからない。
- 文字列一致0は意味的な重複がないことの証明ではない。候補化時には既存の一般的なHDD交換・RAID修復記録と照合する。
- 正式データ560件・下書き56件は変更していない。調査台帳のみ更新。

### 次の調査開始点
- Synologyの拡張ユニット/拡張ポートの切断・接続異常と、DSMログ上の表示・復旧手順を調べる。
- QNAPのTR（USB/SATA）とTL（SAS/PCIe）シリーズの仕様差は、型番別公式マニュアルを用いて補足する。


## 追加調査：Synology拡張ユニット切断・接続異常・DSM診断（2026-12-28）

### 1. DSMのExpansion Topologyで接続状態を確認
- DSM公式ヘルプ: https://kb.synology.com/index.php/en-us/DSM/help/DSM/StorageManager/expansion_topology?version=7
- Expansion Topology画面はホストNASと接続拡張ユニットの図、接続状態、接続異常メッセージを表示する。画面はマルチパス接続モード対応機種のみ。
- 接続異常が表示された場合、画面上の指示と機種別製品マニュアルに従う。
- 拡張ケーブル接続を変更する前に、必ずシステムをシャットダウンする。
- 接続モードを変更する場合も、画面のShutdown指示後に電源を切り、製品マニュアルどおりにケーブルを変更してから起動する。HAクラスタでは両方のサーバーが同時に停止し、両側の配線を同一にする必要がある。
- Multipath modeは対応機種で接続冗長性と転送速度を向上させる推奨モード。すべての拡張ユニット/NASに存在する機能ではない。

### 2. 拡張ユニットが認識されない場合の公式確認順
- RS826+公式マニュアル: https://kb.synology.com/en-us/HIGs/RS826p_HIG/5
- RS6426xs+公式マニュアル: https://kb.synology.com/en-global/HIGs/RS6426xsp_HIG/5
- NAS本体と拡張ユニットの互換性、拡張ポートの腐食/異物/破損、拡張ケーブルの接続位置と確実な装着、拡張ユニット電源の供給を確認する。
- 既知正常と確認済みのケーブルで交換テストし、改善しなければSynologyサポートへ。
- 物理的なケーブル/ポート点検は、対象機種の電源停止・安全手順に従う。一般的な稼働中抜き差しとして案内しない。

### 3. ドライブI/O異常と拡張ユニット経路の切り分け
- Synology公式FAQ（最終更新 2026-09-30）: https://kb.synology.com/en-global/DSM/tutorial/How_do_I_know_whether_the_problem_is_with_my_Synology_NAS_or_drive_when_drive_errors_occur
- 症状: Drive slot disabled / Cannot be detected by controller、I/O error、drive plugged in/outの頻発、I/O command timeout、再接続/アクセスエラー。
- 原因候補はドライブ本体またはドライブスロット/接続経路。拡張ユニット内のドライブなら、NASとの互換性と拡張ケーブルの接続状態も確認する。
- 同一スロットに別の正常ドライブを入れても異常が再現するならスロット/筐体側の疑い。異常がドライブに追従するならドライブ側の疑い。ただしRAID再構築中・プール劣化中に安易な入替テストをしない。HA/1ベイモデルなどで公式手順が異なるため、モデル別手順を優先。
- 1ベイ機の切り分け手順はバックアップ後の電源停止・OS再インストール・プール再作成を含むため、通常の多ベイNASへ転用しない。

### 4. 電源系と外部機器の切り分け
- Synology公式FAQ（2025-12-09）: https://kb.synology.com/en-ca/DSM/tutorial/Why_am_I_unable_to_install_my_Synology_NAS_and_why_is_my_power_LED_is_flashing_constantly
- 起動不能/Power LED点滅の切り分けで、外部機器（拡張ユニット含む）を取り外し、NAS本体・ドライブ・外部機器を個別に調べる手順を示す。
- 複数ドライブ装着時のみ起動不能なら電源アダプタ/PSUの供給電流不足も候補。電源LEDの状態を確認し、正常な電源供給を確認する。
- これはNAS起動不能時の診断であり、稼働中プールの拡張ユニットを突然切り離す指示ではない。

### 5. DX517固有の接続上の注意（機種限定）
- 日本語公式ハードウェア設置ガイド: https://global.download.synology.com/download/Document/Hardware/HIG/ExpansionUnit/17-year/DX517/jpn/Syno_HIG_DX517_jpn.pdf
- DX517はDiskStationの電源オン/オフに連動する。ホストの電源が入っている間に拡張ケーブルを外すとデータ損失の可能性がある。
- ボリューム作成済みの場合、DX517の前面電源ボタンは誤操作防止のため電源OFF機能が働かない場合がある。
- ALERT LEDのファン故障表示はDX517固有の記載であり、他モデルのLED意味に流用しない。
- Synology純正拡張ケーブルを推奨し、他社ケーブルは推奨しない旨のSHAガイド記載あり。

### 6. Safe Ejectの適用範囲に注意
- DSM Enterprise公式ヘルプ: https://kb.synology.com/index.php/en-global/PAS/help/PAS/StorageManager/storage_pool_safe_eject?version=1_0
- Safe Ejectは健全状態の拡張ユニット上のストレージをアンマウントする機能で、単一ボリュームではなくストレージ全体の全ボリュームが対象。パッケージ/SSD cacheなどの条件もある。
- DSM Enterprise/PAS向け機能であり、一般のDiskStation全モデルにある標準機能として案内しない。主機側のドライブを取り外す場合はシャットダウンが必要。
- 取り外し後はDSM Storage Managerから消え、一時的にアクセス不能になる。再利用時は元の全ドライブを装着し、ストレージを再構成する。

### 既存NASデータ照合
- 正式NASデータ件数: 560。
- 文字列一致: {"Synology":0,"Expansion Topology":0,"DX517":0,"expansion unit":0,"eSATA":0,"multipath":0,"I/O errors":0}。
- Synologyの拡張Topology、DX517、マルチパス、拡張ケーブル切断/認識不良の固有手順は既存正式データで文字列一致なし。
- 文字列一致なしは意味的な重複なしの証明ではない。候補化時は既存のRAID/ドライブ障害説明と重複確認が必要。
- 正式データ560件・下書き56件は変更なし。調査台帳のみ追記。

### 次の調査開始点
- QNAPのTR USB/SATAとTL SAS/PCIeシリーズの機種別仕様、LED/ビープ、ケーブル/電源診断の違いを公式資料で調べる。
- Synologyは、拡張ユニット上の複数ドライブ同時I/Oエラー時に、DSM通知/ログ/Expansion Topologyをどう相関させるか、モデル別に追加調査する。


## 追加調査：QNAP TR USB外部RAID / TL SATA JBOD・PCIe JBODの違い（2026-12-28）

### 1. TR-002 / TR-004：USB接続の外部RAID筐体
- 日本語公式ユーザーガイド: https://download.qnap.com/TechnicalDocument/Storage/Expansion%20Unit/TR%20Series/tr-00x-ug-ja-jp.pdf
- TR-002はUSB 3.1 Gen 2 Type-C、TR-004はUSB 3.0 Type-C。外観が似ていてもケーブル/速度仕様を同一扱いしない。
- 前面LEDはSTATUS、USB、各ドライブ。EjectボタンとUSBワンタッチコピー機能を備える。
- EjectボタンはQTS 4.3.6以降のQNAP NASまたはQNAP External RAID Managerを使用するWindows PCから外部RAID筐体/パーティションを切断する機能。macOSではボリュームのアンマウントにとどまり、筐体自体は切断されない。
- STATUS LED（TR-002/TR-004ガイド記載）: 緑=準備完了、緑点滅=スタンバイ、緑/赤交互点滅=RAID再構築中、赤=ドライブ無効/ファン故障/RAID degraded等、2秒ごとの赤点滅=スタンバイ中だが異常、消灯=電源OFF。条件はドライブ正常装着かつ筐体接続中。LEDだけで故障部品を断定しない。
- USB LED/各ドライブLEDも独立して確認する。USB LEDの状態とドライブLEDを同時に記録し、ホスト側認識と個別ドライブ状態を分ける。
- TR-002/004は筐体自身が外部RAID機能を持つ。TL SATA JBODのようにQXP PCIeカードでホストへ接続する製品と混同しない。

### 2. TL-D400S / TL-D800S / TL-D1600S：SATA JBOD＋QXP PCIeカード
- TL-D800S公式: https://www.qnap.com/en/product/tl-d800s
- QXPカード公式: https://www.qnap.com/en/product/qxp-1600es
- SFF-8088/SFF-8644ケーブルでQXP PCIeカードと接続。TL-D800S製品説明ではケーブル1本あたり4 SATA 6Gb/sチャネル、最大24Gb/sと説明。
- TL-D800Sの互換性注記: TL SATA JBODは1台のNASにのみ接続。TL SATA JBODとQXP SATA拡張カードの接続では、指定ケーブル長上限1m。旧NASモデルではBIOS最小要件に達しないと起動問題の可能性がある。
- TL-D1600S公式: https://www.qnap.com/tr-tr/product/tl-d1600s
- TL-D1600SはQXPカードとSFF-8088/SFF-8644接続。製品ページにはNAS上で個別ストレージプール/ボリュームとして使い、ホストNASのプールと結合できない旨の制約がある。TL-Dシリーズ全モデルへ無条件に一般化せず、個別製品ページを確認する。

### 3. TL-R1200PES-RP / R1600PES-RP / R2400PES-RP：PCIe JBOD
- 日本語公式ユーザーガイド: https://eu1.qnap.com/TechnicalDocument/Storage/Expansion%20Unit/TL%20Series/tl-rxx00pes-rp-ug-ja-jp.pdf
- 製品公式: https://www.qnap.com/ja-jp/product/tl-r1600pes-rp
- 各モデルは12/16/24ベイのラック型SATA JBOD。2 x SFF-8644 1x2ポート。QXP-3X8PES / QXP-3X4PESカードとモデル指定の専用CAB-PCIE10M-8644-8X / -4Xケーブルを使う。
- TL-R1600PES-RPのホストNASはQuTS hero h5.1.2 / QTS 5.1.2以降と、NASモデルごとの指定BIOSが必要。接続カード/ケーブルも対応表で照合する。
- 電源状態はホストNASと連動。R1600PES-RPは550W電源2基、前面にPower/Status/Link/Fan errorとHDD LED、背面にSAS connector/Enclosure ID表示、システム警告ブザーを備える。
- TL-Rx00PES-RPガイドはQNAP NAS上でのJBODホットプラグをサポートと記載。ただし対応NAS/OSと接続手順が条件。ホットプラグ対応を理由に、ケーブル・電源・接続カードの変更を無条件で実施しない。
- TL-R1600PES-RPのPCIe拡張カードに接続する特定ケーブルは専用品であり、TL-D SATA JBODの一般的なSFF-8088ケーブルと互換と決めつけない。

### 4. LED/ビープと故障箇所の切り分け
- TR系: STATUS/USB/個別ドライブLEDの組み合わせで、RAID筐体の状態、USB接続、各ドライブを分けて記録。
- TL-Rx00PES-RP系: Power/Status/Link/Fan error、個別HDD LED、背面コネクタリンク/アクセスLED、Enclosure ID、ブザーを確認。複数ベイ同時異常なら個々のHDDだけでなく共通リンク/電源/ファン/筐体側も調べる。
- 同じ「TL」でもTL-D SATA JBODとTL-R PCIe JBODでLED/ポート構成が異なる。今回確認した情報は特定モデルの仕様であり、他シリーズのLED色やビープパターンへ流用しない。
- 物理配線の差し替え/電源操作は、該当モデルのマニュアルとQTS/QuTS heroの安全な切断手順に従う。RAID/ストレージプールが稼働中に推測で抜き差ししない。

### 既存NASデータ照合
- 正式NASデータ件数: 560。
- 文字列一致: {"TR-002":0,"TR-004":0,"TL-D800S":0,"TL-R1600PES-RP":0,"SFF-8644":0,"SFF-8088":0,"QXP-3X8PES":0,"USB Type-C":0}。
- TR/TLの型番別接続方式、STATUS/USB/Link LED、QXPカード、SFFケーブル、ホストBIOS条件は既存正式データで文字列一致なし。
- 文字列一致なしは意味的な重複なしの証明ではない。既存の一般的なRAID/ドライブ異常レコードと、適用モデル・接続方式を比較してから候補化する。
- 正式データ560件・下書き56件は変更なし。調査台帳のみ追記。

### 次の調査開始点
- QNAPのTR-004/TR-002で、STATUS/USB/各HDD LEDの状態表を公式PDFの表に沿って詳細化し、赤点灯・赤点滅の違いを確認。
- TL-Rx00PES-RPでLink/Fan error/Enclosure ID/ブザーの意味と、電源ユニット片系異常時の表示を機種別マニュアルから調べる。
- 同時にSynology/QNAPで、複数ドライブの同時切断と電源/共通接続経路の切り分け条件を比較する。


## 追加調査：QNAP TR-002/TR-004・TL-Rx00PES-RPのLED/ビープ診断表（2026-12-28）

### A. TR-002 / TR-004（日本語公式ユーザーガイド v4、2022-10-02）
公式PDF: https://download.qnap.com/TechnicalDocument/Storage/Expansion%20Unit/TR%20Series/tr-00x-ug-04-ja-jp.pdf

**システムSTATUS LED**
- 0.5秒ごとに緑/赤交互点滅：RAID再構築中。
- 赤点灯：ドライブ無効、システムファン故障、またはRAID 1/5でメンバードライブ1台故障による低下モード。
- 2秒ごとに赤点滅：スタンバイ中だがシステム状態異常。
- 緑点灯：RAID筐体準備完了。
- 1.5秒ごとに緑点滅：スタンバイ。
- 消灯：電源OFF。

**ドライブLED**
- 緑点滅：アクセス/コピー中、または外部アプリケーションがRAID筐体を監視中。
- 緑点灯：ドライブにアクセス可能。
- 消灯：スタンバイ、またはドライブ未検出。

**USB LED**
- 青点灯：ホストに接続。
- 消灯：ホスト未接続、またはスタンバイ。

**ビープ**
- 短音0.5秒・1回：起動、準備完了、RAID設定変更。
- 長音2秒・3回（5分ごと）：ファン故障、システム/ドライブ過熱、RAID低下、RAID失敗。
- 長音2秒・3回（繰り返しなし）：RAID再構築の開始/終了。

**重要な診断上の制約**
- このLED表は、ドライブが正しく装着され、筐体が接続されている場合にのみ有効とガイドに明記。
- STATUS赤は複数の原因を含むため、LEDだけでドライブ故障と決めつけない。USB LEDと各ドライブLED、ホスト側の認識、QTSログを合わせて見る。
- USBケーブルが切断されるとTR筐体はスタンバイに入る場合がある。USB LED消灯だけでは電源故障と判定しない。
- EjectボタンはQTS 4.3.6以降のQNAP NAS、またはWindowsのQNAP External RAID Managerで筐体/パーティションを切断する。macOSではボリュームをアンマウントするが筐体はホストから切断されない。

### B. TL-R1200PES-RP / TL-R1600PES-RP / TL-R2400PES-RP（日本語公式ガイド v1、2025-02-25）
公式PDF: https://eu1.qnap.com/TechnicalDocument/Storage/Expansion%20Unit/TL%20Series/tl-rxx00pes-rp-ug-ja-jp.pdf

**システムSTATUS LED**
- 赤：ファン故障、システム温度65°C超過、または1基以上のPSU異常。
- 緑：オンライン。
- オレンジ：スタンバイへ移行中。
- 消灯：全ドライブがスタンバイ、または電源OFF。

**ドライブLED**
- 緑：電源ONかつドライブアクセス可能。
- 緑点滅：データアクセス中。
- 赤：ドライブ読み取り/書き込みエラー。
- 4Hz琥珀点滅：OSによるドライブ位置特定中。
- 全ドライブLEDが1Hzで緑/赤点滅：OSによる筐体位置特定中。
- 消灯：ドライブ未検出。

**接続LED**
- Link LED緑：接続ポートが完全接続。消灯：ケーブル未接続。
- Connector Link LED緑：デバイス完全接続。オレンジ：不完全接続。消灯：未接続/ケーブルなし。
- Connector Access LED緑：データアクセス中。消灯：アクセスなし、またはドライブ未検出。
- Fan Error LED赤：システムファン故障。消灯：正常。

**ビープ**
- 短音0.5秒・1回：JBODトレイリンクの接続/切断、ホスト-NAS間接続、JBODカスケード接続。
- 長音2秒・3回（5分ごと）：ファン故障、温度しきい値超過。デフォルト65°C、JBOD Managerで55～69°C設定可能。
- 長音1Hz：筐体の位置特定/位置解除。

**電源**
- TL-R1200PES-RPは2 x 300W、TL-R1600PES-RP/TL-R2400PES-RPは2 x 550W PSU。STATUS赤はPSU異常も含むため、ファン/温度だけに原因を限定しない。
- 指定モデルではPSUファンが電源OFF後も回り続ける/PSU LED緑のままになることが仕様上正常な場合がある（PSU U1A-D10550-DRB-H suffix -32、2024-10-15公式FAQ）。電源OFF後のファン回転だけでPSU故障と判定しない。
  URL: https://www.qnap.com/ja-jp/how-to/faq/article/my-psu-fan-continues-to-spin-even-after-the-unit-is-powered-down

### C. 同時異常の判定に使う組み合わせ
- 複数ベイのドライブLEDが同時に赤/消灯し、同時にTLのConnector Linkがオレンジ/消灯、またはSTATUS赤の場合は、個別ディスクのみでなく共通の接続経路・筐体・電源/ファン/温度を優先して調査する。
- TRでUSB LEDが消灯し、複数ドライブが同時に見えなくなった場合は、USB経路/ホスト接続とスタンバイ状態を先に確認する。ただしUSB LED消灯はスタンバイでも起こる。
- これはLED組み合わせに基づく診断の優先順位で、原因確定ではない。時刻をそろえてホスト側ログ・QTS Storage & Snapshots・JBOD Manager・各ドライブS.M.A.R.T.と照合する。
- TL-Rx00PES-RPのガイドではJBOD接続/切断時に短いビープ1回が鳴るため、ビープ履歴は接続の再発生を捉える補助情報になる。ただし同じ短音は正常な接続時にも鳴る。

### D. 安全性・誤案内防止
- TL-Rx00PES-RPは指定QXP-3X4PES/3X8PES HBA、対応するCAB-PCIE10M-8644-4X/-8X、QTS 5.1.2またはQuTS hero h5.1.2以降、対応NAS/BIOSが必要。サードパーティHBAは互換性がない場合がある。
- TLガイドは対応環境でJBODホットプラグ接続を案内する一方、取り外し時はNASのストレージUIから対象筐体を選択して取り外し処理を行い、最後段のJBODから順番に接続/電源ケーブルを外すよう指示する。全TL機種共通としない。
- TRガイドの「全ドライブを抜いて認識させる」手順は、認識しないRAID筐体のトラブルシューティング項目である。既存データを保持したままの稼働中RAIDへ無条件に転用しない。RAID構成・バックアップ・対象機種を確認せず実施を勧めない。

### 既存NASデータ照合
- 正式NASデータ件数: 560。
- 文字列一致: {"TR-002":0,"TR-004":0,"TL-R1600PES-RP":0,"JBOD drive tray link":0,"Fan error":0,"USB LED":0,"QXP-3X8PES":0}。
- TR STATUS/USB/HDD LEDの状態表、TL Connector Link/Fan Error/PSU状態、型番別ビープパターンは既存正式データで文字列一致なし。
- 文字列一致なしは意味的重複なしの証明ではない。既存のRAID劣化・ドライブエラー情報との説明重複を候補化時に確認する。
- 正式データ560件・下書き56件は変更なし。調査台帳のみ追記。

### 次の調査開始点
- QNAP複数筐体/カスケード接続の切断時のLEDと再接続手順を型番別に追加確認。
- Synology拡張ユニットとQNAP TL系で、複数ドライブ同時異常が起きた際の「共通経路の異常」と「同時に複数ドライブ故障」の見分け方をメーカー公式情報で比較。


## 追加調査：QNAP複数JBOD・カスケード接続の切断と復旧（2026-12-28）

### 1. 複数拡張筐体の適用範囲
- QNAP公式FAQ（最終更新2025-10-01）:
  https://www.qnap.com/ja-jp/how-to/faq/article/how-do-i-use-multiple-qnap-expansion-enclosures-with-my-nas
- 複数筐体管理の説明はSAS/PCIe拡張筐体 TL-RXXXXSep-RP / TL-RXXXXPES-RPシリーズ向け。USB/SATA拡張筐体には適用しない。
- 複数筐体のドライブを単一RAIDグループにまとめることは非対応。ストレージプールを筐体間にまたがせる構成は可能な場合があるが、一筐体の切断でプールと全ボリュームが利用不能となる単一障害点を生む。
- QNAP推奨は各筐体を独立ストレージプールとして管理すること。
- デュアルパスはTL-RXXXXSep-RPシリーズ限定。NAS-JBOD間を2経路に配線し、ケーブル/ポート片系障害時に他方の経路でオンラインを維持する。TL-RXXXXPES-RPやUSB/SATAモデルへ一般化しない。

### 2. 切断を検知したときの復旧UI
- QTS 4.2公式Disks/VJBODヘルプ:
  https://docs.qnap.com/operating-system/qts/4.2.x/cat2/en-us/disks.htm
- 物理拡張筐体が予期せず切断（予定外停止、SASケーブル抜去など）されると、Chassis Viewにbroken chainアイコンが表示され、対象ストレージプールは `Error`、RAIDグループは `Not active` となる。
- Recover > Recover Enclosureは、誤って切断された筐体上のボリュームを復旧する機能。Recoverは、切断筐体にボリュームが存在する場合にのみ表示される。
- Reinitialize enclosure IDは筐体IDの番号順再配置であり、ストレージプール復旧操作ではない。
- Scan All Free DrivesはNAS本体/接続済み筐体のFree状態ディスクを走査し、既存ボリューム/プールを検出する機能。Recover Enclosureとは目的が異なる。
- OS世代によってメニュー名称/配置が変わるため、古いQTS 4.2 UIを現行OSの画面として案内しない。現行QTS/QuTS heroのバージョン別手順を優先する。

### 3. JBOD Managerによる確認
- QNAP JBOD Enclosure Software User Guide:
  https://eu1.qnap.com/TechnicalDocument/Storage/Expansion%20Unit/TL%20Series/JBOD%20Enclosure%20Software-UG-01-en.pdf
- JBOD ManagerのSATA JBOD Mapping Tableは、どのQXPカードにどのSATA JBODが接続されているかを示し、各JBODポートが4台のJBODドライブをホストへ接続する対応を表示する。
- Enclosure Infoでは筐体のモデル、シリアル、バス種別、温度、PSU/ファン状態を確認できる。
- Action > Scanは既存RAIDグループ、プール、ボリューム、iSCSI LUNを走査。Action > Safely Detachは全処理を停止してホストNASから筐体を安全にアンマウントする。Action > LocateはLED点滅/ビープで筐体位置を確認する。
- USB TL-R1200C-RPは別製品。USB 3.2 Gen1以上対応ホストが必要で、筐体内プール/ボリュームをNAS内プールへ結合できない。TL-RXXXXSep-RPのSASデュアルパス手順を転用しない。
  URL: https://www.qnap.com/en/product/tl-r1200c-rp

### 4. Link LED/ビープによるカスケード切断の補助診断
- TL-D800C公式ガイド:
  https://download.qnap.com/TechnicalDocument/Storage/Expansion%20Unit/TL%20Series/tl-d800c-ug-04-en-us.pdf
- System Status赤: ファン故障または温度65°C超過。Link緑: ホスト接続。Link消灯: ホスト未接続。Fan赤: ファン故障。Drive赤: ドライブ読み書きエラー。
- 短いビープ1回はJBODリンクが上がった/下がった両方で発生するため、音だけで切断か再接続かを判断できない。時刻とLink LED/ホストログを照合する。
- TL-R1220Sep-RP/R1620Sep-RP公式ガイド:
  https://eu1.qnap.com/Storage/TechnicalDocument/Storage/Expansion%20Unit/TL%20Series/tl-r1220sep-r1620sep-rp-ug-01-en-us.pdf
- Drive LED赤は読み書きエラー、SAS connector link橙は不完全接続、消灯は未接続/ケーブルなし、Fan Error赤はファン故障。短音1回はトレイリンクの接続/切断の両方で発生する。
- LED/音は機種固有。TL-D800CのLink LEDやTL-R1220SepのSAS connector LEDを他機種に一般化しない。

### 5. 安全な取り外しと復旧の区別
- QNAP JBOD Software GuideのSafely Detachは、処理を停止し、ホストNASから安全にアンマウントする操作。
- 複数筐体/カスケードのケーブル変更は、対象シリーズのマニュアルとStorage UIのSafe Detach/取り外し手順を優先。短いビープやLED消灯を見て物理的に抜いてよいと判断しない。
- 予期しない切断後は、全筐体/ケーブルの接続順、Link状態、Enclosure ID、プール/RAID状態を記録してからOSのRecover操作を検討。Reinitialize Enclosure IDsをデータ復旧目的で不用意に実行しない。

### 既存NASデータ照合
- 正式NASデータ件数: 560。
- 文字列一致: {"Recover Enclosure":0,"broken chain":0,"TL-RXXXXSep-RP":0,"Reinitialize enclosure ID":0,"JBOD Manager":0,"Safely Detach":0,"TL-R1200C-RP":0}。
- カスケード切断後のbroken chain / Recover Enclosure / Enclosure ID / JBOD Manager mapping / Safely Detachの固有手順は既存正式データで文字列一致なし。
- 文字列一致なしは意味的重複なしの証明ではない。既存のRAID劣化・プールErrorの説明と比較してから候補化する。
- 正式データ560件・下書き56件は変更なし。調査台帳のみ追記。

### 次の調査開始点
- Synology/QNAPの複数ドライブ同時切断を、ログ時刻・共通接続経路・電源・個別ドライブSMARTで比較する。
- QNAPのEnclosure ID再初期化が必要なケース（HA構成/接続順差）と、データ復旧操作ではないことを別記録として整理する。


## QNAP複数拡張筐体・カスケード接続と切断後の復旧（2026-12-28）

### カスケード構成・障害影響
- QNAP公式FAQは、複数拡張筐体を使う場合、各筐体に独立したストレージプールを作ることを推奨。筐体をまたぐプールでは、1台の筐体切断でプール全体・全ボリュームが利用不能になる単一障害点が生じ得る。RAIDグループは単一筐体内に収めることを推奨。
- デュアルパスはSAS拡張筐体のうちTL-RXXXXSep-RPシリーズ等、対応機種に限定。片方のケーブルまたはポートが故障しても別経路で接続を維持できる設計。全TLシリーズに一般化しない。
- TL-R1200PES-RP / R1600PES-RP / R2400PES-RPのガイドでは、QXP-3X4PESとCAB-PCIE10M-8644-4X、またはQXP-3X8PESとCAB-PCIE10M-8644-8X等、PCIeスロット・HBA・ケーブルの組合せ条件が指定されている。付属8Xケーブルを3X4PESに使用できない等の制約あり。対応NAS、QTS/QuTS hero最低バージョン、BIOS条件も型番別に確認する。
- 旧TL-DX00S系ガイドでは最大2台、QXP HBA必須、複数ホストへの同時接続不可などの制限がある。新しいシリーズの仕様と混同しない。

### 切断時の状態・復旧
- QTS 6.1: 拡張筐体内のストレージプールは Error、RAIDグループは Not Active。再接続後、QTSの案内に従って復旧。手動操作は Storage & Snapshots > Storage > Disks/VJBOD > Recover の案内を確認。
- QuTS hero 6.0: プールは Error、RAIDグループは Failed。再接続後、OSの案内に従う。QTSのNot ActiveとheroのFailedを同一表示として扱わない。
- Reinitialize Enclosure IDsは筐体IDの並び順が異常な場合のID再初期化。Attach and Recover Storage Poolは既存プール等の検出・復旧用。原因未確認のまま機械的に実行しない。
- TL-R系ガイドは、ストレージプール/RAIDグループがある筐体のホット切断を禁止。事前にSafely Detachを実行し、複数台を外す場合は末端のJBODから順に、電源と指定ケーブルを外す手順を示す。
- 非検出時の一般確認: 電源・データケーブル・LED確認。電源を切り、電源線と全データ線を外して10秒待ち、再接続する手順をQNAP FAQが案内。ただし、稼働中プールの筐体を不用意に電源断・ケーブル抜去する指示として転用しない。まず安全な切り離し可否とデータ状態を確認する。

### 既存NASデータとの関係
- 正式NASデータ560件、下書き56件は変更していない。
- 今回の概念は筐体構成・接続・復旧手順であり、単一のドライブ故障コードとして登録可能と判断しない。正式データ化する場合は機種/OS/接続方式別の記録に分け、既存のBUFFALO/I-O DATAコードとの重複判定も別途行う。

### 公式出典
- QNAP複数拡張筐体FAQ（日本語）: https://www.qnap.com/ja-jp/how-to/faq/article/how-do-i-use-multiple-qnap-expansion-enclosures-with-my-nas
- QTS 6.1 Expansion unit recovery: https://docs.qnap.com/operating-system/qts/6.1.x/en-us/expansion-unit-recovery-1A08D640.html
- QuTS hero 6.0 Expansion unit recovery: https://docs.qnap.com/operating-system/quts-hero/6.0.x/en-us/expansion-unit-recovery-B5046343.html
- TL-R PES-RP user guide: https://download.qnap.com/TechnicalDocument/Storage/Expansion%20Unit/TL%20Series/tl-rxx00pes-rp-ug-en-us.pdf
- QNAP expansion enclosure non-detection FAQ: https://www.qnap.com/en-us/how-to/faq/article/what-should-i-do-if-a-nas-or-computer-does-not-detect-a-connected-raid-or-jbod-expansion-enclosure
- Older TL-DX00S user guide: https://download.qnap.com/TechnicalDocument/Storage/Expansion%20Unit/TL%20Series/tl-dx00s-ug-04-en.pdf


## メーカー横断：Synology / QNAP 共通経路障害の診断比較（2026-12-28）

### 共通の観察パターン（原因確定ではなく調査優先度）
- 複数ドライブが同時に切断/消失: 個別HDDより先に、共通経路（拡張筐体、電源、ケーブル、バックプレーン、HBA/コントローラ）を調査。
- 同じドライブが別ベイでも異常: ドライブ側を疑う方向。
- 異なるドライブが同じベイで異常: ベイ/トレイ/バックプレーン/接続経路を疑う方向。
- 拡張筐体内の複数台が同時消失: 拡張筐体の電源・ケーブル・接続ポート・共有経路を優先確認。
- これらは診断優先順位であり、単一ログやLEDだけで故障部品を確定しない。

### 共通の初動で記録する情報
1. 発生日時（タイムゾーン付き）、NAS/拡張筐体の正確な型番、OS/ファームウェア。
2. RAID方式・プール/ボリューム状態、影響ドライブのシリアル番号・元のベイ・RAIDグループ。
3. 同時に消えたドライブ数、筐体/ベイ位置、イベントログとカーネルログの前後メッセージ。
4. SMART/温度/不良セクタ等の既存情報、ケーブル/HBA/電源の構成。
5. 再起動やケーブル変更の前に診断ログを保存（NAS UIが利用可能な場合）。

### メーカー固有の確認画面・制約
- QNAP: QuLog Center > System Event Log、Storage & Snapshots > Disks/VJBOD、Helpdesk > Diagnostic Tool > Download Logs。Disk disconnected、Disk I/O error、Disk Plugged Out、RAID degraded、Expansion enclosure disconnectedを発生時刻と照合。RAID劣化中に他メンバーも異常、または同一RAIDグループ複数台異常なら、ディスク交換・再構築・高負荷テストを停止してデータ保護とQNAP Supportを優先。
- Synology: Storage Managerのドライブ状態/ログとExpansion Topology（マルチパス対応モデルのみ）を確認。拡張ケーブル変更前に必ずシステムをシャットダウン。互換性とケーブル固定を確認し、モデルのマニュアルに従う。Synology公式のベイ切り分け手順はHA/一ベイ等の条件があり、全機種共通のホットスワップ手順に転用しない。
- QNAPのKernel Log文字列 UNC、reset failed, giving up、Command timeout、ATA bus errorは原因を単独確定しない。前後ログ、イベント時刻、ドライブ/ベイ、SMART、隔離テストと相関させる。

### 安全上の共通原則
- 複数メンバー異常/RAID劣化中に、無計画なディスク入れ替え、強制再構築、長時間SMART/Bad Block試験を行わない。
- 拡張筐体の電源・ケーブルを稼働中に抜かない。Synologyは配線変更前のシャットダウン、QNAP SAS JBODはプール/RAIDがある場合にSafely Detachが必要。
- 原因不明のままファームウェア更新を診断目的だけで実施しない。
- 重要データのバックアップ状況を先に確認し、同時切断やシステムクラッシュを伴う場合はメーカーサポートへ。

### 公式出典
- QNAP 初期ディスク切断診断（2026-10-02更新）: https://www.qnap.com/en-ca/how-to/faq/article/how-do-i-perform-initial-troubleshooting-when-a-disk-drops-from-a-nas
- QNAP 高度なディスク切断ログ分析: https://www.qnap.com/ja-jp/how-to/faq/article/how-do-i-perform-advanced-analysis-of-disk-drop-issues
- Synology ドライブ/スロットの切り分け（2026-09-30更新）: https://kb.synology.com/en-global/DSM/tutorial/How_do_I_know_whether_the_problem_is_with_my_Synology_NAS_or_drive_when_drive_errors_occur
- Synology Expansion Topology: https://kb.synology.com/index.php/en-us/DSM/help/DSM/StorageManager/expansion_topology?version=7
- Synology 拡張ユニット認識不良（RS826+マニュアル）: https://kb.synology.com/en-us/HIGs/RS826p_HIG/5
- QNAP JBOD安全な取り外し: https://download.qnap.com/TechnicalDocument/Storage/Expansion%20Unit/TL%20Series/tl-rxx00pes-rp-ug-en-us.pdf

### 既存データとの関係
- NAS正式データ560件、下書き56件は変更していない。
- 今回のメーカー横断診断は障害コードそのものではなく、切り分け手順/診断ナレッジ候補。将来登録する場合はメーカー共通の一般手順とQNAP/Synology固有手順を別項目にし、型番・OS条件を必須化する。


## ASUSTOR USB拡張ユニット（AS6004U / AS5004U）接続・電源・LED調査（2026-12-28）

### 接続方式とモデル差
- AS6004U: USB 3.2 Gen 1 Type-B（旧資料ではUSB 3.0/USB 3.1 Gen 1表記）。NAS側の指定USB 3.2 Gen 1ポートとASUSTOR付属ケーブルを使う。ケーブル固定ブラケットあり。
- AS5004U: USB 3.2 Gen 2 10Gbps Type-C。90Wアダプター。対応NASモデルとADM 4.2.4以降など、製品仕様上の条件を確認。
- AS6004Uは機種により最大接続台数が異なる。現行製品ページでは一部70シリーズは最大3台とし、接続ポート/USBデバイス数の制限も注記。古いQIGでは対応シリーズごとに1台/2台の表記があるため、購入・障害診断時はNAS本体モデルの現行互換表を優先し、旧QIG台数を全機種に一般化しない。
- AS5004Uの拡張ユニット内ドライブはNAS内部ドライブと同じRAIDアレイに組み込めない。拡張側は独立したストレージ領域として扱う。
- AS6004UはNASのスリープ/電源状態と連動してスタンバイ・再マウントする電源同期機能を持つ。復帰直後の未マウントを即時故障と断定せず、NAS状態・USB接続LED・電源LED・ADM認識状態を照合。

### AS6004U LEDの型番限定解釈
- Power青点灯: 電源ON。オレンジ点灯: スリープ。消灯: 電源OFF。
- Status緑点灯: RAIDモード。赤点灯: RAIDボリューム損傷。黄点灯: RAIDレベル低下。消灯: RAID未使用。
- USB青点灯: NASとUSB接続。消灯: USB未接続。
- Alert赤点灯: ファン異常。
- HDD緑点灯: HDD準備完了。緑点滅: アクセス中。赤点灯: HDD異常。消灯: HDD未検出。
- これらはAS6004U QIGに記載の表示であり、AS5004UやNAS本体のLED表示に流用しない。

### 同時ドライブ消失時の切り分け
- AS6004UでUSB LED消灯と複数HDD未検出が同時発生: USBケーブル、NAS側指定USBポート、ケーブル固定、筐体電源/電源同期状態を先に確認。
- USB LED点灯のまま一部HDDのみ異常: 個別ドライブ/トレイ/ベイ、RAID状態を調査。
- Alert赤点灯: ファン異常として扱い、HDD故障と混同しない。温度・冷却も確認。
- これらは調査優先順位であり、LEDだけで故障部品を確定しない。RAID劣化時は不用意な抜き差し・再構築を避ける。
- ASUSTORの公式資料で今回確認できたAS6004U接続/LEDの範囲では、QNAP SAS JBODのようなデュアルパス機能を示す根拠は確認できず、USB単一路として扱う。別型番に一般化しない。

### 公式出典
- AS6004U 日本語製品ページ: https://www.asustor.com/ja/product/AS6004U
- AS6004U 日本語仕様: https://www.asustor.com/ja/product/AS6004U_belonging?tab=3
- AS6004U 日本語クイックインストールガイド（LED/台数）: https://downloadgb.asustor.com/download/docs/QIG/AS6004U/ASUSTOR_AS6004U_QIG_JPN_3.00413.pdf
- AS5004U 日本語仕様: https://www.asustor.com/ja/product/AS5004U_belonging?tab=3
- AS5004U クイックインストールガイド: https://downloadgb.asustor.com/download/docs/QIG/AS5004U/ASUSTOR_AS5004U_QIG_ENU_4.20607.pdf
- AS6004U USBケーブル/電源同期/固定機構: https://www.asustor.com/product/AS6004U

### 既存データとの関係
- 正式NASデータ560件、下書き56件は変更していない。
- 今回の内容は拡張筐体の接続・LED・診断手順であり、ドライブ故障コードとは別種。登録する場合は型番別の手順ナレッジとして管理する。


## ASUSTOR ADMログ・ディスク異常の具体的な判定情報（2026-12-28）

### 公式に確認できたコード/状態
- Seagate IronWolf Health Management (IHM) の出力コード101: ASUSTOR NASとHDDインターフェースの接続問題。HDDの筐体/トレイへの装着状態を確認し、改善しなければASUSTORサポートへ。これは対応するSeagate IronWolf系HDDのIHMコードであり、ADM共通エラーコードではない。
- IHM 100: 高温。背面通気、室温、ファン設定を確認。
- IHM 102: 過度な物理衝撃。
- IHM 105: 過度な振動。
- IHM 106: 過度なホストリセット。HDD/トレイの装着状態と電源サイクルを確認し、改善しなければサポートへ。
- IHM 200以上: IHMがエラーを検出しSMART全体スキャンを自動開始する警告。結果に応じSeagateサポートへ。
- ADM volume status Degradedの公式列挙原因: HDD故障、ドライブ切断/ベイへの装着不良、不良セクタまたは読み書きエラー、RAID再構築の中断/失敗。
- NAS状態が再起動後にUninitializedとなる場合、システムパーティションを認識できない可能性。初期化画面で1-Click Setup/Custom Setupへ進むと既存HDDのデータを消去・フォーマットする危険があるため、既存データがある場合は続行しない。メーカーサポートへ。

### ログ/診断データ
- ADM System Information > Logからシステムイベントを確認。
- Dr. ASUSTOR > Support Tools > Export Health Record（ADM 4.1以降）。レポートにはSystem events、NAS kernel messages、Basic settingsが含まれ暗号化される。ZIPのパスワードはNASシリアル番号末尾6桁という仕様のため、公開共有しない。
- Storage Manager > DriveでSMART情報とDisk Doctorを確認できる。IronWolf対応ドライブはIHMの詳細診断結果を確認。
- 公式Online Helpに、ドライブアクセスエラー時はトレイLEDが赤点灯する旨の記載。

### 登録分類上の注意
- IHMコード101/106はドライブインターフェース・接続経路を調べる診断候補として価値がある。ただしSeagate IHM固有であり、ASUSTOR全機種・全メーカー共通コードとして扱わない。
- ADMのDegraded、Uninitialized、Abnormal、Failed等は状態名。固有の数値エラーコードと区別。
- 初期化ウィザードの表示は、データを保持したまま進めてよい根拠にならない。データ消去の可能性を明示。

### 公式出典
- ASUSTOR Drive Online Help / IHM codes 100,101,102,105,106,>=200: https://www.asustor.com/en/online/online_help?id=30
- ASUSTOR Volume Degraded原因（2025-12-08）: https://www.asustor.com/en-gb/knowledge/detail/?group_id=1503&id=
- ASUSTOR赤色LEDとSystem Log（2025-12-08）: https://www.asustor.com/en-gb/knowledge/detail/?group_id=1502&id=
- ASUSTOR再起動後Uninitialized時の注意（2025-12-19）: https://www.asustor.com/en-gb/knowledge/detail?group_id=1513&id=15
- ASUSTOR Health Record: https://support.asustor.com/knowledgebase.php?article=21
- ASUSTOR ADM 4.2.1日本語ガイド（IHMコード表）: https://downloadgb.asustor.com/download/docs/User_Guide/ADM42/ASUSTOR_NAS_USER_GUIDE_JPN_4.2.1.0519.pdf

### 既存データとの関係
- 正式NASデータ560件、下書き56件は変更していない。
- 今回はIHM固有の診断コードとADM状態・ログの調査。登録候補にする場合はメーカー=ASUSTOR、診断機能=Seagate IronWolf Health Management、適用条件=対応IronWolfモデルを明記し、既存のBUFFALO/I-O DATA RAIDコードとは重複扱いしない。


## ASUSTOR RAID劣化・再構築中断・交換条件（2026-12-28）

### 公式に示されたDegradedの原因
- HDD故障/正常動作しない
- ドライブ切断、ベイへの装着不良
- 不良セクタ、読み書きエラー
- RAID再構築の中断または失敗
- 確認場所: ADM > Storage Manager > Volume。LEDだけで原因を決めず、ボリューム状態と対象ドライブを照合。

### 交換・再構築の条件
- 対応するホットスワップベイでは、故障ドライブを交換するとADMが自動同期/再構築を開始する。ドライブ未装着・未認識中は一時的にDegradedになることがある。
- ホットスワップ非対応のHDD/M.2 SSDはNASをシャットダウンしてから交換。
- ドライブは1台ずつ交換し、同期/再構築中に別ドライブを交換しない。複数同時交換や同期中の交換はデータ損失につながると公式が警告。
- SSDキャッシュは交換前にアンマウント。
- RAID1/5/6/10は構成と残存ドライブ状態に応じて交換後の再構築が可能。RAID0、JBOD、単一ドライブは冗長性がなく、交換前にデータを退避。
- RAID5は1台、RAID6は2台の故障許容という一般条件も、残存メンバーが正常である場合に限る。RAID10は故障位置の組み合わせによる。
- 再構築中は高負荷I/Oを避ける。複数台異常、ボリュームアクセス不能、再構築が開始できない場合は、追加交換や強制操作をせずASUSTORサポートへ。

### 危険な操作と注意
- VolumeをRemove/Createするとデータが消去され、HDDがフォーマットされる。ファイルシステムエラーの修復不能やRAIDレベル変更等の特定用途として案内される機能で、通常のDegraded復旧策ではない。
- RAID再構築中の中断/失敗は再びDegradedになる要因。電源断やドライブ抜去を意図的に行わない。
- Spare Driveは対応ボリュームに事前割り当てできるが、容量はアレイ内最小ドライブ以上。これにより故障時の同期を自動化できる場合がある。モデル/RAID対応条件を確認。

### 公式出典
- Why is the volume status degraded? (2025-12-08): https://www.asustor.com/en-gb/knowledge/detail/?group_id=1503&id=
- What happens if my NAS hard drive fails? (2026-11-03): https://www.asustor.com/en/knowledge/detail/?group_id=684&id=
- ASUSTOR College RAID Level Migration and Capacity Expansion (Japanese): https://www.asustor.com/ja/online/College_topic?topic=352
- ASUSTOR College RAID Level Migration and Capacity Expansion (English): https://www.asustor.com/online/College_topic?lan=en&topic=352
- Introduction to RAID / Spare Drive: https://www.asustor.com/online/College_topic?topic=251
- Remove/Create Volume1 data erasure warning (2025-12-08): https://www.asustor.com/en-gb/knowledge/detail/?group_id=1512&id=
- Volume online help: https://www.asustor.com/online/online_help?id=29&lan=jpn

### 既存データとの関係
- NAS正式データ560件、下書き56件は変更していない。
- 今回の主題はRAID状態/復旧手順であり、単独のエラーコードではない。Degraded/Failed/Inactiveは状態名として管理し、HDD故障コードに水増ししない。


## 既存560件・下書き56件と公式コード表の初回実照合（2026-12-28）

### 現在の実ファイル集計（GitHub mainから再取得）
- data/nas/knowledge.json: 560件（BUFFALO 61、I-O DATA 499）。
- data/nas/knowledge-drafts.json: 56件（全件BUFFALO TS3030由来）。
- 正式データと下書きのBUFFALO同一メーカー・同一codeを照合した結果、56下書き中45件は既存正式データに同一コードが存在。コードだけでなく説明/モデル適用範囲を比較してから扱う必要があり、単純に新規候補として数えない。
- 残る11コードは正式BUFFALOデータに同一codeが見つからず、追加監査対象: E42, I20, I65, I66, I72, I73, I74, I75, I78-1, I78-2, I78-3。いずれもTS3030モデル範囲・sourceUrlは公式FAQ https://www.buffalo.jp/support/faq/detail/124161806.html として下書きに記録されているが、まだreviewStatus=未確認。正式登録可とは判定しない。
- I-O DATAのLAN DISK Lシリーズ拡張USBボリュームコード2108-0210〜0219、0220〜0229、0250〜0259、0260〜0269および2108-0160〜0166は、既存正式データに同一コードが存在。今回の検索で見つけた同系列コードは新規として重複計上しない。
- 正式データのtypeは従来windows_issue、下書きはnas_issueの分類差が残る。今回も修正していない。

### 公式出典との照合結果
- BUFFALO公式「TeraStationでメール通知（エラー/警告/情報）されるコード」ページは2026-12-01更新。E10/E11/E12/E14/E16/E22/E30/E32/E41、I10/I11/I12/I33/I34/I44/I45/I49/I54/I55/I60/I62/I64/I70/I78等と通知有無を掲載。既存データの公式照合・通知属性補完に利用可能。
- BUFFALO公式TS3030 FAQはE11/E12/E14等の対処を掲載。TS3030固有のコード説明として適用範囲を保持する。
- I-O DATA公式LAN DISK Lシリーズログ一覧にUSBボリューム別のコード群を掲載。USB1/2/5/6ごとのRAID degraded/崩壊/HDD未検出/HDDエラー/温度/ファン等をモデルシリーズ別に記載。既存499件のうち該当するコード群は正式登録済み。
- I-O DATA公式FAQは「RAID構成異常」と「RAID崩壊」を明確に区別。構成異常は故障HDDの特定・交換、RAID崩壊は共有フォルダにアクセスできずデータの一部/全部が失われている可能性。強制復帰はデータ復旧を保証せず、バックアップなしでデータ救出が必要なら復旧サービス検討。

### 重要な保留事項
- 11件のBUFFALO新コード候補は、TS3030 FAQ原文と各メッセージの適用範囲、既存の別モデル同種コードとの意味重複、Severity/通知有無を個別確認するまで保留。
- 45件の同一コード重複は、TS3030専用のより詳細な文言/対処/通知差がある可能性があるため、ただちに削除・統合しない。差分監査を行う。
- 正式データ・下書きのどちらもこの照合では変更していない。

### 公式出典
- BUFFALO TeraStation email notification code list (updated 2026-12-01): https://www.buffalo.jp/support/faq/detail/124165788.html
- BUFFALO TS3030 INFO/ERROR troubleshooting: https://www.buffalo.jp/support/faq/detail/124161806.html
- I-O DATA LAN DISK L series log list: https://www.iodata.jp/lib/manual/hdl_log_l/?lsrc=emanu_hdl-lh
- I-O DATA RAID configuration abnormal: https://www.iodata.jp/support/qanda/answer/s34236.htm
- I-O DATA RAID collapse response: https://www.iodata.jp/support/qanda/answer/s30562.htm

## BUFFALO TS3030下書き56件の公式照合・同一コード差分監査（2026-12-28）

### 公式FAQで確認した11コード
- 対象公式FAQ: https://www.buffalo.jp/support/faq/detail/124161806.html （TS3030シリーズ、公開/更新 2024-10-03）。FAQ本文の対象商品欄でTS3030シリーズ限定と確認。
- 下書き中の同一コードなし11件は、全件FAQ本文でコードと説明を確認できた: E42、I20、I65、I66、I72、I73、I74、I75、I78-1、I78-2、I78-3。
- E42: データ移行中のエラーにより移行処理中止。ERRORコード群。
- I20: ドライブのフォーマット中。
- I65: 空き容量が設定したしきい値以下。
- I66: 空き容量が全容量の1%以下。
- I72: ファイル操作ログ保存先をシステム領域へ変更。
- I73/I74/I75: データ移行中/完了/一部ファイルまたはフォルダーの移行失敗。
- I78-1/I78-2/I78-3: 異常なファイル操作検出/特定ユーザーのログイン失敗回数超過/特定IPアドレスのログイン失敗回数超過。
- 判定: 11件とも公式裏付けあり。ただしTS3030シリーズのコード説明を確認したという意味であり、下書きから正式登録へ昇格したことを意味しない。通知メールの対象/非対象、severity詳細はコード一覧との追加照合を要する。I78-1〜3は通知一覧側でI78一括表記の可能性があり、枝番単位の通知属性を推測しない。

### 同一コード45件の差分監査（正式560件・下書き56件を再取得）
- 56下書き中45件が既存BUFFALO正式データと同一code。残る11件は上記の未登録コード。
- 45件すべてで下書きと正式レコードのdescription/solution文字列が異なる。これは「45件すべてが新規障害」という意味ではない。既存正式レコードのsolutionが汎用確認文である一方、TS3030下書きには公式FAQの具体的対処・表示内容が入っているため。
- 差分の価値が特に高い例:
  - E14: TS3030 FAQは初回起動時の全ドライブ再装着条件と、それ以外の場合のRAIDチェックを区別。
  - E22: 交換直後か否かで確認方法を分け、フォーマット/再構成/交換まで記載。データ保全上の注意を追加検証してから扱う。
  - E30: I31表示・ステータスLED・Functionキー操作による再構築手順がある。RAID状態やバックアップ確認なしに一般化しない。
  - I31: 新規挿入ドライブをRAID修復またはホットスペアへ設定する条件、通常ドライブへの変更手順がある。
  - I19: 既存正式レコードはTS5010シリーズに限定され、下書きはTS3030シリーズ。コード一致だけで統合せず、機種別適用範囲を別々に保持する必要がある。
- その他のIコードには、待機/処理中/完了の通知が多数含まれる。情報通知を障害・故障と誤分類しない。
- 推奨整理: 45件を新規重複として追加せず、「既存コードのTS3030固有補足/対処更新候補」として差分保持する。既存正式レコードは保護し、ユーザーの明示承認前に編集しない。

### データ保護と未解決
- 今回も data/nas/knowledge.json 560件、data/nas/knowledge-drafts.json 56件は変更していない。
- 11件は公式FAQでコード定義を確認済みだが、severity/メール通知属性とI78枝番の通知範囲は保留。
- 45件は同一コード重複だがTS3030固有の公式説明/対処が追加価値を持つ。統合方針と正式データの更新は未実施。
- 次の作業: 45件を「具体的な対処追加あり」「説明差のみ」「危険操作を含み要安全レビュー」に分類し、特にE14/E22/E30/I31の手順を公式関連FAQと照合する。

### 公式出典
- BUFFALO TS3030 INFO/ERROR FAQ: https://www.buffalo.jp/support/faq/detail/124161806.html
- BUFFALO TeraStationメール通知コード一覧: https://www.buffalo.jp/support/faq/detail/124165788.html

## BUFFALO TS3030公式ユーザーマニュアルとの危険操作・手順照合（2026-12-28）

### 公式資料
- TS3030ユーザーマニュアル（障害コード/エラー表示）: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter14=
- TS3030 INFO/ERROR FAQ: https://www.buffalo.jp/support/faq/detail/124161806.html
- TS3030/3020/3010系の関連FAQ: https://www.buffalo.jp/support/faq/detail/16062.html

### 照合結果と安全上の注意
- E14: 初回起動直後ならドライブ再装着、その他の場合はRAIDアレイチェック。単に全ドライブを抜き差しする一般手順にしない。マニュアルの指定章を参照する。
- E16: ドライブ未検出。電源投入直後の初回表示に対する再装着手順がある。正常稼働中のRAIDメンバーを無条件に抜き差しする案内にしない。
- E22: FAQは交換直後か否かで対応を分け、交換直後でない場合のフォーマット/再起動・その後の再構成/交換を記載。一方、マニュアルはドライブのフォーマット後に再起動し、再発時は交換と記載。フォーマットは対象ドライブのデータ消去を伴い得るため、バックアップ/RAID状態/対象ドライブの確認なしに実行させない。再構成もメーカー手順・サポート確認を優先。
- E30: RAIDアレイから外されたドライブ。FAQは再接続後、赤点滅とNAS Navigator2のI31表示が確認できた場合に限りFunctionキー操作で再構築を開始する手順を示す。条件が確認できない場合は交換案内。LED/I31を確認せずFunctionキー操作を促さない。
- I31: デグレード状態なら新しいドライブでRAID修復、それ以外ならホットスペアとして設定。通常ドライブ化は設定画面で明示操作する。I31は単なる待機通知ではなく、次の操作がRAID状態に影響するため、現状確認を必須にする。
- E42: データ移行エラーにより移行処理中止。NAS移行マニュアル参照。移行元/移行先の機種・移行条件を確認せず汎用RAID障害へ分類しない。
- I20: ドライブフォーマット中。処理中通知であり、障害コードとして扱わない。マニュアル/FAQにある長時間継続時の案内は対象型番・状況に限定。
- 公式資料の表現差がある場合は、FAQと製品マニュアルの両方を出典として保持し、より危険な操作を自動的に採用しない。特にフォーマット、RAID再構成、ドライブ抜去、Functionキー操作は安全レビュー対象。

### 既存データとの扱い
- E14/E22/E30/I31は既存正式コードへのTS3030固有の詳細手順候補。重複追加ではなく補足候補として保留。
- 正式データ560件、下書き56件は変更していない。
- 次の監査では、残る45件の具体的手順を安全度別に分類し、通知レベル/通知メール属性の確認を行う。

### 公式出典
- TS3030ユーザーマニュアル: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter14=
- TS3030 INFO/ERROR FAQ: https://www.buffalo.jp/support/faq/detail/124161806.html
- TeraStationメール通知コード一覧（2026-12-01更新）: https://www.buffalo.jp/support/faq/detail/124165788.html

## BUFFALO TS3030 同一コード45件の安全度・追加価値分類（2026-12-28）

対象は正式データ560件と下書き56件を再取得して照合した45コード。TS3030 FAQ本文を再確認し、コードの意味/対処を照合した。出典: https://www.buffalo.jp/support/faq/detail/124161806.html

### A. 具体的な対処差分はあるが、安全レビュー必須（14件）
- E14、E16: ドライブ再装着。電源OFF/対象機種/初回起動条件を明記し、正常RAIDメンバーの不用意な抜去を防ぐ。
- E22: フォーマット・RAID再構成・ドライブ交換を含む。フォーマットはデータ消去リスクがあるため、バックアップ/RAID状態/対象ドライブを確認するまで自動案内しない。
- E30、I31: Functionキー操作でRAID修復またはホットスペア設定が起きる。LED・NAS Navigator2のI31表示・RAID状態を確認した場合に限定する。
- I11: ドライブ交換。SMART/ログ/型番/RAID状態を確認し、交換対象を特定してから案内。
- I32: RAID修復またはフォーマットを促すため、状態確認とデータ保全を先行。
- I33: レプリケーション再同期・アクセス権設定変更。同期方向/複製先/データ整合性を確認してから案内。
- I34: 隔離ファイル削除。隔離対象と誤検知/業務影響を確認する。
- I38、I41、I43: 再起動/Functionキー/リカバリーUSB交換を伴う初期化フロー。初期化対象とデータ消去の可能性を明示。
- I70、I71: ファイル操作ログ削除。監査証跡を失う可能性があるため、必要ログの退避・保存先変更を先に検討。

### B. 状態・処理中通知が中心（19件）
- I01、I13、I14、I15、I16、I17、I18、I19、I21、I22、I23、I25、I26、I27、I28、I37、I40、I42、I46。
- 多くはチェック/フォーマット/リビルド/消去/初期化/ファームウェア更新/移行の進行状態であり、新しい独立障害というより「現在進行中の処理」を表す。
- 特にI19/I22/I40は消去処理、I13/I28はフォーマット、I18はRAID修復、I25はファームウェア更新中。コードが表示中であること自体を新たな消去/再起動/初期化操作の指示と誤解させない。
- FAQには長時間継続時の再起動案内があるコードもあるが、RAID/ファイルシステム処理中の再起動は状況依存。経過時間・ログ・製品マニュアルを確認し、無条件の再起動推奨にしない。

### C. 運用上の説明・確認手順として追加価値あり（12件）
- E10、E11、E12、I10、I12、I44、I45、I52、I54、I55、I61、I64。
- E10はUPS/停電とケーブル接続を分ける。E11はファン異常、E12/I10は温度、I12はデグレード状態の補足。
- I44/I45は初期化USB/ディスク検出・初期化失敗、I52は新ファームウェア通知、I54はバックアップタスク失敗、I55は設定復元時の認証、I61はドライブセットアップ、I64はクラウド連携ログの確認。
- I52の更新実施は機種/ファームウェア/バックアップ/リリースノート確認後に限る。I54/I64はログ調査を優先。

### 全体判定
- 45件のうち、単純な重複削除でよいものはない。45件すべてTS3030向け公式FAQの追加説明/対処があり、既存正式レコードは汎用的な案内文が中心。
- ただし45件を一括で正式データに上書き/追加するのも不適切。Aは安全レビュー付きの機種別補足候補、Bは状態通知として分類し独立障害件数を増やさない、Cは運用手順の補足候補として分ける。
- I19は既存正式レコードがTS5010シリーズ限定、下書きはTS3030シリーズ。機種スコープを統合せず別々に保持する。
- 11件の同一コードなし候補はTS3030 FAQでコード定義を確認済みだが、severity/メール通知属性の照合は未完了。
- 正式データ560件・下書き56件は変更していない。今回の分類は調査台帳のみ。

### 通知属性に関する重要な制約
- メーカーのメール通知一覧はコードの通知有無を示す別資料であり、TS3030のINFO/ERRORランプ区分と同一概念ではない。例えばI78枝番を通知一覧のI78に対応付ける場合も、枝番個別の通知属性を断定しない。
- 出典: https://www.buffalo.jp/support/faq/detail/124165788.html

## BUFFALO TS3030未登録11コードのメール通知属性照合（2026-12-28）

### 参照した公式資料
- TS3030 INFO/ERRORコード一覧（FAQ ID 124161806、対象TS3030）: https://www.buffalo.jp/support/faq/detail/124161806.html
- TeraStationメール通知コード一覧（FAQ ID 124165788、2026-12-01更新）: https://www.buffalo.jp/support/faq/detail/124165788.html
- I78表示説明（FAQ ID 124162210、TS5020/TS3030）: https://www.buffalo.jp/support/faq/detail/124162210.html
- I78-2/I78-3ログイン失敗通知説明（FAQ ID 124162406、TS5020/TS3030、FW Ver.2.10）: https://www.buffalo.jp/support/faq/detail/124162406.html
- TS3030ユーザーマニュアル: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter14=

### 11コードのメール通知判定
- E42: メール通知一覧に記載なし。メール通知の有無は公式一覧から確定できない。
- I20: 一覧に記載なし。処理中INFOコードであることはTS3030 FAQで確認済み。メール通知の有無は確定不可。
- I65/I66: 一覧に記載なし。空き容量警告としてTS3030 FAQで確認済み。メール通知の有無は確定不可。
- I72: 一覧に記載なし。ファイル操作ログ保存先変更としてTS3030 FAQで確認済み。メール通知の有無は確定不可。
- I73/I74/I75: 一覧に記載なし。データ移行中/完了/一部移行失敗としてTS3030 FAQで確認済み。メール通知の有無は確定不可。
- I78-1/I78-2/I78-3: メール通知一覧は親コードI78を「不正ログイン・メール通知×」として記載。枝番ごとのメール通知は一覧に明示されない。I78-2/I78-3の別FAQはFW Ver.2.10で不正ログインブロック機能が追加され、一定回数のログイン失敗でコード通知が発生することを説明しているが、これはメール通知一覧の×と矛盾しない。画面/NAS Navigator2等での表示・通知とメール通知を区別する。

### 判定上の注意
- 「メール通知一覧に記載なし」は「メール通知されない」と同義ではない。公式表が対象とする機種・ファームウェア範囲を完全にTS3030へ適用できるかも別途確認が必要。
- I78親コードの×はメール通知属性として記録できるが、I78-1/2/3各枝番のメール属性を個別確定したものではない。I78-2/3はFW Ver.2.10以降のログインブロック機能の説明を併記する。
- 11件のコード定義はTS3030 FAQで確認済み。severity区分は同FAQのINFO/ERROR表の区分に従う。メール通知属性は別フィールドとして、未記載を未確認のまま保持する。
- 正式データ560件・下書き56件は変更していない。調査台帳のみ更新。

### 次の作業
- 45件の既存コード差分のうち、A分類14件の具体的な手順をモデル別/状況別に精査し、危険操作の前提条件をメーカー公式資料で補強する。
- 特にE22のフォーマット/再構成、E30/I31のFunction操作、I32のRAID修復/フォーマット、I70/I71のログ削除について、データ損失・監査証跡消失リスクを明記する。

## TS3030 RAID操作の追加安全照合（E22/I32/E30/I31）（2026-12-28）

### 追加で確認した公式資料
- TS3030ユーザーマニュアル・INFO/ERROR付録: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter14=
- TS3030ユーザーマニュアル・ドライブ交換章: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter13=
- BUFFALO「ドライブをチェックする方法」FAQ（2026-10-08更新）: https://www.buffalo.jp/support/faq/detail/14099.html
- BUFFALO「内蔵ハードディスクを交換している時にエラーが発生しました」: https://www.buffalo.jp/support/faq/detail/16287.html （汎用/複数機種の情報を含むため、TS3030への直接適用は確認できない手順を流用しない）

### 追加確認・訂正
- E22: TS3030ユーザーマニュアルはドライブをフォーマットし、再起動後もエラーが出る場合はドライブ交換を案内。TS3030 FAQは交換直後/それ以外を分け、後者にフォーマット・再起動、その後のRAID再構成または交換を記載。手順は公式裏付けがあるが、フォーマットは対象ドライブのデータ消去につながるため、障害検索アプリでは「直ちに実行」ではなく、バックアップ有無・RAIDモード・対象ドライブ・データ復旧要否を確認する強い警告を先に表示する。
- I32: TS3030 FAQ/マニュアルは設定画面からRAIDアレイの修復またはフォーマットを行うと説明。フォーマットと修復を同列の無害な操作として案内しない。RAID構成・ディスク状態・データ保全を確認できない場合は操作を止めてメーカーサポートへ。
- E30/I31: TS3030 FAQでは、再接続後にステータスランプ赤点滅かつNAS Navigator2のI31表示を確認してからFunctionキー操作でRAID再構築。I31単独の表示はRAIDデグレード時には修復、それ以外ではホットスペア設定となる。誤ったFunction操作を避けるため、表示状態とRAID状態を必須条件にする。
- TS3030ユーザーマニュアルのドライブ交換章はRAID 0では交換前にアレイ削除が必要で、抜いたドライブで作成したアレイのデータはすべて消えると説明。したがって、RAIDモードを確認せずに交換/再構築を案内しない。
- 汎用FAQ ID 16287にはRAID削除・フォーマット・再作成等の説明があるが、TS3030専用の裏付けとは見なさず、TS3030のナレッジへそのまま転記しない。
- ドライブチェックFAQはチェック中に電源を切らないよう明記。チェック/修復処理中の電源断を避ける注意を補足する。

### 運用方針
- E22/I32/E30/I31はTS3030機種固有の対処候補として残すが、手順の前にデータ保全警告・RAID状態確認・型番/機種確認を置く。
- 公式の記載があっても、データ消失につながる可能性がある操作を無条件の自動推奨にしない。データ復旧が必要、バックアップなし、複数ドライブ異常、RAID状態不明の場合は操作停止・メーカー/専門復旧窓口への相談を優先。
- 正式データ560件・下書き56件は変更していない。調査台帳のみ更新。

## TS3030差分分類の件数訂正と追加安全根拠（2026-12-28）

### 前節の分類件数訂正
- 前節に記載した「A14/B19/C12」は、列挙したコード数と一致していなかったため訂正する。再取得した45件の実際の分類タグに基づく正しい内訳は、危険操作を含む・要安全レビュー23件、具体的対処の追加候補13件、説明・状態通知中心9件、合計45件。
- 危険操作23件: E22、E30、I11、I13、I14、I16、I18、I19、I21、I25、I26、I27、I28、I31、I32、I34、I37、I38、I41、I42、I43、I70、I71。
- 具体的対処13件: E11、E14、E16、I01、I12、I15、I17、I22、I23、I33、I40、I54、I64。
- 説明・状態通知9件: E10、E12、I10、I44、I45、I46、I52、I55、I61。
- これらは「追加価値/安全確認」の一次分類であり、各コードのINFO/ERROR severityそのものを示す分類ではない。

### 追加の公式安全根拠
- TS3030 FAQ: https://www.buffalo.jp/support/faq/detail/124161806.html 。E22は交換直後か否かで手順が分かれ、交換直後でない場合にフォーマット・再起動、その後のRAID再構成または交換を案内。E30は再接続後に赤点滅とI31表示を確認してからFunction操作を行う条件がある。
- TS3030ユーザーマニュアルのドライブ交換章: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter13= 。RAID0ではアレイ削除後の交換手順となり、既存アレイデータが消える旨を明記。複数台交換でも1台ずつ行うよう記載。
- BUFFALO公式のI32/交換時FAQ: https://www.buffalo.jp/support/faq/detail/16287.html 。TS系製品でI32時のリビルド/フォーマット不能、I31通知確認等を説明するが、TS3030専用FAQではないため、TS3030の確定手順として直接流用しない。
- TS3030のドライブセットアップでEMモードを復旧する公式FAQ: https://www.buffalo.jp/support/faq/detail/124167675.html 。TS3030を対象に含むが、これはOS復旧の手順であり、通常のRAID障害の一般手順ではない。
- Buffalo Americas公式のDrive Setup Mode説明: https://buffaloamericas.com/knowledge-base/KB5500 。OS再インストールはデータ破壊の可能性があり、バックアップがない場合はデータ復旧業者へ相談するよう警告。これはOS復旧の文脈に限定して参照。

### メール通知表の読み方に関する確定事項
- 2026-12-01更新の公式通知表: https://www.buffalo.jp/support/faq/detail/124165788.html 。この表は「メール通知されるコード」を○/×で示す。表に載らないコードについて、メール通知なしと推定しない。
- 親コードI78の通知表記だけからI78-1/2/3の枝番ごとの通知有無を確定しない。別FAQで画面/イベント通知の仕様を確認し、メール通知属性は別途未確認のままとする。

### データ保護
- 公式NAS正式データ560件と下書き56件は変更していない。調査台帳のみ更新。


## TS3030 ファイル操作ログとRAID処理通知の安全確認（2026-12-28）

### 公式資料
- TS3030 INFO/ERROR FAQ（対象: TS3030シリーズ）: https://www.buffalo.jp/support/faq/detail/124161806.html
- TS3030ユーザーマニュアル「ログを管理する」: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter10=
- TS3030ユーザーマニュアル「情報表示」: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter14=
- BUFFALO「ファイル操作ログのアーカイブ規則を変更する方法」: https://www.buffalo.jp/support/faq/detail/124141897.html
- BUFFALO「I70/I71頻発時の対処（TS5010/TS3010シリーズ Ver.4.00）」: https://www.buffalo.jp/support/faq/detail/16433.html 。このFAQはTS3030専用ではないため、ログ退避の安全原則の参考に限定し、TS3030の固有手順として転記しない。

### I70 / I71 / I72: ファイル操作ログ
- I70: ファイル操作ログ保存先の空き容量不足。TS3030 FAQはログを削除して空き容量を増やすよう案内。
- I71: 保存先の空き容量不足により古いログが削除された通知。FAQの文面はI70と同じくログ削除を案内するが、I71自体が既に古いログの自動削除を示している点を区別する。
- I72: 保存先共有フォルダー/ドライブ領域の変更等により保存先がシステム領域へ変更された通知。保存先とアーカイブ規則を再設定する。
- TS3030ユーザーマニュアルでは、管理 > ログ > 編集から保存先、管理単位、世代数/容量を設定できる。ファイル操作ログは「ファイル操作ログ削除」から削除できる。
- 保存先の空き容量が尽きると古いログから順に自動削除される。したがってI70/I71発生時に直ちに削除を促すだけでは監査証跡を失うおそれがある。必要なログを先に共有フォルダー等へコピー/退避し、その後に保持期間・容量・保存先を見直す順序を優先する。
- BUFFALOの別シリーズ向けFAQも、ログ保管が必要なら削除前にコピーするよう明記している。ただし推奨値や手順の全てをTS3030にそのまま適用しない。
- 登録候補にする場合は「ログ容量不足」「既に古いログが自動削除」「保存先変更」の3状態を分け、ログ削除を第一手順として無条件に案内しない。

### I13 / I14 / I16 / I18: RAID処理中のINFO通知
- I13: RAIDアレイのフォーマット中。
- I14: RAIDアレイのチェック中。TS3030 FAQはファイルシステム破損の確認/修復であり、実行中はTeraStationへアクセスできないと説明。マニュアルは最適化処理でもI14が表示される場合があると説明しており、コードだけでユーザーが手動実行したディスクチェックと断定しない。
- I16: RAIDアレイ作成中。FAQはアクセス可能、1TBあたり5～8時間程度という目安を示すが、構成・容量に依存するため目安としてのみ扱う。
- I18: RAIDアレイ修復中。FAQは処理中の転送速度低下を説明。
- これらは基本的に処理状態の通知であり、独立した新規障害として数えない。実行中に追加のフォーマット/修復/再構築を重ねて指示しない。
- TS3030 FAQは「何日も表示される場合は再起動」とするコードもあるが、実行中のRAID/ファイルシステム処理を中断する影響は状況依存。実際の案内では対象コード、経過時間、ログ、RAID状態、製品マニュアルを確認し、バックアップやデータ保全が不明な場合に機械的な再起動を促さない。I15のように長期継続時に問い合わせを案内するコードもあり、コードごとの公式文面を保持する。
- I13/I16/I18は状態表示を意味し、フォーマット/作成/修復をユーザーに新たに開始させる指示ではない。特にI13はフォーマット中という表示なので、データ保全と操作履歴を先に確認する。

### 判定と既存データへの扱い
- I70/I71はログ容量・保持/自動削除の運用問題。I72は保存先変更。RAID故障コードとは分ける。
- I13/I14/I16/I18は進行中状態の通知として扱い、障害件数へ水増ししない。
- I70/I71のログ削除は監査証跡消失リスクを伴うため、必要ログの退避を先に置く。
- 今回も調査台帳のみ更新。正式NASデータ560件・下書き56件は変更していない。

### 次の調査
- 残る安全レビュー対象のうちI25（ファームウェア更新）、I26/I37/I38/I40/I41/I42/I43（初期化/リカバリー）、I33/I34（レプリケーション/隔離ファイル）の手順とデータ影響を確認する。


## TS3030 ファームウェア更新・設定初期化・リカバリー通知の安全確認（2026-12-28）

### 公式出典
- TS3030 INFO/ERROR FAQ: https://www.buffalo.jp/support/faq/detail/124161806.html
- TS3030ユーザーマニュアル INFO/ERROR一覧: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter14=
- TS3030ユーザーマニュアル「設定を出荷時状態に戻す」: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter8=
- BUFFALOメール通知コード一覧: https://www.buffalo.jp/support/faq/detail/124165788.html
- BUFFALOオンラインアップデート手順（TS3030を対象に含む、2026-11-18更新）: https://www.buffalo.jp/support/faq/detail/15751.html
- BUFFALO TS3030パスワード/設定初期化案内（Buffalo Americas）: https://buffaloamericas.com/knowledge-base/KB5638

### コードの意味と安全な解釈
- I25: ファームウェア更新中。TS3030 FAQ/マニュアルは更新中に電源をOFFにしないよう明記。更新処理中に電源断や強制再起動を案内しない。オンライン更新の実行前には対象モデル・現行/更新先FW・空き容量（オンライン更新は2GB以上）・バックアップ・リリース情報を確認する。I25は更新中の状態通知であり、ユーザーに再度アップデートを開始させる指示ではない。
- I26: 設定画面から実行した設定初期化。TS3030ユーザーマニュアルは、設定初期化後も本体保存データは消去されないと明記。ただしネットワーク/認証/各種設定が初期値へ戻るため、接続不能や運用停止の可能性がある。設定バックアップと管理アクセス手段を確保してから実行する。
- I37: 専用の設定初期化USBで設定初期化を開始し、処理中であることを示す。マニュアルは設定初期化USB以外のUSBドライブを接続しない手順を示す。TS3030 FAQは通常数時間で完了、長期間継続する場合にUSBを外して再起動と案内するが、実際の案内では処理状況・対象モデル・USBを確認し、処理中の不用意な抜去を避ける。
- I38: 設定初期化完了。マニュアルは再起動を必要とする。完了通知と初期化開始通知を混同しない。
- I40: 設定初期化の開始。TS3030 FAQはディスク1のデータ消去、TS3030ユーザーマニュアルの表示文は本体データが消去される可能性と記載。データ保全上の重大警告として扱い、ユーザーがデータ消去を明確に意図し、バックアップ/対象ディスクを確認した場合以外は実行を案内しない。
- I41: 設定初期化USB起動後のFunctionボタン待ち。Function操作が初期化フローを進めるため、単独で押すよう指示せず、対象機種・初期化目的・専用USBを確認する。
- I42: 設定初期化準備中。処理状態として表示し、通常の障害やドライブ故障と誤分類しない。長期継続時も正しい専用USBかを確認し、無条件の再起動を案内しない。
- I43: 設定初期化USBから起動したが、そのUSBでは初期化できない状態。正しい対象機種用USBか、作成元/対象機種が一致するかを確認。別シリーズ用USBを流用しない。
- I23との区別: RESETボタンによる設定初期化。TS3030向け公式説明では管理者認証/ネットワーク等の一部設定を初期化する目的であり、I26やUSB初期化と同じ操作経路ではない。ボタンを長押しする前に対象モデル・リセット設定・初期化範囲を確認する。

### メール通知属性
- BUFFALOの公式メール通知一覧ではI25、I26、I37、I38、I40、I41、I42、I43は×（メール通知対象外として掲載）。
- この属性はメール通知に限る。NAS Navigator2/INFOランプ/液晶表示等でコードが表示されるかどうかとは別。
- I40はコード説明にデータ消去の可能性があるため、メール通知×でも危険度が低いことを意味しない。

### データ保護・分類
- I25はファームウェア更新中の状態。更新中の電源断を避ける。
- I26は設定初期化で、TS3030マニュアル上は保存データ非消去。ただし設定復旧準備は必要。
- I37/I38/I41/I42/I43は専用USBを使う設定初期化フローの状態。I40はデータ消去リスクがあるため別格の警告対象。
- I23/I26/I37は初期化経路が異なるため、ひとまとめにしない。
- これらは状態/操作通知であり、独立した障害コードの新規件数として水増ししない。
- 今回も調査台帳のみ更新。正式NASデータ560件・下書き56件は変更していない。

### 次の調査
- I33（レプリケーション失敗）とI34（ウイルス隔離）のTS3030固有の対処・データ影響を確認し、同期方向/アクセス権/隔離ファイルの削除前確認を整理する。


## TS3030 I33レプリケーション失敗・I34ウイルス隔離の安全確認（2026-12-28）

### 既存正式データとの照合
- `data/nas/knowledge.json`を再取得。正式NASデータは560件。
- 既存 `NAS-BUF-I33` と `NAS-BUF-I34` を確認。いずれもBUFFALO共通コード表を根拠にした一般説明で、今回のTS3030固有の対処・安全条件までは含まない。
- したがってコード自体の新規追加ではなく、既存レコードのTS3030適用範囲・対処内容を補強する調査。正式データは変更していない。
- I33既存説明: レプリケーション失敗。I34既存説明: セキュリティーリスク検出。今回のTS3030 FAQではI34を「ウイルススキャンでウイルスが見つかり、隔離フォルダーに隔離された状態」と具体化できる。

### I33: レプリケーション失敗
- TS3030シリーズFAQ（INFO/ERROR一覧）: https://www.buffalo.jp/support/faq/detail/124161806.html
  - I33はレプリケーションエラー。設定画面の［バックアップ］-［レプリケーション］-［再同期］を案内。
  - サブフォルダーのアクセス権限設定を保持する設定が有効な場合、無効化またはレプリケーション先変更を案内。再発時は修理相談。
- TS3030ユーザーマニュアル（INFO/ERROR一覧）: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter14=
  - FAQと同様のI33説明・再同期手順を確認。
- BUFFALO「レプリケーション機能を使用するときの注意事項」FAQ ID 16313（TS3030 Ver.08）: https://www.buffalo.jp/support/faq/detail/16313.html
  - 元NAS・先NASはDHCPを無効化し固定IPを推奨。
  - 元フォルダーへの複数台同時アクセスで処理速度が低下し得る。ネットワーク/NAS稼働状態によって転送に時間がかかる。
  - サブフォルダーの属性（隠しファイル・読み取り専用）を保持する設定がある。先NAS側がサブフォルダーのアクセス制限機能に対応している必要がある。
  - 同じネットワークに2つのLAN端子を接続した場合、指定ポートではなく速度の速い方が使用される場合がある。
  - 再同期はレプリケーション元のデータをレプリケーション先フォルダーへ**すべて上書きコピー**する。残りジョブ数は0になる。
  - エラー中もジョブが継続し、残りジョブ数が0になっても未反映操作が残る場合があるため、公式は再同期を案内。
  - 1つの元に複数先を設定しない。元フォルダーへの大量連続書込み不可。カスケード不可。FAT32 USB先では4GB以上のファイルで失敗し得る。
- 重要な安全判断:
  - 再同期は単なる差分再試行ではなく、元→先への全面上書きコピー。方向を誤る、元/先を誤認する、先側だけに存在するファイルがある状態で実行するとデータ損失につながる。
  - I33の案内では、再同期を押す前にタスク設定画面で元NAS/元共有フォルダーと先NAS/先共有フォルダーを特定し、両側の最新データ・先側独自データ・バックアップの有無を確認する。
  - 元/先のどちらが正か不明、先側にしかないファイルがある、フェイルオーバー構成でメイン/バックアップの役割が不明、データ退避未完了なら再同期を即時実行させず、作業を止めて確認する。
  - 公式資料は同期方向の役割を定義しているが、すべての運用構成でどちらが最新の正本かは保証しない。利用者の設定・フェイルオーバー状態を確認せずに方向を決めない。
  - サブフォルダーアクセス制限の保持設定を無効化する場合も、アクセス権の変化が起こり得るため、無効化を無条件に推奨せず、先NAS側の機能対応・アクセス要件を確認する。

### I34: ウイルス隔離
- TS3030シリーズFAQ: https://www.buffalo.jp/support/faq/detail/124161806.html
  - I34はウイルススキャンでウイルスが検出され、隔離フォルダーへ隔離された通知。FAQの基本対処は隔離フォルダーから感染ファイルを削除すること。
- BUFFALO FAQ ID 16266（更新日2026-11-09、TS3030を対象機種に含む）: https://www.buffalo.jp/support/faq/detail/16266.html
  - I34は検出・隔離時、または隔離フォルダー内に感染ファイルが残っている状態。
  - 初期隔離先は共有フォルダーTMNAS（DiXiM Security Endpoint）内のTMNAS.Quarantine（quarantined_items）とされるが、初期値は製品により異なる。
  - 隔離先を変更している場合は変更後の共有フォルダー。場所が不明ならWeb設定画面で隔離フォルダー名を確認。
  - TS3030はWeb設定画面の［アプリケーション］-［ウイルスチェック］から確認。
  - 駆除設定でウイルスが駆除された場合はI34が表示されない。
- 判定上の注意:
  - 隔離ファイルの削除は復元できない可能性があるため、ファイル名・パス・検出名・検出日時・利用部署/業務上の必要性・バックアップを確認してから行う。
  - 誤検知かどうかはこのFAQだけでは判定できない。誤検知の疑い、業務必須ファイル、検出名が不明、ファイルの所有者不明の場合は、利用者/管理者とセキュリティー担当へ確認し、独断で復元・削除しない。
  - 隔離フォルダーを共有フォルダーとして通常アクセスできる状態に戻したり、隔離ファイルを別PCへコピーして実行したりしない。確認用に扱う場合も実行せず、セキュリティー管理下で扱う。
  - 公式FAQの「削除」は最終的な隔離ファイル処分手順として扱い、最初の一手にしない。削除前に調査・証跡保全・必要性確認を置く。
  - I34はI33のようなレプリケーション方向問題とは別カテゴリ。ウイルス隔離/セキュリティーイベントとして扱う。

### 調査結果・データ状態
- I33/I34とも既存コードと重複。新規コード件数は0。今回の価値は既存の一般説明にTS3030固有の対処条件とデータ保護上の注意を追加できる点。
- 正式NASデータ560件・下書き56件は変更していない。調査台帳のみ更新。
- 出典URLはすべてBUFFALO公式。I34 FAQ ID 16266は2026-11-09更新、レプリケーション注意事項FAQ ID 16313は2026-10-20更新。

### 次の調査
- TS3030の残る安全レビュー対象コード（I11、I21、I27、I28、I34以外のRAID/ドライブ操作系）のうち、I11不良セクタ頻発、I21ドライブチェック、I27/I28 USBドライブチェック/フォーマットのデータ影響・操作条件を確認する。


## TS3030 I11不良セクター・I21内蔵ドライブチェック・I27/I28 USBドライブ処理の安全確認（2026-12-28）

### 既存正式データとの照合
- `data/nas/knowledge.json`を再取得し、正式NASデータ560件を確認。
- `NAS-BUF-I11`、`NAS-BUF-I21`、`NAS-BUF-I27`、`NAS-BUF-I28`の4レコードが既に存在。
- いずれも共通コード表に基づく一般説明であり、TS3030固有のチェック対象・処理中の制約・データ消去リスクを補足する調査。新規コード追加ではない。
- 正式データ560件・下書き56件は変更しない。

### 公式出典
- TS3030シリーズINFO/ERROR FAQ（FAQ ID 124161806）: https://www.buffalo.jp/support/faq/detail/124161806.html
- TS3030ユーザーマニュアル INFO/ERROR一覧: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter14=
- TeraStationドライブチェック方法（FAQ ID 14099、2026-10-08更新、TS3030を対象に含む）: https://www.buffalo.jp/support/faq/detail/14099.html
- TS3030ユーザーマニュアル「ドライブをチェックする」: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/pc_index.html?Chapter4=
- TeraStation HDD/SSD交換案内（FAQ ID 12431、2026-12-01更新）: https://www.buffalo.jp/support/faq/detail/12431.html
- TeraStation USBドライブのフォーマット形式（FAQ ID 1909、2026-10-08更新、TS3030を対象に含む）: https://www.buffalo.jp/support/faq/detail/1909.html
- TeraStationメール通知コード一覧: https://www.buffalo.jp/support/faq/detail/124165788.html

### I11: ドライブ不良セクター
- TS3030公式FAQは「ドライブの不良セクターが危険な範囲に達する可能性」と説明し、ドライブ交換を案内。警告コードであり、単なるチェック実行中の状態ではない。
- メール通知コード一覧ではI11はメール通知対象外（×）。これはメール通知属性であり、画面/INFOランプの警告表示や重要度を否定するものではない。
- 交換時は対象型番の保守・交換用HDD/SSDと機種固有の取扱説明書を確認する。共通の「同容量なら何でもよい」等の案内はしない。
- BUFFALOの交換FAQは、保守契約の有無で窓口/手順が異なること、修理センターはデータ保証をしないこと、送付前バックアップが必要であること、データ復旧を希望する場合は修理前に復旧サービスを利用するよう明記。
- RAID構成、縮退状態、他ディスクのSMART/エラー、バックアップ、データ復旧要否を確認せず、ユーザーに直ちにディスクを抜かせない。RAID0/単体/JBOD等の冗長性がない構成や複数ディスク異常では、交換操作より先にデータ保全/復旧相談を優先。
- I11は「不良セクターが危険範囲に達する可能性」という警告であり、必ずしも既に完全故障したことを意味しない。ただし公式が交換を案内しているため、単なる様子見・繰り返しチェックで解消する扱いにしない。

### I21: 内蔵ドライブチェック
- TS3030 FAQ/マニュアルでI21は本体内蔵ドライブをチェック中の状態。
- TeraStation共通の公式チェックFAQ（TS3030を対象に含む）では、ドライブデータをチェックし、異常があれば自動修復する機能と説明。チェック時間はドライブ容量により数十分～数十時間。
- 同FAQはチェック中にTeraStationの電源スイッチを絶対に切らないよう明記。TS3030マニュアルではチェック中は共有フォルダーへアクセスできず、完了するとI21通知が消える。
- I21は処理中の状態通知であり、ユーザーに新たなチェックを開始させる指示ではない。重複実行や強制電源断を案内しない。
- 公式FAQは「何日も表示される場合は再起動」と記載する一方、同じ公式チェック手順はチェック中の電源OFFを禁止している。実際の案内ではコード表示だけで再起動を即指示せず、処理経過・ログ・アクセス状態を確認し、長期継続時はメーカーサポートへ相談する。自動再起動を一般化しない。

### I27: USBドライブチェック
- TS3030 FAQ/マニュアルでI27はUSB端子に接続した増設USBドライブのチェック中。I21（内蔵ドライブ）とは対象が異なる。
- 公式チェックFAQはUSBドライブも内蔵ドライブと同じチェック画面から対象を選択する手順を説明。チェック中はI27が通知される。TS3030マニュアルではチェック終了まで共有フォルダーにアクセスできない旨が記載されている。
- チェック機能はデータを検査し、異常があれば自動修復する説明がある。USBドライブのファイルシステム状態・データの重要性を確認し、唯一のバックアップ媒体に対して不用意な修復を始めない。
- I27はチェック処理中の状態であり、フォーマットを意味しない。処理中のUSBケーブル抜去や電源断を促さない。チェックが長引く場合は対象ドライブ・容量・接続状態・ログを確認し、無条件の抜き差しや再フォーマットは避ける。

### I28: USBドライブフォーマット
- TS3030 FAQ/マニュアルでI28はUSB端子に接続したUSBドライブのフォーマット中。
- TS3030ユーザーマニュアルでは、USBドライブのフォーマットでパーティションを作り直すと説明。BUFFALO公式FAQはフォーマットすると対象USBドライブ内のデータが消去されると明記。
- 対応フォーマット形式は製品シリーズにより異なる。TS3030の表ではBtrfs/XFS/EXT3/NTFS/HFS+/exFAT/FAT32の対応可否が個別に示されるため、別シリーズの対応表を流用しない。
- 2.2TB以上のUSBドライブではGPT設定を確認してフォーマットする旨の注意がある。これは容量/形式選択の条件であり、既存データを消去してよい根拠ではない。
- I28が表示されているときは既にフォーマット処理中。USBを抜く・電源を切る・別フォーマットを重ねる指示をしない。処理開始前の案内では、対象USBの型番/容量/パーティション/必要データのバックアップを確認し、フォーマットによる全データ消去を明示して明確な意思確認を行う。
- I27とI28は同じUSBドライブを対象にし得るが、チェック（検査/修復）とフォーマット（パーティション再作成・データ消去）という異なる操作。検索結果や対処手順で統合しない。

### 判定・今後の扱い
- I11はドライブ劣化警告・交換検討。I21/I27はチェック中状態。I28はUSBフォーマット中状態。
- I21/I27のチェックは長時間かかり得るため、進行中に電源断を案内しない。I28はデータ消去を伴うため、開始前のバックアップ・対象確認・明示的意思確認を必須にする。
- I11は交換時のデータ保証がないこと、修理前のデータ復旧相談が必要となる場合があることを明記。
- 今回も調査台帳のみ更新。正式NASデータ560件・下書き56件は変更していない。

### 次の調査
- TS3030の残りの安全レビュー対象コードを棚卸しし、まだ未確認の危険操作（I19完全消去、I22ドライブデータ完全消去、I34隔離ファイル、E22/E30/I31等の交換・RAID操作）について、既存調査済み項目との重複を除きながら未調査の安全条件を確認する。


## TS3030 I19本体データ完全消去・I22ドライブデータ完全消去の安全確認（2026-12-28）

### 既存データとの照合
- 正式NASデータ560件を再取得して照合。I19は `NAS-BUF-TS5010-I19`（TS5010シリーズ限定）が既に存在し、I22は `NAS-BUF-I22`（シリーズ共通の一般説明）が既に存在する。
- 下書き56件には `DRAFT-TS3030-I19` と `DRAFT-TS3030-I22` が存在する。
- したがって新規コードは0件。I19はTS5010の既存レコードをTS3030に拡張せず、TS3030固有の適用範囲と安全情報を別途記録する。I22は既存の一般レコードにTS3030固有の消去機能・注意点を補足する調査結果。
- 正式NASデータ560件・下書き56件は変更せず、調査台帳のみ更新。

### 公式出典
- TS3030 INFO/ERROR FAQ（FAQ ID 124161806）: https://www.buffalo.jp/support/faq/detail/124161806.html
- TS3030ユーザーマニュアル「ドライブのデータを完全に消去する」: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/mobile_index.html?Chapter4=&h_class=h3anc1
- TS3030ユーザーマニュアル「ドライブのモードと管理」: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter4=
- TS5020/TS3030 ファームウェアVer.3.00変更内容: https://www.buffalo.jp/support/other/ts5020_3030_fw300.html
- BUFFALOの旧シリーズI19/I22コード説明は参考比較にとどめ、TS3030の動作仕様として転用しない: https://www.buffalo.jp/support/faq/detail/15134.html

### I19: TeraStation本体のデータ完全消去
- TS3030公式INFO/ERROR FAQはI19を「TeraStationのデータを完全に消去しています」と定義。TS3030マニュアルのINFO一覧も「本製品のデータを完全に消去しています」と定義する。
- I19はI20（ドライブフォーマット）、I23（RESETボタンによる設定初期化）、I26（設定画面からの設定初期化）とは別の状態コード。単なる設定初期化や通常フォーマットとして説明しない。
- TS3030マニュアルの完全フォーマット手順では、内蔵ドライブ上のデータだけでなく、USB端子に接続したUSBドライブのデータおよび共有フォルダー関連設定も消去対象となる旨を注意喚起。完全フォーマット後は内蔵ドライブが通常ドライブとなり、共有フォルダーは再作成されるがデータは消去済み、全設定は出荷時状態、ログも全消去となる。
- ただしI19コード表自体は処理対象の個々の領域・消去方式・実行操作名を詳述していない。上記マニュアル記載の完全フォーマット操作とI19の内部実装が完全に同一であるとは断定しない。
- I19表示中は消去処理が進行している状態。ユーザーに追加の初期化・フォーマット・RAID作成を重ねて実行させない。実行意図、管理者の操作履歴、対象機器、バックアップの有無を確認し、意図しない表示なら追加操作を止めてメーカーサポートへ相談する。
- FAQは「何日も表示される場合は再起動」「1週間以上変化しなければ問い合わせ」と記載するが、完全消去中の電源断リスクや再開可否はコード説明だけでは保証されない。データ保全・消去処理の整合性を優先し、単純な強制電源断を案内せず、長時間停滞時はログと操作履歴を確保してサポートに確認する。
- 他シリーズのFAQにある「RAIDアレイに0を書き込む」という方式説明はTS3030の公式コード説明にないため、TS3030のI19の方式として流用しない。

### I22: ドライブデータ完全消去
- TS3030公式INFO/ERROR FAQはI22を「ドライブのデータを完全に消去しています」と定義。TS3030マニュアルのINFO一覧も同じ意味。I22はI20（ドライブフォーマット）と区別する。
- TS3030マニュアルは、通常の削除やフォーマットではドライブのデータが完全には消去されないと説明し、完全消去方法を2種類掲載する。
  1. 完全フォーマット: ドライブをゼロ書きしてデータを消去。譲渡・交換・修理時に選択する方法。
  2. ドライブ廃棄データ消去: ドライブ内蔵のSecure Eraseコマンドを使用し全領域を消去。廃棄時に選択する方法。
- ドライブ廃棄データ消去機能は、HDDについてADEC認証を取得したPurgeレベル、SSD（SSDキャッシュを除く）についてClearレベルと説明される。ADEC認証の対象はHDDのPurge消去であり、SSDまで同じ認証範囲と誤記しない。
- TS5020/TS3030のファームウェアVer.3.00変更情報では、従来HDDのみだったドライブ廃棄データ消去をSSDにも対応させたと説明。SSDキャッシュは対象外。ファームウェア版・ドライブ種別を確認せず、全SSD/全キャッシュが消去可能と案内しない。
- マニュアルはドライブ廃棄データ消去について、複数台を同時に消去し、目安は1TBあたり約1.5～2.5時間（ドライブ状態・型番で変動）と記載。処理によりファームウェアの入ったシステム領域も消去され、ドライブセットアップモード以外では起動しなくなる旨を明記。
- 消去中に停電等で電源がOFFになった場合の復旧手順は、単純な再起動や消去の継続ではない。マニュアルは電源OFF、内蔵ドライブをすべて取り外して起動、起動後に全ドライブを戻し、消去手順を再実行する手順を記載。一般ユーザー向け検索結果では不用意にこの作業を指示せず、型番・ファームウェア・処理状況を確認し、公式手順またはメーカーサポートへ誘導する。
- I22コードそのものは対象ドライブ番号や、完全フォーマット/ドライブ廃棄データ消去のどちらの実行中かを示さない。I22だけを根拠に対象ディスクの抜去、交換、電源断、再消去を指示しない。設定画面の処理状態・実行履歴・対象ドライブ・バックアップを確認する。
- 公式マニュアルには、ドライブを取り外した状態で完全フォーマットを行うと終了後にE22が通知される場合があり、その場合は動作上問題ない旨の記載がある。ただしこれは特定の完全フォーマット手順後の条件付き説明であり、他のE22発生状況に一般化しない。

### 判定・登録上の扱い
- I19は「TeraStation本体データの完全消去中」、I22は「ドライブデータの完全消去中」。どちらも情報レベルの状態表示であり、故障コードやユーザーに消去を開始させる指示ではない。
- I19は本体全体の初期化/完全フォーマットと混同せず、I22は通常フォーマット・I20と混同しない。
- 消去方式・消去範囲・対象媒体・消去後の起動状態はTS3030マニュアルとファームウェア版に依存する。別シリーズの「0埋め」説明を転用しない。
- いずれも消去処理のため、開始前に対象範囲・対象ドライブ・バックアップ・消去の明確な承認を確認する。処理中は再実行・抜去・強制電源断を安易に案内しない。
- 今回の調査で新規コード追加は0件。既存I19/I22情報へのTS3030固有の安全補足候補であり、正式データへの反映は未実施。


## TS3030 I73/I74/I75データ移行状態・E42移行中断の安全確認（2026-12-28）

### 既存正式データ・下書きとの照合
- 正式NASデータ560件を再取得し、BUFFALOのI73/I74/I75/E42に一致する正式レコードは見つからなかった。
- 下書きには `DRAFT-TS3030-I73`、`DRAFT-TS3030-I74`、`DRAFT-TS3030-I75`、`DRAFT-TS3030-E42` が存在する。
- これら4コードはTS3030公式INFO/ERROR FAQおよびNAS移行マニュアルに記載がある。正式データと重複する既存コードではなく、既存下書きの公式根拠・安全条件を確認したもの。
- 正式NASデータ560件・下書き56件は変更しない。今回の調査だけで正式登録・下書き修正は行わない。

### 公式出典
- TS3030 INFO/ERROR FAQ（FAQ ID 124161806）: https://www.buffalo.jp/support/faq/detail/124161806.html
- TeraStation NAS移行マニュアル（移行イベント、E42/I74/I75、ログ確認）: https://www.buffalo.jp/s3/guide/nas_migration/11/ja/index.html?Chapter4=&h_class=h2anc0
- I75の未移行ファイル名・フォルダー名制限と修正ファームウェア（FAQ ID 124158464、2024-10-23更新、TS3030を対象）: https://www.buffalo.jp/support/faq/detail/124158464.html
- TS3030ユーザーマニュアル: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter14=

### I73: データ移行中
- TS3030公式INFO/ERROR FAQはI73を「データを移行しています」と定義。状態表示であり、障害原因や移行完了を意味しない。
- 移行処理中は移行元/移行先の通信状態、移行タスクの進捗、対象共有フォルダー、移行ログを確認する。移行中にNASを電源断・強制再起動しない。I73の表示だけから再実行・中止を指示しない。
- 移行処理の実際の終了条件や所要時間はデータ量・ファイル数・ネットワーク・機種/ファームウェア等に左右される。表示が長いという理由だけで異常と断定しない。

### I74: データ移行完了
- TS3030公式INFO/ERROR FAQはI74を「データ移行が完了しました」と定義。ただし移行マニュアルによるとI74通知は移行完了後も残ることがあり、単純に故障・未完了を意味しない。
- Linux搭載TeraStationを移行先とする手順では、移行処理を終了するか、ネットワーク設定を移行するとI74が消える。［移行終了］を実行するとネットワーク設定を移行できなくなるため、ネットワーク設定の移行が必要か確認してから終了する。
- Windows Server搭載TeraStation向け手順ではBuffaloデータ移行ツールの［進捗］タブで［クリア］する。移行先OS/モデルにより通知解除方法が異なるため、TS3030の画面手順と混ぜない。
- I74はデータ移行完了の通知であり、全設定が完全移行された保証とは別。移行ログ・共有フォルダー・ユーザー/グループ・アクセス権・ネットワーク設定等を必要範囲で確認してから、移行処理を終了する。

### I75: 一部ファイル/フォルダーの未移行
- TS3030公式FAQはI75を「一部のファイルまたはフォルダーを移行できませんでした」と定義。移行マニュアルは、設定・データ移行情報画面で未移行フォルダーを確認し、データ移行詳細ログで未移行ファイル名を確認するよう案内。
- Linux搭載TeraStation移行先では、移行元データ/フォルダーの変更や移行先フォルダーの変更が原因の場合、［移行を再実行］で改善する場合がある。再実行では移行先にないデータだけがコピーされる。再実行前に、ログで未移行対象と移行元/先の状態を照合する。
- Windows Server搭載TeraStation移行先ではBuffaloデータ移行ログから未移行データ・フォルダーを確認する。Linux搭載移行先の手順をそのまま流用しない。
- TS3030を対象とする公式FAQ ID 124158464は、過去のI75の原因として、UTF-8 4バイト文字（絵文字・旧字体などJIS第3/第4水準漢字）を含むファイル名/フォルダー名、および半角255文字以上（漢字約85文字以上）の名前を挙げる。TS5020/TS3030はファームウェアVer.1.63以降で該当問題を修正したと記載。したがって、I75発生時はまず現在のファームウェア版を確認し、Ver.1.63未満なら最新版への更新要否を公式情報で確認する。
- 文字制限に該当するファイル名を変更/削除する前に、対象パス・業務上の必要性・バックアップ・移行元データの保全を確認する。原本を不用意に削除しない。文字数や文字種以外の理由でもI75は発生し得るため、I75全体をこの既知問題だけで説明しない。

### E42: データ移行中のエラーで処理中止
- TS3030公式FAQはE42を「データ移行中にエラーが発生したため、移行処理を中止しました」と定義。
- NAS移行マニュアルはLinux搭載TeraStation移行先での原因例として、移行先の空き容量不足、移行元NASとの通信断を挙げる。容量不足なら移行先の不要データを整理し空き容量を確保、通信断ならLANケーブル・ネットワーク設定を確認する。
- Linux搭載移行先では［設定・データ移行情報］画面から［移行を再実行］または［中止］を選択でき、再実行時は移行先にないデータだけがコピーされる。移行先にしか存在しないデータの有無を確認せずに、移行先を初期化/削除しない。
- Windows Server搭載TeraStation移行先はマニュアル上の対処が異なり、容量不足なら移行先の空き容量を増やし、通信断なら接続/ネットワークを確認する。Linux側の「移行先にないデータだけをコピー」の説明をWindows Server側へ無条件に適用しない。
- E42は移行停止を示す。原因を解消せずに再試行を繰り返さず、移行ログ・空き容量・ネットワーク・移行元/先のデータ差分を先に確認する。

### 判定・次の扱い
- I73/I74/I75/E42は、移行中・移行完了・一部未移行・移行中断という異なる段階/結果であり、ひとまとめの「移行エラー」にしない。
- I75はファームウェアVer.1.63以降で修正された既知のファイル名問題がある一方、他の原因もある。バージョン・詳細ログ・対象パスを組み合わせて診断する。
- E42/I75の再実行は機種/OS/移行方式により挙動が異なる。再実行前に移行元と移行先の役割・データ差分・バックアップを確認する。
- 新規コードを正式登録していない。4件とも下書き段階で保留。正式NASデータ560件・下書き56件は維持。


## TS3030 I40～I45設定初期化・リカバリーUSBの安全条件追加確認（2026-12-28）

### 既存データとの照合
- 正式NASデータ560件を再取得。BUFFALO共通コードとしてI40/I41/I42/I43/I44/I45は既存。TS3030下書きにも `DRAFT-TS3030-I40`～`DRAFT-TS3030-I45` がある。新規コード追加なし。
- 既存台帳の初期化安全レビュー（I40～I43）とI44/I45のコード説明に対し、今回は公式FAQ ID 16030で、設定初期化USBの作成時・使用時のデータ影響、対象機器の一致条件、保存ファームウェア版、I41操作の開始条件を追加確認。
- 正式NASデータ560件・下書き56件は変更しない。

### 公式出典
- TS3030 INFO/ERROR FAQ（FAQ ID 124161806）: https://www.buffalo.jp/support/faq/detail/124161806.html
- TeraStation管理者パスワード初期化FAQ（FAQ ID 16030、2026-10-06更新、TS3030対象）: https://www.buffalo.jp/support/faq/detail/16030.html
- TS3030ユーザーマニュアル「設定を出荷時状態に戻す」: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter8=
- TS3030ユーザーマニュアル「設定初期化USBドライブの作成」: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter2=

### I40: ディスク1データ消去を伴う初期化
- TS3030 INFO/ERROR FAQ ID 124161806はI40を「設定を初期化します。ディスク1のデータは消去されます」と明記。
- 一方、TS3030ユーザーマニュアルのINFO一覧は「本製品のデータは消去される可能性があります」と表現している。コード表とマニュアルの表現に差があるため、I40を「設定だけの初期化」と扱わず、少なくともディスク1のデータ消去を伴い得る重大な初期化として扱う。データ消去範囲の詳細は実際の初期化方法・型番別手順で確認し、ディスク1以外は必ず保持される等と保証しない。
- I40表示は初期化処理の状態。ユーザーに待機以外の初期化やディスク交換を追加で指示しない。意図した操作か、対象NAS・バックアップ・データ復旧の要否を確認する。

### I41/I42/I43: 専用USBによる初期化フロー
- 設定初期化USBの作成自体は、TeraStation本体の既存データ/設定を消去しない。ただし作成に使用するUSBドライブ上のデータはすべて消去される。1GB以上の空き容量があるUSBドライブを用意し、USB側の必要データを先に退避する。
- 作成したUSBは、作成元TeraStationと同一または同型のTeraStationだけでリカバリーに使用可能。別シリーズや異なる型番へ流用しない。
- USBには作成時点の設定情報が保存され、USBから初期化すると作成時点のファームウェアバージョンが自動適用される。初期化後はNAS本体に保存されたデータと設定が消去される。USB作成時点と実行時点の設定/ファームウェア差に注意する。
- 初期化実行時は、TeraStationをシャットダウンし、専用USB以外のUSBドライブを外す。Functionボタンを押しながら起動し、I41が表示された段階でFunctionボタンを押すとI37の初期化処理が開始する。したがってI41は単なる確認表示ではなく、Function操作が破壊的な初期化フローを進める確認点。機種・専用USB・初期化目的・バックアップが確認できない状態で「Functionを押す」と案内しない。
- I42は初期化準備中。長期表示時はFAQの指示に正しい設定初期化USBか確認するが、実行中の状況やデータ保全が不明なら無条件にUSBを抜去・再起動させず、型番・処理状況を確認する。
- I43は起動したUSBがそのTeraStationの初期化に対応していない状態。USBの作成元・対象モデル・型番一致を確認し、別シリーズUSBを流用しない。繰り返し初期化を試す前に正しい媒体かを確認する。

### I44: 初期化対象ディスク1が見つからない
- TS3030 FAQは設定初期化USBから起動したが、初期化対象のディスク1が見つからない状態と定義。
- コードだけでは、ドライブ未装着、接続不良、認識不良、対応ドライブ構成のどれかを確定できない。I44をディスク故障確定やRAID崩壊と扱わない。
- 対象型番のドライブベイ番号/ディスク1の位置、装着状態、直前の交換・抜去履歴、NASの電源状態を確認する。ドライブの抜き差しを案内する場合は機種固有の手順に従い、稼働中に内蔵ドライブを不用意に抜かせない。データが必要なら初期化フローを続行せず、既存ディスクの並び・状態を保全してサポートへ相談する。

### I45: 設定初期化失敗
- TS3030 FAQはI45を設定初期化失敗と定義し、再実施、再発時は修理を案内。
- ただしUSB初期化はNAS本体のデータ/設定を消去し得るため、原因確認なしに初期化を何度も繰り返す案内は避ける。USB型番/作成元/対象機器一致、I43/I44の有無、ディスク1認識、USB作成時点のファームウェア、直前の操作、ログを先に確認。
- データが必要な場合は再初期化・ディスク交換・RAID再構成を止め、データ保全/復旧の要否を先に確認。I45だけでディスク故障やデータ消失確定とは判断しない。

### 登録候補への安全修正ポイント
- TS3030のI40下書きは「そのままお待ちください」だけではデータ消去リスクが伝わらない。I41下書きの「ファンクションボタンを押してください」は前提条件が不足し危険。I43の「USBを変更し再起動」も対応機種確認を先に置く。I44はディスク1未検出の原因を確定しない表現にする。I45は無条件の再実施ではなく、USB/対象機種/ディスク認識/データ保全確認を先に置く必要がある。
- I40のFAQとマニュアルで消去範囲表現に差がある点は未解決として残し、詳細な消去対象の断定はしない。
- 新規コード0件。正式NASデータ560件・下書き56件は未変更。


## TS3030 I25ファームウェア更新中・I46 RAIDマイグレーション中の安全条件（2026-12-28）

### 既存データ照合
- 正式NASデータ560件にBUFFALO共通コード `NAS-BUF-I25`、`NAS-BUF-I46` が存在。TS3030下書きにも `DRAFT-TS3030-I25`、`DRAFT-TS3030-I46` が存在する。
- 新規コード追加なし。既存コードへのTS3030固有の安全条件・公式マニュアル情報の補足調査。
- 正式NASデータ560件・下書き56件は変更しない。

### 公式出典
- TS3030 INFO/ERROR FAQ（FAQ ID 124161806）: https://www.buffalo.jp/support/faq/detail/124161806.html
- TS3030ユーザーマニュアル「ファームウェアをアップデートする」: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter10=
- TS3030ユーザーマニュアル「ドライブのモードと管理 / RAID Mode Manager」: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter4=
- TS3030/TS5020ファームウェア配布ページ（2026-10-14掲載、Ver.3.16）: https://www.buffalo.jp/support/download/detail/?dl_contents_id=62358
- RAIDモード変更に関するBUFFALO FAQ ID 1793（TS3030の取扱説明書へ案内）: https://www.buffalo.jp/support/faq/detail/1793.html

### I25: ファームウェアアップデート中
- TS3030 FAQはI25を「ファームウェアをアップデートしています」と定義し、アップデート中は電源をOFFにしないよう明記。
- 同FAQには何日も表示される場合は再起動とあるが、更新処理のどの段階で停滞したか・再起動で安全に復帰する条件・失敗時のリカバリー詳細まではコード表にない。したがって、I25が長時間続く場合に即座に強制電源断を指示せず、表示状態・LED・経過時間・更新方法（オンライン/オフライン）・直前の作業を記録し、メーカーの個別案内を確認する。電源ケーブルを抜く、電源ボタン長押し、更新を繰り返す等を安易に案内しない。
- TS3030ユーザーマニュアルのオンライン更新手順では、NASに2GB以上の空き容量が必要。アップデート中は操作しているPCから設定変更できず、他のPCからも設定画面を操作しない。更新完了メッセージ後にブラウザーを更新し、設定画面へログインし直す。
- 自動アップデートを有効にする場合、バックアップ実行時刻と重ならないよう設定する。バックアップタスク実行中は自動アップデートが実行されない場合がある。
- ファームウェア更新後は設定初期化USBも作り直すことを推奨。USB側のファームウェアがNASより古い場合、設定初期化できない可能性がある。
- 2026-12-28調査時にBUFFALO公式ダウンロードページで確認できたTS5020/TS3030用最新アップデーターはVer.3.16（掲載/更新2026-10-14）。Ver.2.98未満からは先にVer.2.98へ上げ、その後Ver.3.16へ更新する必要がある。これは当該配布ページの時点情報であり、将来の更新時には必ず最新の公式ページを再確認する。
- I25は更新中の状態通知であり、更新を再実行する指示ではない。対象モデル（TS3230DN/TS3430DN/TS3430RN）、現在のFW、配布ファイル対応機種、段階更新要否を照合してから更新計画を立てる。更新前バックアップを確保し、更新中は電源・ネットワーク・設定操作を安定させる。

### I46: RAIDマイグレーション中
- TS3030 FAQとユーザーマニュアルはI46を「データの移行、変換作業（RAIDのマイグレーション）中」と定義し、本体電源をOFFにしないよう明記。
- TS3030マニュアルのRAID Mode Manager（RMM）は、既存データを保持したままRAIDアレイを段階的に操作する機能。通常のRAIDモード変更/設定ウィザードと同じではない。
- RMMの1回の操作で対象にできるドライブは1台だけ。複数台を一度に追加・変更しない。RAID1/RAID5からRMMを使うには、設定画面で「通常」と表示されたドライブが1台以上必要。
- マニュアルの状態遷移例では、通常ドライブからRAID1、RAID1からRAID1/RAID5/RAID6、RAID5からRAID5/RAID6等へ段階的に変更できる。通常ドライブをRAID5/6に一度に変えるのではなく、まずRAID1を作り、その後1台ずつ追加する例が示される。
- RMMは容量や冗長性を増やすための段階操作で、実行中は再構成/データ移行が進む。I46表示中に電源断、ドライブ抜去/交換、別のRAID操作、フォーマット、初期化を行わない。対象アレイ・対象ドライブ・現在/変更後のRAIDモード・進行状況を確認し、処理完了まで待つ。
- 通常のRAIDモード変更は別操作であり、TS3030マニュアルはドライブ使用モードを変更するとドライブ内のデータがすべて消去されると警告。設定ウィザードでRAIDモードを変更する場合も本体に保存されているすべてのデータが削除される。既存データを保持する目的ならRMM手順と通常変更を混同しない。
- TS3230DNは2ベイでRAID1/0/通常ドライブ、TS3430DN/RNは4ベイでRAID6/5/10/1/0/通常ドライブに対応。モデルごとの対応RAIDモードを確認せず、全TS3030で同じ変換経路が使えると案内しない。
- I46だけでは対象アレイ・対象ドライブ・変更前後のRAIDモード・進捗率・障害の有無は分からない。I46は故障コードではなく進行状態。I46表示だけでドライブ交換やRAID再構築を始めない。
- TS3030 FAQはI47もI46と同様にRAIDマイグレーション中として掲載。I46/I47の表示文だけでは処理段階の違いを確定できないため、I47を独自に「別種の移行」や完了状態と解釈しない。

### 登録候補への補足ポイント
- I25下書きの「何日も表示される場合は再起動」はFAQの記載に由来するが、電源断/再起動のリスクを考慮し、表示状態・更新方式・経過時間を確認してから公式サポートへつなぐ条件を加える必要がある。
- I46下書きの「電源を切らない」は正しいが、RAID Mode Managerの一度に1台という制限、データ保持の段階変更と通常RAID変更（全データ消去）の違い、モデル別RAID対応を補足する価値が高い。
- 新規コード0件。正式NASデータ560件・下書き56件は未変更。


### 2026-12-28 追加照合: I25/I46のTS3030マニュアル原文による補足
- I25のTS3030 FAQ ID 124161806は、更新中は電源をOFFにしないことを明記する一方、「何日も表示される場合は再起動」とも記載している。FAQの再起動案内は事実として記録するが、更新段階・LED・オンライン/手動更新・直前の操作が不明な状況で強制電源断を一般推奨しない。更新中の電源OFF禁止と、長期停滞時のFAQ記載を区別し、ユーザーにはまず状況確認と公式サポート照会を案内する。
- I46について、TS3030のRMMマニュアル原文で追加確認した重要事項:
  1. RMMは「データを残したままRAIDアレイを操作」する機能だが、通常ドライブからRAID1を作る際に「データを残すドライブ」を明示選択し、選択しなかったドライブのデータは削除される。全ドライブのデータが無条件で保持されるわけではない。
  2. 通常ドライブからRMMでRAID1を作成するには、RAIDアレイ未作成ドライブが2台以上、かつ通常ドライブが1台以上必要。
  3. 既存RAID1/RAID5にドライブを追加するRMMでは、通常ドライブが1台以上必要で、1回に追加するドライブは1台のみ。
  4. RMMでデータを保持する操作と、通常のドライブモード変更/RAIDアレイ削除・再作成は別物。通常のモード変更はドライブ内データを全消去する。ユーザーの意図が「データ保持」なら通常変更を案内しない。
  5. RAIDモードの利用可否は型番・ベイ数によって異なる。TS3230DNは2ベイでRAID1/0/通常ドライブ、TS3430DN/RNは4ベイでRAID6/5/10/1/0/通常ドライブ。TS3230DNはホットスペアを設定できない。
- したがってI46の案内では、電源を切らないことに加え、対象機種、対象アレイ、現在のRAID状態、通常ドライブの有無、追加/保持するドライブ、バックアップを確認する。I46コードのみから操作対象・進捗・保持対象を推測しない。
- 公式原文: TS3030マニュアル「ドライブのモードと管理」 https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter4=
- 公式原文: TS3030 FAQ「INFO・ERRORランプ点灯時」 https://www.buffalo.jp/support/faq/detail/124161806.html


### 2026-12-28 公式配布ページ・RAID Mode Manager原文の追加確認
- BUFFALO公式Windows版・Mac版ファームウェア配布ページで、TS5020/TS3030向けVer.3.16、公開/更新日2026-10-14を確認。TS3030の対象型番はTS3230DN/TS3430DN/TS3430RN。
- Ver.2.98未満の場合は先にVer.2.98へ更新してからVer.3.16へ進む。Ver.3.16はVer.2.98未満を直接飛び越える更新ではない。更新前の現在バージョンをNAS Navigator2で確認し、必ずWindows/Macの該当配布物と型番を一致させる。
- 配布ページは、更新完了メッセージが表示されるまで待つこと、Ver.1.63以前でiSCSIボリューム接続中ならiSCSIイニシエーターで切断してから更新することを記載。オンライン更新の2GB空き容量条件とは別の注意事項として扱う。
- ファームウェア更新でデータは削除されないとするBUFFALO FAQ ID 2576も確認。ただしバックアップ推奨。更新でデータ消去されないことと、更新中の電源断が安全であることは別。
- RMM公式マニュアルの追加確認: 通常ドライブからRAID1を作る場合「データを残すドライブ」を指定し、選択しなかったドライブのデータは削除される。RAID1/RAID5にドライブを追加する場合も1回1台。I46中に別ドライブを抜いたり、追加操作を重ねない。
- 公式URL: Windows firmware https://www.buffalo.jp/support/download/detail/?dl_contents_id=62358 ; Mac firmware https://www.buffalo.jp/support/download/detail/?dl_contents_id=62359 ; manual https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter4= ; manual update FAQ https://www.buffalo.jp/support/faq/detail/2576.html


## TS3030横断診断フロー（共有フォルダーにアクセスできない/障害コード不明時）（2026-12-28）

### 既存記録との関係・データ照合
- 正式NASデータ560件（BUFFALO 61件を含む）とTS3030下書き56件を再取得して確認。今回の成果は新規コードではなく、既存コード・症状別情報を横断して使う診断順序の整理。
- 既存台帳には個別コードの安全手順（RAID/ディスク/移行/初期化/更新）とログ・再構築条件の記録があるが、アクセス不能時にNAS本体・ネットワーク・端末を切り分ける一連のTS3030診断フローは独立していないため追記。
- 正式NASデータ560件・下書き56件は変更しない。

### 公式出典
- BUFFALO「TeraStationにアクセスできない！ネットワークトラブル時にデータを守りつつ対処する方法」: https://www.buffalo.jp/topics/trouble/detail/recovery_0034.html
- BUFFALO「共有フォルダーにアクセスできません（TeraStation）」FAQ ID 7656: https://www.buffalo.jp/support/faq/detail/7656.html
- TS3030ユーザーマニュアル「困ったときは」: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter13=
- TS3030ユーザーマニュアル「ログを管理する」: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter10=
- TS3030ユーザーマニュアル「ドライブをチェックする」: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter4=
- TeraStationドライブチェックFAQ ID 14099（TS3030対象）: https://www.buffalo.jp/support/faq/detail/14099.html
- TS3030 INFO/ERROR FAQ ID 124161806: https://www.buffalo.jp/support/faq/detail/124161806.html

### 推奨診断順序（データ保全優先）
1. **症状と直前操作を記録する。** いつから、全端末か一部端末か、全共有フォルダーか特定フォルダーか、読み取り/書き込みのどちらが不可か、停電・更新・ドライブ交換・RAID操作・設定変更・ネットワーク変更の有無を記録。コードやランプ表示を消す目的の再起動・初期化・ディスク交換を先に行わない。
2. **NAS本体の状態を確認する。** NAS Navigator2で対象機器が検出されるか、表示IPアドレス・エラー・EM/I61等を記録。本体の電源/INFO/ERRORランプ、液晶表示も直接確認。INFO/ERRORが点灯していればDISPLAYボタンで表示内容を確認し、TS3030固有コード表と照合する。
3. **電源・起動状態を分ける。** 電源ランプ消灯なら電源状態/コンセント/ケーブルを確認。電源ランプ点灯でINFO/ERRORなし、NAS Navigator2で検出される場合は、NASのIPアドレスと端末が同一ネットワークにいるかを確認。NAS Navigator2で検出されない場合は、NASの起動状態・EMモード・LAN経路を別々に調べ、データ保全が不明なまま初期化USBやファームウェア再インストールを開始しない。
4. **LAN経路を切り分ける。** NAS・スイッチ/ハブ・ルーター・PCのLANポートのリンクランプ、ケーブルの抜け/爪折れ/断線、ハブの状態を確認。既知正常なケーブル・別ポートで比較する。複数端末が同時にアクセス不可ならNAS/ネットワーク側、一台だけなら端末側のIP・資格情報・セキュリティソフト・SMB設定を優先確認。
5. **NASが見えるが共有フォルダーだけ開けない場合。** IP/ホスト名変更、Windows資格情報、NASユーザー/パスワード、共有フォルダーのアクセス制限、所有者/アクセス許可、SMBプロトコル設定を確認。NAS Navigator2で検出できることだけで共有サービス正常とは判断しない。アクセス権を無差別に緩和したりguestを有効化したりしない。
6. **コード・ログ・ストレージ状態を照合する。** TS3030設定画面の［管理］→［ログ］から該当時刻前後のシステム/管理/ファイル操作ログを確認。ファイル操作ログは内蔵ドライブ上の操作を記録し、USBドライブ操作は対象外。NAS Navigator2の表示、INFO/ERRORコード、ディスク/RAID状態、SMART情報、ログ時刻を一緒に記録し、単一コードだけで故障部品を断定しない。
7. **ドライブチェックは必要条件を確認してから。** TS3030マニュアルはチェック中に共有フォルダーが使えず、数十分～数十時間かかり、電源OFFを禁止。バックアップデバイスとして設定されたドライブにはチェックを実行しないよう記載。I14/I21/I27は対象がそれぞれRAIDアレイ/内蔵ドライブ/USBドライブで異なる。チェックはデータを自動修復することがあるため、障害が進行中・複数ディスク異常・RAID崩壊・データ復旧希望の場合は、安易にチェックや再構築を開始せずサポート/復旧相談を優先する。
8. **復旧後にバックアップを確認する。** アクセス回復だけで完了扱いにせず、最新バックアップの成否・日時・対象・復元可能性を確認。原因が不明な場合はログと状態を保存して継続調査する。

### 直ちに操作を止めて専門窓口へ相談する条件
- RAID崩壊/プール非アクティブ、複数ドライブの異常、再構築中の別ドライブ異常、複数ディスクの脱落、繰り返すドライブ切断、読み取り専用化、データが見えない/共有フォルダーが消えた。
- バックアップがなく、保存データが必要。誤フォーマット・初期化・RAID再作成・完全消去・誤った再同期を行った可能性がある。
- 初期化・完全消去・ファームウェア更新・RAIDマイグレーション・ドライブチェック等の進行中に停止/停電し、現在の状態が不明。
- これらの場合、電源断、ドライブ抜去/順番変更、RAID再構築/再同期、フォーマット、初期化、繰り返し再起動を自己判断で行わない。操作履歴・ドライブベイ/シリアル番号・コード・ログ・バックアップ有無を記録して相談する。

### 診断ロジックの注意
- 「NAS Navigator2で検出できる」と「共有フォルダーが使える」は別判定。
- 「電源/INFO/ERRORランプが正常」と「ディスク/RAIDが正常」は別判定。
- 「ドライブチェック」は単なる読み取りテストではなく、異常時に自動修復を行う機能。障害状況によりリスクが異なる。
- 共有フォルダーへのアクセス不可はNAS故障だけでなく、LANケーブル/ハブ/ルーター/端末IP/資格情報/アクセス権/SMB設定が原因の場合もある。最初からNASの初期化やRAID操作に誘導しない。
- 今回の横断診断フローは公式の一般的な切り分けをTS3030向けに整理したもの。WSS搭載機は出典記事の対象外であり、TS3030の非WSSモデルの手順をWSS搭載NASへ流用しない。
- 新規コード0件。正式NASデータ560件・下書き56件は未変更。


## TS3030複数コード同時表示・RAID障害の組み合わせ診断（2026-12-28）

### 既存データ照合
- 正式NASデータ560件、BUFFALO共通コードのE14/E16/E22/E30/I11/I12/I14/I15/I17/I18/I31/I32/I54を再取得して照合。いずれも既存コードとして存在する。
- TS3030下書きにも個別コードが存在する。新規コード追加なし。今回の成果は単一コード説明だけでは不足する「同時表示時の優先順位・操作停止条件」を横断補足するもの。
- 正式NASデータ560件・下書き56件は変更しない。

### 公式出典
- TS3030 INFO/ERROR FAQ ID 124161806: https://www.buffalo.jp/support/faq/detail/124161806.html
  - I12はRAIDデグレード状態で、E30同時表示の場合はE30の対処を確認するよう明記。
  - E14/E16/E22/E30の機種別手順も記載。
- BUFFALO TeraStation障害FAQ ID 16286（RAID構成別の交換後トラブル、共有アクセス不能の切り分け）: https://www.buffalo.jp/support/faq/detail/16286.html
- TS3030マニュアル「ドライブのモードと管理」: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter4=
- TS3030マニュアル「困ったときは」: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter13=
- BUFFALO公式「液晶画面に表示されたエラー内容の確認/対処方法」: https://www.buffalo.jp/support/other/ts-error.html

### 組み合わせ別の診断優先順位

#### 1. I12（RAIDデグレード）＋E30（ドライブがアレイから除外）
- TS3030公式FAQはI12とE30が同時表示された場合、E30の内容・対処を確認するよう明記。単なる警告ではなく、RAID冗長性が低下し、対象ドライブがアレイから外れている状態として優先度を上げる。
- E30後の再接続で、対象ドライブのステータスランプが赤点滅し、NAS Navigator2にI31が表示された場合に限り、公式手順に従ってFunctionキー操作で再構築を開始する。赤点滅/I31のどちらかが確認できない場合、無条件にFunctionキーを押さず、FAQの交換手順/サポートへ進む。
- 対象ドライブ番号、ベイ、シリアル、RAIDアレイ、他ドライブのSMART/状態、バックアップを先に記録する。別ドライブの抜去、複数台交換、ドライブ順序の入れ替え、フォーマット、RAID削除・再作成をしない。
- I12だけでは故障したドライブ番号は分からない。I12+E30でもE30の表示と機種の手順に従い、別のエラーコードがあれば併記する。

#### 2. I11（不良セクター警告）＋I12/E30/I18（デグレード/除外/再構築）
- I11はTS3030公式FAQで不良セクターが危険域に達する可能性があるとしてドライブ交換を案内する。I12/E30/I18等と同時に現れた場合、単独のI11よりもストレージ全体のリスクが高い可能性があるため、他ドライブの状態・RAIDレベル・バックアップを確認する。
- I18が表示されている場合はRAID修復中。修復中の別ドライブ交換・抜去・別の再構築操作を重ねない。I11やE30が追加表示された、別ドライブにも異常が出た、再構築が停止/失敗した場合は、ユーザー自身で追加交換を続けずサポート/データ復旧を優先する。
- I11があるから直ちにドライブチェックを行う、またはI18中だから別ドライブも予防交換する、という判断はしない。チェックはファイルシステム修復を伴い、再構築は残存ドライブに負荷をかける。状態・バックアップを踏まえて手順を選ぶ。

#### 3. E14（RAIDアレイをマウントできない）＋E16（ドライブが見つからない）
- TS3030 FAQでは、購入後初めて電源を入れたときにE14が出た場合、電源OFF後にすべてのドライブを順に正しく取り付け直す手順を示す。E16についても、電源OFF後のカートリッジ再装着を案内。
- ただし「初回起動時」という条件を外して、稼働中/既存データありの障害に対して全ドライブを一斉に抜き差しする案内に転用しない。過去に正常稼働していたNASでE14/E16が出た場合、最後に正常だった時点、ドライブ番号、抜去/交換履歴、RAID状態、複数コードを記録し、ベイ順・元のドライブを保持してサポートへ確認する。
- RAIDアレイのチェックはTS3030 FAQにある対処候補だが、バックアップがなくデータが必要、複数ドライブ異常、RAID崩壊、物理故障疑いの場合はチェックを始める前に復旧可否を確認する。

#### 4. E22（ドライブのマウント失敗）＋I12/E30/複数ドライブ異常
- E22のTS3030 FAQには、交換直後なら接続し直し、交換直後でなければフォーマット/再起動等の手順が記載される。しかし、I12/E30や複数ドライブ異常が併発しデータが必要な場合、フォーマットはデータ消失を招く可能性があるため、コード文だけを見て実行させない。
- 交換直後か、対象ドライブ、RAID状態、バックアップ、対象ディスクのデータ復旧要否を確認する。データ保全が最優先ならフォーマット・RAID再構成・初期化を止め、メーカー/復旧相談へ進む。

#### 5. I14（RAIDアレイチェック中）＋E14/アクセス不能
- I14はRAIDアレイのファイルシステム破損をチェック・修復している状態。チェック中はTeraStationへアクセスできない。
- I14が実行中なら同じチェックを重ねて開始しない。進行中のチェックを中断する目的の電源断・ドライブ抜去を行わない。完了後に新しいエラーコードとRAID状態を再確認する。
- I14とE14の同時表示だけでディスク故障を確定しない。I14の処理対象とE14の対象アレイ、開始契機、ログを照合する。

#### 6. I54（バックアップタスク失敗）＋RAID障害
- I54はバックアップ失敗を示す。バックアップタスクが失敗した状態を「バックアップ済み」と扱わない。
- I12/E30/I11/I18等と併発した場合、最新バックアップの日時・対象・完了ログ・復元可能性を確認する。障害中のNASにバックアップ処理を何度も再実行して負荷をかける前に、保存先・容量・通信・タスクログを確認する。
- バックアップが唯一の復旧手段であるか不明なら、ドライブ交換/RAID操作より先にバックアップ状態を確認し、失敗が続く場合は復旧相談を優先する。

### RAIDレベルに関する誤案内防止
- TS3030マニュアルでは、RAID6は4台構成で2台分のパリティを持ち、2台故障まで交換による復旧が可能と説明。一方、3台以上故障ではデータ復旧できない。RAID5/RAID1等は耐障害台数・復旧条件が異なる。
- RAID6の「2台まで」は正常なRAID構成・所定の交換手順を前提とする仕様説明であり、任意の2台を抜いてよい/2台目も安全に交換できるという意味ではない。障害の同時性、リビルド中の追加障害、ドライブの認識状態によりリスクが異なる。
- RAID5/RAID1/RAID6のどれかを確認する前に「あと何台交換できる」と案内しない。モデル（TS3230DN/TS3430DN/RN）、RAIDモード、アレイごとのドライブ構成を確認する。
- 交換後のRAID再構築中は保護能力が通常状態に戻るまで低下する。再構築中に別ドライブの警告が出た場合は、独断で追加交換・再構築を開始しない。

### 下書きの安全性ギャップ
- 既存TS3030 I12下書きは「E30が同時に表示されている場合はエラー内容を確認」とFAQを転記しているが、E30とI31の条件付きFunction操作、対象ドライブ特定、再構築中の別ドライブ操作禁止、バックアップ確認が不足。
- E14/E16下書きは公式FAQの手順を転記しているが、E14は「購入後初めて電源を入れたとき」の条件を目立たせ、稼働中の既存データ環境へ無条件に全ドライブ再装着を促さない説明を補う必要。
- E22下書きはフォーマット/再構成が対処候補として列挙されているが、I12/E30/複数ドライブ異常/データ復旧希望がある場合の実行停止条件を先に表示する必要。
- I11/I18/I54下書きは単独コードの説明に留まるため、複数コード同時発生時の優先順位と「バックアップ失敗をバックアップ成功と見なさない」注意が必要。
- 今回の調査では新規コード0件。正式NASデータ560件・下書き56件は変更していない。調査結果は台帳にのみ保存。


### 2026-12-28 追加照合：BUFFALO公式FAQの交換後E14事例とRAID別の限界
- BUFFALO FAQ ID 16286（2026-12-17更新）は「HDD交換後、他のHDDも故障した／NAS Navigator2にE14」としてRAID別の復旧可能性を明示。RAID6は2台故障まで交換による復旧が可能、3台以上は復旧不可。RAID5/RAID1で複数故障した場合はFAQ上、RAID削除・新HDD取付・フォーマット・再作成の案内となり、データ復旧はできない（復旧業者で可能性がある場合はある）と記載。
- このFAQは交換後に追加ドライブ障害が起きる具体的な複合障害を扱うため、単一コード表だけでは表現できない重要な診断シナリオ。E14表示だけでRAID6と決めず、型番・実際のRAIDモード・アレイ構成・交換履歴・対象ドライブを確認する。
- FAQに記載されるRAID削除/フォーマット/再作成はデータを保持する復旧策ではない。ユーザーがデータ復旧を希望する場合は実行を案内せず、追加操作を停止して専門窓口/復旧業者へ相談する。復旧不要で再構築を受け入れる場合に限り、バックアップと対象アレイを確認して機種別手順を案内する。
- RAID10は「任意の2台故障まで安全」と一般化しない。RAID10はミラーの組み合わせに依存するため、同じミラーペアの両方が故障するとデータを失う可能性がある。TS3030のRAID10説明もモデル/構成の公式マニュアルに限定し、故障したベイの組み合わせを確認せず許容台数を断定しない。
- 公式FAQ: https://www.buffalo.jp/support/faq/detail/16286.html （更新2026-12-17）
- TS3030 RAIDモード説明: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter4=
- 今回も新規コード0件。正式NASデータ560件・下書き56件は未変更。


### 2026-12-28 追加確認：RAID一般FAQの適用範囲と誤一般化防止
- BUFFALO FAQ ID 16286（更新2026-12-17）は、RAID6の2台故障/3台以上故障、RAID5/RAID1の複数故障後の扱いを説明する一方、ページの対象商品欄は別途確認が必要。TS3030に適用できるかは型番別の対象商品一覧とTS3030マニュアルの両方で照合し、対象外モデルの記述をそのまま移植しない。
- BUFFALO FAQ ID 10800（更新2026-10-08）は一般的なRAID容量・構成概要、FAQ ID 5163はRAIDモード別の耐障害性の一般説明。RAID5は1台、RAID6は2台までの故障耐性を説明するが、これは通常状態の理論上の冗長性であり、故障ドライブの特定・同時性・再構築中の状態・コントローラ/ファイルシステム障害を無視した安全保証ではない。
- RAID10は「1台故障なら復旧可能」という一般説明だけで、同じミラーペアの複数故障の個別条件までは当該参照資料から確認できていない。したがって「同じミラーペアの両方が故障すると失われる可能性」という構造上の注意は一般論として別途検証対象にし、TS3030の確定対処手順としては登録しない。構成図・アレイ情報がないままRAID10の許容故障台数を断定しない。
- 一般RAID資料: https://www.buffalo.jp/support/faq/detail/10800.html ; https://www.buffalo.jp/support/faq/detail/5163.html
- FAQ 16286: https://www.buffalo.jp/support/faq/detail/16286.html
- FAQの更新日が新しくても、対象型番・シリーズがTS3030であることを自動的に意味しない。今後の候補化時に対象商品一覧を必ず保存する。


## TS3030コード横断監査：認証・容量・ログ・フェイルオーバーの誤診防止（2026-12-28）

### 照合範囲と既存データ
- 最新の正式NASデータを再取得し、全560件中BUFFALO 61件を確認。TS3030下書き56件も再取得した。正式データ・下書きとも変更しない。
- 今回の対象コードI65/I66/I70/I72/I78/I78-1/I78-2/I78-3/I49/E27/I33/I54は、TS3030下書きまたはBUFFALO既存正式コード表に存在する。新規コード候補は0件。
- 今回はコード追加ではなく、複数原因・複数ログの切り分けと、既存レコードに追記すべき条件の監査。

### 1. I78親コードと枝番の意味を分離
- TS3030公式FAQ ID124162210では、I78はログイン失敗回数またはファイル操作が一定の数/サイズを超えたときに表示される包括的な通知。ダッシュボードで具体的な内容を確認する。I78表示はダッシュボードの［クリア］で非表示にできるが、原因確認前に消去を促さない。
- TS3030公式FAQ ID124161806とマニュアルでは、I78-1は異常なファイル操作、I78-2は特定ユーザーのログイン失敗、I78-3は特定IPアドレスのログイン失敗。枝番別にファイル操作ログ・ブロックユーザー・ブロックIPを確認する。
- 公式FAQ ID124162406では、FW2.10で不正ログインブロック機能が追加され、既定で有効。一定回数のログイン失敗でI78-2/I78-3が通知される。本人がログイン操作していないのに通知される場合、Windowsが保存済み資格情報でSMB接続を自動試行することが原因の可能性がある。
- したがってI78を見ただけで「外部から侵入された」と断定しない。枝番、ダッシュボード詳細、時刻、送信元IP、対象ユーザー、ファイル操作ログ、Windows資格情報/接続先を照合する。疑わしいファイル操作がある場合は、ログを保全して管理者のセキュリティー対応を優先し、安易にログ削除や検知解除をしない。
- ファイル操作ログは内蔵ドライブへの操作を記録し、USBドライブへのファイル操作は記録しない。ログがないことだけでUSB上の操作や不正アクセスを否定しない。

### 2. I65/I66の容量診断は対象領域を特定
- TS3030マニュアルではI65は設定した空き容量しきい値以下、I66は空き容量が全容量の1%以下。空き容量警告設定は内蔵ドライブ、RAIDアレイ、LVMボリュームに有効。
- 同マニュアルは、LVMを有効にした領域にiSCSIボリュームを作成するとI65が通知される場合があると明記。したがってI65を共有フォルダーの容量不足と決めつけず、対象のストレージ領域、LVM/iSCSI、警告しきい値、実際の空き容量を確認する。
- I66は極端な容量不足の警告として扱い、共有データの削除を即案内しない。容量を占有する共有フォルダー、スナップショット/バックアップ、iSCSI領域、ログ等を確認し、削除前にデータ所有者・保持要件・バックアップを確認する。

### 3. I70/I71/I72はログ容量と保存先変更を別々に診断
- TS3030マニュアルChapter10では、I70はファイル操作ログ保存先の空き容量不足。空き容量がなくなると古いログから自動削除される。I71はその不足により古いログが削除された通知。I72は保存先共有フォルダー/ドライブ領域の変更等に伴い、保存先がシステム領域へ自動変更された通知。
- I70/I71発生時は、ログが消える前に必要なログを外部へ保全し、保存先容量とアーカイブ規則を確認する。単純に「ログを全部削除」と案内しない。
- I72発生時は、ログ保存先設定が意図せず変更されていないか、保存先共有フォルダーやRMMによる領域変更履歴を確認し、ログ保存先・アーカイブ規則を再設定する。I70の容量不足対処と混同しない。
- ファイル操作ログはUSBドライブ操作を記録しない点を、I78-1の調査でも共通の制約として明示する。

### 4. I49/E27のフェイルオーバーはネットワーク経路を先に確認
- BUFFALO公式TeraStationマニュアルでは、I49はバックアップ機からメイン機が一定時間確認できず切替が発生した状態、E27はバックアップ機が見つからない状態として説明される。ネットワーク障害でも発生し得る。サービスIPアドレスの引き継ぎ失敗やIPアドレス競合もあり得る。
- したがってI49/E27だけでNAS本体やディスクの故障と断定しない。メイン機・バックアップ機双方の電源/稼働状態、LANリンク、スイッチ/ルーター、各IPアドレス、サービスIP、同一セグメント/経路、双方のイベントログを同じ時刻で比較する。
- フェイルオーバー構成を解除・再設定する前に、どちらが現在の稼働系か、最新データがどちらにあるか、同期状態を確認する。I33（レプリケーション/同期失敗）を伴う場合は、同期方向・データ差分・上書き対象を確認し、安易な再同期を開始しない。

### 5. I54バックアップ失敗は成功扱い禁止・適用型番を確認
- BUFFALO公式FAQ ID8423はI54の原因候補として、バックアップ中の通信切断やバックアップ先（USB HDD/TeraStation）の接続不良等を挙げ、タスク設定・バックアップログで切り分ける。
- ただしFAQの対象商品一覧はシリーズごとに異なるため、TS3030へ個別手順を適用する前に対象商品欄を確認する。TS3030固有の手順が確認できない場合は、一般的な切り分け項目としてのみ参照する。
- I54が出たバックアップは成功済みとみなさない。タスク結果、バックアップログ、保存先の到達性/容量、最後に成功した日時、対象範囲、復元テストの有無を確認する。I12/E30/I18等のRAID障害と同時なら、NASへの負荷を増やす再実行を繰り返さず、データ保全を優先する。

### 今回の監査結論
- 新規コード候補0件。既存コードの説明補強・複合診断シナリオのみ。
- 優先補強対象は、I78（親通知と枝番、Windows自動SMB接続の可能性）、I65（LVM/iSCSI条件）、I70/I71/I72（ログ保全と保存先変更）、I49/E27（ネットワーク/サービスIP切り分け）。
- 正式NASデータ560件・下書き56件は未変更。調査結果は本台帳にのみ保存。
- 公式出典：
  - TS3030 INFO/ERROR FAQ: https://www.buffalo.jp/support/faq/detail/124161806.html
  - I78親通知 FAQ: https://www.buffalo.jp/support/faq/detail/124162210.html
  - I78-2/I78-3とWindows自動ログイン FAQ: https://www.buffalo.jp/support/faq/detail/124162406.html
  - TS3030マニュアル（ログ）: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter10=
  - TS3030マニュアル（容量警告/LVM）: https://www.buffalo.jp/s3/guide/ts3030/jp/99/ja/index.html?Chapter4=
  - BUFFALO I54バックアップ失敗 FAQ: https://www.buffalo.jp/support/faq/detail/8423.html
  - BUFFALOフェイルオーバー説明: https://www.buffalo.jp/s3/guide/ts/02/ja/mobile_main.html?Chapter5=


## Synology・QNAP・ASUSTORの複合状態診断（2026-12-28）

### 既存データとの照合
- 最新の `data/nas/knowledge.json` は全560件。manufacturer完全一致でSynology 0件、QNAP 0件、ASUSTOR 0件を確認。既存NAS正式データはBUFFALO 61件、I-O DATA 499件で構成される。
- `data/nas/knowledge-drafts.json` は56件で、今回確認した下書きはBUFFALO TS3030由来。Synology/QNAP/ASUSTORの正式レコード・下書きに重複するコードは今回の対象範囲にはない。
- 今回はコード表の新規採番ではなく、各社公式管理画面の状態名・ログ・ディスク診断を組み合わせる複合診断フローを調査。正式NASデータ560件・下書き56件は変更しない。

### 1. Synology：System Partition Failed と Storage Pool/Volume 状態の優先順位
- Synology公式Knowledge Center「The system partition has degraded or crashed」（最終更新2026-12-09）では、System partition degradedは一部ドライブのシステムパーティションにアクセスできないが、少なくとも1台は正常で、システムパーティションのRAID1ミラーは縮退状態。System partition crashedは全ドライブのシステムパーティションがアクセス不能で、DSMへアクセスできない場合がある。
- Storage Managerの全体Health表示は、複数異常がある場合、Storage space（volume/storage pool）→SSD Cache→system partitionの順で優先表示される。従って、画面上の単一の総合ステータスだけで他の異常がないと判断せず、Storage Manager Overview、Storage Pool、Volume、HDD/SSD、SSD Cacheを個別に確認する。
- HDD/SSDのAllocation status「System Partition Failed」はディスクのシステムパーティションにアクセスできない状態、「Crashed」はストレージプールからドライブが除外された状態、「Deactivated」はドライブが無効化された状態。Drive Health status（Healthy/Warning/Critical/Failing/Access Error）とは別軸で記録する。
- System partition degradedで修復を行う場合も、他の緊急問題があれば画面上のより優先度の高い指示を先に確認する。複数の故障ドライブは一台ずつ修復完了を待って処理する。System partition crashedはバックアップ後のDSM再インストール手順が示されるが、データ保全・プール状態を確認せず初期化/再インストールを案内しない。
- Volume read-onlyは、機能互換性（WriteOnce/immutable snapshot等）とハードウェア/ドライブ/ファイルシステム異常の双方が原因候補。read-onlyだけでディスク故障と断定せず、DSM/モデル間の機能互換性、Drive health、Pool/Volume状態、異常終了履歴を分けて確認する。Synologyはvolume crashが未修正のデータ破損を伴う場合、データが読める場合は先に別媒体へバックアップし、読めない場合はデータ復旧相談を案内している。
- 公式資料：
  - System partition degraded/crashed（更新2026-12-09）: https://kb.synology.com/en-ca/DSM/tutorial/What_to_do_when_system_partition_failed
  - Drive abnormal statuses: https://kb.synology.com/en-global/DSM/tutorial/Drive_in_abnormal_statuses
  - Volume read-only: https://kb.synology.com/en-ca/DSM/tutorial/What_to_do_when_volume_is_read_only
  - Volume crashed: https://kb.synology.com/en-af/DSM/tutorial/What_do_I_do_when_a_volume_crashes
  - Storage Manager overview/status priority: https://kb.synology.com/en-br/DSM/help/DSM/StorageManager/overview?version=6

### 2. QNAP：RAID group Error/Inactive と物理切断・故障を区別
- QTS 6.1公式ガイドでは、複数ディスクがRAID groupから取り外された/切断された場合、RAID groupはError、関連Volume/Storage PoolはInactiveとなり、Volume/LUNのデータへアクセスできなくなる。
- QNAPの「Recover RAID」は一時的な切断後に元のディスクを再接続した場合の回復機能であり、ディスク自体の故障には使えない。再接続する場合は必ず元のドライブベイへ戻す。従ってRAID group Error/Pool Inactiveの組み合わせでは、まず物理切断・エンクロージャ接続・元ベイ情報・ディスクの認識状態を調べ、ディスク故障と一時切断を区別する。故障ディスクへRecover RAIDを適用しない。
- RAID group Degradedは、故障台数がRAID方式の許容範囲内でデータアクセス可能な状態。Rebuildingは再構築中。Read-OnlyはRAID groupがNot Activeとなった状態で、Volume/LUNから一部データを救出できる可能性がある。これらは同じ「警告」ではなく、アクセス可能性・操作可否が異なる。
- Storage PoolのWarning (Space Low)/(Threshold Reached)はディスク故障ではなく容量警告。空き容量不足はデータ保存、Snapshot、アプリケーションサービスに影響するため、Pool容量とVolume/LUNの使用量、Snapshot、アプリ領域を確認する。容量警告とRAID Degradedが同時なら両方を別々に扱い、容量を空けるための一括削除を先に案内しない。
- Disk HealthのSMART WarningとDisk Access History (I/O) Errorは別情報。SMARTがWarningでも直ちに物理故障を確定せず、I/O ErrorやRAID状態、Bad Block、温度、ディスクモデル/ファームウェアを合わせる。QTSのTLER/ERC設定は、ドライブの読み書きエラー回復待ちをQTSが故障と誤認しRAID rebuildを始める可能性に関係するが、一般ユーザーに無条件変更させず、対応ディスク・QNAPサポートと照合する。
- 公式資料：
  - QTS 6.1 RAID group Error recovery: https://docs.qnap.com/operating-system/qts/6.1.x/en-us/recovering-a-raid-group-with-an-error-status-7E19C750.html
  - QTS 6.1 RAID group Degraded recovery: https://docs.qnap.com/operating-system/qts/6.1.x/en-us/recovering-a-raid-group-with-a-degraded-status-BCD7BE1D.html
  - QTS 6.1 Storage Pool status: https://docs.qnap.com/operating-system/qts/6.1.x/en-us/storage-pool-status-4469DFB5.html
  - QTS 6.1 Disk health: https://docs.qnap.com/operating-system/qts/6.1.x/en-us/disk-health-63ACC54A.html
  - QTS 6.1 Disk/device settings (TLER/ERC): https://docs.qnap.com/operating-system/qts/6.1.x/en-us/disk-and-device-global-settings-E1C221D2.html

### 3. ASUSTOR：Volume Degraded と Dr. ASUSTOR Health Record を組み合わせる
- ASUSTOR公式Knowledge Base（2025-12-08）はVolume Degradedの原因として、HDD故障、ドライブ切断/装着不良、不良セクター・読み書きエラー、RAID再構築の中断/失敗を挙げる。従ってDegraded表示だけでディスク単体故障と断定せず、Storage Manager > Volumeの状態とDriveの個別状態、イベント発生時刻、直前の再構築/交換履歴を照合する。
- Dr. ASUSTORのHealth RecordはSystem Informationから出力し、System events、NAS kernel messages、Basic settingsを含む暗号化レポート。ディスク異常・Volume Degraded・再構築中断が重なった場合、ADM画面の状態だけで判断せず、Health RecordのSystem eventsとKernel messagesを時刻で照合する。
- Health Recordの展開パスワードはNASシリアル番号末尾6桁と公式FAQに記載される。レポートには機器設定情報が含まれるため、公開掲示板や第三者へ無加工で共有せず、正規サポート窓口に限って安全に扱う。
- ASUSTOR公式資料は、Degraded要因を列挙するが、各要因を単一コードに一意対応させる診断表までは示していない。したがって、HDD故障・接触・セクターエラー・再構築中断のいずれかを確定するには、Drive状態/SMART/ログ/実際のRAID状態が必要。
- 公式資料：
  - Why is the volume status degraded?（2025-12-08）: https://www.asustor.com/en-gb/knowledge/detail/?group_id=1503&id=
  - Where is the ADM Health Record?: https://support.asustor.com/knowledgebase.php?article=21

### 4. 3社共通の複合診断パターンと安全停止条件
1. **Pool/Volume Degraded + Disk Warning/Critical/Abnormal**：RAIDの冗長性低下とディスクの個別状態を別々に記録し、対象ベイ/シリアル/RAID groupを特定する。再構築中の追加交換を避け、SMART・I/O・イベントログを同時刻で照合する。
2. **Pool/RAID Error or Inactive + 複数Disk Missing/Disconnected**：一時切断か物理故障かを先に分ける。QNAPのRecover RAIDは一時切断後の元ベイ再接続に限定され、故障ディスクには適用しない。Synology/ASUSTORにも同じ手順を流用しない。
3. **Volume Read-Only/Crashed + Drive status apparently Healthy**：ディスクSMARTが正常でもファイルシステム、メタデータ、機能互換性、異常終了、メモリ等の問題を除外できない。読み取り可能なら書き込み・修復・再作成より先に別媒体へバックアップ。読み取り不能/Pool Crashedはサポート・復旧相談を優先。
4. **Pool Space Low + Snapshot/LUN/App service errors**：物理ディスク交換ではなく容量/割当/スナップショット/シンプロビジョニング側を調べる。容量不足とディスク故障が併発していないか別軸で確認する。
5. **System Partition Failed + Pool/Volume Degraded**：システムパーティション状態をデータVolume状態と混同しない。SynologyではStorage Managerの優先表示順も確認し、全体Healthだけで他の異常を見落とさない。
6. **Degraded + Rebuilding interrupted/failed**：最後に正常だった時刻、停電/強制終了、接続抜け、再構築の進捗・失敗ログを記録する。繰り返し再構築、初期化、フォーマット、別ドライブ抜去を自己判断で重ねない。
- どのメーカーでも、Pool/Volume Crashed、Read-Only、複数ドライブ異常、データが読めない、再構築中に追加異常、バックアップなしでデータが必要、ディスクの元ベイ/順番が不明な場合は、初期化・再作成・フォーマット・強制修復・ドライブ順変更を停止する。
- メーカー共通の「コード番号」を創作しない。Synology/QNAP/ASUSTORは管理画面の状態名やイベント/Kernelログが中心であり、状態名をBUFFALOのE/Iコード体系へ変換しない。

### 今回の監査結論
- 新規正式コード候補0件（3社の正式登録が現在0件のため、今回は状態名/診断フロー候補）。
- 重要な不足は、SynologyのシステムパーティションとデータVolumeの状態分離、QNAPの一時切断と故障ディスクの区別、ASUSTORのHealth Recordを用いたイベント/Kernelログ相関。
- 正式NASデータ560件・下書き56件は未変更。調査結果は台帳にのみ保存。


## 3社の具体的なログ文字列・ディスク異常通知の追加調査（2026-12-28）

### 既存データ照合
- 調査開始時点でNAS正式データ560件、下書き56件。Synology/QNAP/ASUSTORの正式登録はmanufacturer完全一致で各0件。今回もコードを創作せず、公式資料に記載された画面表示・ログ表現・診断条件を候補として整理する。
- 正式NASデータ560件・下書き56件は変更しない。新規正式コード候補0件。

### 1. Synology：I/Oエラー・抜き差しログはドライブ本体かスロットかを示す手掛かり
- Synology公式Knowledge Center「Drive errors occurred, but I am not sure if they resulted from the drives or the drive slots. How do I check?」（2026-09-30更新、DSM 7/旧DSM対象）は、次の症状を明示する。
  - Drive status: 'Drive slot disabled' / 'Cannot be detected by controller'
  - Logs: 手動操作なしに繰り返す 'I/O errors'、'drive plugged in'、'drive plugged out'
  - Notifications: 'I/O command timeouts'、ドライブ再接続、ドライブアクセスエラー
- これらはドライブ本体とドライブスロットの双方で起こり得る不安定接続の兆候であり、単独でHDD故障確定とはしない。
- DSM 7.2以上はLog Center > Logs > Drives、DSM 7.1以下はStorage Manager > HDD/SSD > Logsでドライブログを確認する。
- 複数ベイ機でドライブとスロットの切り分けを行う公式手順は、すべてのStorage Pool/VolumeがHealthyであることが前提。電源を切り、疑わしいドライブを空きスロットへ移すか、正常ドライブと交換し、問題がドライブについて移動するかスロットに残るかを見る。Pool/VolumeがHealthyでない場合、このクロステストを実施せず画面の指示・サポートへ進む。RAID Degraded/Rebuilding中のドライブ移動を一般手順として案内しない。
- 具体的な検索キーワード候補：'Drive slot disabled'、'Cannot be detected by controller'、'I/O errors'、'drive plugged in'、'drive plugged out'、'I/O command timeouts'。これらはログ表現であり、独立したSynology共通エラーコードではない。
- 公式出典：https://kb.synology.com/en-global/DSM/tutorial/How_do_I_know_whether_the_problem_is_with_my_Synology_NAS_or_drive_when_drive_errors_occur

### 2. QNAP：SMART WarningとDisk Access History (I/O) Errorは別の診断軸
- QTS 5.2公式ガイドでは、ディスクの「正常性状態」と「状態（動作状態）」を別に表示する。
  - 正常性状態 '良好'：ディスク正常。
  - '警告'：SMARTエラーを検出。完全なSMARTテストとディスクスキャンを実施するよう説明。
  - 'エラー'：I/Oエラーを検出。公式ガイドはディスク交換を指示。
  - 動作状態 '準備完了'、'移行中'、'再構築中'、'削除中'、'不良ブロックスキャン中'、'安全消去'、'非アクティブ'は、正常性状態とは別の進行/接続状態。
- 'Disk Access History (I/O)'も別項目で、'Good'はQTSがI/Oエラーを検出していない、'Error'は1件以上のI/Oエラーを検出した状態。SMART WarningとI/O Errorを同じ「ディスク故障コード」にまとめない。
- Disk Informationにはディスク温度（SMARTから取得）、現在/最大接続速度、モデル、シリアル等も含まれる。複合診断ではディスクベイ、型番、シリアル、温度、接続速度、SMART、I/O履歴、RAID状態を同じ時刻軸で記録する。
- 公式QTS 5.2日本語資料に基づく検索用語：'SMARTエラー'、'I/Oエラー'、'Disk Access History (I/O)'、'再構築中'、'非アクティブ'、'不良ブロックスキャン中'。これらは状態名/表示名であり、固有の通知番号とは区別する。
- 公式出典：
  - ディスク状態（QTS 5.2日本語）: https://docs.qnap.com/operating-system/qts/5.2.x/ja-jp/%E3%83%87%E3%82%A3%E3%82%B9%E3%82%AF%E3%81%AE%E7%8A%B6%E6%85%8B-A5ED039.html
  - Disk information (QTS 5.2): https://docs.qnap.com/operating-system/qts/5.2.x/en-us/disk-information-F42ACC3D.html

### 3. ASUSTOR：赤色LEDは単一のディスク故障通知ではない
- ASUSTOR公式FAQ「Why is there a red light on my NAS unit?」（2025-12-08）は、赤色LEDのシナリオを少なくとも次のように分ける。
  1. HDDエラーでVolume RAIDがDegraded：システム状態LED（円柱アイコン）が赤/緑点滅し、通常は該当ディスクトレイLEDも赤。ADM > Storage Manager > Volumeで状態を確認。
  2. NASハードウェアエラー：電源ボタンLEDまたはシステム状態LEDが赤。ADM > System Information > Logでイベントを確認。
  3. S3スリープ/LED Night Mode：橙色表示であり、赤色エラーと取り違えない。
- よって「NASの赤ランプ」だけでHDD交換を案内しない。LEDの位置・点灯/点滅色、該当トレイLED、Volume状態、System Information > Logを一緒に確認する。
- 公式出典：https://www.asustor.com/en-gb/knowledge/detail/?group_id=1502&id=

### 4. ASUSTOR：ファイルアクセスログは初期状態で無効
- ASUSTOR公式FAQ「How to know if the file has been accessed」（2025-10-15）は、File Access Logが既定で無効であると明記。ADM > System Information > Log > Preferenceで有効化し、Archiveタブで保存先を指定し、監視対象プロトコルを選ぶ。
- 従って、ログが見つからない場合、ログ機能が事前に有効だったか、対象プロトコルが選択されていたか、保存先/保存期間が適切かを確認する。無効だった期間のアクセス履歴を後から完全に復元できるとは扱わない。
- System Log / Connection Log / File Access Logは目的が異なる。ログ保存前に発生したアクセスをFile Access Logが記録していたと仮定しない。必要なら今後の監査目的で設定するが、設定変更は保存先容量とプライバシー/保持方針を確認してから行う。
- 公式出典：https://www.asustor.com/en-gb/knowledge/detail?group_id=512&id=

### 5. ASUSTOR：ログの実例とHealth Recordの扱い
- ADM公式ユーザーガイドのログ例には、'[System] "ADM" login failure from IP "..." detected.'、'[Internal Backup] Task "..." is finished/has started'、'[EZ-Connect] Service started'等が示される。これらはログ本文の例であり、全モデル/ADMバージョンで固定されたエラーコードではない。
- System Logはシステムイベント、Connection Logは接続イベント、File Access Logはファイルアクセスを記録する。Syslogサーバーへの転送機能も記載される。
- Health RecordはSystem events、NAS kernel messages、Basic settingsを含む暗号化レポート。展開パスワードはNASシリアル番号末尾6桁と公式FAQに記載されるため、レポートは機密情報として扱い、一般公開や不特定第三者への共有を避ける。ここではパスワード規則をユーザー向け操作手順としてむやみに露出させない。
- 公式出典：
  - ADM 5.0日本語ユーザーガイド（ログ）: https://downloadgb.asustor.com/download/docs/User_Guide/ADM50/ASUSTOR_NAS_USER_GUIDE_JPN_5.0.0.0920.pdf
  - ADM Health Record: https://hesk.asustor.com/knowledgebase.php?article=21

### 6. 3社共通のログ診断に必要な記録項目
- 発生日時とタイムゾーン、NAS型番/OS・ファームウェア、ログ種別、イベント本文の原文、対象ドライブ番号/ベイ/シリアル、RAID/Pool/Volume状態、SMART、I/O履歴、温度、接続速度、直前の停電/再起動/更新/交換/拡張操作を一組で記録する。
- ログ文字列があるだけで原因を確定せず、ドライブ本体・ベイ/バックプレーン・SAS/SATA/USBケーブル・拡張筐体・電源経路・ファームウェアを候補として分離する。
- Pool/VolumeがDegraded/Inactive/Crashed、Read-Only、Rebuilding中、複数ドライブ異常、データ復旧が必要な状態では、Synology公式のHealthy前提クロステストを含め、ドライブ移動・交換・抜き差しを一般案内しない。
- メーカー間で同じ「I/O error」表記があっても、イベントIDや原因コードが共通とは限らない。ログ原文・OSバージョン・機種を保持し、共通コードへ正規化しない。

### 今回の監査結論
- 新規正式コード候補0件。検索用の具体的な文字列・状態表示は得られたが、現段階では独立したエラー番号ではない。
- 追加候補として有用なのは、Synologyのドライブ/スロット切り分けログ、QNAPのSMARTとI/O履歴の分離、ASUSTORのLED状態とFile Access Log初期無効の注意。
- 正式NASデータ560件・下書き56件は未変更。調査結果は本台帳にのみ保存。


## Synology・QNAP・ASUSTORの具体的な障害事例と復旧判断（2026-12-28）

### 既存データとの照合
- NAS正式データ560件、下書き56件。Synology/QNAP/ASUSTORの正式登録は各0件。既存のBUFFALO/I-O DATA情報と混同しないよう、メーカー固有の症状・復旧条件として整理。
- 今回も正式データ・下書きは変更しない。新規正式コード候補0件。FAQで得られたのは主に障害事例と復旧判断であり、固有の数値コードではない。

### 1. Synology：Volume Read-onlyは機能互換性とハードウェア障害を分ける
- DSM 7系/Enterprise (PAS)公式記事（2026-09-30更新）は、Read-onlyの原因を少なくとも2系統に分ける。
  - 機能互換性：他のSynology機から移行したVolumeにWriteOnceやimmutable snapshots等、現在のOS/機種で未対応の機能がある場合。データ破損を意味するとは限らず、OS更新や互換機への移行を検討。
  - ハードウェア異常：ドライブまたはファイルシステム障害。Volume crashを伴う場合があり、早急なデータ保護が必要。
- ハードウェア起因の場合、公式手順はFile Stationで別Volumeまたは外部ストレージへデータを退避してからRead-only Volumeを削除・再作成する流れ。削除/再作成はデータを失う操作なので、バックアップ確認前に実行させない。
- Volume crash公式記事（2026-09-29更新）は、データが読める場合はシステムを不用意に停止せず、クライアントPC等へバックアップ後にStorage Pool/Volumeを再作成し復元する流れ。データが読めない場合はデータ復旧業者への相談を案内。Crash状態を通常のRepair操作で直せると誤案内しない。
- Volume crash原因公式記事は、RAID許容数を超えたドライブの脱落/誤抜去、SSD read-write cacheのCrash/不適切なUnmount、非互換ドライブ、停電等による過剰なファイルシステムエラー、非Synology/故障メモリ、非対応Btrfs移行を列挙。ドライブだけに原因を決めつけない。
- 検索候補：Volume Read-only、Volume crashed、WriteOnce、immutable snapshots、SSD read-write cache、Btrfs。状態名/機能名であり、共通エラーコードではない。
- 公式出典：
  - Read-only: https://kb.synology.com/en-sg/DSM/tutorial/What_to_do_when_volume_is_read_only
  - Volume crashed: https://kb.synology.com/en-uk/DSM/tutorial/What_do_I_do_when_a_volume_crashes
  - Crash causes: https://kb.synology.com/en-ph/DSM/tutorial/What_are_the_reasons_of_volume_crash

### 2. QNAP：Disk Dropはディスク本体故障とは限らない
- QNAP公式FAQ（2026-10-02更新）は、Disk I/O Error / Disk Plugged Out / RAID Degraded / Disk disconnectedの発生原因候補として、HDD/SSD本体だけでなく、トレイ、ベイ、バックプレーン、SATA/SAS/NVMe接続、Controller/HBA、拡張筐体、電源、互換性/ファームウェアを挙げる。
- QuLog Center > System Event LogでDisk disconnected、Disk I/O error、RAID degraded、SMART warning、Expansion enclosure disconnected等の同時刻イベントを確認。Storage & Snapshots > Disks/VJBODではSMART、温度、Reallocated/Pending/Uncorrectable Sectorを照合する。
- GUIにアクセスできる場合は再起動前にHelpdesk > Diagnostic Tool > Download Logsで診断ZIPを保存。時刻を正確に記録し、kernel/storageログと突合する。
- RAIDが安定し、他のメンバーに異常がなく、バックアップ済みの場合に限りComplete SMART Test/Bad Block Scanを検討。Degraded中や別メンバー異常時は長時間テストを行わない。
- ベイ切り分けは安全に取り外せる場合だけ。元ベイ・シリアル・RAID Groupを記録し、既知正常ベイへ移した際に症状がディスクについて移るか、同じベイで別ディスクにも再現するかを比較する。RAIDメンバーをランダムに交換しない。
- 複数ディスク異常、Pool Inactive、データアクセス不可、複数台同時Drop/I/O error、Rebuild反復失敗、再接続反復、NASクラッシュ、バックアップ未確認は自己診断停止・QNAPサポート相談条件。
- 公式出典：https://www.qnap.com/en-us/how-to/faq/article/how-do-i-perform-initial-troubleshooting-when-a-disk-drops-from-a-nas

### 3. QNAP：Degraded Read-OnlyはRAID許容障害数超過の重大状態
- QNAP公式FAQ（2026-10-17更新）は、Degraded Read-Onlyを、RAIDが許容する台数を超えてディスクが故障し、故障ディスク交換だけでは再構築できない状態と説明する。システムは追加のデータ破損を防ぐためPool/VolumeをRead-onlyにする。
- FAQ記載の許容故障台数はRAID5=1、RAID6=2、RAID10=2。ただしRAID10は構成/故障位置による制約もあるため、この単純表だけで個別ボリュームの生存を断定しない。
- 最優先は別媒体へのデータコピー。バックアップ完了後に限ってPool/Volume削除・再作成・ディスク交換・復元へ進む。Pool/Volume削除はデータを消去するため、コピー完了確認前に実施しない。
- 公式出典：https://www.qnap.com/en/how-to/faq/article/my-raid-is-in-degraded-read-only-mode-what-should-i-do

### 4. QNAP：RAID 0/Singleはディスク故障時に冗長性がない
- QNAP公式FAQ（2026-10-29更新）は、SingleとRAID 0にディスク故障への冗長性がないと説明。RAID 0は複数ディスクへデータを分散するため、1台故障でVolumeが利用不能になり、アプリも消える場合がある。故障ディスクを交換するだけではRAID 0のVolume/ファイルは復元しない。
- RAIDレベルだけでなく、実際の構成、故障台数、バックアップの有無を確認する。RAIDはバックアップの代替ではない。
- 公式出典：https://www.qnap.com/en-us/how-to/faq/article/what-happens-when-a-disk-fails-in-different-raid-configurations

### 5. ASUSTOR：Volume Degradedの原因は4系統
- ASUSTOR公式FAQ（2025-12-08）は、Volume Degradedの原因として、HDD故障、ドライブ切断/ベイへの不完全挿入、不良セクタや読み書きエラー、RAID再構築の中断/失敗を列挙。ADM > Storage Manager > Volumeで状態を確認する。
- Degradedという表示だけで故障ディスクを断定しない。トレイLED、ADMログ、SMART、直近の物理移動/電源断/再構築履歴と合わせる。
- 公式出典：https://www.asustor.com/en-gb/knowledge/detail/?group_id=1503&id=

### 6. ASUSTOR：HDD故障後の交換は機種のHot-swap対応を確認
- ASUSTOR公式FAQ（2026-11-03）は、データアクセス可否がRAID構成と故障台数に依存すると説明。Degradedで再構築可能な構成では、互換ドライブへ交換し、Rebuild進捗を監視する。
- 電源ON状態での交換前に、NAS機種がHot-swap対応か確認する。全機種/全ベイでホットスワップ可能とは扱わない。RAID冗長性はバックアップの代替ではない。
- 公式出典：https://www.asustor.com/en/knowledge/detail/?group_id=684&id=

### 横断的な安全判断ルール
1. Degraded：まずRAID構成・故障台数・他メンバー状態・バックアップを確認。交換/再構築は当該機種の公式手順と許容範囲に従う。
2. Degraded Read-Only / Pool Inactive / Volume Crashed：追加の試験や再構築より、読み出し可能なデータの別媒体退避を優先。データが読めない場合はサポート/復旧専門業者へ。
3. Disk Drop / Plugged Out / I/O Error：ディスク本体だけでなく、ベイ/トレイ/バックプレーン/ケーブル/コントローラー/拡張筐体/電源を候補に残す。複数ディスク同時発生なら共通経路を疑う。
4. RAID 0 / Single / JBOD等はRAID1/5/6/10と同じ復旧期待を持たせない。構成と故障位置を確認し、単純なディスク交換で復旧すると案内しない。
5. 初期化・Volume削除・Pool再作成・フォーマット・強制RAID復旧は破壊的操作になり得る。バックアップとデータ救出方針が確定するまで案内しない。

### 今回の監査結論
- 新規正式コード候補0件。Synology/QNAP/ASUSTORのメーカー固有障害事例・復旧条件・危険操作の区別を追加。
- 正式NASデータ560件・下書き56件は未変更。調査結果は本台帳にのみ保存。


## メーカー別FAQの具体的な障害事例・復旧条件（2026-12-28）

### 既存データ照合
- NAS正式データ560件、下書き56件。Synology/QNAP/ASUSTORの正式登録は各0件。今回も既存BUFFALO/I-O DATAデータを変更せず、メーカー別の症状・原因・安全な復旧判断を調査。
- 新規正式コード候補0件。数値コードではなく、検索可能な状態名と具体的なトラブル事例を追加した。

### Synology：Volume Read-only / Volume crashed
- DSM 7系/Enterprise公式資料（2026-09-30更新）では、Read-onlyの原因を機能互換性とハードウェア障害に区別。WriteOnce/immutable snapshots等の未対応機能による移行互換性問題は、データ破損とは限らない。一方、ドライブ/ファイルシステム障害はVolume crashに進む場合があり、早急なデータ保護が必要。
- ハードウェア起因のRead-onlyでは、データを別Volume/外部媒体へバックアップした後にVolumeを削除・再作成する公式手順。削除は破壊的操作なので、バックアップ確認前に実行しない。
- Volume crashed公式資料（2026-09-29更新）は、データが読める場合はNASを不用意に停止せず、クライアントPC等へバックアップしてからStorage Pool/Volumeを再作成し復元する。File Stationでデータが読めない場合はデータ復旧業者へ相談。Crash状態を通常のRepairで直せると案内しない。
- 原因として、RAID許容数超過のドライブ脱落/誤抜去、SSD read-write cacheのCrash/不適切Unmount、非互換ドライブ、停電や既存I/Oエラーによるファイルシステムエラー、非Synology/故障メモリ、非対応Btrfs移行が公式に列挙される。
- 検索語：Volume Read-only、Volume crashed、WriteOnce、immutable snapshots、SSD read-write cache、Btrfs。これらは状態名/機能名であり共通エラーコードではない。
- 公式出典：
  - https://kb.synology.com/en-sg/DSM/tutorial/What_to_do_when_volume_is_read_only
  - https://kb.synology.com/en-uk/DSM/tutorial/What_do_I_do_when_a_volume_crashes
  - https://kb.synology.com/en-ph/DSM/tutorial/What_are_the_reasons_of_volume_crash

### QNAP：Disk Dropはドライブ本体故障とは限らない
- 公式FAQ（2026-10-02更新）はDisk I/O Error、Disk Plugged Out、RAID Degraded、Disk disconnectedについて、HDD/SSDだけでなくトレイ、ベイ、バックプレーン、SATA/SAS/NVMe接続、Controller/HBA、拡張筐体、電源、互換性/ファームウェアを原因候補に挙げる。
- QuLog Center > System Event LogでDisk disconnected、Disk I/O error、RAID degraded、SMART warning、Expansion enclosure disconnected等の同時刻イベントを確認。Storage & Snapshots > Disks/VJBODでSMART、温度、Reallocated/Pending/Uncorrectable Sectorを照合。
- GUIにアクセスできる場合は再起動前にHelpdesk > Diagnostic Tool > Download Logsで診断ZIPを保存。正確な発生時刻を記録し、kernel/storageログと突合する。
- RAIDが安定し、他のメンバーに異常がなく、重要データのバックアップがある場合に限りComplete SMART Test/Bad Block Scanを検討。Degraded中や別メンバー異常時は長時間テストを行わない。
- ベイ切り分けは安全に取り外せる場合だけ。元ベイ・シリアル・RAID Groupを記録し、症状がディスクについて移るか、同じベイで別ディスクにも再現するか比較。RAIDメンバーをランダム交換しない。
- 複数ディスク異常、Pool Inactive、データアクセス不可、複数台同時Drop/I/O error、Rebuild反復失敗、再接続反復、NASクラッシュ、バックアップ未確認は自己診断を止めQNAP Supportへ相談。
- 公式出典：https://www.qnap.com/en-us/how-to/faq/article/how-do-i-perform-initial-troubleshooting-when-a-disk-drops-from-a-nas

### QNAP：Degraded Read-OnlyとRAID 0/Single
- Degraded Read-Only公式FAQ（2026-10-17更新）は、RAID許容台数を超えるディスク故障で、故障ディスク交換だけでは再構築できず、追加破損防止のためPool/VolumeがRead-onlyになる状態と説明。まず別媒体へデータコピーし、バックアップ確認前にPool/Volume削除・再作成しない。
- FAQの一般的な許容故障台数はRAID5=1、RAID6=2、RAID10=2。ただしRAID10は故障位置/ペア構成に依存するため、数字だけで個別構成の生存を断定しない。
- 公式FAQ（2026-10-29更新）はSingleとRAID 0に冗長性がないと説明。RAID 0では1台故障でVolumeが利用不能になり、アプリも消える場合がある。故障ディスクを交換するだけではVolume/ファイルは復元しない。
- 公式出典：
  - https://www.qnap.com/en/how-to/faq/article/my-raid-is-in-degraded-read-only-mode-what-should-i-do
  - https://www.qnap.com/en-us/how-to/faq/article/what-happens-when-a-disk-fails-in-different-raid-configurations

### ASUSTOR：Volume Degradedの原因とHDD交換
- 公式FAQ（2025-12-08）はVolume Degradedの原因としてHDD故障、ドライブ切断/不完全挿入、不良セクタや読み書きエラー、RAID再構築中断/失敗を列挙。ADM > Storage Manager > Volumeで確認する。Degraded表示だけで故障ディスクを断定せず、トレイLED、ADMログ、SMART、直近の物理移動/電源断/再構築履歴と照合する。
- HDD故障時の公式FAQ（2026-11-03）は、データアクセス可否はRAID構成と故障台数によると説明。Degradedで再構築可能なら互換ドライブへ交換し、Rebuildを監視。ただし電源ON状態で交換する前にNASモデルのHot-swap対応を確認する。
- ASUSTOR公式FAQはAS10/AS11/AS31/AS32/FS67/FS68シリーズはHDDのHot-swap非対応で、交換前に電源OFFが必要と明記。またM.2スロット搭載モデルのM.2 SSDはHot-swap非対応。全モデル/全ベイへ一律のホットスワップ手順を案内しない。
- 公式出典：
  - https://www.asustor.com/en-gb/knowledge/detail/?group_id=1503&id=
  - https://www.asustor.com/en/knowledge/detail/?group_id=684&id=
  - https://www.asustor.com/en/knowledge/detail/?group_id=681&id=6

### 横断的な安全判断
1. Degraded：RAID構成・故障台数・他メンバー状態・バックアップを確認。交換/再構築は当該機種の公式手順と許容範囲に従う。
2. Degraded Read-Only / Pool Inactive / Volume Crashed：追加試験より読み出し可能データの別媒体退避を優先。読めない場合はメーカーサポート/復旧専門業者へ。
3. Disk Drop / Plugged Out / I/O Error：ディスク本体だけでなく、ベイ/トレイ/バックプレーン/ケーブル/コントローラー/拡張筐体/電源を候補に残す。複数ディスク同時発生なら共通経路も疑う。
4. RAID 0 / Single / JBOD等にRAID1/5/6/10と同じ復旧期待を持たせない。構成と故障位置を確認し、単純なディスク交換で復旧すると案内しない。
5. 初期化・Volume削除・Pool再作成・フォーマット・強制RAID復旧は破壊的操作になり得る。バックアップとデータ救出方針が確定するまで案内しない。
6. ASUSTORのADM Factory Resetはファイルシステム異常を除外する目的で公式FAQに登場するが、初期化/再設定に伴う影響があるため、データ退避・設定バックアップ・機種/ADM版の確認前に安易に案内しない。

### 今回の監査結論
- 新規正式コード候補0件。3社の具体的な障害事例、原因候補、復旧可能性、危険操作、モデル依存のHot-swap条件を追加。
- 正式NASデータ560件・下書き56件は未変更。調査結果は本台帳にのみ保存。


## NASネットワーク・SMB共有接続障害（Synology/QNAP/ASUSTOR＋Windows）（2026-12-28）

### 既存データ照合
- NAS正式データ560件、下書き56件。Synology/QNAP/ASUSTORの正式登録は各0件。今回も正式データ・下書きは変更しない。
- 新規NASメーカー固有の数値エラーコード候補0件。Windows側のエラー文字列/NTSTATUS、NAS側ログ文言、SMB設定・権限状態を分けて記録する。

### 1. Synology：SMB共有へ接続できない場合
- Synology公式FAQ（2026-04-08更新、DSM 7/旧DSM/Enterprise）は、NASとWindows PCが同一LAN、NAS固定IP、ファイアウォール、Volume Normal、共有フォルダ存在/暗号化フォルダのマウント、SMB有効化、SMBアプリ権限、共有フォルダACL、Auto Block、SMB最小/最大バージョンを確認するよう案内。
- Windows側では資格情報マネージャーのNAS IP/サーバー名に紐づく保存済み資格情報を確認。IPでは接続できるが名前では失敗する場合は名前解決を疑い、pingで名前の解決先を確認し、必要に応じて nbtstat -R。異なる資格情報で同じPCから複数接続している場合は既存接続/マップドドライブを整理して再接続する。net use * /delete /y は全マップドライブを切断するため、実行前に影響を確認する。
- Synology FAQはSMBの137-139/445ポートをファイアウォールで遮断しないことを案内。インターネットへSMBを直接公開するポート転送は避け、リモート利用はVPNを優先。
- Windows Hello利用時の資格情報問題として A specified logon session does not exist. It may already have been terminated が出る事例を公式が記載。保存済み資格情報とNASアカウントのユーザー名形式を確認し、Windows Hello PIN/顔認証自体をNASパスワードと混同しない。
- DSM 7更新後のConnection Log例：User [xxx] from [x.x.x.x] failed to log in via [SMB] due to [NTLMv1 not permitted]. DSM 7.0でNTLMv1認証はセキュリティ上無効化され、NTLMv2のみ許可。古いWindows/カメラ/複合機等がNTLMv1しか使えないと認証失敗する。NTLMv1再有効化はセキュリティ低下を伴う最終手段であり、端末更新/交換を優先。
- ドメインアカウントのみ失敗する場合は、共有フォルダ権限・SMBアプリ権限・ドメイン接続・NTLM制限ポリシー・PC/NAS/ドメインコントローラーのDNS/時刻を確認。
- 公式出典：
  - https://kb.synology.com/en-af/DSM/tutorial/Why_cant_access_shared_folder
  - https://kb.synology.com/en-in/DSM/tutorial/specified_logon_session_does_not_exist_error_message_SMB
  - https://kb.synology.com/en-af/DSM/tutorial/I_cannot_access_shared_folders_from_WinXP_computer
  - https://kb.synology.com/en-id/DSM/tutorial/What_to_do_when_SMB_access_with_domain_accounts_fails

### 2. QNAP：Windows ExplorerからSMB共有へ接続できない
- QNAP公式FAQ（2024-10-25更新、QTS/QuTS hero）は、NAS firmware、File Stationでのファイル可視性、SMB有効化、SMB最大/最小バージョン、共有フォルダ権限、Microsoft Networking host access、QuFirewall/Allow-Deny listを確認する。
- 同FAQは標準的な最低SMBバージョンをSMB2、最高をSMB3とし、一部旧機器はSMB1のみの場合があると説明。SMB1はセキュリティが低いため、通常の解決策として有効化せずNAS/クライアント更新を優先する。
- QNAPのSMBログイン失敗は、ユーザーが共有フォルダを開いていない時にも記録され得る。公式FAQ（2026-09-03更新、QTS 5.1.7+/QuTS hero h5.1.7+）によると、WindowsはバックグラウンドでWindowsアカウント資格情報をSMBサーバーへ送信することがあり、NASアカウントと異なれば拒否ログが残る。ネットワークプリンター、ウイルス対策、同期/スキャンサービス等も接続を試みる。必ずしも侵入やネットワーク障害を意味しない。
- 同FAQでは同一ユーザー・送信元IP・PC名で3秒以内に発生した失敗をQTS側で一つにまとめる。ログ件数をそのまま攻撃回数と数えない。
- Windows更新後にQNAP共有へ突然接続できなくなった公式事例（2026-07-07更新）では、NAS側設定ではなくWindows側の古いSMB資格情報キャッシュが不整合の原因。Credential Managerで対象NASの古い資格情報のみを削除し、NASのIP/ホスト名・NASユーザー名・パスワードを再登録する。
- 公式出典：
  - https://www.qnap.com/ja-jp/how-to/faq/article/windows-%E3%83%95%E3%82%A1%E3%82%A4%E3%83%AB%E3%82%A8%E3%82%AF%E3%82%B9%E3%83%97%E3%83%AD%E3%83%BC%E3%83%A9%E3%83%BC-smb-%E3%81%A7-nas-%E5%85%B1%E6%9C%89%E3%83%95%E3%82%A9%E3%83%AB%E3%83%80%E3%83%BC%E3%81%AB%E3%82%A2%E3%82%AF%E3%82%BB%E3%82%B9%E3%81%A7%E3%81%8D%E3%81%AA%E3%81%84%E3%81%AE%E3%81%AF%E3%81%AA%E3%81%9C%E3%81%A7%E3%81%99%E3%81%8B
  - https://www.qnap.com/ja-jp/how-to/faq/article/smb-%E7%B5%8C%E7%94%B1%E3%81%A7-windows-%E3%81%8B%E3%82%89-nas-%E5%85%B1%E6%9C%89%E3%83%95%E3%82%A9%E3%83%AB%E3%83%80%E3%83%BC%E3%81%AB%E3%82%A2%E3%82%AF%E3%82%BB%E3%82%B9%E3%81%99%E3%82%8B%E3%81%A8windows-%E3%81%A8-qts-%E3%81%8c%E3%83%AD%E3%82%B0%E3%82%A4%E3%83%B3%E5%A4%B1%E6%95%97%E3%81%AB%E9%96%A2%E3%81%99%E3%82%8b%E3%83%A1%E3%83%83%E3%82%bb%E3%83%BC%E3%82%B8%E3%82%92%E8%A1%A8%E7%A4%BA%E3%81%99%E3%82%8b%E3%81%AE%E3%81%af%E3%81%AA%E3%81%9c%E3%81%A7%E3%81%99%E3%81%8b
  - https://www.qnap.com/ja-jp/how-to/faq/article/what-to-do-if-windows-cannot-access-a-qnap-nas-via-smb-after-a-windows-update

### 3. ASUSTOR：SMBサービスとWindowsネットワーク表示
- ASUSTOR公式ADMオンラインヘルプは、SMBを有効にするとSMB対応OSから共有フォルダへアクセスでき、WorkgroupとWS-Discoveryを設定できると説明。WS-DiscoveryはWindows Explorerの「ネットワーク」にNASを表示/発見させる機能。
- Explorerの「ネットワーク」にNASが表示されないことと、SMB共有への接続自体が失敗することを分ける。WS-Discovery/名前解決が原因でも、NASのIPアドレスやサーバー名を直接指定したUNCパスで接続できる場合がある。IP接続も失敗するならSMBサービス、共有名、権限、ネットワーク、ファイアウォールを別に確認。
- ADM共有フォルダの「ネットワーク/マイネットワークに表示しない」設定は自動表示を抑制するだけで、NASへの接続そのものには影響しない。共有フォルダACLはユーザー/グループ単位で設定する。
- 公式出典：
  - https://www.asustor.com/online/online_help?id=17&lan=jpn
  - https://www.asustor.com/online/online_help?id=39&lan=jpn
  - https://www.asustor.com/ja/online/College_topic?topic=106

### 4. Windows 11 24H2以降：SMB署名・ゲスト認証の互換性
- Microsoft Learn公式資料では、Windows 11 24H2 Enterprise/Pro/Educationは送受信両方向のSMB署名を既定で要求。Windows 11 24H2 Homeは既定で要求しない。Windows Server 2025も既定動作が異なるため、Windowsエディションとバージョンを記録する。
- 署名を要求するWindowsとSMB署名をサポート/許可しないNASとの接続では 0xc000a000 / STATUS_INVALID_SIGNATURE / The cryptographic signature is invalid. が出ることがある。
- ゲスト認証を使うNASでは You can't access this shared folder because your organization's security policies block unauthenticated guest access.、0x80070035、System error 3227320323 が現れる場合がある。単純なネットワーク断とは限らず、ゲスト認証/署名要件の不一致が候補。
- MicrosoftはSMB署名を無効にする回避策やゲストアクセスを推奨していない。NAS側で署名を有効にする、ファームウェア更新、個別ユーザー認証へ移行することを優先。SMB1やゲストアクセスを安易に許可しない。
- 公式出典：
  - https://learn.microsoft.com/ja-jp/windows-server/storage/file-server/smb-signing?tabs=group-policy
  - https://learn.microsoft.com/ja-jp/troubleshoot/windows-client/networking/access-denied-access-smb-file-share
  - https://learn.microsoft.com/en-us/windows-server/storage/file-server/enable-insecure-guest-logons-smb2-and-smb3

### 5. Windows側エラー/NTSTATUSの切り分け
| 表示/コード | 意味・主な候補 | 最初に確認 |
|---|---|---|
| 0x80070035 / Network path not found | ネットワーク経路/名前解決、またはゲスト認証/署名ポリシー | IP直指定、DNS/WS-Discovery、TCP 445、Windows版 |
| 0xc000a000 / STATUS_INVALID_SIGNATURE | SMB署名不一致 | NAS firmware/署名対応、Windows 11エディション |
| STATUS_BAD_NETWORK_NAME (0xC00000CC) | 共有名/パスが無効、共有が存在しない | 共有名の綴り、NAS側共有の存在 |
| STATUS_ACCESS_DENIED (0xC0000022) | ユーザーが共有リソースへアクセスする権限を持たない、ACL/暗号化要件 | NAS共有ACL、ユーザー/グループ、SMB暗号化条件 |
| STATUS_LOGON_FAILURE (0xC000006D) | サーバーがログオンを拒否、資格情報不一致 | Windows Credential Manager、NASユーザー名/パスワード |
| NTLMv1 not permitted | DSM 7以降で旧NTLMv1認証が拒否 | クライアントNTLMv2対応、端末更新 |
| A specified logon session does not exist | Windows Hello/保存資格情報形式の問題の可能性 | Credential Manager、NASアカウント資格情報 |
| Explorerの「ネットワーク」にNASが出ない | WS-Discovery/名前解決/表示設定 | SMBを有効にしIP/サーバー名で直接接続 |

### 6. 安全な共通診断フロー
1. NASのIP疎通とTCP 445、NAS/Windowsが同一LAN/VLANか、ファイアウォール/QuFirewall/Auto Blockを確認。
2. IP直指定とNAS名指定を比較し、名前だけ失敗ならDNS/NetBIOS/WS-Discovery側を調べる。
3. NAS側でSMBサービス有効、共有フォルダ存在/マウント、Volume正常、ユーザー/グループACL、SMBアプリ権限を確認。
4. Windows資格情報マネージャーの保存情報と既存SMBセッションの別ユーザー接続を確認。対象NASの資格情報のみを慎重に再登録。
5. エラー文とWindows版/エディションを確認。24H2以降なら署名必須/ゲスト禁止の可能性を評価。NASログのNTLMv1拒否、QNAPのバックグラウンドlogin failureも区別。
6. SMB1、NTLMv1、ゲスト認証、SMB署名無効化、インターネット向け445ポート公開を安易な解決策として案内しない。更新・個別認証・署名対応・VPNを優先。
7. net use * /delete /y は全ネットワークドライブを切断するため、実行前に接続先と影響を明示。資格情報削除も対象NAS以外への影響を確認。

### 今回の監査結論
- NASメーカー固有の新規数値コード候補0件。Windows側のエラー文字列/NTSTATUS、SynologyのNTLMv1拒否ログ、QNAPのバックグラウンドSMBログイン失敗とWindows資格情報キャッシュ、ASUSTORのWS-Discovery/共有表示設定を検索可能な診断候補として整理。
- Windows 11 24H2の署名必須化・ゲスト制限はメーカー共通の重要な互換性条件。SMB1/ゲスト/署名無効化を安易に勧めない安全ルールを追加。
- 正式NASデータ560件・下書き56件は未変更。調査結果は本台帳にのみ保存。


## NASバックアップ・同期・レプリケーション障害（Synology/QNAP/ASUSTOR）（2026-12-28）

### 既存データ照合と今回の範囲
- 調査開始時点のNAS正式データ560件、下書き56件。Synology/QNAP/ASUSTORの正式登録は各0件。今回も正式データ・下書きは変更しない。
- 新規メーカー固有の数値エラーコード候補0件。実際のエラーメッセージ、ジョブ状態、同期ポリシー、バックアップ破損状態を区別して整理。
- バックアップ（世代/復元を目的とする保護コピー）と同期（ソース/宛先の一致または更新反映）は別機能。同期のMirror/Moveは削除・移動を伝播する可能性があるため、バックアップと同等の保護と説明しない。

### 1. Synology Hyper Backup：整合性チェック失敗とRestore Only
- 公式FAQ（2026-04-27更新）はBackup Integrity Checkを、バックアップデータの整合性確認とインデックス構造確認の2段階と説明。データチェックはソースとバックアップの一貫性、変更、ドライブ不良セクタを確認し、インデックスチェックはバックアップ/復元に必要なデータベース構造を確認する。チェック中はバックアップ関連処理が停止する。
- 正常完了ログ例：Backup integrity check is finished. No error was found.
- 異常ログ例：Backup integrity check is finished. The backup target is found broken. (The data stored in backup destination [BACKUP_DESTINATION] was corrupted. Please contact Synology Technical Support.)
- 整合性チェックで破損が検出されると、タスク状態がRestore Onlyへ変更される。以後、新規バックアップは停止され、既存のバックアップバージョンは削除から保護される。原因はバックアップ先の破損で、ハードウェア問題/ドライブ故障等が候補。原因を直さず同じ保存先へ書き込みを再開しない。
- Restore Onlyの公式FAQ（2026-09-18更新）は、原因究明のためソース側とリモート宛先側（該当する場合）のメモリテストを含む診断を案内し、原因修正後にバックアップタスクを再作成するよう案内。
- 公式出典：
  - https://kb.synology.com/en-ro/DSM/tutorial/What_is_backup_integrity_check_for_Hyper_Backup_tasks
  - https://kb.synology.com/en-id/DSM/tutorial/What_can_I_do_when_the_Hyper_Backup_tasks_status_changes_to_Restore_Only

### 2. Synology Hyper Backup：整合性チェック待ちタイムアウト
- 公式FAQ（2026-08-10更新）の正確なログ：Failed to start backup task. (Scheduled backup has been skipped because of timeout waiting for integrity check.)
- Hyper Backupは同一タスクで同時に1処理のみ実行。Integrity Check中に次の定期バックアップが来るとキューに入り、最大3時間待機する。チェックが3時間以内に完了しなければスケジュール実行がスキップされる。
- 対処はバックアップと整合性チェックの時間帯をずらすこと。3時間を超える場合は、チェックが進行中か、保存先ストレージの健全性/読み書き性能に問題がないか確認。単純なネットワーク断やバックアップ破損と断定しない。
- 公式出典：https://kb.synology.com/en-nz/DSM/tutorial/Hyper_Backup_task_fails_with_integrity_check

### 3. Synology Hyper Backup：保存先リネーム・再リンクの失敗
- 公式ヘルプは、バックアップ保存先のフォルダー名や.hbkファイル名を直接変更すると、バックアップやRelinkに問題が生じると警告。保存先の.hbkデータを直接編集/削除することも破損につながる。
- 既存バックアップを別NASへ引き継ぐ場合は、単にフォルダーを移動/改名せずHyper BackupのRelink to existing taskを使用する。元のタスクが停止中の場合、未完了のバックアップバージョンはRelink後に破棄される場合がある。.hbkの所有者アカウント、タスクのバージョン数、Hyper Backupバージョン互換性も確認する。
- 公式出典：
  - https://kb.synology.com/en-global/DSM/help/HyperBackup/data_backup?version=7
  - https://kb.synology.com/en-sg/DSM/tutorial/How_to_relink_to_existing_backup_tasks_of_Hyper_Backup

### 4. QNAP HBS 3：受信バックアップジョブが途中で停止する
- QNAP公式FAQ（2026-11-06更新）は、送信元でジョブがFailedになった一方、宛先のIncoming Backup Jobが特定割合（例：69%/97%）でRunningのまま停止し、Stopボタンがグレーアウト、宛先NAS再起動やHBSアプリ再起動でも解消しない事例を記録。
- 宛先HBS 3のIncoming Jobで該当ジョブを確認し、公式手順に従ってClear Recordsを実行。その後、送信元でRun Nowし、送信元のステータスがSuccessfulになること、宛先の受信ジョブが正常終了すること、次回スケジュールも動くことを確認する。
- Clear Recordsは選択した受信ジョブの設定・記録・バックグラウンドタスクを削除する操作で、公式FAQでは既に宛先へ届いたバックアップデータのサイズ/ファイル数は変わらないと説明。ただし実行対象を正確に特定し、別ジョブの記録を消さない。
- 公式出典：https://www.qnap.com/ja-jp/how-to/faq/article/how-to-stop-a-stuck-hbs-3-incoming-backup-job

### 5. QNAP HBS 3：BackupとSyncの削除動作の違い
- QNAP公式FAQ（2023-12-07更新）は、通常のBackup Jobはソースで削除されたファイルも宛先に保持するのが既定と説明。これは誤削除から復旧するための動作。
- Remove additional files in destination folderを有効にすると、次回バックアップでソースに存在しない宛先ファイルを削除する。Sync JobのMirrorもソース/宛先を同一にするため、宛先にだけあるファイルは削除される。Copyは新規/更新ファイルをコピーし、ソース削除を宛先へ反映しない。Moveはコピー後にソースファイルを削除する。
- したがって、Mirror/MoveやBackup Jobの「宛先の余分なファイルを削除」は、方向・対象フォルダー・削除伝播を確認せず有効化しない。重要データは別の世代管理バックアップを保持する。
- 公式出典：
  - https://www.qnap.com/en/how-to/faq/article/why-do-deleted-source-files-still-appear-in-the-destination-in-hbs-backup-jobs
  - https://www.qnap.com/en-us/how-to/tutorial/article/scenarios-for-using-active-sync-in-hbs-3

### 6. QNAP HBS 3：同期比較設定で毎回全量転送に見える
- QNAP公式FAQ（2026-12-15更新、HBS 3 v24以前）は、Check file contentsの比較方式がRTRRとRsyncで異なると説明。
  - RTRRで有効：バイト単位比較。より厳密だが、毎回全ファイルを読み比較するため時間が長くなる。
  - RTRRで無効：更新日時とサイズで比較。どちらかが違えばファイル全体を転送。
  - Rsyncで有効：ブロック単位比較で変更ブロックだけ転送。
  - Rsyncで無効：更新日時/サイズで比較し、違いがあればファイル全体を転送。
- 設定変更後に転送量が増えたように見える場合、故障と決めつけず、ジョブ種別・設定・ファイル更新日時/サイズ・実転送量を照合する。
- 公式出典：https://www.qnap.com/en-us/how-to/faq/article/how-does-the-check-file-contents-setting-affect-hbs-3-sync-jobs

### 7. QNAP HBS 3：外付けドライブのFolder pairs invalid/inaccessible
- QNAP公式FAQ（2023-01-10更新）は、ジョブ作成後に外付けドライブの名前を変更すると、HBSジョブ内の保存済みドライブ名/パスは変わらず、実行時にFolder pairs are invalid or inaccessibleが発生する事例を説明。
- ジョブが参照している旧ドライブ名と現在のラベルを確認。公式FAQの選択肢は、旧名へ戻すか、現在名を使う新規ジョブを作成すること。既存ジョブでソース/宛先デバイスを直接変更できない場合がある。
- 公式出典：https://www.qnap.com/en-us/how-to/faq/article/why-did-my-hbs-job-fail-with-a-folder-pairs-are-invalid-or-inaccessible-error-when-backing-up-or-syncing-to-an-external-device

### 8. ASUSTOR：Remote Sync (Rsync) の接続条件
- ASUSTOR公式ADMヘルプは、Remote SyncでNASをバックアップ元または宛先として利用でき、リモートASUSTOR NASまたはRsync互換サーバーと転送できると説明。宛先NAS側のServices > Rsync Serverを有効化する必要がある。
- 暗号化転送を選ぶ場合、Rsyncアカウント情報に加えて相手ホストのSSH接続情報も必要。
- Back up multiple items to a singular locationは選択した複数ソースフォルダーを宛先フォルダーへ順にコピー。One on one folder backupは指定宛先フォルダーの内容をソースと同期するため、後者は宛先側の既存データに影響する可能性を確認する。
- 今回確認できた公式ヘルプ範囲では、メーカー共通の数値エラーコードや一律の再試行/削除動作までは確認できず、未確認として扱う。
- 公式出典：https://www.asustor.com/ja/online/online_help?id=44

### 9. 事故防止の共通診断フロー
1. ジョブの種類を確定：世代管理バックアップ、単方向同期、双方向同期、ミラー、移動、Rsync/RTRRのいずれか。
2. ソース/宛先NAS、共有フォルダー、外付けドライブ名、ジョブID、最終成功時刻、失敗開始時刻、失敗時の割合/状態を記録。
3. 宛先容量・Volume状態・接続状態・認証・Rsync/RTRRサービス・時刻・ネットワークを確認。ジョブがRunningのままなら、送信元と受信先双方の表示/ログを比較。
4. データ整合性エラー/Restore Only/バックアップ破損では、原因が分からないまま再実行や保存先への追加書き込みをしない。まず既存世代の保全と復元可能性を確認。
5. Mirror/Move/宛先余分ファイル削除を実行する前に、同期方向と削除対象を確認。誤削除が疑われる場合は、同期を停止して宛先側の残存データ/スナップショットを保全。
6. 保存先フォルダー名、.hbk、外付けドライブ名を直接変更しない。タスク引継ぎはメーカーのRelink機能を使う。
7. 完了表示だけで成功と判断せず、ジョブ状態Successful、宛先ファイル/バージョンの存在、復元テストまで確認する。

### 今回の監査結論
- 新規NASメーカー固有数値コード候補0件。SynologyのIntegrity Check/Restore Only/3時間待機タイムアウト、QNAPのHBS受信ジョブ停止・Folder pairsエラー・Check file contents挙動、ASUSTORのRsync接続条件を検索可能な状態/ログ/設定候補として追加。
- 同期とバックアップの削除動作の違い、破損時の書き込み停止、保存先直接変更禁止、復元確認を横断的な安全ルールとして記録。
- 正式NASデータ560件・下書き56件は未変更。調査結果は本台帳にのみ保存。


## NAS手動監査 #120〜#122（2026-12-29）

### 監査台帳との照合
- 対象ファイル：`data/nas/knowledge.json`、`data/nas/knowledge-drafts.json`。
- 監査時点の正式NASデータは638件（`updatedAt: 2026-12-29`）、下書きは25件。
- 下書き内に今回の3テーマに対応する候補を確認：
  - #120 QNAP HBS 3 Backup Jobの削除ポリシーと保持期間：`NAS-RESEARCH-20261228-QNAP-003`
  - #121 ASUSTOR Remote Syncの宛先余分ファイル保持：`NAS-RESEARCH-20261229-ASU-003`
  - #122 QNAP HBS 3同期後の容量・ファイル数不一致：`NAS-RESEARCH-20261229-QNAP-006`
- これらは下書き候補として存在する。正式NASデータへの新規登録は今回実施していない。

### #120 QNAP HBS 3：削除ポリシーと保持期間
- 公式資料：HBS 3 v21.x「Creating a backup job」
  https://docs.qnap.com/application/hybrid-backup-sync/3v21.x/en-us/creating-a-backup-job-753C8301.html
- Version ManagementのSimple Versioningは保持するバージョン数または日数を設定。Smart Versioningは時間・日・週・月単位で保持するバックアップを管理する。
- Policiesには別々の設定として、(a) Remove deleted data from the destination、(b) Deleted file retention (days)、(c) Remove additional files in destination folder がある。
- (a)はソース側で削除/除去されたデータを宛先から削除する設定、(b)は宛先に保持した削除済みファイルを指定日数後に削除、(c)はソースに存在しない宛先データを削除してソースの変更をミラーする設定。
- 監査判定：公式仕様を確認。3つの削除関連ポリシーと世代管理を混同しない説明が必要。画面名・選択肢はHBSバージョンと宛先種別で差があり得るため、対象環境のバージョンを記録する。
- 登録候補ID：`NAS-RESEARCH-20261228-QNAP-003`。既存下書きとの重複を確認し、同一内容の別レコードは作成しない。

### #121 ASUSTOR Remote Sync：宛先余分ファイルの保持
- 公式資料：ASUSTOR Remote Syncオンラインヘルプ
  https://www.asustor.com/en-gb/online/online_help?id=44
  ASUSTOR College NAS 259
  https://www.asustor.com/online/College_topic?lan=eng&topic=259
- One on one folder backupでは、指定した宛先フォルダーの内容をソースフォルダーと同期し、両者の内容を同一にする仕様。
- 「Keep extra files at the destination」を有効にすると、ソースにはなく宛先にだけ存在する余分なファイルを保持し、変更しない。
- 「Back up multiple items to a singular location」は複数のソースフォルダーを宛先へ順次コピーする別方式。1対1同期の挙動と混同しない。
- 監査判定：メーカー公式資料で設定名と動作を確認。余分なファイル保持は1対1フォルダー同期のオプションとして説明する。すべてのRemote Sync方式に共通の設定と誤記しない。
- 登録候補ID：`NAS-RESEARCH-20261229-ASU-003`。既存下書きとの重複を確認し、同一内容の別レコードは作成しない。

### #122 QNAP HBS 3：同期後の宛先容量・ファイル数不一致
- 公式資料：QNAP FAQ「Why Is the Destination Data Capacity and File Count Inconsistent After a Sync Job Between Two NAS Devices?」（最終更新 2025-07-03）
  https://www.qnap.com/en-uk/how-to/faq/article/why-is-the-destination-data-capacity-and-file-count-inconsistent-after-a-sync-job-between-two-nas-devices
- 「Remove additional files from the destination folder」を有効にした同期ジョブで、宛先から削除されたファイルが完全削除ではなくNetwork Recycle Binへ移動する場合、見えるフォルダー構成は同期していても、ごみ箱内ファイルが容量を消費し、ファイル数にも計上されるため、ソースと宛先の総容量・ファイル数が一致しない。
- 公式対処は、対象同期フォルダーのNetwork Recycle Binを空にする、またはそのフォルダーのごみ箱機能を無効にする。
- 監査判定：特定条件で発生する公式確認済み原因。容量/ファイル数不一致の唯一の原因ではないため、「原因の一つ」として扱い、継続する場合はQNAPサポートへ詳細調査を依頼する注意を残す。
- 登録候補ID：`NAS-RESEARCH-20261229-QNAP-006`。既存下書きとの重複を確認し、同一内容の別レコードは作成しない。

### 総合判定・次の作業
- #120〜#122は各メーカー公式資料で主張の範囲を確認。監査上の主な修正点は、QNAPの削除ポリシー3種を分離すること、ASUSTORの余分ファイル保持を1対1同期に限定して説明すること、QNAPの容量不一致を唯一の原因と断定しないこと。
- 正式NASデータ638件・下書き25件はこの監査作業では変更していない。今回追記したのは調査・監査ログのみ。


## NAS手動監査 #123（2026-12-29）

### 対象下書き
- ID：`NAS-RESEARCH-20261229-QNAP-VS-002`
- 件名：QNAP Virtualization Station：VMバックアップ・スナップショット・復元の動作差と復旧時の注意
- 下書き25件のうち、`verificationStatus: unverified` の項目として確認。今回は調査・監査ログのみを更新し、下書き本文・正式NASデータは変更しない。

### メーカー公式資料で確認
1. 現行Virtualization Station 4公式チュートリアル：
   https://www.qnap.com/en/how-to/tutorial/article/how-to-use-virtualization-station-4
   - VMスナップショットは、取得時点のVMの状態とデータを保存し、障害時にその時点へ復元する機能。
   - PCIe、SR-IOV、Intel QAT等の物理デバイス、またはSATA仮想ディスクに接続されたVMはスナップショットを取得できない制約がある。
   - VMバックアップは仮想ディスクと構成ファイルを含むVMのコピーで、破損・データ損失時にVM全体を復元する用途。
   - バックアップ復元元としてローカルデバイスとリモートデバイスの両方を選択できる。
   - 復元方法は既存VMを上書き（既存VMを削除しバックアップVMに置換）または新しいVMを作成（既存VMを保持）から選ぶ。
   - 復元前に対象VM・バックアップファイル・保存先・復元方法を確認する必要がある。上書きは破壊的操作として明記する。
2. 現行日本語クイックスタートガイド：
   https://www.qnap.com/ja-jp/how-to/tutorial/article/virtualization-station-quick-start-guide
   - VMスナップショットの取得/管理/ロールバックと、バックアップデータ保護プラン/バックアップファイルからのVM復元を別のタスクとして説明。
3. 旧Virtualization Station公式チュートリアル：
   https://www.qnap.com/ja-jp/how-to/tutorial/article/virtualization-station-%E3%82%92%E4%BD%BF%E7%94%A8%E3%81%99%E3%82%8B%E3%81%AB%E3%81%AF
   - 「ローカルNASのVMバックアップをVMとして直接起動できるが、そのバックアップは復旧できない」という旧仕様説明がある。
   - これは旧資料の機能説明であり、現行Virtualization Station 4の一般仕様として転用できない。現行VS4公式チュートリアルはローカル/リモートのバックアップファイルからVM復元する手順を掲載している。両資料の差はバージョン/方式の違いとして扱い、旧仕様を現行手順に混ぜない。

### 監査上の修正・保留点
- VMスナップショット、VMバックアップ、QTS/QuTS heroのボリューム/LUNスナップショットを別機能として区別する。
- 「ローカルバックアップは直接起動できるが復元できない」という説明は旧チュートリアルに限定し、現行VS4の共通仕様として記載しない。
- 既存VMの上書き復元は既存VMを削除して置換するため、下書きの対処手順に強い警告を付ける。既存VMを残したい場合は「新しい仮想マシンを作成」を選ぶ。
- スナップショットはすべてのVMで利用できるわけではない。物理デバイスやSATA仮想ディスクの接続条件を確認する。
- 下書きにはボリューム/LUNスナップショットの復元時に対象ボリュームの変更を失う説明も含まれるが、VM保護情報と一体化すると対象機能が混乱する。NASボリューム/LUNスナップショットの既存レコード（#87との重複）へ分離し、VM固有情報だけをこの候補に残す方が適切。
- バックアップ形式、世代保持上限、整合性検証、異なるCPUアーキテクチャ/モデルへの互換性、実機復元テストは未確認。公式資料で明記されていない内容を推測で補わない。

### 判定
- VMスナップショットとバックアップの違い、現行VS4の復元方法、上書き/新規作成の挙動は公式資料で確認。
- 旧資料と現行資料に仕様説明の差があるため、下書きの現行/旧版の記述整理が必要。監査結果は「主要機能は確認済み、旧版記述の修正と範囲分離が必要」とする。下書きの`verificationStatus`を正式に変更する作業は未実施。


## NAS手動監査 #124（2026-12-29）— QNAP NFS接続設定の追加照合

### 対象と既存登録照合
- 下書きID：`NAS-RESEARCH-20261229-QNAP-NFS-001`
- 既存正式データ：`NAS-QNAP-NFS-ACCESS-01`（正式NASデータ638件内に存在）
- 同じテーマの正式登録が既にあるため、新規正式レコードは作成しない。今回は既存登録の根拠・適用範囲・説明上の注意を追加照合した。

### メーカー公式資料
1. QNAP FAQ「Linux クライアントから NFS アクセスするために NAS の共有フォルダーをどのように設定しますか？」
   https://www.qnap.com/ja-jp/how-to/faq/article/how-to-know-whether-the-nas-shared-folder-is-opened-for-access-via-nfs
   - QTS/QuTS hero全NASを対象とし、NFSサービス有効化、NFSv4/NFSv4.1等のバージョン選択、共有フォルダー単位のNFS host access、Host/IP/NetworkとRead Only/Read Write権限、Linux側`showmount -e NAS_IP`での公開確認を案内。
   - 共有が表示されない場合はNFS権限とネットワーク接続を確認する。
2. QNAP FAQ「Linux クライアントで QNAP NAS の共有フォルダーをマウントする方法」（最終更新2026-11-25）
   https://www.qnap.com/ja-jp/how-to/faq/article/how-to-mount-a-qnap-nas-shared-folder-on-a-linux-client
   - QTS対象のLinuxクライアント手順。NFSv3のマウント例は`NAS_IP:/share/ShareName`、NFSv4の例は`NAS_IP:/ShareName`で、NFSv4はNAS側でNFSv4を有効化する。
   - NFSv3とNFSv4でエクスポートパス形式を混同しない。
   - `showmount -e`でエクスポート一覧を確認する手順も掲載。
3. QNAP FAQ「How to access files on NAS via NFS from UNIX/Linux clients」（最終更新2026-12-09）
   https://www.qnap.com/en/how-to/faq/article/how-to-access-files-on-nas-via-nfs-from-unixlinux-clients
   - NFSサービスと共有フォルダーのNFS host access設定を案内。画面表示や選択肢はファームウェア版で異なる可能性がある。
4. QNAP FAQ「HybridMount で NFS 経由の共有フォルダーをマウントできなかったのはなぜですか？」
   https://www.qnap.com/ja-jp/how-to/faq/article/hybridmount-%E3%81%A7-nfs-%E7%B5%8C%E7%94%B1%E3%81%AE%E5%85%B1%E6%9C%89%E3%83%95%E3%82%A9%E3%83%AB%E3%83%80%E3%83%BC%E3%82%92%E3%83%9E%E3%82%A6%E3%83%B3%E3%83%88%E3%81%A7%E3%81%8D%E3%81%AA%E3%81%8B%E3%81%A3%E3%81%9F%E3%81%AE%E3%81%AF%E3%81%AA%E3%81%9C%E3%81%A7%E3%81%99%E3%81%8B
   - HybridMount固有のNFSマウント失敗では、リモートNFSサーバー側のrootアクセス権や、QNAPサーバーの場合のNFSv4有効化・共有フォルダー権限が関係する。これはHybridMount固有の条件であり、一般Linuxクライアントへ無条件に適用しない。

### 監査判定・修正注意
- 既存正式登録 `NAS-QNAP-NFS-ACCESS-01` の主要記述（サービス有効化、NFS host access、接続元IP/ネットワーク、アクセス権、showmount確認）は公式資料と整合。
- NFSv3とNFSv4のマウントパスは異なる。NFSv3の`/share/`をNFSv4に付けたり、逆にNFSv4の簡略パスをNFSv3に使う案内は避ける。
- NFSの接続確認は、(1)サービス有効化、(2)共有単位のNFSホスト許可、(3)ネットワーク到達性、(4)クライアント側のNFSバージョン/パス、の順に切り分ける。
- `showmount -e`の表示だけで、実際のマウント・読み書き・UID/GID/ACLまで成功したと判断しない。
- UID/GID・Squash・匿名UID/GID・ACL変換は別テーマ（QNAP-008等）と重複するため、本レコードへ過剰に統合しない。
- 正式データ638件・下書き25件は変更していない。監査ログのみ追記。

### 残る未確認
- Windows Server Client for NFS固有の手順・バージョン差。
- QTS/QuTS heroの版別NFSv3/v4サポートとUI差の全網羅。
- 実機でのNFSv3/v4のマウント、読み書き、再起動後の永続マウント試験。


## NAS手動監査 #125（2026-12-29）— QNAP iSCSIターゲット/LUNの追加照合

### 対象と重複確認
- 下書きID：`NAS-RESEARCH-20261229-QNAP-ISCSI-001`
- 既存正式データ：`NAS-QNAP-ISCSI-TARGET-LUN-01`（正式NASデータ638件内に存在）
- 同一テーマの正式登録済みであることを確認。新規登録・二重登録は行わず、公式資料で安全上の注意と接続確認範囲を追加照合した。

### 公式資料と確認事項
1. QNAP「QNAP NAS で iSCSI ターゲットサービスを作成し、使用する方法」
   https://www.qnap.com/ja-jp/how-to/tutorial/article/qnap-nas-%E3%81%A7-iscsi-%E3%82%BF%E3%83%BC%E3%82%B2%E3%83%83%E3%83%88%E3%82%B5%E3%83%BC%E3%83%93%E3%82%B9%E3%82%92%E4%BD%9C%E6%88%90%E3%81%97%E4%BD%BF%E7%94%A8%E3%81%99%E3%82%8B%E6%96%B9%E6%B3%95
   - iSCSIサービスを有効化し、ターゲットを作成。任意でCHAP認証を設定し、LUNを作成してターゲットにマッピングする。
   - Windows Microsoft iSCSI InitiatorでNAS IPを指定してQuick Connect。CHAP有効時はAdvancedでCHAP log onと専用資格情報を設定する。
   - ファイルベースLUNはブロックベースLUN一覧に表示されない場合があり、その正常性は親ボリュームに従う。
2. QNAP「Set Up iSCSI Target and LUN on QNAP NAS」
   https://austore.qnap.com/knowledge-hub-iscsi-target-lun-windows
   - ターゲットとLUNは別オブジェクトで、LUNをターゲットへマッピングすることでイニシエーターがアクセスできる。
   - ストレージプールの空き容量、到達可能なNASネットワークインターフェース、許可するイニシエーター/資格情報を事前確認する。
   - iSCSIは信頼できるネットワークまたは専用ネットワークで使用し、インターネットへ直接公開しない。
   - サポートされたクラスターストレージ構成でない限り、複数の独立したWindowsホストから同一の書き込み可能LUNへ同時接続しない。データ破損の危険がある。
   - Windows側でディスクをオンライン化・初期化・フォーマットする前に、対象が新規かつ空のLUNであることを確認する。既存データディスクを誤って初期化/フォーマットするとデータ損失する。
3. QNAP「Using Qutil to set Windows Registries on a Windows host」（最終更新2026-02-25）
   https://www.qnap.com/ja-jp/how-to/tutorial/article/qutil-%E3%82%92%E4%BD%BF%E7%94%A8%E3%81%97%E3%81%A6-windows-%E3%83%9B%E3%82%B9%E3%83%88%E4%B8%8A%E3%81%AE-windows-%E3%83%AC%E3%82%B8%E3%82%B9%E3%83%88%E3%83%AA%E3%82%92%E8%A8%AD%E5%AE%9A%E3%81%99%E3%82%8B
   - MPIO構成ではQutilによるWindows側設定が案内される。Windows Server 2008以降等の対象範囲があり、一般的な単一経路接続と混同しない。
   - デュアルコントローラー構成例では管理ポートではなくデータポートのIPを使用し、Initiator IPとTarget portal IPの適切な組み合わせを指定する。

### 監査判定・修正注意
- 既存正式レコードの主要手順（サービス、ターゲット、LUNマッピング、CHAP、Windows Initiator接続）はQNAP公式チュートリアルと整合。
- 安全上の追記候補：iSCSIは専用/信頼ネットワークに限定し、WAN/インターネットへ直接公開しない。クラスタ構成でない複数ホストによる同一書き込みLUN共有は避ける。
- Windowsのディスク管理で初期化・フォーマットする前に、LUNが新規空ディスクであることを確認する。既存LUNのデータを消す操作を通常の接続確認手順に含めない。
- ファイルベースLUNとブロックベースLUNは表示場所・正常性確認が異なる。
- MPIO/Qutilは単一経路の一般接続手順と分離し、対応OS・NASモデル・ネットワーク構成を確認してから案内する。
- 正式NASデータ638件・下書き25件は変更していない。監査ログのみ追記。

### 残る未確認
- Windows Serverの現行各版におけるiSCSI Initiator/MPIOの詳細なサポート条件。
- QTS/QuTS hero各版でのターゲットACL、CHAP/Mutual CHAP、ポート・ファイアウォールのUI差。
- 実機でのCHAP接続、LUN再接続、フェイルオーバー、複数経路、復旧テスト。


## NAS手動監査 #126（2026-12-29）— QNAP Virtualization Station 4 VM保護・復元

### 対象・正式登録
- 対象下書きID：`NAS-RESEARCH-20261229-QNAP-VS-002`
- 既存正式データ638件を照合し、VMバックアップ・スナップショット・復元方式を同一テーマとして扱うレコードは見つからなかった。
- 公式資料で確認できた現行VS4の仕様に範囲を絞り、正式レコード `NAS-QNAP-VS-VM-BACKUP-RESTORE-01` として登録。正式NASデータは638件から639件へ。

### QNAP公式資料
1. 日本語「Virtualization Station 4 の使用方法」
   https://www.qnap.com/ja-jp/how-to/tutorial/article/virtualization-station-4-%E3%81%AE%E4%BD%BF%E7%94%A8%E6%96%B9%E6%B3%95
2. 英語「How to use Virtualization Station 4?」
   https://www.qnap.com/en-us/how-to/tutorial/article/how-to-use-virtualization-station-4
- VMスナップショットはVMの特定時点の状態・データを記録し、その時点へ戻す機能。
- PCIe、SR-IOV、Intel QAT等の物理デバイス、またはSATA仮想ディスクに接続されたVMはスナップショット不可。
- VMバックアップは仮想ディスクと構成ファイルを含むVMコピー。ローカル/リモートデバイスへ保存可能。
- バックアップファイルからの復元は、既存VMを削除して置換する「Overwrite」と、既存VMを保持して新しいVMを作成する方式がある。

### 監査・登録上の修正
- VMスナップショット、VMバックアップ、QTSボリューム/LUNスナップショットを分離。
- 旧版チュートリアルにあるローカルバックアップ直接起動の仕様は現行版の確定仕様として採用しない。
- 上書き復元は既存VMを削除するため、破壊的操作として注意喚起を追加。
- 旧版のローカルバックアップ挙動、異なるNAS間の移行互換性、実機復元試験は未解決事項として残す。
- 下書き `NAS-RESEARCH-20261229-QNAP-VS-002` を正式登録済みに更新し、登録先IDを記録。

### 結果
- 正式NASデータ：639件。
- 下書き：25件（対象下書きは登録済み状態へ更新）。
- 監査判定：公式資料で確認できるVS4の機能範囲は合格。未確認事項は確定仕様に含めず保留。



## NAS下書き全件照合 #127（2026-12-29）— 正式データとの重複・登録状態確認

### 照合対象と結果
- 対象：`data/nas/knowledge-drafts.json` の25件、および `data/nas/knowledge.json` の正式データ639件。
- 25件すべてについて、正式データとの対応レコードを確認。未対応・未登録の下書きは0件。
- 対応内訳：
  - registeredKnowledgeIdによるリンク一致：6件
  - メーカー＋コード一致：14件
  - タイトル一致：5件
- #126で登録した `NAS-RESEARCH-20261229-QNAP-VS-002` は `NAS-QNAP-VS-VM-BACKUP-RESTORE-01` として正式登録済み。
- #120〜#122を含む既存対応分は新規登録せず、正式データとの重複を維持。

### 判定と次工程
- 現行のNAS下書き25件はすべて正式データに対応しており、下書きキュー内に未登録候補は残っていない。
- この照合は下書きキューの登録漏れ確認であり、正式データ639件全件の内容・URL・機種適用範囲を再監査したものではない。
- 次工程はNAS正式データの未解決事項・旧URL・古い資料への依存を優先して棚卸しし、その後、ユーザー指定の定時収集ワークフロー修正へ進む。



## NAS手動監査 #128（2026-12-29）— BUFFALO TeraStation E/Iコード公式一覧の再照合

### 対象
- 正式データ内のBUFFALOコード群。まず異常Eコード10件（E10/E11/E12/E14/E16/E22/E27/E30/E32/E41）と警告Iコード15件（I10/I11/I12/I33/I34/I44/I45/I49/I54/I55/I60/I62/I64/I70/I78）を照合。
- 共通公式資料：BUFFALO FAQ「TeraStationでメール通知（エラー/警告/情報）されるコードについて」
  https://www.buffalo.jp/support/faq/detail/124165788.html （公開2025-11-20、更新2026-12-01）

### 確認できた事項
- 公式一覧で上記コードの表示意味、区分（異常/警告）、メール通知有無を確認。
- メール通知対象はE11/E12/E30/E32、I33。その他上記コードは通知対象外。
- 公式一覧はメール通知対象の有無とコード概要を示すもので、各コードの詳細な原因、復旧手順、対応型番範囲をすべて説明する資料ではない。
- 補助公式資料として、BUFFALOの液晶エラーコード案内 https://www.buffalo.jp/support/other/ts-error.html、TS3020/3010 FAQ https://www.buffalo.jp/support/faq/detail/16062.html、TS5010 FAQ https://www.buffalo.jp/support/faq/detail/16031.html、TS3030 FAQ https://www.buffalo.jp/support/faq/detail/124161806.html を確認。これらは機種シリーズごとの説明であり、全TeraStationへ一般化しない。

### 監査判定
- 既存レコードのコード表記・区分・メール通知属性は共通FAQと整合。
- ただし現在の正式レコードは製品欄が「TeraStation（対象型番は機種別資料で要確認）」であり、対応型番を特定していない。コード一覧の確認だけで各レコードを「verified」「手動監査合格」へ変更するのは不適切。
- よって正式データ639件の内容・ステータスは変更せず、今回の確認は「コード概要・区分・通知属性の照合完了、機種適用範囲と個別対処は未確認」として扱う。
- I49は公式一覧の説明文自体に文言上の不自然さがあるため、文面を補正して確定せず、型番別マニュアルで再確認する。

### 個別資料で追加確認すべき事項
- E10/E11/E12/E14/E16/E22/E30等：対象シリーズ別のドライブ・UPS・冷却・RAID対応手順。
- I11/I12/I18等：ディスク障害・RAIDデグレード時の安全な復旧条件。
- I33/I54：レプリケーション/バックアップ失敗時のタスクログと相手側状態。
- I34/I78：セキュリティーリスク/不正ログインのログ確認、認証情報・ネットワーク対処。
- I60/I62：SSD書き込み寿命/書き込み不可の型番・ファームウェア条件。

### 結果
- 今回照合：異常Eコード10件、警告Iコード15件。
- 新規登録・重複登録なし。正式データ件数639件を維持。
- 判定は部分確認。対応型番の確定と各コードの個別対処資料確認を継続する。


## NAS手動監査 #129（2026-12-29）— BUFFALO TeraStation TS5010 Iコードの機種別監査・正式登録

### 対象と照合
- 正式データ639件を再取得し、BUFFALOの汎用Iコードレコードと機種別登録済みレコードを確認。
- TS5010シリーズ公式FAQ（FAQ ID 16031、公開2016-08-08、更新2023-10-23）を確認：
  https://www.buffalo.jp/support/faq/detail/16031.html
- 同FAQは対象商品をTS5010シリーズと明示し、液晶表示・設定画面・NAS Navigator2でのコード確認方法と個別の内容・対応を掲載。
- 共通コード一覧だけでは機種適用範囲を確定できないため、TS5010専用レコードとして登録し、汎用TeraStationレコードは残す。

### 公式資料で確認し正式登録したコード（TS5010シリーズ限定）
- I11：ドライブの不良セクターが危険な範囲に達する可能性。公式案内はドライブ交換。
- I12：RAIDアレイのデグレード状態。E30/E16/E23等の併発コードも確認する。
- I18：RAIDアレイ再構成中。転送速度低下があり、公式案内は待機。
- I33：レプリケーションまたはフェイルオーバー同期失敗。再同期手順とサブフォルダー権限保持設定の注意を反映。
- I34：ウイルス検出・隔離。隔離ファイルの存在を示すコードであり、NAS全体の侵害範囲までは確定しない。
- I49：フェイルオーバーのメイン機が見つからない。メイン機の起動状態を確認する。
- I54：バックアップジョブ失敗。失敗ジョブ番号、タスク状態、エラー詳細を確認する。
- I60：ドライブの保証総書き込み容量（TBW）到達。公式案内はドライブ交換推奨。
- I62：TBW超過により対象ドライブへ書き込み不可。公式案内はドライブ交換。

### 登録上の注意
- 追加した9件はすべてTS5010シリーズ限定。TS3020/3010、TS3030、TS5020等へそのまま適用しない。
- I34は共通一覧上の一般表記「セキュリティーリスク検出」だけでは具体的な事象が不明確だが、TS5010 FAQではウイルス検出・隔離として説明される。シリーズ差を混同しない。
- ドライブ交換・RAID再構築・レプリケーション再同期は、バックアップ、対象ドライブ、相手機状態を確認して公式手順に従う。Iコードだけで交換対象や原因を断定しない。
- I54の詳細な失敗原因はジョブログ・タスク詳細で確認する必要がある。コード単独では原因未確定。
- I60/I62のSSD/HDD種別・対象型番別互換性は個別ドライブ型番で追加照合が必要。

### 結果
- TS5010シリーズの新規正式レコード：9件（I11/I12/I18/I33/I34/I49/I54/I60/I62）。
- 正式NASデータ：639件から648件へ更新。
- 既存の汎用コードレコードおよびTS3030専用レコードは削除・上書きせず保持。
- TS3020/3010の同コード群は次回監査で専用資料に基づき別途確認する。


## NAS手動監査 #130（2026-12-29）— BUFFALO TeraStation TS3020/TS3010 Iコードの機種別監査・正式登録

### 対象と公式資料
- BUFFALO FAQ ID 16062「INFO・ERRORランプ点灯時の原因・対処方法がわかりません（TS3020/3010シリーズ）」を確認。
- URL：https://www.buffalo.jp/support/faq/detail/16062.html
- 対象商品はTS3020シリーズおよびTS3010シリーズ。コード確認方法、コード別の内容・対処が掲載されている。

### 公式資料に基づき登録したコード
- I11：ドライブの不良セクターが危険な範囲に達する可能性。公式案内はドライブ交換。
- I12：RAIDアレイのデグレード状態。E30/E16/E23等の併発コードも確認する。
- I18：RAIDアレイ再構成中。転送速度低下があり、待機が案内される。
- I33：レプリケーション失敗。再同期、サブフォルダーアクセス権限保持設定の確認、再発時の修理相談を反映。
- I34：ウイルス検出・隔離。通知だけでNAS全体の侵害範囲を確定しない。
- I54：バックアップタスク失敗。タスク設定・保存先・ネットワーク・認証・ログを確認する。

### 登録上の注意
- 新規6件はTS3020/TS3010シリーズ限定。TS5010・TS3030等の別シリーズへ一般化しない。
- I49、I60、I62はこのTS3020/3010 FAQで該当内容を確認できなかったため、今回登録対象外。
- I54はFAQにタスク設定確認が記載されるが、個別の失敗原因まではコード単独で確定できない。
- I34は隔離対象の調査を優先し、感染範囲・業務影響を確認せずに削除しない。

### 結果
- TS3020/TS3010シリーズの新規正式レコード：6件（I11/I12/I18/I33/I34/I54）。
- 正式NASデータ：648件から654件へ更新。
- TS5010・TS3030の機種別レコードと汎用レコードは保持。重複上書きなし。
- 次工程はTS7010/TS6000/TS5020の公式コード表を確認し、適用シリーズごとに不足コードを監査する。


## NAS手動監査 #131（2026-12-29）— BUFFALO TS6000/TS5020/TS7010 Iコードの機種別監査・正式登録

### 公式資料
- TS6000：https://www.buffalo.jp/support/faq/detail/124142282.html
- TS5020：https://www.buffalo.jp/support/faq/detail/124157952.html
- TS7010：https://www.buffalo.jp/support/faq/detail/124158284.html
- BUFFALOはシリーズによりコードの意味・対処が異なると案内しているため、各シリーズ専用レコードとして分離。

### 確認・登録したコード
- TS6000：I11、I12、I18、I33、I54、I59（起動認証失敗）。I59はTS6000固有の掲載コードとして登録。
- TS5020：I11、I12、I18、I33、I49、I54、I60、I62、I78-1、I78-2、I78-3。
- TS7010：I11、I12、I18、I33、I49、I54、I78-1、I78-2、I78-3。
- I78は枝番ごとに意味が異なるため、I78-1（異常なファイル操作）、I78-2（ユーザーのログイン失敗ブロック）、I78-3（IPアドレスのログイン失敗ブロック）として分けた。

### 重要な差異・注意点
- TS6000 FAQではI59（起動認証失敗）が掲載される。TS5020/TS7010 FAQに同じコードが確認できないため横展開しない。
- TS5020 FAQにはI60/I62（TBW到達・書き込み不可）がある。TS6000/TS7010 FAQでは今回確認した範囲に掲載がないため登録しない。
- TS6000 FAQはI78枝番を掲載していない。TS5020/TS7010にあるI78枝番をTS6000へ適用しない。
- TS7010/TS6000/TS5020のFAQは、それぞれ対象型番群をシリーズ名で明示。コードの説明と対処をシリーズ限定で登録した。
- I11/I12等のドライブ・RAID対応は、併発コードと設定画面のドライブ状態を確認する。コード単独で交換対象を決めない。

### 結果
- TS6000：6件、TS5020：11件、TS7010：9件、計26件の新規正式レコード。
- 既存の汎用レコード、TS3030/TS5010/TS3020/TS3010専用レコードは保持し、重複上書きなし。
- 正式NASデータ：654件から680件へ更新。
- 監査はコードの意味・公式対処の照合を対象とする。型番別のドライブ互換性・個別故障原因は各機器の詳細情報で確認する。


## NAS手動監査 #132（2026-12-29）— BUFFALO TeraStation TS6000/TS5020/TS7010 Eコード機種別監査・正式登録

### 公式資料
- TS6000：https://www.buffalo.jp/support/faq/detail/124142282.html
- TS5020：https://www.buffalo.jp/support/faq/detail/124157952.html
- TS7010：https://www.buffalo.jp/support/faq/detail/124158284.html
- 3シリーズそれぞれの公式FAQにあるERRORコード表を確認。シリーズごとに掲載コードと対処内容を照合し、別シリーズへ横展開しない方針とした。

### 機種別に確認したコード
- TS6000：E10、E11、E12、E14、E16、E22、E27、E30、E41、E42（10件）。
- TS5020：E10、E11、E12、E14、E16、E22、E27、E30、E32、E41、E42、E43、E44、E45（14件）。
- TS7010：E10、E11、E12、E14、E16、E22、E27、E30、E32、E41、E42、E43、E44、E45（14件）。
- 合計38件をシリーズ別の正式レコードとして追加。既存の汎用Eコード、TS3030等の他シリーズ専用レコードは保持。

### 重要な差異・安全上の注意
- E32（電源ユニット）はTS5020/TS7010のFAQに掲載。TS6000には今回のFAQで確認できないため登録しない。交換用電源ユニットOP-PU-10R2Uの記載はTS5020/TS7010のFAQに限定。
- E43/E44/E45（SSDキャッシュ関連）はTS5020/TS7010に掲載。TS6000へ流用しない。
- E30はドライブがRAIDアレイから外された状態。再接続後の赤色点滅とNAS Navigator2のI31表示が両方確認できる場合に限りFunctionキー操作を案内。条件がそろわない場合は交換・修理を相談する。
- E22はドライブのマウント失敗。公式FAQにはフォーマット等の記載があるが、データ消失リスクがあるため、登録レコードでは安易なフォーマットを推奨せず、バックアップ・RAID状態・公式手順の確認を先行させた。
- E42は移行処理中止を示し、コードだけでは原因を特定できない。移行ログ・移行元／先の条件を確認し、移行元データを検証完了前に削除しない。
- E32の交換部品、ドライブ交換、SSDキャッシュ操作は型番・構成の適合確認を必須とする。

### 結果
- 新規正式登録：TS6000 10件、TS5020 14件、TS7010 14件、合計38件。
- 正式NASデータ：680件から718件へ。
- 既存汎用レコード・他シリーズ専用レコードは削除・上書きなし。
- 今回は公式FAQのコード定義と対処範囲の照合を合格とした。個別NASの故障原因、ドライブ互換性、実機復旧成否までは保証しない。


## NAS手動監査 #133（2026-12-29）— BUFFALO TeraStation TS5010/TS3020/TS3010 Eコード機種別監査・正式登録

### 公式資料
- TS5010：https://www.buffalo.jp/support/faq/detail/16031.html
- TS3020/TS3010：https://www.buffalo.jp/support/faq/detail/16062.html
- それぞれのシリーズ専用FAQのERRORコード表で、掲載コード・原因・対処を照合。

### 機種別に確認したコード
- TS5010：E10、E11、E12、E14、E16、E22、E27、E30、E32、E42（10件）。
- TS3020/TS3010：E10、E11、E12、E14、E16、E22、E30、E42（8件）。
- 合計18件をシリーズ別正式レコードとして追加。汎用コードおよび他シリーズ専用レコードは保持。

### 適用範囲・安全上の注意
- E27はTS5010 FAQで確認。TS3020/TS3010 FAQでは確認できないため追加しない。
- E32はTS5010 FAQで確認。TS3020/TS3010 FAQでは確認できないため追加しない。OP-PU-10R2Uの交換案内はTS5010の該当FAQに限定し、対象型番適合を確認する。
- E30は対象ドライブの再接続後、赤色点滅とNAS Navigator2のI31表示が両方確認できた場合のみFunctionキー操作を案内する。
- E22はドライブのマウント失敗。フォーマット・RAID再構成はデータ消失リスクがあるため、バックアップと公式手順の確認を先行する。
- E42は移行処理中止を示し、コードだけでは原因を確定できない。移行ログを確認し、移行元データを検証完了前に削除しない。

### 結果
- 新規正式登録：TS5010 10件、TS3020/TS3010 8件、合計18件。
- 既存汎用レコード・他シリーズ専用レコードは削除・上書きなし。
- 今回は公式FAQに記載されたコード定義と対処範囲の照合を合格とした。個別故障原因、実機復旧成否、ドライブ互換性は別途確認事項として扱う。


## NAS手動監査 #134（2026-12-29）— BUFFALO旧世代TeraStation ERRORコード一括照合・正式登録

### 公式資料
- TS5000/5000N、TS-X/V/IX：https://www.buffalo.jp/support/faq/detail/2653.html
- TS3000/TS3000N：https://www.buffalo.jp/support/faq/detail/15134.html
- TS5000系FAQはTS-XシリーズについてファームウェアVer.1.51以降の適用注記あり。シリーズ・ファームウェア差異を保持して登録。
- TS3000系FAQはファームウェアVer.1.12以前／Ver.1.13以降・TS3000Nで液晶表示形式の差がある。

### 照合・登録結果
- TS5000/5000N・TS-X/V/IX：E00～E07、E10～E23、E26、E27、E30の25コード。
- TS3000/3000N：E04、E08、E10、E11、E12、E14、E16、E22、E30の9コード。
- 合計34件をシリーズ群別の正式レコードとして追加。既存汎用レコードは保持し、別シリーズの意味・対処を横展開しない。

### 注意点
- E13はRAIDアレイ番号、E15/E16/E23はドライブ番号を示す。併発コードと対象番号を確認してから判断する。
- E14ディスクチェック中は共有フォルダーを利用できず、処理中に電源を切らない。
- E22は公式FAQにフォーマット・RAID再構成の記載があるが、データ消失リスクがあるため登録情報では事前のバックアップ・RAID状態・機種別手順確認を必須とした。
- E04の再起動反復やディスク取り外し診断は二次障害・データ損失の可能性があるため、無条件の実施を推奨しない。

### 結果
- 新規正式登録34件。
- 正式NASデータ：736件から770件へ。
- 本監査はメーカー公式FAQに記載されたコード定義・適用範囲の照合。実機故障原因やデータ復旧成否は保証しない。


## NAS手動監査 #135（2026-12-29）— I-O DATA LAN DISK共通ログ一覧URLの現行化（378件一括）

### 対象・照合
- 対象：I-O DATA正式NASレコード499件のうち、旧形式URL `https://www.iodata.jp/lib/manual/hdl_log/index.html` を参照していたレコード。
- I-O DATA公式検索結果で現行の「LAN DISKシリーズ ログ・お知らせ一覧」が `https://www.iodata.jp/lib/manual/hdl_log/` として公開・索引化されていることを確認。
- 現行ページはLAN DISKシリーズ共通ログを掲載する一方、実際に出力されるログ・お知らせは搭載機能によって異なる旨、情報レベルのメッセージコードはシステムログに表示されない旨、通知設定による差がある旨を明記。

### 修正内容
- 正式データ内のI-O DATAレコードで旧形式URLと完全一致する `sourceUrl` を、現行公式URL `https://www.iodata.jp/lib/manual/hdl_log/` へ一括更新。
- 更新件数：378件。
- 既に現行URLを使用していた95件、個別Q&A・個別マニュアル・PDFを参照するレコードは変更しない。
- レコード本文、コード定義、機種範囲、ステータス、レビュー判定は変更しない。共通ログ一覧への掲載だけでは全型番の出力を保証しないため、未確認ステータスを維持。

### 監査判定・残件
- 旧URLから現行URLへの出典リンク更新は完了。
- I-O DATA 499件のうち、共通ログ一覧URL群は473件（旧URL378件＋現行URL95件）。残る26件は個別FAQ・マニュアル等を参照しており、別途ページ単位で継続照合する。
- 今回はURL現行化であり、499件全件のコード定義・機種適用範囲・個別対処の完全監査完了を意味しない。
- 正式データの件数は維持し、新規登録・削除・重複追加なし。


## NAS手動監査 #136（2026-12-29）— I-O DATA個別資料・クラウド同期コード出典の現行化

### 公式資料の確認
- RAID構成異常：Q&A s34236。H/X/Aシリーズに加えLシリーズも対象。RAID構成異常時は冗長性が失われるためバックアップを先行し、内蔵ディスク故障・USB HDDのミラーリング/拡張ボリューム状態を切り分ける。
- システムログ欠落：Q&A s33574。正常なシャットダウンを経ない電源断でログの一部が表示されなくなる場合がある。強制電源断がない場合は故障・修理検討。
- ジョブログ：Q&A s20116。LAN DISK Logのfailed/supportログを確認し、詳細は対象型番のマニュアル内検索へ進む。
- 起動不能：Q&A s31279。LinuxベースLANDISKとWindows Storage Server搭載モデルで手順を分ける。
- 508-0000：Q&A s33736。LAN1リンク断。ケーブル、接続先ポート、ハブ、対応速度・ケーブル規格を切り分ける。
- 2408-0000：Q&A s33650。UPS未接続警告。停電時は正常シャットダウンを優先し、UPSケーブル・電源を確認。
- 2410-0000：従来の機種別マニュアル参照に加え、現行Q&A s34050でH/X/A/Lシリーズの停電・UPSバッテリー動作の説明を確認。
- クラウド同期19コード（Amazon S3/Cloud、Dropbox、Azure）：現行の共通ログ一覧に19コードの説明・警告レベルが掲載されていることを確認。旧PDFの記載と現行一覧のコード定義が整合。

### 正式データ修正
- クラウド同期コード19件の `sourceUrl` を旧PDF（4年以上前の版）から現行共通ログ一覧 `https://www.iodata.jp/lib/manual/hdl_log/` へ更新。
- 2410-0000の出典を旧HDL2-Xマニュアルから現行Q&A s34050へ更新し、対象製品をH/X/A/Lシリーズに修正。
- 更新：出典URL20件、対象シリーズ表記1件。新規登録・削除なし。
- その他6件のQ&A出典は現行公式ページでコード・説明・対象範囲を確認。本文の大幅な改変は行わない。

### 判定・未解決
- 上記7件の個別Q&A/機種資料は公式サイト上で確認できた。クラウド同期19件は現行共通ログ一覧でコードの意味・レベルを再照合。
- 共通ログ一覧は機能搭載機種で出力されるログが異なる旨を明記している。対象型番・搭載機能の確定は個別製品マニュアルで行う必要があり、レコードの未確認レビュー状態は維持。
- クラウドサービス側（Amazon S3/Dropbox/Azure）の現在の仕様・認証要件まで保証するものではない。NAS側のコード意味のみ確認。
- I-O DATA 499件のうち、現行共通ログ一覧を参照するレコードは492件、個別Q&A/マニュアル参照は7件となった。重複登録なし。


## NAS手動監査 #137（2026-12-29）— Synology／ASUSTOR公式出典URLの現行化

### Synology（3件）
- System Partition Degraded／Crashedの2レコードは、旧地域URLから現行Knowledge Centerの `https://kb.synology.com/en-global/DSM/tutorial/What_to_do_when_system_partition_failed` へ統一。公式ページは2026-12-09更新で、DSM 7系・旧DSM・DSM Enterpriseの適用差を明記。
- Hyper Backup Restore Onlyは旧en-sg URLから現行 `https://kb.synology.com/en-us/DSM/tutorial/What_can_I_do_when_the_Hyper_Backup_tasks_status_changes_to_Restore_Only` へ更新。公式ページは2026-12-07更新。整合性チェックで宛先バックアップデータ破損が検出されるとRestore Onlyとなり、原因確認・修復後にバックアップタスク再作成を案内。

### ASUSTOR（3件）
- Remote Sync宛先余分ファイル保持：旧en-gbオンラインヘルプからADM V5現行オンラインヘルプへ更新。1対1同期と複数フォルダーを1か所へコピーする方式を区別し、「宛先に余分なファイルを維持」は宛先のみのファイルを保持する設定であることを再確認。
- Dr. ASUSTOR Health Record：旧サポートナレッジベースURLから現行ASUSTOR FAQページへ更新。健康記録にはシステムイベント、カーネルメッセージ、基本設定が含まれ、暗号化されて出力される旨を確認。
- Volume Degraded：一般ナレッジベース入口から「Why is the volume status degraded?」の個別FAQへ更新。ドライブ故障などでRAIDボリュームがDegradedとなる説明を確認。RAIDレベル・許容故障数・実機状況でデータ可用性が異なるため、単一ドライブ故障と決めつけない。

### 結果
- 出典URL更新：6件（Synology 3件、ASUSTOR 3件）。正式データの件数・本文・既存登録状態は維持。
- QNAP 13件は公式出典群を棚卸し。QTS 6.1 RAID Error/Degraded、HBS 3.21 Backup Job、受信ジョブ停止FAQなどの現行公式資料を再確認。RAID Errorは一時的なディスク切断後の再接続が対象で、物理ディスク故障の修復手段ではない点を保持。
- 新規登録・削除なし。出典リンクの現行化であり、個別機種での実機検証を意味しない。


## NAS手動監査 #138（2026-12-29）— 登録済み下書き25件のアーカイブ移管・定時検証失敗の修正

### 検出した問題
- GitHub Actions「Validate Knowledge Data and App」のNASアーカイブ検査が `DRAFT-TS3030-I01` の状態不整合で失敗。
- 調査対象の `data/nas/knowledge-drafts.json` 25件は、いずれも `status=正式登録済み` で、正式ナレッジ側に既登録だった。アクティブ下書きとして残っていたため、検証処理が要求する `verificationStatus=unverified` / `reviewStatus=未確認` と衝突していた。

### 既存正式データとの照合
- 25件すべて照合先を特定。正式ID／登録ID一致20件、タイトル完全一致5件。未照合0件。
- TS3030 I01/I10/I14もそれぞれ `NAS-BUF-TS3030-I01` / `NAS-BUF-TS3030-I10` / `NAS-BUF-TS3030-I14` に登録済み。汎用コード記録とは別にTS3030専用範囲を維持していることを確認。
- 追加登録・正式データの上書き・削除は行わない。

### 修正
- 元の25件全レコードを `data/nas/registered-drafts-archive.json` に移し、元の内容・照合先正式ID・照合方式・アーカイブ日を保存。
- `data/nas/knowledge-drafts.json` は未登録の有効な作業対象だけを保持するアクティブキューとして整理し、`knowledge=[]` / `count=0` に変更。
- 25件の監査履歴はアーカイブおよび本台帳に保持。正式NAS件数770件は変更なし。

### 検証
- 本修正後、GitHub Actionsの検証ワークフローを再実行し、NAS下書き状態チェックが成功することを確認する。
- 未登録下書きが今後追加される場合は、必須の未確認状態（unverified／未確認／unassessed／manufacturer_official）を維持する。


## NAS定時再調査ワークフロー整備 #139（2026-12-29）

### 現状確認
- 既存の `reinvestigate-registered-knowledge.yml` は `data/windows/knowledge.json` とWindows下書きだけを対象としており、NAS正式770件は定期再調査対象外だった。
- NAS正式770件の状態を集計すると、レビュー未確認（`reviewStatus=未確認`）が560件。I-O DATA 499件の大部分を含むため、NAS用の独立した定期再調査経路が必要。
- 新規候補の共通DiscoveryはNAS候補を61件含む一方、NASはWindows用の取得経路から明示的に除外されている。Windows用下書きへ混在させない方針は維持し、NAS用経路を独立させる。

### 実装
- NAS専用 `.github/workflows/reinvestigate-nas-knowledge.yml` を追加。NAS正式データ・NAS下書き・NAS再調査状態・NAS更新候補・NASレポートを独立ファイルで管理。
- NAS定期再調査はJST 06:30／17:30の1日2回、1回30件。未解決URLを最優先し、その後は `reviewStatus=未確認`、`verificationStatus=official_source_checked/unverified/unassessed` 等の未確認レコードを優先して巡回。
- 公式URLが404等の場合はメーカー公式ドメイン内で代替URLを検索し、コード・メーカー・製品情報の本文一致を確認してから更新候補へ保存。正式データは自動上書きしない。
- 更新候補は同一レコード・同一出典URLにつき最新1件のみ保持し、古い候補を蓄積しない。
- 既存Windows正式ナレッジ再調査にも未確認優先と最新候補のみ保持を追加。公式検索対象にSynology/QNAP/ASUSTORも追加。
- 新規Windows/メーカー候補収集はJST 09:17／21:17の1日2回に変更。NASの新規候補はWindows用キューへ混ぜず、独立したNAS取得経路を次工程として整備する。

### 安全性
- Windows用とNAS用は状態・候補・レポートファイルを分離。
- すべての書き込みワークフローは既存の共有concurrency groupを使用し、同時更新を避ける。
- 有料API・外部有料検索サービスは使用しない。既存の無料Bing RSS／DuckDuckGo検索と公式サイト取得を使用。


## NAS定時再調査ワークフロー検証 #140（2026-12-29）

- NAS専用 `.github/workflows/reinvestigate-nas-knowledge.yml` がGitHub Actions上で `active` として登録されたことを確認。
- JST 06:30／17:30のスケジュール、30件/回、未確認優先、未解決URL優先、公式ドメイン別の代替URL検索、正式データ自動上書き禁止を設定。
- Windows側の新規候補収集はJST 09:17／21:17へ変更。Windows既存ナレッジ再調査は従来どおりJST 06:00／17:00。
- GitHub検証ワークフローにWindows/NAS再調査スクリプトの構文検査を追加し、両スクリプトのPython構文検査・NASデータ検査・JavaScript/PWA検査が成功。
- 共有concurrency groupにより、Windows/NASの書き込みジョブは直列化。今回の保存時点ではNAS専用定期ジョブの初回実行はまだ未到来のため、実データ30件の再調査結果は初回スケジュール実行後に確認する。
- 注意：新規NAS候補の発見・取得は既存Windows用Discoveryから分離されている。既存770件の再調査経路は追加済み。NAS新規候補を自動で下書き化する独立パイプラインは次工程。
