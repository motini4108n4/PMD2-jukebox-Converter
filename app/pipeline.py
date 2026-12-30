"""Conversion jobs, encoding and metadata for PMD2-jukebox Converter."""
from __future__ import annotations
import json, math, os, re, shutil, subprocess, tempfile, threading, wave
from statistics import median
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from game_data import Nds, discover_hooks, digest
from dse_loops import analyze_bytes

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT / "tools"
CATALOG = ROOT / "data" / "catalog.json"
RATE = 44100
FORMATS = {"WAV":".wav", "FLAC":".flac", "MP3":".mp3", "ALAC":".m4a"}
ALBUMS = {"sky":"ポケモン不思議のダンジョン 空の探検隊",
          "time":"ポケモン不思議のダンジョン 時の探検隊",
          "dark":"ポケモン不思議のダンジョン 闇の探検隊"}
ALBUMS_EN = {"sky":"Pokémon Mystery Dungeon: Explorers of Sky",
             "time":"Pokémon Mystery Dungeon: Explorers of Time",
             "dark":"Pokémon Mystery Dungeon: Explorers of Darkness"}

# Game-wide soundtrack credits; not per-track composition attribution.
COMPOSERS_JA={k:"飯吉新,坂本英城,いとうけいすけ" for k in ALBUMS}
COMPOSERS_EN={k:"Arata Iiyoshi,Hideki Sakamoto,Keisuke Ito" for k in ALBUMS}
RELEASE_YEARS={"time":"2007","dark":"2007","sky":"2009"}


def composer_for(game, title_language="ja", choice="game", custom=""):
    if choice=="none": return ""
    if choice=="custom": return custom
    language=("ja" if title_language in ("ja","ja_kana") else "en") if choice=="game" else choice
    return (COMPOSERS_JA if language=="ja" else COMPOSERS_EN).get(game,"")

class Cancelled(Exception): pass

def scan_rom(path):
    catalogs=json.loads(CATALOG.read_text(encoding="utf-8"))
    with Nds(Path(path)) as rom:
        hooks=discover_hooks(rom)
        rows=rom.banks()
        known=catalogs[rom.game]
        verified_rom=rom.region=="JP" and digest(rom.data)==known["rom_sha256"]
        byid={r["id"]:r for r in known["records"]}
        result=[]
        for row in rows:
            previous=byid.get(row["id"])
            same=previous and all(row[k]==previous[k] for k in
                 ("smd_sha256","swd_sha256","common_sha256"))
            if same:
                copied=dict(previous)
                if not verified_rom:
                    copied["loop"]=dict(copied["loop"])
                    loop=copied["loop"]
                    if loop.get("status")=="runtime_loop": loop["status"]="estimated"
                    elif loop.get("status")=="runtime_one_shot": loop["status"]="one_shot_estimated"
                    loop["waveform_status"]="unverified_for_rom"
                    loop.pop("pcm_period_samples",None);loop.pop("runtime_period_samples",None)
                    copied["runtime_audit"]={"status":"source_rom_only"}
                    copied["audio_capture_status"]="unverified_for_rom"
                    copied["usage"]={"status":"unknown","evidence":"Source ROM classification only"}
                    if copied.get("title_status")=="confirmed": copied["title_status"]="estimated"
                result.append(copied)
                continue
            # Other regions/revisions may have different IDs or arrangements.
            candidates=[r for r in known["records"] if r["smd_sha256"]==row["smd_sha256"]
                        and r["swd_sha256"]==row["swd_sha256"]]
            target=candidates[0] if len(candidates)==1 else {}
            try:
                loop=analyze_bytes(rom.read("sound/bgm/"+row["file"]),row["file"])["loop"]
                loop=dict(loop)
                if loop["status"]=="confirmed": loop["status"]="estimated"
                if loop["status"]=="none": loop["status"]="one_shot_estimated"
            except (ValueError, IndexError, OverflowError):
                loop={"status":"unknown"}
            result.append({**row,"sky_id":None,"sky_jukebox_number":None,
                "title_ja":target.get("title_ja"),"title_en":target.get("title_en"),
                "title_status":"estimated" if target.get("title_ja") else "unknown",
                "mapping_basis":"unique exact SMD and SWD; common bank unverified" if target else "unmatched",
                "loop":loop,"notes":"Unverified regional data"})
        # The verified Japanese Time/Darkness ROMs share a title/order table,
        # but retain their own ROM sequence, banks, playback hooks and loop evidence.
        # Never overwrite Sky's catalogue, ordering or output path.
        time_dark_order = rom.game in ("time", "dark") and verified_rom
        if time_dark_order:
            table=json.loads((ROOT / "data" / "time_dark_track_order.json").read_text(encoding="utf-8"))
            order=table["records"]
            by_source={r["id"]:r for r in result}
            if len(order)!=102 or len({r["id"] for r in order})!=102 or any(r["id"] not in by_source for r in order):
                raise ValueError("Time/Darkness registered title table does not match ROM")
            chosen=[]
            for entry in order:
                row=dict(by_source[entry["id"]])
                for key in ("track_number","title_ja","title_ja_kana","title_en"):
                    row[key]=entry[key]
                row["time_dark_registered"]=True
                row["time_dark_kana_evidence"]=entry["kana_evidence"]
                chosen.append(row)
            result=chosen
        elif rom.game=="sky":
            used={r["sky_jukebox_number"] for r in result if r.get("sky_jukebox_number")}
            next_number=max(used,default=0)+1
            for row in sorted(result,key=lambda r:r["id"]):
                if row.get("sky_jukebox_number"): row["track_number"]=row["sky_jukebox_number"]
                else:
                    row["track_number"]=next_number; next_number+=1
        else:
            # Unverified regional/revision data follow the existing fallback path.
            if rom.game in ("time", "dark") and rom.region=="JP":
                result=[row for row in result if row["id"]!=1]
            for row in result: row["track_number"]=row["id"]+1
        for row in result: row["setting_key"]=f"{rom.code}:{row['id']}"
        scan={"game":rom.game,"code":rom.code,"revision":rom.revision,"verified_rom":verified_rom,
              "hooks":hooks,"records":result}
        if time_dark_order:scan["track_order_mode"]="time_dark_registered"
        return scan

