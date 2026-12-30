"""Windows Tk frontend. All game files are opened read-only."""
from __future__ import annotations
import ctypes, json, os, queue, sys, threading
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
from pipeline import ROOT, scan_rom, convert_batch, title_for, waveform_period, playback_period

from ui_layout import UnifiedLayout, UI_WORDS
LANGS=("ja","en","ko","zh-CN","zh-TW")
LANG_NAMES=("日本語","English","한국어","简体中文","繁體中文")
EXTRA={
 "空版の承認名":("Approved Sky title","승인된 하늘의 탐험대 곡명","已认可的空版曲名","已認可的空版曲名"),
 "ROMファイル":("ROM file","ROM 파일","ROM 文件","ROM 檔案"),
 "内部ID":("Internal ID","내부 ID","内部 ID","內部 ID"),
 "曲名":("Title","곡명","曲名","曲名"),
 "照合":("Match","대조","匹配","比對"),
 "ループ":("Loop","루프","循环","循環"),
 "確定":("Confirmed","확정","已确认","已確認"),
 "未確認":("Unverified","미확인","未确认","未確認"),
 "未照合":("Unmatched","미확인","未匹配","未比對"),
 "単発（未確認）":("One-shot (unverified)","단발 (미확인)","单次（未确认）","單次（未確認）"),
 "不明":("Unknown","알 수 없음","未知","未知"),
 "曲別回数":("Track passes","곡별 반복","单曲次数","單曲次數"),
 "共通回数":("Common passes","공통 반복","统一次数","共同次數"),
 "不明曲の収録秒数":("Unknown track seconds","미확인 곡 녹음 초","未知曲目秒数","未知曲目秒數"),
 "設定":("Settings","설정","设置","設定"),
 "FFmpeg の場所":("FFmpeg path","FFmpeg 경로","FFmpeg 路径","FFmpeg 路徑"),
 "画像なし":("No image","이미지 없음","无图片","無圖片"),
 "読み込み":("Load","불러오기","加载","載入"),
 "停止中":("Stopping","중지 중","正在停止","正在停止"),
 "選択した曲を編集":("Edit selected track","선택 곡 편집","编辑所选曲目","編輯所選曲目"),
 "出力先":("Output directory","출력 폴더","输出目录","輸出目錄"),
 "既存ファイルは保護されます":("Existing files are protected","기존 파일은 보호됩니다","保护现有文件","保護現有檔案"),
 "未確認の曲名を使用":("Use unverified titles","미확인 곡명 사용","使用未确认曲名","使用未確認曲名"),
 "読込完了":("Loaded","불러옴","已加载","已載入"),
 "処理中":("Working","처리 중","处理中","處理中"),
 "完了":("Complete","완료","完成","完成"),
 "曲名を選択してください":("Select tracks first","곡을 선택하세요","请先选择曲目","請先選擇曲目"),
 "未検証の地域":("Unverified region","미검증 지역","未验证地区","未驗證地區"),
 "曲の詳細":("Track details","곡 정보","曲目详情","曲目詳細資料"),
 "曲を1件選択してください":("Select one track","곡 하나를 선택하세요","请选择一首曲目","請選擇一首曲目"),
 "PCM未確認":("PCM unverified","PCM 미확인","PCM 未验证","PCM 未驗證"),
 "ループ命令あり":("Loop command found","루프 명령 있음","存在循环指令","有循環指令"),
 "終了命令あり":("End command found","종료 명령 있음","存在结束指令","有結束指令"),
 "再生未照合":("Playback unverified","재생 미확인","播放未验证","播放未驗證"),
 "ROMが変更されました。再度読み込んでください。":("The ROM has changed. Please load it again.","ROM이 변경되었습니다. 다시 불러오세요.","ROM 已更改，请重新加载。","ROM 已變更，請重新載入。"),
 '技術情報を表示':('Show technical details', '기술 정보 표시', '显示技术信息', '顯示技術資訊'),
 '曲の概要に戻る':('Back to track summary', '곡 요약으로 돌아가기', '返回曲目概要', '返回曲目概要'),
 
 '曲名が未確認です。':('The track title is unverified.', '곡명이 확인되지 않았습니다.', '曲名尚未确认。', '曲名尚未確認。'),
}

