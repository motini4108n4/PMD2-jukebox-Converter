"""Assemble the Windows runtime from an installed CPython 3.13 distribution.

Run with the same CPython that is to be bundled. No package downloads required.
"""
import os,sys,shutil,subprocess,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
runtime=ROOT/"runtime"; runtime.mkdir(exist_ok=True)
source=Path(sys.base_prefix)
for name in ("python.exe","pythonw.exe","python3.dll","python313.dll","LICENSE.txt"):
    shutil.copy2(source/name,runtime/name)
for name in ("DLLs","Lib","tcl"):
    shutil.copytree(source/name,runtime/name,dirs_exist_ok=True,
        ignore=shutil.ignore_patterns("__pycache__","*.pyc","site-packages","test","tests",
                                      "idlelib","ensurepip","*.pdb","*.lib","*.png","*.gif",
                                      "*.jpg","*.jpeg","*.svg","*.eps","*.ico","vcruntime*.dll"))
msys=Path(r"C:\msys64\ucrt64\bin")
objdump=msys/"objdump.exe"
todo=[ROOT/"tools/desmume-pmd2-cli.exe"]; seen=set()
while todo:
    binary=todo.pop()
    info=subprocess.check_output([str(objdump),"-p",str(binary)],text=True,errors="replace")
    for name in re.findall(r"DLL Name:\s*(\S+)",info):
        key=name.lower()
        if key in seen: continue
        seen.add(key)
        candidate=msys/name
        if candidate.is_file():
            dest=ROOT/"tools"/name
            shutil.copy2(candidate,dest); todo.append(dest)
print("Bundled dependencies:",sorted(p.name for p in (ROOT/"tools").glob("*.dll")))

# Mutagen is pure Python; vendor the exact matching reviewed source into Lib.
import zipfile
mutagen_archive=ROOT.parent/"corresponding_source/Mutagen-1.48.1-Source-no-test-media.zip"
with zipfile.ZipFile(mutagen_archive) as z:
    for i in z.infolist():
        if i.is_dir() or not i.filename.startswith("mutagen-1.48.1/mutagen/"): continue
        relative=Path(i.filename).relative_to("mutagen-1.48.1")
        dest=runtime/"Lib"/relative
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(z.read(i))
    (runtime/"Mutagen-COPYING.txt").write_bytes(z.read("mutagen-1.48.1/COPYING"))