def safe_name(s):
    s=re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", str(s)).strip().rstrip(". ")
    if not s: return "unknown"
    if s.split(".")[0].upper() in {"CON","PRN","AUX","NUL",*(f"COM{i}" for i in range(1,10)),*(f"LPT{i}" for i in range(1,10))}:
        s="_"+s
    return s[:160]

def title_for(row,language):
    # Explicit fallback keeps unverified names out of tags.
    key="title_"+language.replace("-","_")
    return row.get(key) or f"bgm{row['id']:04}"

def run_process(cmd, cancel, *, cwd=None, env=None, log=None):
    if cancel.is_set(): raise Cancelled()
    flags=subprocess.CREATE_NO_WINDOW if os.name=="nt" else 0
    with tempfile.TemporaryFile() as stream:
        proc=subprocess.Popen([str(x) for x in cmd],cwd=cwd,env=env,stdout=stream,
                              stderr=subprocess.STDOUT,creationflags=flags)
        try:
            while proc.poll() is None:
                if cancel.wait(.2):
                    proc.terminate()
                    try: proc.wait(timeout=5)
                    except subprocess.TimeoutExpired: proc.kill(); proc.wait()
                    raise Cancelled()
            stream.seek(0)
            detail=stream.read().decode("utf-8","replace")
            if log: log(detail)
            if proc.returncode:
                raise RuntimeError(f"{Path(str(cmd[0])).name} ({proc.returncode}): {detail[-1500:]}")
            return detail
        finally:
            if proc.poll() is None: proc.terminate(); proc.wait()

def trim_wave(src, dst, frames, start=0):
    with wave.open(str(src),"rb") as inp:
        if inp.getframerate()!=RATE or inp.getsampwidth()!=2 or inp.getnchannels()!=2:
            raise ValueError("Unexpected emulator PCM format")
        if start>=inp.getnframes(): raise ValueError("Loop start exceeds capture")
        inp.setpos(max(0,start))
        remaining=min(max(0,frames),inp.getnframes()-start)
        with wave.open(str(dst),"wb") as out:
            out.setparams(inp.getparams())
            while remaining:
                n=min(remaining,65536)
                block=inp.readframes(n)
                if not block: break
                out.writeframesraw(block); remaining-=len(block)//4

def non_silent(path):
    with wave.open(str(path),"rb") as w:
        while block:=w.readframes(65536):
            if any(block): return True
    return False

def copy_rom_for_capture(src, dst, cancel):
    # The emulator may create save sidecars. Give each job a private copy so
    # all writes stay in its temporary directory, including during parallel runs.
    with Path(src).open("rb") as inp, Path(dst).open("xb") as out:
        while block:=inp.read(1024*1024):
            if cancel.is_set(): raise Cancelled()
            out.write(block)

