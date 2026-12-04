$ErrorActionPreference='Stop'
$p=(Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$src=Join-Path $p 'deliverables\2026-10-29\PROPOSAL_ORIGINAL_FORMAT_REVISED.docx'
$tmp=Join-Path $p 'deliverables\2026-10-29\.build\revision\word_fields_refreshed.docx'
Copy-Item -LiteralPath $src -Destination $tmp -Force
$wa=New-Object -ComObject Word.Application;$wa.Visible=$false;$wa.DisplayAlerts=0;$wa.AutomationSecurity=3
try{$d=$wa.Documents.Open($tmp,$false,$false,$false);try{$d.Fields.Update()|Out-Null;$d.Repaginate();$d.Fields.Update()|Out-Null;$d.Save();Write-Output ('FIELD_REFRESH_PAGES '+$d.ComputeStatistics(2))}finally{$d.Close(0)}}finally{$wa.Quit(0);[System.Runtime.InteropServices.Marshal]::ReleaseComObject($wa)|Out-Null}
