"""Trim only known one-shot PCM16 edge silence, without touching musical frames."""
from __future__ import annotations
import struct
import wave

ONE_SHOT_STATUSES=frozenset(("none","one_shot_estimated","runtime_one_shot"))
THRESHOLD=32
BLOCK=65536

def is_one_shot(row):
    return (row.get("loop") or {}).get("status") in ONE_SHOT_STATUSES

def effective_fade(row, fade):
    return 0.0 if is_one_shot(row) else fade

def shorten_edges(source, destination):
    """Return sample-level trim evidence; write destination only if changed.
    PCM16 frame is silent iff all channels abs(sample)<=32. If an edge's
    continuous silence is >=1 s, keep precisely 0.5 s. All-silent files,
    sub-second edges, and interior silence are protected.
    """
    with wave.open(str(source),"rb") as w:
        rate=w.getframerate();channels=w.getnchannels();frames=w.getnframes()
        if w.getsampwidth()!=2 or w.getcomptype()!="NONE":raise ValueError("Expected PCM16 WAV")
        fmt="<"+"h"*channels
        first=None
        for base in range(0,frames,BLOCK):
            w.setpos(base);raw=w.readframes(min(BLOCK,frames-base))
            for offset,samples in enumerate(struct.iter_unpack(fmt,raw)):
                if any(abs(v)>THRESHOLD for v in samples):
                    first=base+offset;break
            if first is not None:break
        if first is None:return {"changed":False,"all_silent":True,"frames":frames,"removed_start":0,"removed_end":0}
        last=None
        upper=frames
        while upper>first:
            base=max(first,upper-BLOCK);w.setpos(base)
            raw=w.readframes(upper-base)
            samples=list(struct.iter_unpack(fmt,raw))
            for offset in range(len(samples)-1,-1,-1):
                if any(abs(v)>THRESHOLD for v in samples[offset]):
                    last=base+offset;break
            if last is not None:break
            upper=base
        assert last is not None and first<=last
        keep=round(rate*.5)
        leading=first;trailing=frames-1-last
        remove_start=leading-keep if leading>=rate else 0
        remove_end=trailing-keep if trailing>=rate else 0
        info={"changed":bool(remove_start or remove_end),"all_silent":False,"frames":frames,
              "leading_frames":leading,"trailing_frames":trailing,
              "removed_start":remove_start,"removed_end":remove_end,"output_frames":frames-remove_start-remove_end,
              "sample_rate":rate,"threshold_pcm16":THRESHOLD}
        if not info["changed"]:return info
        w.setpos(remove_start);remaining=info["output_frames"]
        with wave.open(str(destination),"wb") as out:
            out.setparams(w.getparams())
            while remaining:
                n=min(BLOCK,remaining);block=w.readframes(n)
                if not block:raise EOFError("PCM shortened unexpectedly")
                out.writeframesraw(block);remaining-=len(block)//(channels*2)
        return info
