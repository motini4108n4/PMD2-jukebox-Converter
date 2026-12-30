"""Read-only NDS filesystem, DSE metadata and validated ARM9 hook discovery."""
from __future__ import annotations
import hashlib
import mmap
import re
import struct
from pathlib import Path

GAMES = {
    "C2SJ": ("sky", "JP"), "C2SE": ("sky", "NA"), "C2SP": ("sky", "EU"),
    "YFTJ": ("time", "JP"), "YFTE": ("time", "NA"), "YFTP": ("time", "EU"),
    "YFYJ": ("dark", "JP"), "YFYE": ("dark", "NA"), "YFYP": ("dark", "EU"),
}

def u16(data, off):
    return struct.unpack_from("<H", data, off)[0]

def u32(data, off):
    return struct.unpack_from("<I", data, off)[0]

def digest(data):
    return hashlib.sha256(data).hexdigest()

class Nds:
    """All access is read-only. Paths are taken from the cartridge's FNT."""
    def __init__(self, path: Path):
        self.path = Path(path).resolve()
        self.file = self.path.open("rb")
        try:
            self.data = mmap.mmap(self.file.fileno(), 0, access=mmap.ACCESS_READ)
            if len(self.data) < 0x200:
                raise ValueError("Truncated NDS header")
            self.code = self.data[12:16].decode("ascii")
            self.revision = self.data[0x1e]
            if self.code not in GAMES:
                raise ValueError("Unsupported game code: " + self.code)
            self.game, self.region = GAMES[self.code]
            self.files = self._files()
        except Exception:
            self.close()
            raise
    def close(self):
        if hasattr(self, "data"): self.data.close()
        self.file.close()
    def __enter__(self): return self
    def __exit__(self, *args): self.close()
    def _files(self):
        fnt, fntlen, fat, fatlen = struct.unpack_from("<IIII", self.data, 0x40)
        if fnt + fntlen > len(self.data) or fat + fatlen > len(self.data) or fntlen < 8:
            raise ValueError("Invalid NDS FNT/FAT")
        count = u16(self.data, fnt + 6)
        if not 1 <= count <= 4096 or count * 8 > fntlen:
            raise ValueError("Invalid directory table")
        result, visited = {}, set()
        def walk(index, prefix):
            if index >= count or index in visited: raise ValueError("Invalid directory tree")
            visited.add(index)
            pos = fnt + u32(self.data, fnt + index * 8)
            file_id = u16(self.data, fnt + index * 8 + 4)
            while True:
                if not fnt <= pos < fnt + fntlen: raise ValueError("Invalid FNT entry")
                size = self.data[pos]; pos += 1
                if not size: break
                length = size & 0x7f
                if not length or pos + length > fnt + fntlen: raise ValueError("Invalid filename")
                name = self.data[pos:pos+length].decode("ascii", "strict"); pos += length
                if "/" in name or "\\" in name or name in (".", ".."): raise ValueError("Invalid filename")
                if size & 0x80:
                    if pos + 2 > fnt + fntlen: raise ValueError("Invalid directory ID")
                    child = u16(self.data, pos); pos += 2
                    if child < 0xf000: raise ValueError("Invalid directory ID")
                    walk(child - 0xf000, prefix + name + "/")
                else:
                    if file_id * 8 + 8 > fatlen: raise ValueError("Invalid file ID")
                    start, end = struct.unpack_from("<II", self.data, fat + file_id * 8)
                    if not 0 <= start <= end <= len(self.data): raise ValueError("Invalid FAT range")
                    key = (prefix + name).lower()
                    if key in result: raise ValueError("Duplicate path")
                    result[key] = (start, end)
                    file_id += 1
        walk(0, "")
        return result
    def read(self, name):
        start, end = self.files[name.lower()]
        return self.data[start:end]
    def arm9(self):
        off, _, base, size = struct.unpack_from("<IIII", self.data, 0x20)
        if off + size > len(self.data) or base < 0x02000000 or base + size > 0x02400000:
            raise ValueError("Invalid ARM9 segment")
        return base, self.data[off:off+size]
    def banks(self):
        names = sorted(n for n in self.files if re.fullmatch(r"sound/bgm/bgm\d{4}\.smd", n))
        common = "sound/bgm/bgm.swd"
        if not names or common not in self.files: raise ValueError("SOUND/BGM or common bank missing")
        common_data = self.read(common)
        if common_data[:4] != b"swdl": raise ValueError("Invalid common SWD")
        common_hash = digest(common_data)
        rows = []
        for name in names:
            data = self.read(name)
            if len(data) < 0x40 or data[:4] != b"smdl": raise ValueError("Invalid SMD: " + name)
            bank = name[:-4] + ".swd"
            bank_data = self.read(bank) if bank in self.files else None
            if bank_data is not None and bank_data[:4] != b"swdl": raise ValueError("Invalid SWD: " + bank)
            rows.append({"id": int(name[-8:-4]), "file": name.rsplit("/", 1)[-1],
                "label": data[0x20:0x30].split(b"\0")[0].decode("ascii", "replace").strip(),
                "smd_sha256": digest(data), "swd_sha256": digest(bank_data) if bank_data else None,
                "common_sha256": common_hash})
        return rows