def waveform_period(loop):
    """Return a tightly clustered measured period, or None when evidence is weak."""
    if loop.get("waveform_status")=="sample_lag_cluster":
        value=loop.get("pcm_period_samples")
        return value if isinstance(value,int) and value>0 else None
    if loop.get("waveform_status") != "period_corroborated":
        return None
    start, end = loop.get("start_sample"), loop.get("end_sample")
    if not isinstance(start, int) or not isinstance(end, int) or end <= start:
        return None
    expected = end - start
    lags = [w["lag"] for w in loop.get("waveform_windows", [])
            if w.get("correlation", 0) >= .75 and isinstance(w.get("lag"), int)
            and abs(w["lag"] - expected) <= 1103]
    clusters = [[v for v in lags if abs(v - center) <= 220] for center in lags]
    if not clusters:
        return None
    best = max(clusters, key=lambda c: (len(c), -abs(median(c) - expected)))
    return round(median(best)) if len(best) >= 3 else None

def playback_period(loop):
    measured=waveform_period(loop)
    if measured: return measured
    if loop.get("status")=="runtime_loop": return loop.get("runtime_period_samples")
    start,end=loop.get("start_sample"),loop.get("end_sample")
    return end-start if isinstance(start,int) and isinstance(end,int) and end>start else None

def plan_capture(row, settings):
    loop=row.get("loop") or {}
    start=loop.get("start_sample"); end=loop.get("end_sample")
    valid=(loop.get("status") in ("confirmed","estimated","runtime_loop") and isinstance(start,int)
           and isinstance(end,int) and 0<=start<end and end< RATE*3600)
    overrides=settings.get("per_track",{})
    passes=int(overrides.get(row.get("setting_key",str(row["id"])),
               overrides.get(str(row["id"]),settings.get("passes",2))))
    passes=max(1,min(32,passes))
    minutes=float(settings.get("minutes",0) or 0)
    if valid:
        period=playback_period(loop) or (end-start)
        if loop.get("status")=="runtime_loop":
            if minutes>0: passes=max(1,min(32,1+round((minutes*60*RATE-end)/period)))
            final=end+period*(passes-1)
        else:
            if minutes>0: passes=max(1,min(32,round((minutes*60*RATE-start)/period)))
            final=start+period*passes
        return math.ceil((final+2*RATE)*60/RATE), final
    # One-shot estimates are kept separate from loop estimates.
    end_tick_sample=loop.get("end_sample")
    if loop.get("status") in ("none","one_shot_estimated","runtime_one_shot") and isinstance(end_tick_sample,int):
        seconds=max(1,min(3600,end_tick_sample/RATE+4))
    else: seconds=max(1,min(3600,float(settings.get("fallback_seconds",120))))
    return math.ceil(seconds*60), None

