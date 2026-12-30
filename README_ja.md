# PMD2-jukebox Converter

Windows x64 向けの非公式変換ツールです。空・時・闇の日本語版を対象とします。所有するROMを指定してください。ROM、ゲーム音声、カバー画像は同梱していません。海外版は未検証です。

`PMD2-jukebox_Converter.exe` を起動し、ROMと出力先を指定して曲を選択します。WAV、FLAC、MP3、ALAC、曲別・共通ループ、目標時間、フェード、タグ、任意のローカルカバーに対応します。曲名言語とUI言語は独立しています。既存出力は保護します。

CLIの例を示します。

~~~powershell
.\PMD2-jukebox_Converter.exe --cli 'C:\path\game.nds' --list
.\PMD2-jukebox_Converter.exe --cli 'C:\path\game.nds' --ids 2 16 --output 'C:\path\new-output' --format FLAC --passes 2
~~~

時・闇の冒頭修正、曲名の根拠、ループの未確認事項は `OPENING_FIX.md` と `data/title_normalization_v7.json` を参照してください。照合詳細から内部IDと根拠を確認できます。

実測結果と残る確認事項は `VALIDATION_RELEASE.md` にまとめています。配布ZIPにはROM、試聴音声、個別実行ログは含めていません。

Windows 10/11 x64 と Microsoft Visual C++ 2015–2022 x64 Redistributable が必要です。Microsoftの再配布DLLは同梱していません。ビルド方法と第三者ライセンスは `BUILD_AND_REPRODUCE.md`、`THIRD_PARTY.md` を参照してください。

タグは Mutagen 1.48.1 を使用し、FFmpeg は USUM/GTI と共通の音声用ビルドです。標準のカバーアートは付属しません。カバーが必要な場合は自分の PNG/JPEG/BMP 画像を指定してください。


## 時・闇版の曲順とタイトル

確認済み日本語版の時・闇の探検隊は、共通の登録済み102曲を採用します。曲順・日本語（漢字／かな）・英語タイトルは `data/time_dark_track_order.json` を使用し、ゲーム音声・楽器バンク・ループ情報は入力した各ROM固有のデータをそのまま使用します。ID0064を1曲目に配置し、ID0001と未登録曲は対象外です。登録済み未使用曲は末尾の3曲として扱います。空の探検隊は従来のジュークボックス順・対応表を使用します。

ループなしと判定された曲はフェードアウトを適用しません。PCM16で全チャンネルの絶対振幅が32以下（約-60.2dBFS）の連続無音が曲の先頭・末尾に1秒以上ある場合、その端は0.5秒残して短縮します。全無音・1秒未満の端・曲中の間・ループ曲はこの処理で変更しません。未確認のループ状態には適用しません。

## v1.1.1 の変更点

- 年タグを日本での初発売年に統一：時・闇の探検隊は2007年、空の探検隊は2009年。言語・地域によらず共通です。
- 音声処理・ループ、既存の曲名・他タグは変更していません。

## v1.1 の変更点

- 並列処理数を最大8（既定2）まで指定できます。利用可能なRAMやCPU負荷を考えて設定してください。既存の音声・ループ処理は変更していません。
- 検証済みの日本語版ROMでは、起動時に読まれる2回のRTC応答だけを同一の実測値に揃え、その後は標準RTCのまま動作します。音声を加工せずに、收録ごとの演奏差の原因を抑えるための処理です。所定の起動時読み取りを確認できない場合は録音開始前に停止し、未検証ROMでは標準RTCを使用します。
- 曲名を「時の海を越えて」、英語の「Sentry Duty」に修正しました。
- 作曲者タグには作品全体の音楽担当クレジットを指定できます。既定値は曲名言語に対応した `飯吉新,坂本英城,いとうけいすけ` または `Arata Iiyoshi,Hideki Sakamoto,Keisuke Ito` です。曲ごとの個別作曲者を示すものではありません。日本語・英語・任意入力・なしを選べ、従来のアーティストやアルバムの設定は保たれます。ジャンルの既定値は全UI言語共通の `Soundtrack` です。

作曲者クレジットの確認資料： [ノイジークロークの制作実績](https://www.noisycroak.co.jp/works/product/pokedan_timedark.html)、[任天堂公式取扱説明書（空の探検隊）](https://www.nintendo.com/eu/media/downloads/games_8/emanuals/nintendo_ds_21/Manual_NintendoDS_PokemonMysteryDungeonExplorersOfSky_EN.pdf#page=29)。


The matching application source and build scripts are in [app/](app/). See [BUILD_FROM_REPOSITORY.md](BUILD_FROM_REPOSITORY.md) for the repository layout, dependency sources, and SHA-256 verification.


[Build from source / 対応ソースとビルド手順](BUILD_FROM_REPOSITORY.md) · [v1.1.1 release](https://github.com/motini4108n4/PMD2-jukebox-Converter/releases/tag/v1.1.1)

V1.1 の検証: 日本語版3作品の全357曲について、4並列と8並列のPCMが全長一致し、通常DeSmuMEで確認した自然な録音とも一致しました。Core i7-12700、32 GB RAMで12曲を比較した結果、31.84秒から26.06秒（18.2%短縮）となり、12曲すべての出力SHA-256が一致しました。速度は環境・曲数によって異なります。

[検証結果](REVISION_QA.md)