def _literal(data, base, offset):
    word = u32(data, offset)
    if word & 0x0f7f0000 != 0x051f0000: raise ValueError("Expected PC-relative LDR")
    pos = offset + 8 + ((word & 0xfff) if word & (1 << 23) else -(word & 0xfff))
    if not 0 <= pos <= len(data)-4: raise ValueError("Invalid literal")
    return u32(data, pos)

def _branch(data, base, offset):
    word = u32(data, offset)
    if word >> 24 != 0xeb: raise ValueError("Expected ARM BL")
    displacement = word & 0xffffff
    if displacement & 0x800000: displacement -= 0x1000000
    return base + offset + 8 + displacement * 4

def discover_hooks(rom):
    """Match ARM calling conventions and cross-check both playback paths.

    This recognizes the observed compiler layout. Unknown layouts fail closed.
    No Sky address is applied to Time/Darkness.
    """
    if rom.revision != 0: raise ValueError("ROM revision has no validated hook profile")
    base, data = rom.arm9()
    def word(pos): return u32(data, pos)
    def pc_load(w, reg, cond):
        return (w & 0xff7ff000) == ((cond << 28) | 0x051f0000 | (reg << 12))
    candidates = []
    for pos in range(0, len(data)-0x100, 4):
        w = word(pos)
        if w != 0xe92d4038: continue
        if not pc_load(word(pos+4), 1, 14) or word(pos+8) != 0xe1a05000: continue
        if word(pos+12) != 0xe1550001 or not pc_load(word(pos+16), 0, 1): continue
        if word(pos+20) != 0x11d000b2 or word(pos+24) != 0x11550000: continue
        if word(pos+28) != 0x08bd8038: continue
        try:
            # Validate command type 3 and matching volume entry and send target.
            if word(pos+0x34) != 0xe3a00003: continue
            vol = pos + 0x7c
            if word(vol) != 0xe92d40f8 or not pc_load(word(vol+4), 3, 14): continue
            if word(vol+8) != 0xe1a06000 or word(vol+0x30) != 0xe3a00003: continue
            send = _branch(data, base, pos+0x6c)
            if send != _branch(data, base, vol+0x68): continue
            current = _literal(data, base, pos+0x10)
            if current != _literal(data, base, vol+0x10): continue
            sendpos = send - base
            if not 0 <= sendpos <= len(data)-0x10 or word(sendpos) != 0xe92d4010: continue
            if not pc_load(word(sendpos+4), 1, 14): continue
            if _literal(data, base, sendpos+4) != current + 0x14: continue
            if not 0x02000000 <= current < 0x023ff000 or current & 1: continue
            candidates.append({"play": base+pos, "volume": base+vol, "send": send,
                               "current": current, "buffer": current+0x64})
        except (ValueError, struct.error): continue
    if len(candidates) != 1:
        raise ValueError(f"ARM9 hook discovery found {len(candidates)} validated candidates")
    return candidates[0]