def normalize_language(tags):
    for tag in tags:
        p=str(tag).replace("_","-").lower().split("-")
        if p[0] in ("ja","en","ko"): return p[0]
        if p[0]=="zh":
            if any(x in p[1:] for x in ("hant","tw","hk","mo")): return "zh-TW"
            if any(x in p[1:] for x in ("hans","cn","sg")): return "zh-CN"
    return "ja"

def os_language():
    if os.name=="nt":
        try:
            from ctypes import wintypes
            fn=ctypes.WinDLL("kernel32",use_last_error=True).GetUserPreferredUILanguages
            fn.argtypes=[wintypes.DWORD,ctypes.POINTER(wintypes.ULONG),wintypes.LPWSTR,ctypes.POINTER(wintypes.ULONG)]
            fn.restype=wintypes.BOOL
            count=wintypes.ULONG(); size=wintypes.ULONG()
            if fn(8,ctypes.byref(count),None,ctypes.byref(size)):
                buf=ctypes.create_unicode_buffer(size.value)
                if fn(8,ctypes.byref(count),buf,ctypes.byref(size)):
                    return normalize_language([x for x in buf[:].split("\0") if x])
        except (OSError,AttributeError,ValueError): pass
    return "ja"

def settings_path():
    base=Path(os.environ.get("EXPLORERS_CONFIG_DIR") or
             Path(os.environ.get("LOCALAPPDATA",Path.home()))/"PMD2-jukebox_Opening_Candidate")
    return base/"settings.json"

def defaults():
    lang=os_language()
    return {"ui":lang,"title_language":"ja","rom":"","output":"",
       "format":"FLAC","sample_rate":"source","channels":"source","bits":"16",
       "flac":"5","bitrate":"192","mp3_mode":"CBR","passes":"2","minutes":"0",
       "fade":"5","workers":"2","fallback_seconds":"120","ffmpeg":"","cover":"",
       "artist":"","album":"","genre":"Soundtrack","per_track":{},"estimated":True,
       "include_unused":True,"cover_mode":"none","cover_file":"","artist_choice":"game","artist_custom":"",
       "album_choice":"game","album_custom":"","composer_choice":"game","composer_custom":"","loop_mode":"common"}

def load_settings():
    result=defaults()
    try:
        path=settings_path()
        if not path.exists() and not os.environ.get("EXPLORERS_CONFIG_DIR"):
            base=Path(os.environ.get("LOCALAPPDATA",Path.home()))
            for name in ("Explorers-Jukebox_Converter_v6_FileMatch","Explorers-Jukebox_Converter_v5_UI","Explorers-Jukebox_Converter_v4","Explorers-Jukebox_Converter_v3","Explorers-Jukebox_Converter_v2","Explorers-Jukebox_Converter"):
                legacy=base/name/"settings.json"
                if legacy.exists():
                    path=legacy; break
        saved=json.loads(path.read_text(encoding="utf-8"))
        if isinstance(saved,dict):
            result.update({k:v for k,v in saved.items() if k in result})
            if "cover_mode" not in saved and saved.get("cover"):
                result.update(cover_mode="custom",cover_file=saved["cover"])
            for k in ("artist","album"):
                if k+"_choice" not in saved and saved.get(k):
                    result[k+"_choice"]="custom"; result[k+"_custom"]=saved[k]
            if "loop_mode" not in saved and float(saved.get("minutes",0) or 0)>0:
                result["loop_mode"]="target"
    except (OSError,ValueError): pass
    if result["ui"] not in LANGS: result["ui"]="ja"
    return result

def save_settings(values):
    path=settings_path(); path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(values,ensure_ascii=False,indent=2),encoding="utf-8")
    os.replace(tmp,path)

