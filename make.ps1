# One command from a hero file to a finished video with sound.
#   .\make.ps1 -Hero viking -Test      a few frames in one picture, look at it first
#   .\make.ps1 -Hero viking            6 seconds: one skill and a turn
#   .\make.ps1 -Hero viking -Full      about 17 seconds: four skills, a turn and the ultimate
#   .\make.ps1 -Hero viking -Sheet     character sheet, 3200 x 1800
# Results are in build\<hero>. Stopped halfway? Run the same line again, finished frames are kept. After changing the code add -Fresh.
# Blender crashes or renders slowly? Add -OpenGL.
param([string]$Hero = 'viking', [switch]$Test, [switch]$Full, [switch]$Sheet, [switch]$Fresh, [switch]$OpenGL, [string]$Handle = '@yourname', [int]$Workers = 3, [int]$Samples = 24, [string]$Blender = '')
$ErrorActionPreference = 'Stop'; $sw = [Diagnostics.Stopwatch]::StartNew(); $eng = "$PSScriptRoot\engine"
if (-not (Test-Path "$PSScriptRoot\heroes\$Hero.py")) { throw "heroes\$Hero.py not found. There are: $((Get-ChildItem "$PSScriptRoot\heroes\*.py").BaseName -join ', ')" }
if (-not $Blender) { $Blender = (Get-Item "$env:ProgramFiles\Blender Foundation\Blender *\blender.exe" -ErrorAction SilentlyContinue | Select-Object -Last 1).FullName }
if (-not $Blender) { throw 'Blender not found, give its path with -Blender' }
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) { throw 'ffmpeg not found, install it and open a new terminal' }
$cut = if ($Full) { 'full' } else { 'short' }; $root = "$PSScriptRoot\build\$Hero"; $work = "$root\$cut"; $gpu = if ($OpenGL) { '--gpu-backend opengl' } else { '' }
function Start-Blender([string]$Rest, [string]$Log) { $q = Start-Process $Blender -ArgumentList "$gpu -b --factory-startup --python-exit-code 1 -P `"$eng\kit.py`" -- --hero $Hero --cut $cut --handle `"$Handle`" --samples $Samples $Rest" -PassThru -WindowStyle Hidden -RedirectStandardOutput "$Log.txt" -RedirectStandardError "$Log.err.txt"; $null = $q.Handle; $q }
function Assert-Blender($Process, [string]$Log) { $Process.WaitForExit(); if ($Process.ExitCode) { Get-Content "$Log.err.txt" -Tail 12; throw "Blender stopped, see $Log.err.txt" } }

if ($Test) {
  $t = "$root\test"; $null = New-Item -ItemType Directory -Force $t; Remove-Item "$t\*.png" -Confirm:$false; $cut = 'full'
  $sets = '0,16,24,32', '84,94,104,298', '274,280,345,352', '366,440,447,464'
  $p = 0..1 | ForEach-Object { Start-Blender "--out `"$t`" --still $($sets[$_ * 2]),$($sets[$_ * 2 + 1])" "$t\log$_" }
  0..1 | ForEach-Object { Assert-Blender $p[$_] "$t\log$_" }
  $in = ($sets -join ',').Split(',') | ForEach-Object { '-i', ('{0}\{1:D4}.png' -f $t, [int]$_) }; $lay = (0..15 | ForEach-Object { "$(403 * ($_ % 8))_$(478 * [Math]::Floor($_ / 8))" }) -join '|'
  $flt = ((0..15 | ForEach-Object { "[$_`:v]scale=403:478[a$_]" }) -join ';') + ';' + ((0..15 | ForEach-Object { "[a$_]" }) -join '') + "xstack=inputs=16:layout=$lay"
  & ffmpeg -v error -y @in -filter_complex $flt -frames:v 1 -q:v 2 "$root\test.jpg"; if ($LASTEXITCODE) { throw 'ffmpeg failed' }
  "DONE $root\test.jpg in $([int]$sw.Elapsed.TotalSeconds) s"; return
}
if ($Sheet) {
  $s = "$root\sheet"; $null = New-Item -ItemType Directory -Force $s; Copy-Item "$eng\sheet.html" $s -Force
  Assert-Blender (Start-Blender "--out `"$s`" --info `"$s`" --sheet" "$s\log") "$s\log"
  $web = Get-Item "$env:ProgramFiles\Google\Chrome\Application\chrome.exe", "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe", "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe", "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe" -ErrorAction SilentlyContinue | Select-Object -First 1
  if (-not $web) { throw 'Chrome or Edge not found' }
  $prof = "$env:TEMP\sheet_$([guid]::NewGuid().ToString('N'))"
  $q = Start-Process $web.FullName -ArgumentList "--headless=new --hide-scrollbars --allow-file-access-from-files --user-data-dir=`"$prof`" --window-size=1600,900 --force-device-scale-factor=2 --virtual-time-budget=9000 --screenshot=`"$root\sheet.png`" `"$(([Uri]"$s\sheet.html").AbsoluteUri)`"" -PassThru -WindowStyle Hidden
  if (-not $q.WaitForExit(60000)) { throw 'The browser did not finish' }
  "DONE $root\sheet.png in $([int]$sw.Elapsed.TotalSeconds) s"; return
}
if ($Fresh -and (Test-Path "$work\frames")) { Remove-Item "$work\frames\*.png" -Confirm:$false }
$null = New-Item -ItemType Directory -Force "$work\frames"; Copy-Item "$eng\panel\index.html" $work -Force
Assert-Blender (Start-Blender "--out `"$work\frames`" --info `"$work`" --still 0" "$work\log") "$work\log"
$plan = Get-Content "$work\plan.json" -Raw | ConvertFrom-Json; $all = [int]$plan.frames; $sec = $all / 30
function Get-Have { @(Get-ChildItem "$work\frames" -Filter '????.png').Count }
"1/3 rendering $all frames"
for ($try = 1; $try -le 5 -and (Get-Have) -lt $all; $try++) {         # a crashed Blender is started again and goes on with the missing frames
  $p = 0..($Workers - 1) | ForEach-Object { Start-Blender "--out `"$work\frames`" --start $_ --step $Workers" "$work\log$_" }
  while ($p | Where-Object { -not $_.HasExited }) { Start-Sleep -Milliseconds 800; $n = Get-Have; Write-Progress -Activity 'Rendering' -Status "$n of $all" -PercentComplete ([Math]::Min(100, 100 * $n / $all)) }
}
if ((Get-Have) -ne $all) { throw "$(Get-Have) of $all frames, see $work\log0.err.txt. If you changed the code, add -Fresh" }
"2/3 sound, $([int]$sw.Elapsed.TotalSeconds) s so far"
& "$eng\sound.ps1" -Out "$work\sound.wav" -Seconds $sec -Cues $plan.cues -Typing ''
'3/3 panel and video'
& "$eng\render.ps1" -Page "$work\index.html" -Out "$root\$Hero-$cut.mp4" -Seconds $sec -Audio "$work\sound.wav"
"DONE $root\$Hero-$cut.mp4 in $([Math]::Round($sw.Elapsed.TotalMinutes, 1)) min"
