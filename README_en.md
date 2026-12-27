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