class App(UnifiedLayout):
    def __init__(self,root):
        self.root=root; self.cfg=load_settings(); self.vars={}; self.events=queue.Queue()
        self.scan=None; self.checked_ids=None; self.completed=0; self.total=0; self.cancel=threading.Event(); self.busy=False; self.save_timer=None
        self.root.title("PMD2-jukebox Converter v1.1.1")
        self.root.geometry(f"{min(1250,max(900,root.winfo_screenwidth()-60))}x{min(970,max(700,root.winfo_screenheight()-80))}"); self.root.minsize(900,700)
        self._load_translations()
        for k,v in self.cfg.items():
            if k!="per_track":
                self.vars[k]=tk.BooleanVar(value=v) if isinstance(v,bool) else tk.StringVar(value=str(v))
        self._build()
        self.root.protocol("WM_DELETE_WINDOW",self.close)
        self.root.after(100,self.poll)
        for v in self.vars.values(): v.trace_add("write",self.changed)
    def _load_translations(self):
        self.trans={}
        for lang in LANGS:
            self.trans[lang]=json.loads((ROOT/"locales"/(lang+".json")).read_text(encoding="utf-8"))
    def tr(self,s):
        lang=self.vars["ui"].get()
        if lang=="ja":
            if s=="ループ設定説明":return "目標時間は照合済みループに近い回数を使用します。周期不明の曲は収録秒数を使用します。"
            return s
        if s in UI_WORDS: return UI_WORDS[s][LANGS.index(lang)-1]
        if s in EXTRA: return EXTRA[s][LANGS.index(lang)-1]
        return self.trans[lang].get(s,s)
    def info_text(self):
        if not self.scan: return ""
        suffix="" if self.scan.get("verified_rom") else " / "+self.tr("未検証の地域")
        name={"sky":"空の探検隊","time":"時の探検隊","darkness":"闇の探検隊"}.get(self.scan["game"],self.scan["game"])
        return self.tr(name)+suffix
    def changed(self,*_):
        if self.save_timer: self.root.after_cancel(self.save_timer)
        self.save_timer=self.root.after(700,self.save)
    def values(self):
        result={**self.cfg,**{k:v.get() for k,v in self.vars.items()}}
        from pipeline import ALBUMS,ALBUMS_EN
        result["artist"]={"custom":result["artist_custom"],"chunsoft":"Chunsoft"}.get(result["artist_choice"],"")
        albums=ALBUMS_EN if result["title_language"]=="en" else ALBUMS
        result["album"]=result["album_custom"] if result["album_choice"]=="custom" else albums.get(result["album_choice"],"")
        result["cover"]=self.effective_cover()
        result["ffmpeg"]=""
        if result["loop_mode"]!="target": result["minutes"]="0"
        return result
    def save(self):
        self.save_timer=None
        try: self.cfg=self.values(); save_settings(self.cfg)
        except OSError as e: self.write(str(e))
    def browse_rom(self):
        p=filedialog.askopenfilename(filetypes=[("Nintendo DS","*.nds"),("All","*.*")])
        if p: self.vars["rom"].set(p); self.load_rom()
    def browse_output(self):
        p=filedialog.askdirectory()
        if p: self.vars["output"].set(p)
    def browse_file(self,key):
        p=filedialog.askopenfilename()
        if p: self.vars[key].set(p)
    def load_rom(self):
        if self.busy: return
        path=self.vars["rom"].get()
        if not path: return
        self.busy=True; self.write(self.tr("処理中"))
        def work():
            try: self.events.put(("scan",(path,scan_rom(path))))
            except Exception as e: self.events.put(("error",str(e)))
        threading.Thread(target=work,daemon=True).start()
    def edit_track(self):
        if self.vars["loop_mode"].get()=="target":
            messagebox.showinfo(self.root.title(),self.tr("目標時間では曲別回数は使用されません"),parent=self.root);return
        selected=self.tree.selection()
        if len(selected)!=1:
            messagebox.showinfo(self.root.title(),self.tr("選択した曲を編集")); return
        ident=selected[0]; key=f"{self.scan['code']}:{ident}"
        current=self.cfg["per_track"].get(key,self.cfg["per_track"].get(ident,self.vars["passes"].get()))
        n=simpledialog.askinteger(self.tr("曲別回数"),f"bgm{int(ident):04}",initialvalue=int(current),minvalue=1,maxvalue=32,parent=self.root)
        if n is not None: self.cfg["per_track"][key]=n; self.changed()
    def match_details(self):
        selected=self.tree.selection()
        if len(selected)!=1:
            messagebox.showinfo(self.root.title(),self.tr("曲を1件選択してください")); return
        row=next((r for r in (self.scan or {}).get("records",[]) if r["id"]==int(selected[0])),None)
        if not row: return
        win=tk.Toplevel(self.root); win.title(self.tr("曲の詳細")); win.geometry("760x460")
        body=ttk.Frame(win,padding=8); body.pack(fill="both",expand=True)
        scroll=ttk.Scrollbar(body); scroll.pack(side="right",fill="y")
        view=tk.Text(body,wrap="word",yscrollcommand=scroll.set); view.pack(fill="both",expand=True)
        scroll.configure(command=view.yview)
        detail={k:row.get(k) for k in ("id","label","title_ja","title_en","in_game_title_ja","title_evidence","title_status","mapping_basis",
            "sky_id","comparison","file_match","sequence_audit","bank_chunks","audio_capture_status",
            "smd_sha256","swd_sha256","common_sha256","asset_identity","usage","content_hint","related_sky_id","runtime_audit","loop")}
        detail["playback_period_samples"] = playback_period(row.get("loop") or {})
        values=self.tree.item(selected[0],"values")
        summary=[f"{self.tr('曲名')}: {values[2]}",f"{self.tr('内部ID')}: {row['id']:04}",
                 f"{self.tr('ループ')}: {values[5]}"]
        if values[4]: summary.append(f"{self.tr('使用区分')}: {values[4]}")
        if not row.get("time_dark_registered") and row.get("title_reference_sky_id") is None:
            if row.get("title_status")=="estimated": summary.append(self.tr("曲名が未確認です。"))
            elif row.get("title_status")!="confirmed": summary.append(self.tr("曲名が未確認です。"))
        if row.get("audio_capture_status")=="silent_or_failed": summary.append(self.tr("PCM未確認"))
        if (row.get("runtime_audit") or {}).get("status") in ("unmatched_trace","ambiguous_trace_base","fingerprint_only","error"):
            summary.append(self.tr("再生未照合"))
        technical=False
        bar=ttk.Frame(win,padding=(8,0,8,8));bar.pack(fill="x")
        def show():
            view.configure(state="normal");view.delete("1.0","end")
            view.insert("1.0",json.dumps(detail,ensure_ascii=False,indent=2) if technical else "\n".join(summary));view.configure(state="disabled")
            toggle.configure(text=self.tr("曲の概要に戻る" if technical else "技術情報を表示"))
        def switch():
            nonlocal technical
            technical=not technical;show()
        toggle=ttk.Button(bar,command=switch);toggle.pack(side="left");show()
    def start(self):
        if self.busy: return
        if not self.scan or not self.checked_ids:
            messagebox.showinfo(self.root.title(),self.tr("曲名を選択してください")); return
        if self.vars["rom"].get()!=self.loaded_path:
            messagebox.showerror(self.root.title(),self.tr("ROMが変更されました。再度読み込んでください。")); return
        if not self.vars["output"].get():
            messagebox.showerror(self.root.title(),self.tr("出力先")); return
        cfg=self.values()
        try:
            for k in ("passes","minutes","fade","workers","fallback_seconds"): float(cfg[k])
            import math
            if not all(math.isfinite(float(cfg[k])) for k in ("passes","minutes","fade","workers","fallback_seconds")):raise ValueError()
            if not (1<=int(cfg["passes"])<=32 and 1<=int(cfg["workers"])<=8 and
                    0<=float(cfg["fade"])<=60 and 1<=float(cfg["fallback_seconds"])<=3600 and
                    0<=float(cfg["minutes"])<=240):raise ValueError()
            if cfg["loop_mode"]=="target" and float(cfg["minutes"])<=0:raise ValueError()
        except (ValueError,OverflowError):
            messagebox.showerror(self.root.title(),self.tr("数値設定を確認してください")); return
        if (cfg["artist_choice"]=="custom" and not cfg["artist"].strip() or cfg["album_choice"]=="custom" and not cfg["album"].strip() or cfg["composer_choice"]=="custom" and not cfg["composer_custom"].strip()):
            messagebox.showerror(self.root.title(),self.tr("自入力"));return
        if cfg["cover_mode"]=="custom" and not cfg["cover"]:
            messagebox.showerror(self.root.title(),self.tr("画像がありません"));return
        if cfg["cover_mode"] in ("local","custom") and (not cfg["cover"] or not Path(cfg["cover"]).is_file()):
            messagebox.showerror(self.root.title(),self.tr("画像がありません"));return
        ids=([r["id"] for r in self.scan["records"] if r["id"] in self.checked_ids]
             if self.scan.get("track_order_mode")=="time_dark_registered" else sorted(self.checked_ids))
        self.cancel.clear(); self.busy=True; self.save()
        self.total=len(ids);self.completed=0
        self.progress.configure(maximum=self.total,value=0)
        self.status_var.set(self.tr("変換中"));self.stop_btn.configure(state="normal");self.start_btn.configure(state="disabled")
        path=self.loaded_path; scan=self.scan
        def work():
            try: convert_batch(path,scan,ids,cfg,self.cancel,lambda s:self.events.put(("log",s)))
            except Exception as e: self.events.put(("log",str(e)))
            finally: self.events.put(("done",None))
        threading.Thread(target=work,daemon=True).start()
    def stop(self):
        if self.busy:
            self.cancel.set(); self.write(self.tr("停止中"))
            self.stop_btn.configure(state="disabled")
    def browse_output(self):
        path=filedialog.askdirectory(parent=self.root)
        if path:self.vars["output"].set(path)
    def write(self,s):
        if not hasattr(self,"log") or not self.log.winfo_exists(): return
        self.log.configure(state="normal"); self.log.insert("end",str(s)+"\n"); self.log.see("end"); self.log.configure(state="disabled")
    def poll(self):
        try:
            while True:
                kind,data=self.events.get_nowait()
                if kind=="scan":
                    self.loaded_path,self.scan=data; self.busy=False; self.checked_ids=None
                    self.info.configure(text=self.info_text()); self.populate(); self.write(self.tr("読込完了")+" "+self.info_text())
                elif kind=="error": self.busy=False; self.write(data); messagebox.showerror(self.root.title(),data)
                elif kind=="done":
                    self.busy=False; self.write(self.tr("完了"))
                    self.status_var.set(self.tr("待機中"));self.stop_btn.configure(state="disabled")
                    self.start_btn.configure(state="normal")
                else:
                    if kind=="log" and len(str(data))>=6 and str(data)[:4].isdigit() and str(data)[4]==":":
                        self.completed+=1;self.progress.configure(value=self.completed)
                    self.write(data)
        except queue.Empty: pass
        self.root.after(100,self.poll)
    def close(self):
        if self.busy:
            self.cancel.set(); self.root.after(300,self.close_when_idle); return
        self.save(); self.root.destroy()
    def close_when_idle(self):
        if self.busy: self.root.after(300,self.close_when_idle)
        else: self.save(); self.root.destroy()

