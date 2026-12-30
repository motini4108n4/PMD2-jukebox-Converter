"""Console entry point for automation and validation."""
import argparse,json,threading,sys
from pathlib import Path
from pipeline import scan_rom,convert_batch
if hasattr(sys.stdout,"reconfigure"): sys.stdout.reconfigure(encoding="utf-8",errors="replace")
if hasattr(sys.stderr,"reconfigure"): sys.stderr.reconfigure(encoding="utf-8",errors="replace")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--version",action="version",version="PMD2-jukebox Converter v1.1.1")
    p.add_argument("rom",type=Path)
    p.add_argument("--list",action="store_true")
    select=p.add_mutually_exclusive_group()
    select.add_argument("--ids",type=int,nargs="+")
    select.add_argument("--all",action="store_true")
    p.add_argument("--output",type=Path)
    p.add_argument("--format",choices=("WAV","FLAC","MP3","ALAC"),default="FLAC")
    p.add_argument("--language",default="ja")
    p.add_argument("--passes",type=int,default=2)
    p.add_argument("--fade",type=float,default=0)
    p.add_argument("--workers",type=int,default=2)
    p.add_argument("--seconds",type=float,default=120)
    p.add_argument("--minutes",type=float,default=0)
    p.add_argument("--cover",type=Path)
    p.add_argument("--artist",default="")
    p.add_argument("--album",default="")
    p.add_argument("--genre",default="Soundtrack")
    composer=p.add_mutually_exclusive_group()
    composer.add_argument("--composer",default=None,help="Custom composer credit (empty string omits the tag).")
    composer.add_argument("--composer-language",choices=("game","ja","en","none"),default="game",help="Whole-game music staff credit; default follows track-title language.")
    a=p.parse_args(); scan=scan_rom(a.rom)
    if a.list:
        fields=("id","label","title_ja","title_en","title_status","usage","content_hint","related_sky_id","file_match","loop")
        if scan.get("track_order_mode")=="time_dark_registered":
            fields+=("track_number","title_ja_kana","time_dark_registered")
        print(json.dumps({"code":scan["code"],"verified_rom":scan["verified_rom"],"hooks":scan["hooks"],
              "records":[{k:r.get(k) for k in fields} for r in scan["records"]]},ensure_ascii=False))
        return 0
    if not a.output or not (a.ids or a.all): p.error("--output and --ids or --all are required for conversion")
    valid={r["id"] for r in scan["records"]}
    ids=([r["id"] for r in scan["records"]] if scan.get("track_order_mode")=="time_dark_registered" else sorted(valid)) if a.all else list(dict.fromkeys(a.ids))
    if not set(ids)<=valid: p.error("Unknown track ID")
    settings={"output":str(a.output),"format":a.format,"title_language":a.language,
              "passes":a.passes,"fade":a.fade,"workers":a.workers,"fallback_seconds":a.seconds,
              "minutes":a.minutes,"cover":str(a.cover) if a.cover else "", "artist":a.artist,
              "album":a.album,"genre":a.genre,"composer":a.composer,"composer_choice":a.composer_language}
    results=convert_batch(a.rom,scan,ids,settings,threading.Event(),print)
    return 0 if all(r["status"]=="ok" for r in results) else 1
if __name__=="__main__": sys.exit(main())
