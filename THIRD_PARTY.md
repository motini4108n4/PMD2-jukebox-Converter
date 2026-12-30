# 第三者コンポーネント

| コンポーネント | 使用方法・条件 | 対応ソース |
|---|---|---|
| DeSmuME | 改変したヘッドレス録音実行ファイル、GPL-2.0-or-later | `vendor/desmume`、同梱COPYINGと各ファイルの通知 |
| FFmpeg / ffprobe 9.1 | 別プロセス、LGPL-2.1-or-later設定 | `../corresponding_source/USUM_Audio_Corresponding_Source.zip` 内のソース・ビルド・通知 |
| LAME 3.100 | 交換可能なDLL、GNU Library GPL v2 or later | 同音声ソースZIP、修正パッチとCOPYING |
| Mutagen 1.48.1 | GPL-2.0-or-later; in-process Python metadata writer | Mutagen-1.48.1-Source-no-test-media.zip; runtime/Mutagen-COPYING.txt |
| CPython 3.13.17 / Tcl/Tk / OpenSSL等 | 各ライセンス | `runtime/LICENSE.txt`、`../corresponding_source/python` と依存ソース |
| GCC runtime / winpthreads / zlib | GCC Runtime Library Exception、各通知 | 音声ソースZIPのGCC・MinGW資料、`../corresponding_source/runtime` |

共通FFmpeg/LAMEはUSUMと共通の音声用ビルドに由来し、配布ファイルはGTI公開版の匿名化済みファイルとSHA-256が一致します。以前のGyanビルドは置き換えました。ビルド元と対応ソースの出所は記録しています。第三者バイナリすべてのバイト単位の再ビルド一致は保証していません。

GCC C++ ランタイムの対応ソースと zlib 1.3.2-2 の MSYS2 固定ビルド定義・パッチは `../corresponding_source/runtime` にあります。zlib の公開 PR 1165 パッチは現在の取得ハッシュが固定定義の値と異なります。差分は同梱しない minizip のみを対象とし、経緯を同ディレクトリの `provenance.json` に記録しました。表示用の図版と一部のテスト鍵は除き、変更記録を対応ソース内に保存しています。

アプリとユーザー作成ICOのライセンスは `LICENSE_SCOPE.md` を参照してください。ポケモンの名称・商標等の権利は各権利者に帰属します。ゲーム素材や第三者のカバーアートは同梱していません。


FFmpeg/ffprobe/LAME は公開済み GTI と同じ、コンパイラ診断文中の絶対パスを匿名化したバイナリです。匿名化による変換コード自体の変更はありません。元と配布版のハッシュ、匿名化手順は source-audio-runtime.lock.json、audio-runtime.lock.json、tools/sanitize_audio_paths.py に記録しました。

Windows 標準の GDI+ をユーザー選択カバーのプレビューと BMP 変換に利用します（ライブラリの追加同梱なし）。タグの書き込みは同梱した Mutagen のみで行い、tag-cli/TagLib は同梱・使用しません。

../corresponding_source/ などの相対パスは、タグ付きソース内の app/ を基準としています。対応ソースの取得手順は [BUILD_FROM_REPOSITORY.md](BUILD_FROM_REPOSITORY.md) を参照してください。

UIアイコンの作成: motiti（もちち）。既存アイコンを本人が手作業で作成したものです。図柄に関する各権利者の権利表記は維持します。
