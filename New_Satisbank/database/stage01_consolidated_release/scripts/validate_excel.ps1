$ErrorActionPreference = 'Stop'
$stagePath = Join-Path $PSScriptRoot '..'
$excel = $null
$book = $null
try {
    $excel = New-Object -ComObject Excel.Application
    $excel.Visible = $false
    $excel.DisplayAlerts = $false
    $excel.AutomationSecurity = 3
    $excel.AskToUpdateLinks = $false
    $path = Join-Path $stagePath 'CONSOLIDATED_APPROVAL_REVIEW.xlsx'
    $book = $excel.Workbooks.Open([IO.Path]::GetFullPath($path), 0, $true)
    $result = [pscustomobject]@{File='CONSOLIDATED_APPROVAL_REVIEW.xlsx';Result='PASS';ReadOnly=$book.ReadOnly;Sheets=$book.Worksheets.Count;SavedByValidation=$false}
    $result | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $stagePath 'validation\NATIVE_EXCEL_RESULT.json') -Encoding UTF8
    Write-Output 'Approval workbook opened read-only in installed Excel.'
}
finally {
    if ($null -ne $book) { $book.Close($false); [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($book) }
    if ($null -ne $excel) { $excel.Quit(); [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($excel) }
}
