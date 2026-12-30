# PMD2-jukebox Converter

An audio conversion tool for Windows x64, supporting Japanese editions of Pokémon Mystery Dungeon: Explorers of Sky, Time and Darkness. Select your own ROM. No ROMs, game audio or cover art are included. Other regions have not been verified.

Launch PMD2-jukebox_Converter.exe, choose a ROM and output directory, and select tracks. The tool supports WAV, FLAC, MP3 and ALAC, per-track and shared loop settings, target duration, fades, metadata tags and a user-selected local cover. Track-title language is independent of UI language. Existing outputs are protected.

CLI examples:

~~~powershell
.\PMD2-jukebox_Converter.exe --cli 'C:\path\game.nds' --list
.\PMD2-jukebox_Converter.exe --cli 'C:\path\game.nds' --ids 2 16 --output 'C:\path\new-output' --format FLAC --passes 2
~~~

See OPENING_FIX.md and data/title_normalization_v7.json for the Time/Darkness opening repair, track title evidence and remaining loop verification. Track details show internal IDs and evidence.

See VALIDATION_RELEASE.md for verified and unverified items. The distribution does not include ROMs, game recordings or private run logs.

Requires Windows 10/11 x64 and the Microsoft Visual C++ 2015–2022 x64 Redistributable. Microsoft redistributable DLLs are not bundled. See BUILD_AND_REPRODUCE.md and THIRD_PARTY.md for build and license details.

Metadata uses Mutagen 1.48.1 with the same audio-focused FFmpeg build as USUM/GTI. No default cover artwork is shipped. Choose your own PNG/JPEG/BMP if desired.


## Track order and titles for Time and Darkness

The verified Japanese Explorers of Time and Darkness ROMs use a shared 102-track list of registered titles. Order and Japanese (kanji/kana) and English titles come from `data/time_dark_track_order.json`. The selected ROM retains its own audio, instrument banks and loop metadata. ID0064 is track 1; ID0001 and unregistered tracks are excluded. The three registered unused tracks are placed last. Explorers of Sky retains its original jukebox order and title mapping.

Known non-looping tracks do not receive a fade-out. For PCM16, an edge frame is silent when all channels have absolute amplitude at most 32 (about -60.2 dBFS). A continuous silent edge of at least one second is shortened to leave precisely 0.5 seconds. Entirely silent data, shorter edges, internal pauses, looped tracks and tracks with unknown loop status are not altered by this edge processing.

## Changes in v1.1.1

- The year tag now uses the original Japanese release year in all languages and regions: 2007 for Explorers of Time/Darkness and 2009 for Explorers of Sky.
- Existing audio processing, loop handling, track titles and other tags are unchanged.

## Changes in v1.1

- Up to eight parallel conversions can be selected (default: two); choose a level appropriate for the available RAM and CPU resources. The original audio processing and loop handling remain unchanged.
- For the verified Japanese ROMs, the headless emulator stabilizes two initial RTC register responses to the same observed startup profile, then uses normal RTC behavior. This prevents a known source of naturally varying performances without processing the recorded audio. Captures stop before recording if the expected startup signature is not observed. Unverified ROMs retain the standard RTC behavior.
- Corrected the Japanese title of “Crossing the Sea of Time” and the English spelling “Sentry Duty”.
- Composer tags can include the soundtrack-wide music staff credit. The defaults follow the title language: `飯吉新,坂本英城,いとうけいすけ` or `Arata Iiyoshi,Hideki Sakamoto,Keisuke Ito`. These names are game-wide credits, not individual track composer attribution. Japanese, English, custom and no composer options are available. Existing artist and album settings remain unchanged. The genre default is `Soundtrack` in every UI language.

Credit references: [noisycroak production credits](https://www.noisycroak.co.jp/works/product/pokedan_timedark.html) and [Nintendo's Explorers of Sky manual](https://www.nintendo.com/eu/media/downloads/games_8/emanuals/nintendo_ds_21/Manual_NintendoDS_PokemonMysteryDungeonExplorersOfSky_EN.pdf#page=29).


The matching application source and build scripts are in [app/](app/). See [BUILD_FROM_REPOSITORY.md](BUILD_FROM_REPOSITORY.md) for the repository layout, dependency sources, and SHA-256 verification.


[Build from source / 対応ソースとビルド手順](BUILD_FROM_REPOSITORY.md) · [v1.1.1 release](https://github.com/motini4108n4/PMD2-jukebox-Converter/releases/tag/v1.1.1)



V1.1 verification: all 357 tracks in the three Japanese editions matched in full-length PCM in independent four- and eight-worker captures, and matched observed natural DeSmuME recordings. In a controlled 12-track test (Core i7-12700, 32 GB RAM), four workers took 31.84 seconds and eight took 26.06 seconds (18.2% shorter), with all 12 output SHA-256 hashes identical. Actual speed varies with hardware and workload.

[Validation results](REVISION_QA.md)
