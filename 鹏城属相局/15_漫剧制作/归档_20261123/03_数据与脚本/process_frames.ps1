param([string]$Manifest, [string]$Tmp)

$items = Get-Content -LiteralPath $Manifest -Encoding UTF8 -Raw | ConvertFrom-Json
$results = @()
foreach ($it in $items) {
    $raw = Join-Path $Tmp ("raw_" + $it.slug + ".png")
    Invoke-WebRequest -Uri $it.url -OutFile $raw
    $cli = mediakit-cli image enhance-image --image-url $raw --tool-version professional --generative-enhance-mode fidelity_first --target-width 1440 --target-height 2560 2>&1 | Out-String
    $obj = $cli | ConvertFrom-Json
    if (-not $obj.success) { $results += "FAIL-enhance $($it.slug)"; continue }
    $enh = Join-Path $Tmp ("enh_" + $it.slug + ".png")
    Invoke-WebRequest -Uri $obj.image_url -OutFile $enh
    $final = $it.out
    ffmpeg -y -loglevel error -i $enh -vf "delogo=x=1160:y=2460:w=265:h=88" -pix_fmt rgb24 $final
    Add-Type -AssemblyName System.Drawing
    $img = [System.Drawing.Image]::FromFile($final)
    $results += ("OK {0} {1}x{2} {3}KB" -f $it.slug, $img.Width, $img.Height, [int]((Get-Item $final).Length / 1KB))
    $img.Dispose()
}
$results -join "`n"
