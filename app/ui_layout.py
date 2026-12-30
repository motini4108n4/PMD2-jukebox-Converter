"""Shared Rescue-style layout for the Explorers converter."""
import tkinter as tk
from tkinter import ttk, messagebox
from pipeline import ALBUMS, ALBUMS_EN, ROOT, composer_for

LANGS_UI=("日本語","English","한국어","简体中文","繁體中文")
LANG_CODES=("ja","en","ko","zh-CN","zh-TW")
TITLE_LABELS=("日本語","English","한국어 (ID)","简体中文 (ID)","繁體中文 (ID)","日本語かな")
TITLE_CODES=("ja","en","ko","zh_CN","zh_TW","ja_kana")

UI_WORDS={
"作曲者":("Composer","작곡가","作曲者","作曲者"),
"曲順":("Track no.","곡 순서","曲序","曲序"),
"作品":("Game","작품","作品","作品"),
"UI 言語":("UI language","UI 언어","界面语言","介面語言"),
"曲名言語":("Title language","곡명 언어","曲名语言","曲名語言"),
"カバー画像":("Cover art","커버 이미지","封面图片","封面圖片"),
"画像プレビュー":("Preview cover","이미지 미리 보기","预览封面","預覽封面"),
"曲別ループ設定":("Track loop settings","곡별 반복 설정","单曲循环设置","單曲循環設定"),
"入力":("Input","입력","输入","輸入"),
"出力先":("Output","출력","输出","輸出"),
"参照…":("Browse…","찾아보기…","浏览…","瀏覽…"),
"準備完了":("Ready","준비 완료","就绪","就緒"),
"自動判定":("Auto-detect","자동 감지","自动识别","自動識別"),
"音符一致":("Note match","음표 일치","音符匹配","音符比對"),
"別版（未確認）":("Variant (unverified)","다른 버전 (미확인)","其他版本（未确认）","其他版本（未確認）"),
"未使用（未確認）":("Unused (unverified)","미사용 (미확인)","未使用（未确认）","未使用（未確認）"),
"環境音（未確認）":("Ambient (unverified)","환경음 (미확인)","环境音（未确认）","環境音（未確認）"),
"SE（未確認）":("SFX (unverified)","효과음 (미확인)","音效（未确认）","音效（未確認）"),
"資産一致":("Asset match","자산 일치","资源匹配","資源比對"),
"同一SMD":("Same SMD","동일 SMD","相同 SMD","相同 SMD"),
"ファイル未一致":("No file match","파일 불일치","文件未匹配","檔案未比對"),
"目標時間では曲別回数は使用されません":("Per-track passes are disabled in target mode.","목표 시간 모드에서는 곡별 반복을 사용하지 않습니다.","目标时间模式不使用单曲次数。","目標時間模式不使用單曲次數。"),
"数値設定を確認してください":("Check numeric settings","숫자 설정을 확인하세요","请检查数值设置","請檢查數值設定"),
"元の値":("Original","원본","原始值","原始值"),
"空の探検隊":("Sky","하늘의 탐험대","空之探险队","空之探險隊"),
"時の探検隊":("Time","시간의 탐험대","时之探险队","時之探險隊"),
"闇の探検隊":("Darkness","어둠의 탐험대","黑暗探险队","闇之探險隊"),
"入力ROM":("Input ROM","입력 ROM","输入 ROM","輸入 ROM"),
"出力フォルダ":("Output folder","출력 폴더","输出文件夹","輸出資料夾"),
"ゲーム":("Game","게임","游戏","遊戲"),
"再スキャン":("Rescan","다시 검색","重新扫描","重新掃描"),
"出力オプション・メタデータ":("Output options and metadata","출력 옵션 및 메타데이터","输出选项与元数据","輸出選項與中繼資料"),
"なし":("None","없음","无","無"),
"自入力":("Custom","직접 입력","自定义","自訂"),
"作品の既定値":("Game default","작품 기본값","游戏默认值","遊戲預設值"),
"ローカル画像":("Local artwork","로컬 이미지","本地图片","本機圖片"),
"画像を選択…":("Choose image…","이미지 선택…","选择图片…","選擇圖片…"),
"プレビュー":("Preview","미리보기","预览","預覽"),
"画像なし":("No artwork","이미지 없음","无图片","無圖片"),
"未使用曲を含める":("Include unused tracks","미사용 곡 포함","包含未使用曲目","包含未使用曲目"),
"曲の選択":("Track selection","곡 선택","曲目选择","曲目選擇"),
"音声詳細設定":("Audio settings","오디오 설정","音频设置","音訊設定"),
"ループ設定":("Loop settings","루프 설정","循环设置","循環設定"),
"設定方法":("Control mode","설정 방식","设置方式","設定方式"),
"共通回数":("Common passes","공통 반복","统一次数","共同次數"),
"目標分数":("Target minutes","목표 시간","目标分钟","目標分鐘"),
"ループ回数":("Loop passes","루프 횟수","循环次数","循環次數"),
"選択数":("Selected","선택 수","已选","已選"),
"待機中":("Idle","대기 중","空闲","待機中"),
"変換中":("Converting","변환 중","转换中","轉換中"),
"変換開始":("Start conversion","변환 시작","开始转换","開始轉換"),
"停止":("Stop","중지","停止","停止"),
"変更…":("Change…","변경…","更改…","變更…"),
"カバーアート":("Cover art","커버 이미지","封面","封面"),
"選択":("Select","선택","选择","選擇"),
"未使用曲を表示":("Show unused tracks","미사용 곡 표시","显示未使用曲目","顯示未使用曲目"),
"曲別設定":("Track settings","곡별 설정","单曲设置","單曲設定"),
"ループ設定説明":("Target time uses the nearest verified loop count. Unknown periods use the capture duration.","목표 시간은 확인된 루프 횟수를 사용합니다. 미확인 주기는 녹음 시간을 사용합니다.","目标时间使用最接近的已验证循环次数。未知周期使用录制时长。","目標時間使用最接近的已驗證循環次數。未知週期使用錄製時長。"),
"画像がありません":("Artwork unavailable","이미지 없음","图片不可用","圖片無法使用"),
"作品未選択":("No game loaded","작품 미로드","尚未加载游戏","尚未載入遊戲"),
}

