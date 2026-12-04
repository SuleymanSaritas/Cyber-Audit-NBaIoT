param([switch]$Reference,[switch]$Final,[switch]$Deck)
$ErrorActionPreference='Stop'
$p=(Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$build=Join-Path $p 'deliverables\2026-10-29\.build\revision'
if ($Reference -or $Final) {
    $wa=New-Object -ComObject Word.Application
    $wa.Visible=$false; $wa.DisplayAlerts=0; $wa.AutomationSecurity=3
    try {
        if ($Reference) {$src=Join-Path $p 'docs\BAU_English_Project_Proposal-2.docx';$qa=Join-Path $build 'reference'}
        else {$src=Join-Path $p 'deliverables\2026-10-29\PROPOSAL_ORIGINAL_FORMAT_REVISED.docx';$qa=Join-Path $build 'proposal'}
        New-Item -ItemType Directory -Path $qa -Force | Out-Null
        $d=$wa.Documents.Open($src,$false,$true,$false)
        try {$d.Fields.Update()|Out-Null;$d.Repaginate();$d.ExportAsFixedFormat((Join-Path $qa 'document.pdf'),17);Write-Output ('WORD_PAGES '+$d.ComputeStatistics(2))} finally {$d.Close(0)}
    }finally{$wa.Quit(0);[System.Runtime.InteropServices.Marshal]::ReleaseComObject($wa)|Out-Null}
}
if($Deck){
    $qa=Join-Path $build 'powerpoint';New-Item -ItemType Directory -Path $qa -Force | Out-Null
    $pa=New-Object -ComObject PowerPoint.Application;$pr=$null
    try{$pr=$pa.Presentations.Open((Join-Path $p 'deliverables\2026-10-29\PROJE_SUNUMU_YENI_TASARIM.pptx'),$true,$false,$false);$pr.Export($qa,'PNG',1280,720);Write-Output ('POWERPOINT_SLIDES '+$pr.Slides.Count)}finally{if($pr){$pr.Close()};$pa.Quit();[System.Runtime.InteropServices.Marshal]::ReleaseComObject($pa)|Out-Null}
}
