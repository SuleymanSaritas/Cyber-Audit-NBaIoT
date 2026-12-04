$ErrorActionPreference='Stop'
$deliveryRoot=(Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\deliverables\2026-10-29')).Path
$qa=Join-Path $deliveryRoot '.build\powerpoint'
New-Item -ItemType Directory -Path $qa -Force | Out-Null
$pptApp=New-Object -ComObject PowerPoint.Application
$pres=$null
try {
    $pres=$pptApp.Presentations.Open((Join-Path $deliveryRoot 'PROJE_SUNUMU_DENEYLER_VE_SONUCLAR.pptx'),$true,$false,$false)
    $pres.Export($qa,'PNG',1280,720)
    Write-Output ('POWERPOINT_RENDERED slides='+$pres.Slides.Count)
} finally {
    if ($null -ne $pres) { $pres.Close() }
    $pptApp.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($pptApp) | Out-Null
}