def main():
    root=tk.Tk(); root.iconbitmap(default=str(ROOT/'assets/jukebox01_02.ico')); app=App(root)
    if "--self-test" in sys.argv:
        root.withdraw()
        if "--rom" in sys.argv:
            index=sys.argv.index("--rom")
            if index+1>=len(sys.argv): raise ValueError("--rom requires a path")
            app.loaded_path=sys.argv[index+1]
            app.vars["rom"].set(app.loaded_path)
            app.scan=scan_rom(app.loaded_path)
            app.populate()
            if len(app.tree.get_children())!=len(app.scan["records"]):
                raise RuntimeError("GUI track list does not match ROM")
            for row in app.scan["records"]:
                values=app.tree.item(str(row["id"]),"values")
                if len(values)!=7:
                    raise RuntimeError("GUI track columns are incomplete")
                if (row.get("usage") or {}).get("status") in ("unused","unused_inferred") and not values[4]:
                    raise RuntimeError("GUI usage label missing")
            if app.scan.get("track_order_mode")=="time_dark_registered":
                expected=[str(row["id"]) for row in app.scan["records"]]
                for lang in ("ja","ja_kana","en"):
                    app.vars["title_language"].set(lang);app.populate()
                    if list(app.tree.get_children())!=expected:raise RuntimeError("Shared title table order differs")
                    for row in app.scan["records"]:
                        values=app.tree.item(str(row["id"]),"values")
                        if app.tree.set(str(row["id"]),"number")!=f"{row['track_number']:03}" or app.tree.set(str(row["id"]),"id")!=f"{row['id']:04}" or values[2]!=title_for(row,lang):
                            raise RuntimeError("Shared title table number or localized title differs")
                app.vars["title_language"].set("ja");app.populate()
            app.select_none()
            if app.checked_ids:raise RuntimeError("Clear selection failed")
            app.select_all()
            if len(app.checked_ids)!=len(app.scan["records"]):raise RuntimeError("Select all failed")
            app.vars["include_unused"].set(False);app.populate()
            if len(app.tree.get_children())!=len(app.scan["records"])-3:
                raise RuntimeError("Unused filter failed")
            app.vars["include_unused"].set(True);app.populate()
        for lang in LANGS:
            app.vars["ui"].set(lang); app._build(); root.update_idletasks()
        root.destroy(); print("GUI self-test passed"); return
    root.mainloop()
if __name__=="__main__": main()
