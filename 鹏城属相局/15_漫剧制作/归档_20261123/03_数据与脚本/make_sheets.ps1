Add-Type -AssemblyName System.Drawing
$src = "D:\Work\xiaoshuo\shenMiFuSu\鹏城属相局\15_漫剧制作\首帧成品\第01集"
$out = "D:\Work\xiaoshuo\shenMiFuSu\鹏城属相局\15_漫剧制作\_audit_tmp"
New-Item -ItemType Directory -Force -Path $out | Out-Null

$files = Get-ChildItem -LiteralPath $src -Filter *.png | Sort-Object Name
$files += Get-ChildItem -LiteralPath (Join-Path $src "尾帧") -Filter *.png | Sort-Object Name

$cw = 360; $ch = 640; $label = 26; $pad = 6
$cols = 4; $rows = 3
$per = $cols * $rows
$sheetW = $cols * ($cw + $pad) + $pad
$sheetH = $rows * ($ch + $label + $pad) + $pad

for ($s = 0; $s -lt [math]::Ceiling($files.Count / $per); $s++) {
  $bmp = New-Object System.Drawing.Bitmap($sheetW, $sheetH)
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.Clear([System.Drawing.Color]::FromArgb(24, 24, 24))
  $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
  $font = New-Object System.Drawing.Font("Microsoft YaHei", 13)
  $brush = [System.Drawing.Brushes]::White

  for ($i = 0; $i -lt $per; $i++) {
    $idx = $s * $per + $i
    if ($idx -ge $files.Count) { break }
    $f = $files[$idx]
    $r = [math]::Floor($i / $cols); $c = $i % $cols
    $x = $pad + $c * ($cw + $pad)
    $y = $pad + $r * ($ch + $label + $pad)
    $img = [System.Drawing.Image]::FromFile($f.FullName)
    $scale = [math]::Min($cw / $img.Width, $ch / $img.Height)
    $dw = [int]($img.Width * $scale); $dh = [int]($img.Height * $scale)
    $dx = $x + [int](($cw - $dw) / 2); $dy = $y + [int](($ch - $dh) / 2)
    $g.DrawImage($img, $dx, $dy, $dw, $dh)
    $img.Dispose()
    $name = [System.IO.Path]::GetFileNameWithoutExtension($f.Name)
    $g.DrawString($name, $font, $brush, $x + 2, $y + $ch + 2)
  }
  $g.Dispose()
  $path = Join-Path $out ("sheet_{0}.jpg" -f ($s + 1))
  $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Jpeg)
  $bmp.Dispose()
}
"saved: $([math]::Ceiling($files.Count / $per)) sheets, total $($files.Count) images"
