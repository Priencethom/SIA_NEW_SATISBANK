$ErrorActionPreference = 'Stop'
$phase10Path = Join-Path $PSScriptRoot '..'
$phase10Results = @()
$phase10Excel = $null
try {
    $phase10Excel = New-Object -ComObject Excel.Application
    $phase10Excel.Visible = $false
    $phase10Excel.DisplayAlerts = $false
    $phase10Excel.AutomationSecurity = 3
    $phase10Excel.AskToUpdateLinks = $false
    foreach ($phase10File in Get-ChildItem -LiteralPath $phase10Path -Filter '*.xlsx' -File) {
        $phase10Book = $null
        try {
            $phase10Book = $phase10Excel.Workbooks.Open($phase10File.FullName, 0, $true)
            $phase10Results += [pscustomobject]@{File=$phase10File.Name; Result='PASS'; ReadOnly=$phase10Book.ReadOnly; Worksheets=$phase10Book.Worksheets.Count; SavedByValidation=$false}
        }
        finally {
            if ($null -ne $phase10Book) { $phase10Book.Close($false); [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($phase10Book) }
        }
    }
    $phase10Results | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $phase10Path 'validation\NATIVE_EXCEL_OPEN_RESULTS.json') -Encoding UTF8
    Write-Output ('Read-only Excel opens passed: ' + $phase10Results.Count)
}
finally {
    if ($null -ne $phase10Excel) { $phase10Excel.Quit(); [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($phase10Excel) }
    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()
}
