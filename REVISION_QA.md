# Revision and validation history

This revision retains the previously distributed v1.0 Windows x64 application and matching source as its baseline. Audio and Python third-party runtime binaries and matching source archives are unchanged. No ROMs or audio outputs are packaged.

## Changes
- Verified JP Time/Darkness: independent common 102-track ID/title/order table; ID0064 first, ID0001 and unregistered tracks excluded, registered unused ID71/92/93 last. Time and Darkness keep their own ROM SMD/SWD/common-bank hashes and captured loop evidence.
- GUI displays track number and internal ID; CLI --list includes corresponding track numbers and kana titles for Time/Darkness, and --all follows the common order. ALAC filenames and tags follow this numbering. Sky's pre-existing scan results, list order, title mapping and numbering are unchanged.
- Legacy kana-only estimated alternate annotation removed from 16 affected entries where Japanese/English titles have no corresponding annotation; original wording retained in each row's evidence field.
- Known one-shot tracks: effective fade-out zero; PCM16 leading/trailing edge silence all channels abs<=32 and >=1 second leaves exactly 0.5 seconds. No interior/loop processing; unknown or wholly silent data protected.

## Verification
- Launcher CLI and isolated-configuration GUI self-tests with the three verified Japanese editions: Time/Darkness 102 each, all three title languages and ordering matched; ID1/RAW100 rejected; Sky 196 scan/CLI records compared exactly to published release.
- Seven synthetic edge cases plus existing Time ID0064 verified byte-exact retained samples. Time ID0064 trailing silence: 276163 frames reduced to 22050; shorter leading silence kept.
- Five ALAC conversions of ID67: Time ja with requested fade 5/0 yielded identical decoded PCM hashes; Darkness ja-kana and English; Sky ja. Time/Darkness new track 27/102, Sky existing 148. Codec, title, filename, tags verified.
- Local verification logs are retained separately and are not included in the distribution.


## Stable startup capture verification
- The previous normal RTC implementation showed two naturally varying performances in repeated captures. The verified Japanese editions use the same observed startup profile for the two expected date/time register reads; subsequent RTC reads remain native. Startup signature mismatch is rejected before recording. Unverified ROMs use the original RTC behavior.
- Representative 12-track comparison: two profile recordings per track were bit-exact in raw and final PCM, and all matched previously observed natural recordings in full. Three deliberately insufficient startup delays failed before recording.
- All 357 registered tracks were captured independently with four and eight workers. Raw and final PCM were bit-exact across both passes and matched observed natural variants. Output geometry, filenames, previous metadata fields and expected soundtrack-wide composer tags were confirmed.
- These results apply to the three tested Japanese editions. They do not mean that each earlier recording made with the standard RTC had identical audio.

- Controlled 12-track timing (Core i7-12700, 32 GB RAM): 4 workers 31.84 s; 8 workers 26.06 s; all 12 output file SHA-256 values equal. Performance depends on hardware and workload.

## v1.1.1 release-year metadata verification

- Three verified Japanese editions, four output formats each: 12/12 actual conversions matched the corresponding v1.1 decoded PCM, filenames, existing metadata and test artwork. All nine lossless outputs additionally matched the v1.1 all-track PCM baseline.
- Time and Darkness use 2007; Sky uses 2009. The year is written as ID3 TDRC for MP3/WAV, Vorbis DATE for FLAC and the MP4 date atom for ALAC. No independent YEAR field is emitted in FLAC.
- All three ROM catalog listings (including loop data) were exactly unchanged. Game/region mapping covers the recognized Japanese, North American and European game codes; actual conversion testing used only the three verified Japanese ROMs.
- The emulator, loop/length and encoding processing were not changed.
