"""Conservative SMD loop analysis based on the pmd-sky DSE implementation.

This parser deliberately distinguishes verified event positions from raw byte
candidates.  Unknown event encodings never become loop points automatically.
"""

from __future__ import annotations

import argparse
import json
import struct
from datetime import datetime, timezone
from pathlib import Path


SHORT_WAITS = [0x60, 0x48, 0x40, 0x30, 0x24, 0x20, 0x18, 0x12, 0x10, 0x0C, 0x09, 0x08, 0x06, 0x04, 0x03, 0x02]
# The SMD song header stores ticks per quarter note at song+0x12.
# The three examined Japanese releases use 48. The driver timer is separate.
SEQUENCE_TICKS_PER_EIGHTH_BEAT = 6
SEQUENCE_TICKS_PER_BEAT = 48
SAMPLE_RATE = 44100
EVENT_NAMES = {
    0x90: "WaitSame",
    0x91: "WaitDelta",
    0x92: "Wait8",
    0x93: "Wait16",
    0x94: "Wait24",
    0x95: "WaitUntilFadeout",
    0x98: "EndTrack",
    0x99: "MainLoopBegin",
    0x9C: "SubLoopBegin",
    0x9D: "SubLoopEnd",
    0x9E: "SubLoopBreakOnLastIteration",
}

# The returned pointer is after the event parameters.  These entries are
# source-verified for the events encountered before the first loop in the
# current test song; the remaining event forms remain intentionally unknown.
CONTROL_PARAMETER_LENGTHS = {
    # Operand advances checked against the JP Sky ARM9 DSE dispatch table.
    0xB2: 1, 0xB4: 2, 0xB5: 1, 0xBE: 1, 0xBF: 1, 0xC0: 0,
    0xD0: 1, 0xD1: 1, 0xD2: 1, 0xD4: 3, 0xD6: 2, 0xDC: 5, 0xF6: 1,
    0xDB: 1,  # SetKeyBendRange, pmd-sky main_020721B0.c
    0xE3: 1,  # DseTrackEvent_SetExpression (event opcode + one byte)
    0xA4: 1,  # SetBpm
    0xA5: 1,  # SetBpm2
    0xA8: 2,  # SetBank
    0xA9: 1,  # SetBankMsb
    0xAA: 1,  # SetBankLsb
    0xAB: 1,  # Dummy1Byte
    0xAC: 1,  # SetInstrument
    0xA0: 1,  # SetOctave
    0xA1: 1,  # OctaveDelta
    0xE0: 1,  # SetVolume
    0xE1: 1,  # VolumeDelta
    0xE2: 3,  # VolumeFade
    0xE8: 1,  # SetPan
    0xE9: 1,  # PanDelta
    0xEA: 3,  # PanFade
    0xD7: 2,  # SetKeyBend
}


def u32(data: bytes, offset: int) -> int:
    return struct.unpack_from("<I", data, offset)[0]


def aligned_chunk_end(data: bytes, offset: int) -> int:
    # Chunk byte +8 is the alignment in bytes (4 for trk, 16 for song).
    # Treating it as an exponent skips subsequent 4-byte-aligned tracks.
    alignment = data[offset + 8]
    if alignment not in (1, 2, 4, 8, 16, 32, 64):
        raise ValueError("Invalid chunk alignment")
    size = u32(data, offset + 0x0C)
    return offset + ((0x10 + size + alignment - 1) & ~(alignment - 1))


def iter_chunks(data: bytes, start: int, limit: int | None = None):
    limit = len(data) if limit is None else min(limit, len(data))
    offset = start
    while offset + 0x10 <= limit:
        kind = data[offset : offset + 4].decode("ascii", errors="replace")
        end = aligned_chunk_end(data, offset)
        if end <= offset or end > limit:
            break
        yield offset, kind, u32(data, offset + 0x0C), end
        if kind == "eod ":
            break
        offset = end


