param(
  [string]$PptxPath = "C:\Users\ASUS\.gemini\antigravity\scratch\solar-terms-3d\presentation\物候立体_二十四节气3D沉浸数字特展_项目汇报.pptx",
  [string]$OutDir = "C:\Users\ASUS\.gemini\antigravity\scratch\solar-terms-3d\presentation\preview",
  [int]$Width = 1600,
  [int]$Height = 900
)

$ErrorActionPreference = "Stop"
if (!(Test-Path $OutDir)) {
  New-Item -ItemType Directory -Path $OutDir -Force | Out-Null
}
Get-ChildItem -Path $OutDir -Filter "*.png" -ErrorAction SilentlyContinue | Remove-Item -Force

$pp = $null
$pres = $null
try {
  $pp = New-Object -ComObject PowerPoint.Application
  # Open(FileName, ReadOnly=msoTrue(-1), Untitled=msoFalse(0), WithWindow=msoFalse(0))
  $pres = $pp.Presentations.Open($PptxPath, -1, 0, 0)
  $count = $pres.Slides.Count
  Write-Host "Opened presentation with $count slides."
  for ($i = 1; $i -le $count; $i++) {
    $slide = $pres.Slides.Item($i)
    $outFile = Join-Path $OutDir ("slide_{0:D2}.png" -f $i)
    $slide.Export($outFile, "PNG", $Width, $Height)
    Write-Host "Exported slide $i -> $outFile"
  }
} finally {
  if ($pres -ne $null) {
    try { $pres.Close() } catch {}
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($pres) | Out-Null
  }
  if ($pp -ne $null) {
    try { $pp.Quit() } catch {}
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($pp) | Out-Null
  }
  [GC]::Collect()
  [GC]::WaitForPendingFinalizers()
}
Write-Host "DONE_EXPORT"
