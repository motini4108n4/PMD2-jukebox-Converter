# Building from the v1.1.1 source tree

Use the Git tag [v1.1.1](https://github.com/motini4108n4/PMD2-jukebox-Converter/tree/v1.1.1) for the matching application. The corresponding Windows runtime and third-party sources are available in the [v1.1.1 release](https://github.com/motini4108n4/PMD2-jukebox-Converter/releases/tag/v1.1.1). Earlier release assets are unchanged.

## Obtain the matching assets

Download the ZIP files from that release, check each with SHA256SUMS.txt, or run the supplied verifier in a writable PowerShell checkout:

```powershell
.\fetch_release_assets.ps1 -Destination C:\path\to\new-assets
```

The SOURCE_LOCK.json file in the tagged repository records the filenames, fixed versioned URLs, hashes and sizes. The source tag contains the application code and title-table data; generated code and prebuilt dependencies are not checked into Git.

## Build

The original app/ structure is preserved to retain the build scripts' relative paths. Extract PMD2-jukebox_V1.1.1_DeSmuME_Corresponding_Source.zip into the repository root to restore app/vendor/desmume. Extract the Python/runtime corresponding-source archive into the repository root so corresponding_source/ is alongside app/. Place the verified audio source ZIP at corresponding_source/USUM_Audio_Corresponding_Source.zip (the expected local filename), then follow app/BUILD_AND_REPRODUCE.md and app/build.ps1 from the app/ directory. The Git tree does not include build products or game audio; the release contains the exact modified DeSmuME corresponding-source archive and required third-party sources.

The documented build is a functional reproduction. Compiler versions and build timestamps can cause different binary hashes; we do not claim byte-identical rebuilds on arbitrary toolchains. Never use an unchecked runtime binary or disable its integrity checks to force a build. The source/license notices and game-specific limitations in the README files apply.

## 対応ソース・ビルド

このタグは配布した v1.1.1 のアプリソースと曲名対応表に対応します。上記の版別リリースから実行版と第三者対応ソースを取得し、SOURCE_LOCK.json / SHA256SUMS.txt の SHA-256 を確認してから展開してください。ソフトウェアと曲名表の来歴・ライセンスは README、THIRD_PARTY.md と各依存先の同梱通知を参照してください。配布バイナリと任意の環境で再ビルドしたバイナリの完全一致を保証するものではありません。