class UnifiedLayout:
    def _build(self):
        previous_log=""
        if hasattr(self,"log") and self.log.winfo_exists():
            previous_log=self.log.get("1.0","end-1c")
        for child in self.root.winfo_children(): child.destroy()
        style=ttk.Style(self.root)
        style.configure(".",font=("Segoe UI",10))
        style.configure("TButton",padding=(8,5))
        outer=ttk.Frame(self.root,padding=12);outer.pack(fill="both",expand=True)
        outer.columnconfigure(0,weight=1);outer.rowconfigure(3,weight=3);outer.rowconfigure(6,weight=1)
        top=ttk.Frame(outer);top.grid(row=0,column=0,sticky="ew",pady=(0,6))
        header=ttk.Frame(top);header.pack(fill="x")
        # Reuse the 32px PNG frame embedded in the existing application icon.
        import struct, base64
        icon_data=(ROOT/"assets/jukebox01_02.ico").read_bytes()
        for i in range(struct.unpack_from("<H",icon_data,4)[0]):
            width,height,_,_,_,_,size,offset=struct.unpack_from("<BBBBHHII",icon_data,6+16*i)
            frame=icon_data[offset:offset+size]
            if (width,height)==(32,32) and frame.startswith(b"\x89PNG\r\n\x1a\n"):
                self._header_icon=tk.PhotoImage(master=self.root,data=base64.b64encode(frame),format="png")
                ttk.Label(header,image=self._header_icon).pack(side="left",padx=(0,6))
                break
        ttk.Label(header,text="PMD2-jukebox Converter v1.1.1",font=("Segoe UI",17,"bold")).pack(side="left")
        selectors=ttk.Frame(top);selectors.pack(fill="x",pady=(5,0))
        ttk.Label(selectors,text=self.tr("作品")).pack(side="left",padx=(4,5))
        self.info=ttk.Label(selectors,text=self.info_text() or self.tr("自動判定"),width=26)
        self.info.pack(side="left",padx=(0,7))
        ttk.Label(selectors,text=self.tr("UI 言語")).pack(side="left",padx=(8,5))
        ui=ttk.Combobox(selectors,values=LANGS_UI,state="readonly",width=11)
        ui.current(LANG_CODES.index(self.vars["ui"].get()))
        def switch_ui(_):
            self.vars["ui"].set(LANG_CODES[ui.current()]);self._switch_ui()
        ui.pack(side="left");ui.bind("<<ComboboxSelected>>",switch_ui)
        ttk.Label(selectors,text=self.tr("曲名言語")).pack(side="left",padx=(12,5))
        titles=ttk.Combobox(selectors,values=TITLE_LABELS,state="readonly",width=13)
        code=self.vars["title_language"].get()
        titles.current(TITLE_CODES.index(code) if code in TITLE_CODES else 0)
        def switch_title(_):
            self.vars["title_language"].set(TITLE_CODES[titles.current()]);self.populate();self._refresh_composer_label()
        titles.pack(side="left");titles.bind("<<ComboboxSelected>>",switch_title)

        source=ttk.LabelFrame(outer,text=self.tr("入出力・基本設定"),padding=8)
        source.grid(row=1,column=0,sticky="ew",pady=4)
        source.columnconfigure(1,weight=1)
        ttk.Label(source,text=self.tr("入力")).grid(row=0,column=0,sticky="w",padx=6,pady=3)
        ttk.Entry(source,textvariable=self.vars["rom"]).grid(row=0,column=1,sticky="ew",padx=6)
        ttk.Button(source,text=self.tr("参照…"),command=self.browse_rom).grid(row=0,column=2,padx=6)
        ttk.Label(source,text=self.tr("出力先")).grid(row=1,column=0,sticky="w",padx=6,pady=3)
        ttk.Entry(source,textvariable=self.vars["output"]).grid(row=1,column=1,sticky="ew",padx=6)
        ttk.Button(source,text=self.tr("参照…"),command=self.browse_output).grid(row=1,column=2,padx=6)

        opt=ttk.LabelFrame(outer,text=self.tr("出力オプション・メタデータ"),padding=8)
        opt.grid(row=2,column=0,sticky="ew",pady=4)
        for col in range(3):opt.columnconfigure(col,weight=1,uniform="meta")
        self.meta_controls={}
        for col,(label,key) in enumerate((("アーティスト","artist"),("アルバム","album"))):
            panel=ttk.Frame(opt)
            panel.grid(row=0,column=col,sticky="ew",padx=4)
            panel.columnconfigure(0,weight=1)
            ttk.Label(panel,text=self.tr(label)).grid(row=0,column=0,sticky="w")
            choices=("game","chunsoft","custom") if key=="artist" else ("game","sky","time","dark","custom")
            labels=("作品の既定値","Chunsoft","自由入力") if key=="artist" else ("作品の既定値","空の探検隊","時の探検隊","闇の探検隊","自由入力")
            box=ttk.Combobox(panel,state="readonly",values=tuple(self.tr(x) for x in labels),width=20)
            box.choice_keys=choices
            current=self.vars[key+"_choice"].get()
            box.current(choices.index(current) if current in choices else 0)
            box.grid(row=1,column=0,sticky="ew")
            entry=ttk.Entry(panel,textvariable=self.vars[key+"_custom"])
            entry.grid(row=2,column=0,sticky="ew",pady=(2,0))
            self.meta_controls[key]=(box,entry)
            box.bind("<<ComboboxSelected>>",lambda _,k=key,b=box:self._meta_choice(k,b))
            self._meta_choice(key,box)
        genre_panel=ttk.Frame(opt)
        genre_panel.grid(row=0,column=2,sticky="new",padx=4)
        genre_panel.columnconfigure(0,weight=1)
        ttk.Label(genre_panel,text=self.tr("ジャンル")).grid(row=0,column=0,sticky="w")
        ttk.Combobox(genre_panel,textvariable=self.vars["genre"],values=("Soundtrack","Video Game"),width=20).grid(row=1,column=0,sticky="ew")

        composer_panel=ttk.Frame(opt)
        composer_panel.grid(row=1,column=0,columnspan=3,sticky="ew",padx=4,pady=(3,0))
        composer_panel.columnconfigure(0,weight=3)
        composer_panel.columnconfigure(1,weight=2)
        ttk.Label(composer_panel,text=self.tr("作曲者")).grid(row=0,column=0,columnspan=2,sticky="w")
        box=ttk.Combobox(composer_panel,state="readonly",width=44)
        box.choice_keys=("game","ja","en","custom","none")
        box.grid(row=1,column=0,sticky="ew")
        entry=ttk.Entry(composer_panel,textvariable=self.vars["composer_custom"])
        entry.grid(row=1,column=1,sticky="ew",padx=(4,0))
        self.meta_controls["composer"]=(box,entry)
        self._refresh_composer_label()
        box.bind("<<ComboboxSelected>>",lambda _,b=box:self._meta_choice("composer",b))
        self._meta_choice("composer",box)

        ttk.Label(opt,text=self.tr("カバー画像")).grid(row=2,column=0,columnspan=3,sticky="w",padx=4,pady=(3,0))
        cover=ttk.Frame(opt);cover.grid(row=3,column=0,columnspan=3,sticky="ew",padx=4)
        cover.columnconfigure(0,weight=1)
        self.cover_labels=[self.tr(x) for x in ("なし","ローカル画像","自由入力")]
        self.cover_display=tk.StringVar(value=self.cover_labels[("none","local","custom").index(self.vars["cover_mode"].get())]
                                    if self.vars["cover_mode"].get() in ("none","local","custom") else self.cover_labels[0])
        cb=ttk.Combobox(cover,textvariable=self.cover_display,values=self.cover_labels,state="readonly")
        cb.grid(row=0,column=0,sticky="ew")
        cb.bind("<<ComboboxSelected>>",lambda _:self.vars["cover_mode"].set(("none","local","custom")[cb.current()]))
        ttk.Button(cover,text=self.tr("参照…"),command=self.choose_cover).grid(row=0,column=1,padx=(5,0))
        ttk.Button(cover,text=self.tr("画像プレビュー"),command=self.preview_cover).grid(row=0,column=2,padx=(5,0))

        track=ttk.LabelFrame(outer,text=self.tr("曲の選択"),padding=6)
        track.grid(row=3,column=0,sticky="nsew",pady=4);track.columnconfigure(0,weight=1);track.rowconfigure(0,weight=1)
        self.tree=ttk.Treeview(track,columns=("check","id","title","match","usage","loop","number"),
                               displaycolumns=("check","number","id","title","usage","loop"),
                               show="headings",selectmode="browse",height=7)
        for key,label,width in (("check","選択",55),("number","曲順",65),("id","内部ID",75),("title","曲名",390),
                                ("match","照合",180),("usage","使用区分",120),("loop","ループ",140)):
            self.tree.heading(key,text=self.tr(label))
            self.tree.column(key,width=width,stretch=key=="title",anchor="center" if key in ("check","number","id") else "w")
        self.tree.grid(row=0,column=0,sticky="nsew")
        scroll=ttk.Scrollbar(track,orient="vertical",command=self.tree.yview)
        scroll.grid(row=0,column=1,sticky="ns");self.tree.configure(yscrollcommand=scroll.set)
        self.tree.bind("<Button-1>",self._toggle_track)
        self.tree.bind("<space>",self._toggle_focused)
        bar=ttk.Frame(track);bar.grid(row=1,column=0,columnspan=2,sticky="ew",pady=3)
        controls=[]
        for label,fn in (("全選択",self.select_all),("全解除",self.select_none)):
            controls.append(ttk.Button(bar,text=self.tr(label),command=fn))
        controls.append(ttk.Checkbutton(bar,text=self.tr("未使用曲を含める"),variable=self.vars["include_unused"],command=self.populate))
        for label,fn in (("再スキャン",self.load_rom),("曲別ループ設定",self.edit_track)):
            controls.append(ttk.Button(bar,text=self.tr(label),command=fn))
        controls.append(ttk.Checkbutton(bar,text=self.tr("未確認の曲名を使用"),variable=self.vars["estimated"],command=self.populate))
        self.count_var=tk.StringVar()
        controls.append(ttk.Label(bar,textvariable=self.count_var))
        last_layout=None
        def layout_controls(event=None):
            nonlocal last_layout
            if not bar.winfo_exists():return
            width=bar.winfo_width()
            if width<=1:width=max(820,self.root.winfo_width()-40)
            coords=[];row=col=used=0
            for widget in controls:
                size=widget.winfo_reqwidth()+8
                if used and used+size>width:row+=1;col=used=0
                coords.append((row,col));col+=1;used+=size
            if coords==last_layout:return
            last_layout=coords
            for widget,(row,col) in zip(controls,coords):widget.grid(row=row,column=col,padx=4,pady=1,sticky="w")
        bar.bind("<Configure>",layout_controls)
        layout_controls()

        tabs=ttk.Notebook(outer);self.detail_tabs=tabs;tabs.grid(row=4,column=0,sticky="ew",pady=4)
        audio=ttk.Frame(tabs,padding=8);tabs.add(audio,text=self.tr("音声詳細設定"))
        self.audio_boxes={}
        fields=(("出力形式","format",("WAV","FLAC","MP3","ALAC")),
            ("サンプルレート","sample_rate",("source","22050","44100","48000","96000")),
            ("チャンネル","channels",("source","1","2")),("ビット深度","bits",("16","24","32")),
            ("FLAC圧縮レベル","flac",tuple(map(str,range(9)))),
            ("MP3ビットレート","bitrate",("128","192","256","320")),("MP3モード","mp3_mode",("CBR","VBR")))
        for i,(label,key,choices) in enumerate(fields):
            row,col=divmod(i,4);audio.columnconfigure(col,weight=1)
            ttk.Label(audio,text=self.tr(label)).grid(row=row*2,column=col,sticky="w",padx=4)
            if "source" in choices:
                labels=tuple(self.tr("元の値") if x=="source" else x for x in choices)
                box=ttk.Combobox(audio,values=labels,state="readonly",width=16)
                box.current(choices.index(self.vars[key].get()) if self.vars[key].get() in choices else 0)
                box.bind("<<ComboboxSelected>>",lambda _,k=key,b=box,c=choices:self.vars[k].set(c[b.current()]))
            else:
                box=ttk.Combobox(audio,textvariable=self.vars[key],values=choices,state="readonly",width=16)
            box.grid(row=row*2+1,column=col,sticky="ew",padx=4,pady=2);self.audio_boxes[key]=box
        self.audio_boxes["format"].bind("<<ComboboxSelected>>",lambda _:self._audio_state())
        self._audio_state()
        loop=ttk.Frame(tabs,padding=8);tabs.add(loop,text=self.tr("ループ設定"))
        for col in range(4):loop.columnconfigure(col,weight=1)
        ttk.Label(loop,text=self.tr("設定方法")).grid(row=0,column=0,sticky="w",padx=4)
        mode_labels=[self.tr("共通回数"),self.tr("目標分数")]
        self.mode_display=tk.StringVar(value=mode_labels[1 if self.vars["loop_mode"].get()=="target" else 0])
        mode=ttk.Combobox(loop,textvariable=self.mode_display,values=mode_labels,state="readonly")
        mode.grid(row=1,column=0,sticky="ew",padx=4)
        mode.bind("<<ComboboxSelected>>",lambda _:self._loop_mode(mode.current()))
        self.loop_boxes={}
        for col,(label,key) in enumerate((("ループ回数","passes"),("目標再生時間（分）","minutes"),
                ("フェードアウト（秒）","fade"),("並列処理数","workers"),("不明曲の収録秒数","fallback_seconds")),start=1):
            rr,cc=divmod(col,4)
            ttk.Label(loop,text=self.tr(label)).grid(row=rr*2,column=cc,sticky="w",padx=4)
            ent=ttk.Entry(loop,textvariable=self.vars[key],width=12)
            ent.grid(row=rr*2+1,column=cc,sticky="ew",padx=4,pady=2);self.loop_boxes[key]=ent
        self._loop_mode(1 if self.vars["loop_mode"].get()=="target" else 0)
        ttk.Label(loop,text=self.tr("ループ設定説明"),wraplength=1000).grid(row=4,column=0,columnspan=4,sticky="w",padx=4)
        buttons=ttk.Frame(outer);buttons.grid(row=5,column=0,sticky="ew",pady=(4,0))
        self.start_btn=ttk.Button(buttons,text=self.tr("変換開始"),command=self.start,
                                 state="disabled" if self.busy else "normal");self.start_btn.pack(side="left")
        self.stop_btn=ttk.Button(buttons,text=self.tr("停止"),command=self.stop,state="normal" if self.busy else "disabled")
        self.stop_btn.pack(side="left",padx=8)
        self.status_var=tk.StringVar(value=self.tr("変換中") if self.busy and self.total else self.tr("準備完了"))
        ttk.Label(buttons,textvariable=self.status_var).pack(side="left",padx=6)
        self.progress=ttk.Progressbar(buttons,mode="determinate",maximum=max(1,self.total if self.busy else 1),
                                      value=self.completed if self.busy else 0)
        self.progress.pack(side="left",fill="x",expand=True,padx=(8,4))
        logframe=ttk.LabelFrame(outer,text=self.tr("処理ログ"),padding=6)
        logframe.grid(row=6,column=0,sticky="nsew",pady=4)
        logframe.rowconfigure(0,weight=1);logframe.columnconfigure(0,weight=1)
        self.log=tk.Text(logframe,height=4,wrap="word",font=("Segoe UI",9),state="disabled")
        self.log.grid(row=0,column=0,sticky="nsew")
        sb=ttk.Scrollbar(logframe,orient="vertical",command=self.log.yview);sb.grid(row=0,column=1,sticky="ns")
        self.log.configure(yscrollcommand=sb.set)
        if previous_log:
            self.log.configure(state="normal");self.log.insert("1.0",previous_log)
            self.log.configure(state="disabled");self.log.see("end")
        self.populate()

    def _switch_ui(self):
        self._build()
    def _refresh_composer_label(self):
        # This is only the displayed text; existing composer_choice and tag logic are untouched.
        box=self.meta_controls["composer"][0]
        game=(self.scan or {}).get("game","sky")
        lang=self.vars["title_language"].get()
        box.configure(values=(self.tr("作品の既定値")+": "+composer_for(game,lang),
                              composer_for(game,"ja"),composer_for(game,"en"),
                              self.tr("自由入力"),self.tr("なし")))
        choice=self.vars["composer_choice"].get()
        box.current(box.choice_keys.index(choice) if choice in box.choice_keys else 0)
    def _meta_choice(self,key,box):
        choice=box.choice_keys[box.current()]
        custom=choice=="custom"
        self.vars[key+"_choice"].set(choice)
        entry=self.meta_controls[key][1]
        entry.configure(state="normal" if custom else "disabled")
        if custom:entry.grid()
        else:entry.grid_remove()
        if key=="composer":box.grid_configure(columnspan=1 if custom else 2)
    def _audio_state(self):
        fmt=self.vars["format"].get()
        for key,box in self.audio_boxes.items():
            enabled=(key not in ("bits","flac","bitrate","mp3_mode") or
                     key=="bits" and fmt=="WAV" or key=="flac" and fmt=="FLAC" or
                     key in ("bitrate","mp3_mode") and fmt=="MP3")
            box.configure(state="readonly" if enabled else "disabled")
    def _loop_mode(self,index):
        self.vars["loop_mode"].set("target" if index==1 else "common")
        self.loop_boxes["passes"].configure(state="disabled" if index==1 else "normal")
        self.loop_boxes["minutes"].configure(state="normal" if index==1 else "disabled")
    def _toggle_track(self,event):
        if self.tree.identify_column(event.x)=="#1":
            item=self.tree.identify_row(event.y)
            if item:self._toggle_id(item)
            return "break"
    def _toggle_focused(self,event):
        item=self.tree.focus()
        if item:self._toggle_id(item)
        return "break"
    def _toggle_id(self,item):
        if self.checked_ids is None:self.checked_ids=set()
        ident=int(item)
        if ident in self.checked_ids:self.checked_ids.remove(ident)
        else:self.checked_ids.add(ident)
        self.tree.set(item,"check","☑" if ident in self.checked_ids else "☐")
        self._count()
    def _count(self):
        total=len((self.scan or {}).get("records",[]))
        self.count_var.set(f"{self.tr('選択数')} {len(self.checked_ids or set())} / {total}")
    def select_all(self):
        self.checked_ids={int(i) for i in self.tree.get_children()}
        for i in self.tree.get_children():self.tree.set(i,"check","☑")
        self._count()
    def select_none(self):
        self.checked_ids=set()
        for i in self.tree.get_children():self.tree.set(i,"check","☐")
        self._count()
    def populate(self):
        if not hasattr(self,"tree") or not self.tree.winfo_exists():return
        self.tree.delete(*self.tree.get_children())
        if not self.scan:self._count();return
        if self.checked_ids is None:self.checked_ids={r["id"] for r in self.scan["records"]}
        lang=self.vars["title_language"].get().replace("_","-")
        if lang=="ja-kana":lang="ja_kana"
        from pipeline import title_for
        common=self.scan.get("track_order_mode")=="time_dark_registered"
        self.tree.heading("id",text=self.tr("内部ID"))
        self.tree.column("id",width=75)
        self._refresh_composer_label()
        for r in self.scan["records"]:
            usage=(r.get("usage") or {}).get("status","unknown")
            if usage.startswith("unused") and not self.vars["include_unused"].get():
                self.checked_ids.discard(r["id"]);continue
            title=title_for(r,lang) if r.get("time_dark_registered") or r.get("title_reference_sky_id") is not None or r["title_status"]!="estimated" or self.vars["estimated"].get() else f"bgm{r['id']:04}"
            stat={"confirmed":"確定","estimated":"未確認","unknown":"未照合"}.get(r["title_status"],"未照合")
            if r.get("title_reference_sky_id") is not None: stat="空版の承認名"
            match=self.tr(stat)
            fm=r.get("file_match")
            if fm:
                tag={"normalized_note_match":"音符一致","variant_candidate":"別版（未確認）",
                     "exact_assets":"資産一致","same_smd_different_bank":"同一SMD",
                     "unmatched":"ファイル未一致"}.get(fm.get("kind"))
                if tag:match+=" / "+self.tr(tag)
            if r.get("audio_capture_status")=="silent_or_failed":match+=" / "+self.tr("PCM未確認")
            if (r.get("runtime_audit") or {}).get("status") in ("unmatched_trace","ambiguous_trace_base","fingerprint_only","error"):
                match+=" / "+self.tr("再生未照合")
            lp={"runtime_loop":"ループ命令あり","runtime_one_shot":"終了命令あり","estimated":"未確認"}.get(r["loop"].get("status"),"不明")
            kind=(r.get("content_hint") or {}).get("kind")
            label={"unused":"未使用","unused_inferred":"未使用（未確認）"}.get(usage) or {"environment_label":"環境音（未確認）","sound_effect_label":"SE（未確認）"}.get(kind,"")
            self.tree.insert("","end",iid=str(r["id"]),values=("☑" if r["id"] in self.checked_ids else "☐",
                f"{r['id']:04}",title,match,self.tr(label) if label else "",self.tr(lp),
                f"{r['track_number']:03}" if isinstance(r.get("track_number"),int) else ""))
        self._count()
    def effective_cover(self):
        mode=self.vars["cover_mode"].get()
        if mode=="custom":return self.vars["cover_file"].get()
        if mode=="local" and self.scan:
            for ext in (".png",".jpg",".jpeg"):
                p=ROOT/"artwork"/(self.scan["game"]+ext)
                if p.is_file():return str(p)
        return ""
    def choose_cover(self):
        from tkinter import filedialog
        p=filedialog.askopenfilename(parent=self.root,filetypes=[("Images","*.png *.jpg *.jpeg *.bmp"),("All","*.*")])
        if p:
            self.vars["cover_file"].set(p);self.vars["cover_mode"].set("custom")
            self.cover_display.set(self.cover_labels[2])
    def preview_cover(self):
        path=self.effective_cover()
        if not path:
            messagebox.showinfo(self.root.title(),self.tr("画像がありません"),parent=self.root);return
        from cover_support import preview_image
        try:preview_image(self.root,path,self.tr("プレビュー"))
        except Exception as e:messagebox.showerror(self.root.title(),str(e),parent=self.root)