def parse_tracks(data: bytes) -> list[dict]:
    if data[0x40:0x44] != b"song":
        raise ValueError("song chunk not found")
    song_offset = 0x40
    song_size = u32(data, song_offset + 0x0C)
    song_end = aligned_chunk_end(data, song_offset)
    # SMD song chunks use a negative/sentinel size in some PMD2 files.  The
    # game loader does not use this field to bound the nested track scan.
    if song_size > len(data) or song_end <= song_offset:
        song_end = len(data)
    # DseSequence_LoadSong receives song+0x10, then scans at song+0x40.
    tracks = []
    for offset, kind, size, end in iter_chunks(data, song_offset + 0x40, song_end):
        if kind != "trk ":
            continue
        payload_start = offset + 0x14
        if size < 4: raise ValueError("Truncated track header")
        payload_end = min(offset + 0x10 + size, len(data))
        tracks.append(
            {
                "index": len(tracks),
                "offset": offset,
                "data_offset": payload_start,
                "data_size": payload_end - payload_start,
                "data": data[payload_start:payload_end],
            }
        )
    if not tracks or len(tracks) != data[0x56]:
        raise ValueError("Track count does not match song header")
    return tracks


def raw_candidates(track: dict) -> list[dict]:
    data = track["data"]
    wanted = {0x98: "EndTrack", 0x99: "MainLoopBegin", 0x9C: "SubLoopBegin", 0x9D: "SubLoopEnd", 0x9E: "SubLoopBreakOnLastIteration"}
    return [
        {"byte_offset": track["data_offset"] + i, "opcode": opcode, "event": wanted[opcode]}
        for i, opcode in enumerate(data)
        if opcode in wanted
    ]


def conservative_events(track: dict) -> dict:
    """Parse only event forms whose byte consumption is established by source.

    A control event not covered here stops the verified walk.  The caller can
    still inspect raw candidates, but they are not promoted to loop events.
    """
    data = track["data"]
    pos = 0
    ticks = 0
    previous_wait = 0
    verified = []
    main_loop = None
    end_events = []
    subloops = []
    tempo_events = []
    stopped_reason = None
    while pos < len(data):
        start = pos
        opcode = data[pos]
        pos += 1
        if 0x80 <= opcode <= 0x8F:
            previous_wait = SHORT_WAITS[opcode - 0x80]
            ticks += previous_wait
            verified.append({"byte_offset": track["data_offset"] + start, "opcode": opcode, "event": "ShortWait", "ticks": ticks})
            continue
        if opcode < 0x80:
            if pos >= len(data):
                stopped_reason = "truncated_note_header"
                break
            note_header = data[pos]
            pos += 1
            extra = note_header >> 6
            if pos + extra > len(data):
                stopped_reason = "truncated_note_duration"
                break
            pos += extra
            verified.append({"byte_offset": track["data_offset"] + start, "opcode": opcode, "event": "Note", "ticks": ticks})
            continue
        if opcode == 0x90:
            verified.append({"byte_offset": track["data_offset"] + start, "opcode": opcode, "event": "WaitSame", "ticks": ticks})
            ticks += previous_wait
            continue
        if opcode == 0x91:
            if pos >= len(data):
                stopped_reason = "truncated_wait_delta"
                break
            previous_wait = (previous_wait + struct.unpack("b", data[pos : pos + 1])[0]) & 0xFFFFFFFF
            pos += 1
            ticks += previous_wait
            continue
        if opcode == 0x92:
            if pos >= len(data):
                stopped_reason = "truncated_wait8"
                break
            previous_wait = data[pos]
            pos += 1
            ticks += previous_wait
            continue
        if opcode == 0x93:
            if pos + 2 > len(data):
                stopped_reason = "truncated_wait16"
                break
            previous_wait = int.from_bytes(data[pos : pos + 2], "little")
            pos += 2
            ticks += previous_wait
            continue
        if opcode == 0x94:
            if pos + 3 > len(data):
                stopped_reason = "truncated_wait24"
                break
            previous_wait = int.from_bytes(data[pos : pos + 3], "little")
            pos += 3
            ticks += previous_wait
            continue
        if opcode == 0x95:
            if pos >= len(data):
                stopped_reason = "truncated_wait_fadeout"
                break
            verified.append({"byte_offset": track["data_offset"] + start, "opcode": opcode,
                             "event": "ConditionalWait", "ticks": ticks})
            pos += 1
            continue
        if opcode == 0x98:
            end_events.append({"byte_offset": track["data_offset"] + start, "ticks": ticks})
            verified.append({"byte_offset": track["data_offset"] + start, "opcode": opcode, "event": "EndTrack", "ticks": ticks})
            # The first pass ends here. DSE jumps to loop_start on subsequent passes.
            break
        if opcode == 0x99:
            if main_loop is None:
                main_loop = {"byte_offset": track["data_offset"] + pos, "ticks": ticks}
            verified.append({"byte_offset": track["data_offset"] + start, "opcode": opcode, "event": "MainLoopBegin", "ticks": ticks})
            continue
        if opcode == 0x9C:
            if pos >= len(data):
                stopped_reason = "truncated_subloop_begin"
                break
            count = data[pos]
            pos += 1
            subloops.append({"begin_byte_offset": track["data_offset"] + start, "start_byte_offset": track["data_offset"] + pos, "count": count, "start_ticks": ticks})
            continue
        if opcode in (0x9D, 0x9E):
            verified.append({"byte_offset": track["data_offset"] + start, "opcode": opcode, "event": EVENT_NAMES[opcode], "ticks": ticks})
            continue
        if opcode in CONTROL_PARAMETER_LENGTHS:
            length = CONTROL_PARAMETER_LENGTHS[opcode]
            if pos + length > len(data):
                stopped_reason = f"truncated_event_0x{opcode:02X}"
                break
            pos += length
            if opcode in (0xA4, 0xA5):
                tempo_events.append({"byte_offset": track["data_offset"] + start, "bpm": data[pos - 1], "ticks": ticks})
            verified.append({"byte_offset": track["data_offset"] + start, "opcode": opcode, "event": f"Control_0x{opcode:02X}", "ticks": ticks})
            continue
        stopped_reason = f"unimplemented_event_0x{opcode:02X}"
        break
    return {
        "verified": verified,
        "main_loop": main_loop,
        "end_events": end_events,
        "subloops": subloops,
        "tempo_events": tempo_events,
        "verified_until_byte_offset": track["data_offset"] + pos,
        "verified_ticks": ticks,
        "stopped_reason": stopped_reason,
    }


