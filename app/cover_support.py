"""Cover handling via the operating system GDI+ decoder (PNG/JPEG/BMP).

No artwork or optional video/image codecs are shipped. Preserve PNG/JPEG input
bytes exactly in tags, convert BMP to PNG. The decoder also creates an in-memory
Tk preview without depending on the audio-only FFmpeg build.
"""
import ctypes
import tempfile
from pathlib import Path
import uuid

class _Startup(ctypes.Structure):
    _fields_=[("version",ctypes.c_uint32),("callback",ctypes.c_void_p),
              ("suppress_background",ctypes.c_int),("suppress_codecs",ctypes.c_int)]

def _png_from_image(path):
    dll=ctypes.WinDLL("gdiplus",use_last_error=True)
    token=ctypes.c_size_t(); image=ctypes.c_void_p()
    dll.GdiplusStartup.argtypes=[ctypes.POINTER(ctypes.c_size_t),ctypes.POINTER(_Startup),ctypes.c_void_p]
    dll.GdiplusShutdown.argtypes=[ctypes.c_size_t]
    dll.GdipLoadImageFromFile.argtypes=[ctypes.c_wchar_p,ctypes.POINTER(ctypes.c_void_p)]
    dll.GdipDisposeImage.argtypes=[ctypes.c_void_p]
    dll.GdipSaveImageToFile.argtypes=[ctypes.c_void_p,ctypes.c_wchar_p,ctypes.c_void_p,ctypes.c_void_p]
    status=dll.GdiplusStartup(ctypes.byref(token),ctypes.byref(_Startup(1,None,0,0)),None)
    if status: raise ValueError(f"Cannot start image decoder ({status})")
    try:
        status=dll.GdipLoadImageFromFile(str(path.resolve()),ctypes.byref(image))
        if status: raise ValueError(f"Unsupported or invalid image ({status}); use PNG, JPEG or BMP")
        with tempfile.TemporaryDirectory(prefix="pmd2-cover-") as temp:
            png=Path(temp)/"preview.png"
            clsid=ctypes.create_string_buffer(uuid.UUID("557cf406-1a04-11d3-9a73-0000f81ef32e").bytes_le)
            status=dll.GdipSaveImageToFile(image,str(png),ctypes.cast(clsid,ctypes.c_void_p),None)
            if status: raise ValueError(f"Cannot convert image ({status})")
            return png.read_bytes()
    finally:
        if image: dll.GdipDisposeImage(image)
        dll.GdiplusShutdown(token)

def cover_bytes(path):
    path=Path(path)
    if not path.is_file(): raise FileNotFoundError(str(path))
    raw=path.read_bytes()
    if raw.startswith(b"\x89PNG\r\n\x1a\n"):
        _png_from_image(path) # validate source bytes
        return raw,"image/png"
    if raw.startswith(b"\xff\xd8"):
        _png_from_image(path)
        return raw,"image/jpeg"
    return _png_from_image(path),"image/png"

def preview_image(parent,path,title):
    import tkinter as tk
    from tkinter import ttk
    image=tk.PhotoImage(data=_png_from_image(Path(path)),format="PNG")
    scale=max(1,(image.width()+639)//640,(image.height()+479)//480)
    if scale>1:image=image.subsample(scale)
    win=tk.Toplevel(parent); win.title(title); win.transient(parent)
    label=ttk.Label(win,image=image); label.image=image; label.pack(padx=12,pady=12)
    return win
