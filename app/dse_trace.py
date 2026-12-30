"""Discover retail ARM9 DSE loop handlers for diagnostic tracing."""
import struct


def discover_loop_handlers(rom):
    if rom.region != "JP" or rom.revision != 0:
        raise ValueError("DSE trace is validated only for Japanese revision 0")
    base, data = rom.arm9()
    variants = [
        (struct.pack("<3I", 0xe92d4010, 0xe592c020, 0xe1a04000), 0x4c,
         (0xe5820020, 0xe12fff1e), 0x20),
        (struct.pack("<3I", 0xe92d4010, 0xe592101c, 0xe1a04000), 0x34,
         (0xe582001c, 0xe5d12000), 0x1c),
    ]
    hits = []
    for prefix, delta, stub, offset in variants:
        pos = 0
        while (pos := data.find(prefix, pos)) >= 0:
            if pos % 4 == 0 and pos + delta + 8 <= len(data):
                if struct.unpack_from("<2I", data, pos + delta) == stub:
                    end, begin = base + pos, base + pos + delta
                    pair = struct.pack("<II", end, begin)
                    table = data.find(pair)
                    if table >= 0 and data.find(pair, table + 4) < 0:
                        hits.append({"begin": begin, "end": end, "offset": offset})
            pos += 4
    if len(hits) != 1:
        raise ValueError(f"DSE loop handler signature: {len(hits)} candidates")
    return hits[0]
