param(
    [string]$Python = "python.exe",
    [string]$Msys = "C:\msys64\ucrt64\bin",
    [string]$Build = (Join-Path $PSScriptRoot "build-desmume")
)
$ErrorActionPreference = "Stop"
$env:PATH = "$Msys;C:\msys64\usr\bin;" + $env:PATH
$src = Join-Path $PSScriptRoot "vendor\desmume\desmume\src\frontend\posix"
if (-not (Test-Path -LiteralPath (Join-Path $Build "build.ninja"))) {
    & (Join-Path $Msys "meson.exe") setup --wrap-mode=nodownload $Build $src -Dbuildtype=release -Dfrontend-cli=false -Dfrontend-pmd2=true -Dfrontend-gtk=false -Dfrontend-gtk2=false -Dopengl=false -Dopengles=false -Dopenal=false -Dwifi=false -Dgdb-stub=false -Dc_args=-DHOST_WINDOWS -Dcpp_args=-DHOST_WINDOWS -Dcpp_link_args=-lws2_32
    if ($LASTEXITCODE) { throw "Meson setup failed" }
}
& (Join-Path $Msys "ninja.exe") -C $Build -j 2 pmd2/desmume-pmd2-cli.exe
if ($LASTEXITCODE) { throw "DeSmuME build failed" }
Copy-Item -LiteralPath (Join-Path $Build "pmd2\desmume-pmd2-cli.exe") -Destination (Join-Path $PSScriptRoot "tools") -Force
Push-Location $PSScriptRoot
try {
    & (Join-Path $Msys "windres.exe") -i launcher.rc -o (Join-Path $Build "launcher_res.o")
    if ($LASTEXITCODE) { throw "Icon resource build failed" }
    & (Join-Path $Msys "g++.exe") -std=c++17 -O2 -static -municode -mwindows (Join-Path $PSScriptRoot "launcher.cpp") (Join-Path $Build "launcher_res.o") -o (Join-Path $PSScriptRoot "PMD2-jukebox_Converter.exe") -lshell32
} finally { Pop-Location }
if ($LASTEXITCODE) { throw "Launcher build failed" }
foreach ($name in 'loop_boundary','loop_wave','match_features','wave_features') {
    & (Join-Path $Msys 'g++.exe') -std=c++17 -O2 -static -municode (Join-Path $PSScriptRoot "analysis_tools\$name.cpp") -o (Join-Path $PSScriptRoot "analysis_tools\$name.exe")
    if ($LASTEXITCODE) { throw "Analysis tool build failed: $name" }
}
& $Python (Join-Path $PSScriptRoot "package_runtime.py")
if ($LASTEXITCODE) { throw "Runtime packaging failed" }
