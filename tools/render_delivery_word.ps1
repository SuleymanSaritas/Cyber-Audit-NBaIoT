$ErrorActionPreference='Stop'
$deliveryRoot=Join-Path $PSScriptRoot '..\deliverables\2026-10-29'
$deliveryRoot=(Resolve-Path -LiteralPath $deliveryRoot).Path
$wordApp=New-Object -ComObject Word.Application
$wordApp.Visible=$false
$wordApp.DisplayAlerts=0
$wordApp.AutomationSecurity=3
try {
    foreach ($name in @('GENEL_RAPOR_DENEYLER_VE_SONUCLAR','PROPOSAL_UPDATED_EXPERIMENTS_AND_RESULTS')) {
        $source=Join-Path $deliveryRoot ($name+'.docx')
        $qa=Join-Path $deliveryRoot ('.build\qa\'+$name)
        New-Item -ItemType Directory -Path $qa -Force | Out-Null
        $pdf=Join-Path $qa ($name+'.pdf')
        $document=$wordApp.Documents.Open($source,$false,$true,$false)
        try {
            $document.Fields.Update() | Out-Null
            $document.ExportAsFixedFormat($pdf,17)
            Write-Output ('WORD_PDF_RENDERED '+$name+' pages='+$document.ComputeStatistics(2))
        } finally { $document.Close(0) }
    }
} finally { $wordApp.Quit(0); [System.Runtime.InteropServices.Marshal]::ReleaseComObject($wordApp) | Out-Null }
