# PMD2-jukebox Converter

A Windows application for extracting audio from `.nds` files of Pokémon Mystery Dungeon: Explorers of Time, Explorers of Darkness, and Explorers of Sky and converting it into common audio formats with track names and metadata.

## System requirements

- Windows 10 or later, 64-bit

## How to use

1. Copy your own dumped `.nds` ROM of Pokémon Mystery Dungeon: Explorers of Time, Explorers of Darkness, or Explorers of Sky to a location of your choice.
2. Extract the ZIP and launch `PMD2-jukebox_Converter.exe` without moving any of the included files or folders.
3. Select the `.nds` file.
4. Set the output format, GUI language, track-name language, track selection, loop options, target playback duration, crossfade, parallel worker count, metadata, and cover art.
5. Start conversion. You can stop a batch in progress from the application.

## Conversion and metadata

- WAV, MP3, ALAC, and FLAC output
- Japanese (hiragana or kanji) and English track names, with independently selectable GUI language
- Manual loop count or automatic loop count based on a target duration
- Loop crossfade and parallel conversion
- Title, artist, album, composer, genre, and track number tags
- Cover art embedding from a usable image

Track-title matching, opening repairs, and loop checks were performed on the Japanese editions of all three games. Waveform agreement has not been confirmed for every track. See the [validation report](VALIDATION_RELEASE.md) for the tested scope and outstanding checks.

## Output location

The application creates an `output` folder in the selected output parent folder and saves converted files there. By default, the parent is the folder containing the EXE. You can select another parent folder using the GUI button. Logs are saved in the `logs` folder beside the EXE.

## Additional notes

- Choose whether to include tracks without registered titles in a batch using the corresponding setting.
- When you select a usable cover image, it is embedded in the metadata. If the image is unavailable, the output has no cover. Cover images are not included.
- The application contains no game data or converted music. Provide your own files that you are authorized to use.
- If the application does not start, install the [Microsoft Visual C++ x64 Redistributable](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist).
- North American and European editions of Explorers of Sky have experimental support, but conversion has not been verified.

## Credits

Code: Codex

Track naming, configuration, fixes, and other adjustments: もちち (motiti)

## Licenses

The original application code is licensed under GPL-3.0-or-later. Third-party software and materials are subject to their respective licenses.

- [LICENSE](LICENSE): application license text
- [LICENSE_SCOPE.md](LICENSE_SCOPE.md): license scope
- [THIRD_PARTY.md](THIRD_PARTY.md): third-party license notices and credits
- [BUILD_AND_REPRODUCE.md](BUILD_AND_REPRODUCE.md): build and reproduction instructions
- Inside the Windows x64 distribution ZIP: license texts and notices are included in `LICENSE`, `THIRD_PARTY.md`, and `licenses/` and `runtime/`.
- [Corresponding sources](https://github.com/motini4108n4/PMD2-jukebox-Converter/releases/tag/v1.0-source): application and third-party component sources and build materials.

Rights to game names, trademarks, music and images remain with their respective owners. This is an unofficial fan-made tool.
