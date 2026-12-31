# Rebuild every data-driven location (Blender), then re-import in Godot.
# Usage: powershell -File tools\build_locations.ps1 [id1 id2 ...]
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
$blender = 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe'
$ids = $args
if (-not $ids) {
  $ids = (Select-String -Path 'blender\scripts\locs_ch*.py' -Pattern '@loc\("([^"]+)"').Matches | ForEach-Object { $_.Groups[1].Value }
}
foreach ($id in $ids) {
  $out = & $blender -b -P 'blender\scripts\build_location.py' -- $id 2>&1
  $ok = ($LASTEXITCODE -eq 0) -and ($out -match 'EXPORT:')
  $stat = ($out | Where-Object { $_ -match '^BUILD:' }) -join ''
  "{0,-34} {1} {2}" -f $id, $(if ($ok) { 'OK ' } else { 'FAIL' }), $stat
  if (-not $ok) { $out | Where-Object { $_ -match 'Error|Traceback|line \d+' } | Select-Object -First 6 }
}
& 'C:\Tools\Godot\godot_console.exe' --headless --path . --import 2>&1 | Where-Object { $_ -match 'ERROR' }
# New textures get the Godot defaults (mipmaps, 3D detection): switch them off and import again.
$fix = & "$PSScriptRoot\fix_texture_import.ps1"
$fix
if ($fix -notmatch 'files=0 ') {
  & 'C:\Tools\Godot\godot_console.exe' --headless --path . --import 2>&1 | Where-Object { $_ -match 'ERROR' }
}