def convert_one(path, scan, row, settings, cancel, log):
    if cancel.is_set(): raise Cancelled()
    audit=row.get("runtime_audit") or {}
    if audit.get("status") in ("unmatched_trace","ambiguous_trace_base","fingerprint_only","error"):
        raise RuntimeError("Selected sequence was not verified in the emulator; conversion skipped")
    if row.get("audio_capture_status")=="silent_or_failed":
        raise RuntimeError("Selected sequence has no verified audible capture; conversion skipped")
    output=Path(settings["output"]).expanduser().resolve()
    output.mkdir(parents=True,exist_ok=True)
    fmt=settings.get("format","FLAC")
    if fmt not in FORMATS: raise ValueError("Unsupported output format")
    title=(title_for(row,settings.get("title_language","ja"))
           if row.get("time_dark_registered") or row.get("title_reference_sky_id") is not None or row.get("title_status")!="estimated" or settings.get("estimated",True)
           else f"bgm{row['id']:04}")
    # Internal ID stays in the filename even when titles coincide.
    number=row.get("track_number",row["id"]+1)
    final=output/(f"{number:03d}_{safe_name(title)}"+FORMATS[fmt])
    if final.exists(): raise FileExistsError(str(final))
    hooks=scan["hooks"]
    env=os.environ.copy()
    env["EXPLORERS_HOOKS"]=",".join(f"{hooks[k]:x}" for k in ("play","volume","send","current","buffer"))
    ffmpeg=Path(settings.get("ffmpeg") or TOOLS/"ffmpeg.exe")
    frames, final_frames=plan_capture(row,settings)
    # Separate directories isolate emulator state and permit safe parallel jobs.
    with tempfile.TemporaryDirectory(prefix=".explorers-",dir=output) as temp:
        work=Path(temp); capture=work/"capture.wav"; trimmed=work/"input.wav"
        stage=work/("result"+FORMATS[fmt])
        local_rom=work/"input.nds"
        copy_rom_for_capture(path,local_rom,cancel)
        cmd=[TOOLS/"desmume-pmd2-cli.exe","--rom",local_rom,"--track",str(row["id"]),
             "--warmup-frames","600","--frames",str(frames),"--output",capture]
        # Boot profile only for the ROM verified against the distributed JP catalog.
        if scan.get("verified_rom", False):
            cmd.append("--stable-boot-profile")
        run_process(cmd,cancel,cwd=work,env=env)
        if not capture.is_file() or not non_silent(capture):
            raise RuntimeError("Empty or silent emulator capture")
        if final_frames is not None: trim_wave(capture,trimmed,final_frames)
        else: shutil.copyfile(capture,trimmed)
        from edge_silence import is_one_shot, shorten_edges, effective_fade
        if is_one_shot(row):
            edges=work/"one_shot_edge_trim.wav"
            edge_info=shorten_edges(trimmed,edges)
            if edge_info["changed"]:
                trimmed=edges
                log(f"ID {row['id']:04}: shortened one-shot edge silence; removed {edge_info['removed_start']} leading, {edge_info['removed_end']} trailing PCM frames")
        with wave.open(str(trimmed),"rb") as w: duration=w.getnframes()/w.getframerate()
        args=[ffmpeg,"-hide_banner","-loglevel","error","-nostdin","-y","-i",trimmed]
        filters=[]
        fade=effective_fade(row,max(0,min(60,float(settings.get("fade",0)))))
        if fade and duration>0: filters.append(f"afade=t=out:st={max(0,duration-fade):.6f}:d={min(fade,duration):.6f}")
        if filters: args+=["-af",",".join(filters)]
        rate=settings.get("sample_rate","source")
        channels=settings.get("channels","source")
        if rate!="source": args+=["-ar",str(rate)]
        if channels!="source": args+=["-ac",str(channels)]
        if fmt=="WAV": args+=["-c:a",{"16":"pcm_s16le","24":"pcm_s24le","32":"pcm_s32le"}[str(settings.get("bits","16"))]]
        elif fmt=="FLAC": args+=["-c:a","flac","-compression_level",str(settings.get("flac","5"))]
        elif fmt=="MP3":
            args+=["-c:a","libmp3lame"]
            if settings.get("mp3_mode","CBR")=="VBR": args+=["-q:a","2"]
            else: args+=["-b:a",str(settings.get("bitrate","192"))+"k"]
        else: args+=["-c:a","alac","-f","ipod"]
        lang=settings.get("title_language","ja")
        album=settings.get("album") or (ALBUMS_EN if lang=="en" else ALBUMS)[scan["game"]]
        artist=settings.get("artist") or ("Chunsoft" if lang=="en" else "チュンソフト")
        genre=settings.get("genre") or "Soundtrack"
        composer=settings.get("composer")
        if composer is None:
            composer=composer_for(scan["game"],lang,settings.get("composer_choice","game"),settings.get("composer_custom",""))
        number=row.get("track_number",row["id"]+1)
        tags={"TITLE":title,"ARTIST":artist,"ALBUM":album,"ALBUMARTIST":artist,
              "GENRE":genre,"TRACKNUMBER":str(number),"TRACKTOTAL":str(len(scan["records"])),
              "COMMENT":f"{scan['code']} bgm{row['id']:04}"}
        for k,v in tags.items(): args+=["-metadata",f"{k}={v}"]
        args+=[stage]
        run_process(args,cancel)
        from tag_backend import tag_file
        from cover_support import cover_bytes
        cover=settings.get("cover")
        image,mime=cover_bytes(cover) if cover else (None,"image/png")
        metadata={"title":title,"artist":artist,"album":album,"albumartist":artist,
                  "genre":genre,"composer":composer,"track":f"{number}/{len(scan['records'])}",
                  "year":RELEASE_YEARS[scan["game"]],
                  "comment":tags["COMMENT"]}
        if cancel.is_set(): raise Cancelled()
        tag_file(stage,metadata,image,mime)
        if cancel.is_set(): raise Cancelled()
        if os.name=="nt": os.rename(stage,final)
        else: os.link(stage,final); stage.unlink()
    return str(final)

def convert_batch(path, scan, ids, settings, cancel, notify):
    byid={r["id"]:r for r in scan["records"]}
    workers=max(1,min(8,int(settings.get("workers",2)),len(ids) or 1))
    results=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures={pool.submit(convert_one,path,scan,byid[i],settings,cancel,notify):i for i in ids}
        for future in as_completed(futures):
            i=futures[future]
            try: result={"id":i,"path":future.result(),"status":"ok"}
            except Cancelled: result={"id":i,"status":"cancelled"}
            except Exception as e: result={"id":i,"status":"error","error":str(e)}
            results.append(result); notify(f"{i:04d}: {result['status']} "+result.get("error",result.get("path","")))
    return results
