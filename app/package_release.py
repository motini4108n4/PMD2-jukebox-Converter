from pathlib import Path
import os,shutil,hashlib,zipfile,json,re
n=Path(__file__).resolve().parent.parent;a=n/'app';sources=n/'corresponding_source';out=n/'release_packages';out.mkdir(exist_ok=True)
runtime_scripts={'app.py','cli.py','cover_support.py','pipeline.py','tag_backend.py','ui_layout.py','dse_loops.py','game_data.py','dse_trace.py','pcm_stream.py','edge_silence.py'}
docs={'README.md','README_ja.md','README_en.md','BUILD_AND_REPRODUCE.md','THIRD_PARTY.md','LICENSE','LICENSE_SCOPE.md','OPENING_FIX.md','VALIDATION_RELEASE.md','audio-runtime.lock.json','source-audio-runtime.lock.json','REVISION_QA.md'}
common_files=[a/i for i in runtime_scripts|docs] + [a/'data/catalog.json',a/'data/title_normalization_v7.json',a/'data/time_dark_track_order.json',a/'assets/jukebox01_02.ico']+[p for d in (a/'locales',a/'licenses') for p in d.rglob('*') if p.is_file()]
source_build_files=['build.ps1','launcher.cpp','launcher.rc','package_runtime.py','package_release.py','tools/sanitize_audio_paths.py']
forbidden={'.nds','.gba','.gb','.smd','.swd','.sav','.dsv','.wav','.flac','.mp3','.m4a','.ogg','.aac','.mid','.png','.jpg','.jpeg','.gif','.bmp','.webp','.svg','.ico','.icns','.eps','.psd','.ttf','.otf','.woff','.woff2'}
def safe(path,base):
    rel=path.relative_to(base)
    if any(i in {'__pycache__','.git','build','build-desmume','opening_state'} for i in rel.parts) or path.suffix.lower() in {'.pyc','.log'}:return False
    if path.suffix.lower() in forbidden and not (base==a and rel.as_posix()=='assets/jukebox01_02.ico'):raise ValueError(f'Unexpected media: {rel}')
    if path.name.lower()=='tag.exe':raise ValueError('tag.exe present')
    return True
def walk(root,base):
    return [p for p in root.rglob('*') if p.is_file() and safe(p,base)]
package='PMD2-jukebox_Converter'
def archive(filename, pairs):
    target=out/filename
    print('Packing',filename,len(pairs),flush=True)
    with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=3,allowZip64=True) as z:
        for p,r in pairs:z.write(p,r)
    with zipfile.ZipFile(target) as z:
        assert len(set(z.namelist()))==len(pairs),(filename,len(z.namelist()),len(pairs))
        fail=z.testzip(); assert fail is None,fail
    print('Verified',filename,target.stat().st_size,flush=True)
runtime_files=common_files+[a/'PMD2-jukebox_Converter.exe']+walk(a/'runtime',a)+[p for p in (a/'tools').glob('*') if p.is_file() and p.suffix.lower() in ('.exe','.dll')]
source_files=common_files+[a/f for f in source_build_files]+walk(a/'vendor',a)+[p for p in (a/'analysis_tools').glob('*') if p.is_file() and p.suffix.lower() in ('.cpp','.h','.hpp')]
# Source zip uses app/ to preserve source recipe layout. All runtime code is identical.
archive('PMD2-jukebox_Windows_x64.zip',[(p,package+'/'+p.relative_to(a).as_posix()) for p in sorted(set(runtime_files))])
archive('PMD2-jukebox_Application_Source.zip',[(p,'app/'+p.relative_to(a).as_posix()) for p in sorted(set(source_files))])
python_files=walk(sources/'python',sources)+walk(sources/'runtime',sources)+[sources/'Mutagen-1.48.1-Source-no-test-media.zip']
archive('PMD2-jukebox_ThirdParty_Python_Runtime_Source.zip',[(p,'corresponding_source/'+p.relative_to(sources).as_posix()) for p in sorted(set(python_files))])
# Use exact published shared audio archive.
shutil.copy2(sources/'USUM_Audio_Corresponding_Source.zip',out/'PMD2-jukebox_Audio_Corresponding_Source.zip')
# Documentation needs the shared ZIP name in its arrangement; keep binary-identical.
def sha(f):
    with f.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
records=[dict(name=f.name,size=f.stat().st_size,sha256=sha(f)) for f in sorted(out.glob('*.zip'))]
(out/'SHA256SUMS.txt').write_text(''.join(f"{r['sha256']}  {r['name']}\n" for r in records),encoding='ascii')
(n/'local_verification').mkdir(exist_ok=True)
(n/'local_verification/mutagen_package_hashes.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf8')
print(json.dumps(records,indent=2),flush=True)
