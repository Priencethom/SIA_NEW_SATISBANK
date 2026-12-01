$ErrorActionPreference = 'Stop'
# PSScriptRoot is New_Satisbank/datasets/05_Validation_Reports/Phase_08_Final_Integration.
$phase8Project = Split-Path (Split-Path (Split-Path $PSScriptRoot -Parent) -Parent) -Parent
$phase8WorkbookPath = Join-Path $phase8Project 'datasets\07_Final_Dataset\E_Services & products.xlsx'
$phase8BeforeHash = (Get-FileHash -LiteralPath $phase8WorkbookPath -Algorithm SHA256).Hash.ToLowerInvariant()
$phase8Excel = $null
$phase8Workbook = $null
$phase8Result = [ordered]@{ Application = 'Microsoft Excel'; ReadOnly = $true; Opened = $false; Saved = $false; WorksheetCount = 0; WorksheetRows = @{}; BeforeSHA256 = $phase8BeforeHash; Error = $null }
try {
    $phase8Excel = New-Object -ComObject Excel.Application
    $phase8Excel.Visible = $false
    $phase8Excel.DisplayAlerts = $false
    $phase8Excel.AskToUpdateLinks = $false
    $phase8Excel.AutomationSecurity = 3
    $phase8Workbook = $phase8Excel.Workbooks.Open($phase8WorkbookPath, 0, $true)
    $phase8Result.Opened = $true
    $phase8Result.ReadOnly = [bool]$phase8Workbook.ReadOnly
    $phase8Result.WorksheetCount = [int]$phase8Workbook.Worksheets.Count
    foreach ($phase8Sheet in $phase8Workbook.Worksheets) {
        $phase8Result.WorksheetRows[$phase8Sheet.Name] = [int]$phase8Sheet.UsedRange.Rows.Count - 1
        [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($phase8Sheet)
    }
} catch {
    $phase8Result.Error = $_.Exception.Message
} finally {
    if ($null -ne $phase8Workbook) {
        $phase8Workbook.Close($false)
        [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($phase8Workbook)
    }
    if ($null -ne $phase8Excel) {
        $phase8Excel.Quit()
        [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($phase8Excel)
    }
    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()
}
$phase8Result.AfterSHA256 = (Get-FileHash -LiteralPath $phase8WorkbookPath -Algorithm SHA256).Hash.ToLowerInvariant()
$phase8Json = $phase8Result | ConvertTo-Json -Depth 8
[System.IO.File]::WriteAllText((Join-Path $PSScriptRoot 'NATIVE_EXCEL_VALIDATION.json'), $phase8Json + [Environment]::NewLine, (New-Object System.Text.UTF8Encoding($false)))
$phase8Json
if (-not $phase8Result.Opened -or $phase8Result.Error -or $phase8Result.BeforeSHA256 -ne $phase8Result.AfterSHA256) { exit 1 }
