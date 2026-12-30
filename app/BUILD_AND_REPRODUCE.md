# ビルドと再現

Windows x64、CPython 3.13、MSYS2 UCRT64 の GCC 16.2、Meson、Ninja、pkg-config、GLib、SDL2、zlib を用意します。`build.ps1 -Python <python.exe> -Msys <ucrt64/bin>` はDeSmuME、解析ツール、ICO付きランチャーをビルドします。書き込み可能な独立コピーで実行してください。既存の製品フォルダでは実行しないでください。

FFmpeg/LAME のビルド手順と対応ソースは `../corresponding_source/USUM_Audio_Corresponding_Source.zip` にあります。`AUDIO_BUILD_AND_LICENSES.md` を参照してください。配布バイナリは公開済みGTIの匿名化版とSHA-256が一致します。バイト単位の再現は保証しません。

Mutagen 1.48.1 は ../corresponding_source/Mutagen-1.48.1-Source-no-test-media.zip の純 Python ソースを runtime/Lib/mutagen に展開します。package_runtime.py に同じ手順を含めています。Rust/TagLib は不要です。

Python本体と依存ソースは `../corresponding_source/python`、GCC/MinGW等は音声ソースZIPと `../corresponding_source/runtime` にあります。CPython公式バイナリと各依存DLLの全てを同一バイトで再構築したことは確認できていません。Microsoftの再頒布物は同梱せず、利用先の公式再頒布パッケージを使用します。


音声バイナリは GTI 公開版の匿名化済みファイルを使用します。共有ソースの音声ビルドを行った後、tools/sanitize_audio_paths.py を使って同じ匿名化を適用できます。元と最終版の SHA-256 は各 lock.json を参照してください。


v1.1 のタグ付きリポジトリは app/ の構成を保持しています。版別リリースから Python・ランタイム対応ソース ZIP と DeSmuME 対応ソース ZIP を取得し、リポジトリ直下へ展開してください。corresponding_source/ は app/ と同じ階層、DeSmuME ソースは app/vendor/desmume/ に配置されます。共通音声ソース ZIP (PMD2-jukebox_V1.1_Audio_Corresponding_Source.zip) は corresponding_source/USUM_Audio_Corresponding_Source.zip という名前で配置します。詳しい取得先とハッシュ照合は [BUILD_FROM_REPOSITORY.md](../BUILD_FROM_REPOSITORY.md) を参照してください。