def sequence_samples_at_tick(tick: int, tempo_events: list[dict], default_bpm: int | None,
                             tpqn: int = SEQUENCE_TICKS_PER_BEAT) -> int | None:
    """Convert an SMD sequence tick to 44.1 kHz samples using DSE tempo."""
    if tick < 0 or not 1 <= tpqn <= 1024:
        return None
    bpm = int(default_bpm or 120)
    previous_tick = 0
    seconds = 0.0
    for event in sorted(tempo_events, key=lambda item: int(item["ticks"])):
        event_tick = int(event["ticks"])
        event_bpm = int(event["bpm"])
        if event_tick > tick:
            break
        if event_tick > previous_tick:
            seconds += (event_tick - previous_tick) * 60.0 / (bpm * tpqn)
            previous_tick = event_tick
        bpm = event_bpm
    seconds += (tick - previous_tick) * 60.0 / (bpm * tpqn)
    return round(seconds * SAMPLE_RATE)


def analyze_bytes(data: bytes, name: str = "input.smd") -> dict:
    tpqn = int.from_bytes(data[0x52:0x54], "little")
    tracks = parse_tracks(data)
    result_tracks = []
    for track in tracks:
        result_tracks.append(
            {
                "index": track["index"],
                "data_offset": track["data_offset"],
                "data_size": track["data_size"],
                "conservative": conservative_events(track),
                "raw_loop_candidates": raw_candidates(track),
            }
        )
    verified = [
        item
        for track in result_tracks
        for item in ([{"track": track["index"], **track["conservative"]["main_loop"]}] if track["conservative"]["main_loop"] else [])
    ]
    loop_ticks = {(item["ticks"], end["ticks"]) for track in result_tracks for item in ([track["conservative"]["main_loop"]] if track["conservative"]["main_loop"] else []) for end in track["conservative"]["end_events"]}
    tempo_events = [event for track in result_tracks for event in track["conservative"]["tempo_events"]]
    # Tracks are visited in file order. Retain the last tempo at a tick and
    # expose conflicts because simultaneous driver scheduling can differ.
    tempo_by_tick = {}
    tempo_values = {}
    for event in tempo_events:
        tick, value = int(event["ticks"]), int(event["bpm"])
        if value:
            tempo_by_tick[tick] = value
            tempo_values.setdefault(tick, set()).add(value)
    tempo_map = [{"ticks": tick, "bpm": value} for tick, value in sorted(tempo_by_tick.items())]
    tempo_conflicts = [tick for tick, values in tempo_values.items() if len(values) > 1]
    bpm = tempo_map[0]["bpm"] if tempo_map else None
    has_unparsed_data = any(track["conservative"]["stopped_reason"] for track in result_tracks)
    all_tracks_end = bool(result_tracks) and all(track["conservative"]["end_events"] for track in result_tracks)
    uncertain_flow = any(t["conservative"]["subloops"] or any(
        e["event"] == "ConditionalWait" for e in t["conservative"]["verified"]) for t in result_tracks)
    if len(loop_ticks) == 1 and bpm and not has_unparsed_data and not uncertain_flow and 1 <= tpqn <= 1024:
        loop_status = "estimated"
    elif not loop_ticks and not has_unparsed_data and all_tracks_end and not uncertain_flow and 1 <= tpqn <= 1024:
        loop_status = "one_shot_estimated"
    else:
        loop_status = "unknown"
    loop_info = {
        "status": loop_status,
        "source": "SMD",
        "start_tick": next(iter(loop_ticks))[0] if len(loop_ticks) == 1 else None,
        "end_tick": next(iter(loop_ticks))[1] if len(loop_ticks) == 1 else None,
        "ticks_per_beat": tpqn,
        "seq_ticks_per_eighth_beat": tpqn / 8,
        "tempo_bpm": bpm,
        "tempo_map": tempo_map,
        "start_sample": None,
        "end_sample": None,
        "loop_count": None,
        "infinite": True if loop_status == "estimated" else (False if loop_status == "one_shot_estimated" else None),
        "uncertain_flow": uncertain_flow,
        "tempo_conflict_ticks": sorted(tempo_conflicts),
        "track_count": len(result_tracks),
        "loop_tick_pairs": [list(pair) for pair in sorted(loop_ticks)],
        "unknown_reason": ("unparsed_event" if has_unparsed_data else
            "conditional_or_subloop" if uncertain_flow else
            "multiple_or_missing_loop_periods" if loop_status == "unknown" else None),
        "sample_conversion": "unknown",
    }
    if loop_info["status"] == "estimated":
        loop_info["start_sample"] = sequence_samples_at_tick(loop_info["start_tick"], tempo_map, bpm, tpqn)
        loop_info["end_sample"] = sequence_samples_at_tick(loop_info["end_tick"], tempo_map, bpm, tpqn)
        loop_info["sample_rate"] = SAMPLE_RATE
        loop_info["sample_conversion"] = "SMD_header_tpqn_and_tempo_map_at_44100Hz"
    elif loop_info["status"] == "one_shot_estimated" and all_tracks_end:
        end_tick=max(e["ticks"] for t in result_tracks for e in t["conservative"]["end_events"])
        loop_info["end_tick"]=end_tick
        loop_info["end_sample"]=sequence_samples_at_tick(end_tick,tempo_map,bpm or 120,tpqn)
        loop_info["sample_rate"]=SAMPLE_RATE
    return {
        "schema_version": 1,
        "source_smd": name,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "file_size": len(data),
        "track_count": len(tracks),
        "loop_status": loop_status,
        "loop": loop_info,
        "verified_main_loop_events": verified,
        "tracks": result_tracks,
        "method": "pmd-sky DSE source-derived chunk parsing; unknown event forms are not guessed",
    }

def analyze(path: Path) -> dict:
    return analyze_bytes(path.read_bytes(), path.name)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("smd", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = analyze(args.smd)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{args.smd.name}: tracks={result['track_count']} status={result['loop_status']} verified_main_loops={len(result['verified_main_loop_events'])}")
    for track in result["tracks"]:
        conservative = track["conservative"]
        print(
            f"  track={track['index']} size={track['data_size']} "
            f"stop={conservative['stopped_reason']} "
            f"raw_loop_candidates={len(track['raw_loop_candidates'])} "
            f"main_loop={conservative['main_loop']} "
            f"end={conservative['end_events']}"
        )
    print(f"  loop={result['loop']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
