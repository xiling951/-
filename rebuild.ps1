# Rebuild in an isolated directory. No change to the shipped .blend or hand edits.
[CmdletBinding()]
param(
    [string]$Blender = '',
    [string]$Python = 'python',
    [switch]$Prepare,
    [switch]$Exchange,
    [switch]$Sample,
    [switch]$All,
    [switch]$Offline,
    [switch]$CheckBrowser
)
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
if ($CheckBrowser -and !$All) { throw 'Use -CheckBrowser together with -All.' }
if (!$Blender) {
    $choices = @((Join-Path $root 'tools\blender-*-windows-x64\blender.exe'),
                 (Join-Path $root '..\tools\blender-*-windows-x64\blender.exe'),
                 (Join-Path $env:ProgramFiles 'Blender Foundation\Blender *\blender.exe'))
    foreach ($pattern in $choices) {
        $item = Get-Item -Path $pattern -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | Select-Object -First 1
        if ($item) { $Blender = $item.FullName; break }
    }
    if (!$Blender) { $Blender = (Get-Command blender.exe -ErrorAction Stop).Source }
}
$Blender = (Resolve-Path -LiteralPath $Blender).Path
if ($All -or $Exchange -or $Prepare) { $Python = (Get-Command $Python -ErrorAction Stop).Source }
if ($All -or $Exchange) {
    foreach ($cmd in 'node','npm.cmd') { Get-Command $cmd -ErrorAction Stop | Out-Null }
}
if ($All) {
    foreach ($cmd in 'ffmpeg','ffprobe') { Get-Command $cmd -ErrorAction Stop | Out-Null }
}
$run = Join-Path (Join-Path $root 'runs') ((Get-Date -Format 'yyyyMMdd-HHmmss-fff') + '-' + $PID)
Write-Host "Rebuilding in $run"
foreach ($folder in 'code','ref','data','web','work','build','review','logs') {
    New-Item -ItemType Directory -Path (Join-Path $run $folder) | Out-Null
}
foreach ($folder in 'code','data','web') {
    Get-ChildItem -LiteralPath (Join-Path $root $folder) -File | Copy-Item -Destination (Join-Path $run $folder)
}
Copy-Item -LiteralPath (Join-Path $root 'assets') -Destination (Join-Path $run 'assets') -Recurse
foreach ($name in 'osm.json','publicrealm.json','landscape.overpass') {
    Copy-Item -LiteralPath (Join-Path $root ('ref\' + $name)) -Destination (Join-Path $run 'ref')
}
foreach ($name in 'README.md','requirements.txt','setup_blender.py','rebuild.ps1') {
    Copy-Item -LiteralPath (Join-Path $root $name) -Destination $run
}
Get-ChildItem -LiteralPath $root -File -Filter '*.md' | Where-Object { $_.Name -ne 'README.md' } | Copy-Item -Destination $run
Get-ChildItem -LiteralPath $root -File -Filter '*.md' | Copy-Item -Destination (Join-Path $run 'build')
Get-ChildItem -LiteralPath (Join-Path $root 'assets') -File -Filter '*LICENSE*' | Copy-Item -Destination (Join-Path $run 'build')
$oldUTF8 = $env:PYTHONUTF8
$env:PYTHONUTF8 = '1'
function Invoke-CampusStep([string]$Program, [string[]]$Parameters) {
    Write-Host ("Running {0} {1}" -f (Split-Path $Program -Leaf), ($Parameters -join ' '))
    & $Program @Parameters
    if ($LASTEXITCODE -ne 0) { throw "Command failed with exit code $LASTEXITCODE : $Program $Parameters" }
}
function Invoke-CampusBlender([string]$Script, [string[]]$Options = @()) {
    $params = @('--background','-t','8','--factory-startup','--disable-autoexec','--python-exit-code','7','--python',"code/$Script.py")
    if ($Options.Count) { $params += '--'; $params += $Options }
    Invoke-CampusStep $Blender $params
}
function Invoke-CampusRender([string]$Mode,[string]$Frames,[int]$Width,[int]$Samples,[string]$Folder) {
    Invoke-CampusBlender 'render' @('--mode',$Mode,'--frames',$Frames,'--size',$Width,'--samples',$Samples,'--folder',$Folder,'--skip')
}
Push-Location -LiteralPath $run
try {
    if ($Prepare -or $Exchange -or $All) { Invoke-CampusStep $Python @('code/asset_check.py','--report') }
    if ($Prepare -or $All) { Invoke-CampusStep $Python @('code/prepare.py') }
    Invoke-CampusBlender 'build'
    Invoke-CampusBlender 'check'
    if ($Prepare -or $Exchange -or $All) {
        Invoke-CampusBlender 'clearances'
        Invoke-CampusStep $Python @('code/site_audit.py')
    }
    foreach ($license in @('来源与许可.md', 'assets/dongbaiwei-LICENSE.md')) {
        if (Test-Path -LiteralPath (Join-Path $root $license)) {
            Copy-Item -LiteralPath (Join-Path $root $license) -Destination 'build'
        }
    }
    Copy-Item -LiteralPath 'code/open_blender.cmd' -Destination 'build/Open-Blender.cmd'
    Copy-Item -Path 'data/*.csv' -Destination 'build'
    if ($Sample) { Invoke-CampusRender 'stills' '4,13,31,33,37,38,46,47,51,53' 1200 8 'build/sample' }
    if ($All -or $Exchange) {
        Invoke-CampusBlender 'export'
        Invoke-CampusStep $Python @('code/compact.py')
        Invoke-CampusBlender 'import_test'
        $npmOptions = @('--prefix','web','ci','--no-audit','--no-fund')
        if ($Offline) { $npmOptions += '--offline' }
        Invoke-CampusStep 'npm.cmd' $npmOptions
        Invoke-CampusStep 'node' @('web/validate.mjs')
        Copy-Item -LiteralPath 'web/node_modules/three/LICENSE' -Destination 'build/THREE-LICENSE.txt'
    }
    if ($All) {
        Invoke-CampusBlender 'webfx'
        Invoke-CampusStep $Python @('code/webmesh.py')
        Invoke-CampusRender 'stills' 'all' 2688 40 'work/stills'
        Invoke-CampusStep $Python @('code/pictures.py')
        Invoke-CampusStep 'node' @('web/bundle.mjs','--refresh')
        Invoke-CampusStep $Python @('code/compare.py')
        Invoke-CampusBlender 'sphere' @('--skip')
        Invoke-CampusStep $Python @('code/panorama.py')
        if ($CheckBrowser) {
            Invoke-CampusStep 'node' @('web/test.mjs')
            Invoke-CampusStep 'node' @('web/compare-test.mjs')
            Invoke-CampusStep 'node' @('web/panorama-test.mjs')
        }
        Invoke-CampusRender 'fx' 'all' 1920 16 'work/fx'
        Invoke-CampusStep $Python @('code/encode.py','fx')
        Invoke-CampusStep $Python @('code/album.py')
        Invoke-CampusRender 'film' 'all' 1920 16 'work/film'
        Invoke-CampusStep $Python @('code/encode.py','film')
        Invoke-CampusStep $Python @('code/gallery.py')
        if ($CheckBrowser) { Invoke-CampusStep 'node' @('web/gallery-test.mjs') }
    }
    Write-Host "Complete. See $run\build"
} finally {
    Pop-Location
    $env:PYTHONUTF8 = $oldUTF8
}
