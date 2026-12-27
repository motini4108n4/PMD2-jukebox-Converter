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
