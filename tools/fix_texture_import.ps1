# Keep small PS1 textures untouched by the importer: no mipmaps, no VRAM compression, no automatic 3D detection.
# Usage: powershell -File tools\fix_texture_import.ps1 [-Check]     (-Check only counts, changes nothing)
# Run the Godot --import step afterwards. Exit code 1 with -Check when something still needs fixing.
param([switch]$Check)
$root = Split-Path -Parent $PSScriptRoot
$utf8 = New-Object System.Text.UTF8Encoding($false)
$rules = @(
  @('mipmap', 'mipmaps/generate=true', 'mipmaps/generate=false'),
  @('vram', 'compress/mode=2', 'compress/mode=0'),
  @('detect_3d', 'detect_3d/compress_to=1', 'detect_3d/compress_to=0')
)
$count = @{ mipmap = 0; vram = 0; detect_3d = 0 }
$total = 0; $changed = 0
foreach ($path in [IO.Directory]::EnumerateFiles((Join-Path $root 'assets'), '*.png.import', 'AllDirectories')) {
  $total++
  $old = [IO.File]::ReadAllText($path)
  $new = $old
  foreach ($r in $rules) {
    if ($new.Contains($r[1])) { $count[$r[0]]++; $new = $new.Replace($r[1], $r[2]) }
  }
  if ($new -ne $old) {
    $changed++
    if (-not $Check) { [IO.File]::WriteAllText($path, $new, $utf8) }
  }
}
"TEXTURE IMPORT: total=$total mipmap=$($count.mipmap) vram=$($count.vram) detect_3d=$($count.detect_3d) files=$changed $(if ($Check) { '(check only)' } else { '(fixed)' })"
if ($Check -and $changed) { exit 1 }
exit 0
