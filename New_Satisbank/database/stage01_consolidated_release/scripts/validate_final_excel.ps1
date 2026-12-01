$ErrorActionPreference = 'Stop'
$stagePath = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
$excel = $null
$book = $null
try {
    $excel = New-Object -ComObject Excel.Application
    $excel.Visible = $false
    $excel.DisplayAlerts = $false
    $excel.AutomationSecurity = 3
    $excel.AskToUpdateLinks = $false
    $results = @()
    foreach ($relative in @('CONSOLIDATED_APPROVAL_REVIEW.xlsx','final_review\FINAL_CONSOLIDATED_APPROVAL_REVIEW.xlsx')) {
        $path = Join-Path $stagePath $relative
        $before = (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash
        $book = $excel.Workbooks.Open($path, 0, $true)
        $results += [pscustomobject]@{File=$relative;Result='PASS';ReadOnly=$book.ReadOnly;Sheets=$book.Worksheets.Count;SavedByValidation=$false}
        $book.Close($false)
        [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($book)
        $book = $null
        if ((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ne $before) {throw 'Workbook modified by read-only validation'}
    }
    $results | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $stagePath 'final_review\validation\NATIVE_EXCEL_RESULTS.json') -Encoding UTF8
    Write-Output 'Both final review workbooks opened read-only in installed Excel; checksums unchanged.'
}
finally {
    if ($null -ne $book) { $book.Close($false); [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($book) }
    if ($null -ne $excel) { $excel.Quit(); [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($excel) }
}
