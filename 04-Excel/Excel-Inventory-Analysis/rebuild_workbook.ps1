param([string]$Source = (Join-Path $PSScriptRoot 'inventory.csv'))
$ErrorActionPreference = 'Stop'
$culture = [Globalization.CultureInfo]::InvariantCulture
$rows = @(Import-Csv -LiteralPath $Source)
if ($rows.Count -ne 120 -or ($rows.'Product ID' | Sort-Object -Unique).Count -ne 120) {
    throw 'The original file must contain 120 unique products.'
}
$excel = New-Object -ComObject Excel.Application
$excel.Visible = $false
$excel.DisplayAlerts = $false
$excel.DefaultSheetDirection = -5003
$book = $null
try {
    $book = $excel.Workbooks.Add(-4167)
    $inventory = $book.Worksheets.Item(1)
    $inventory.Name = 'Inventory'
    $headers = @('Product ID','Product Name','Category','Current Stock','Units Sold (Last 30 Days)',
                 'Reorder Level','Supplier','Unit Cost','Inventory Value','Reorder Status')
    $data = New-Object 'object[,]' ($rows.Count + 1),$headers.Count
    for ($col=0; $col -lt $headers.Count; $col++) { $data[0,$col] = $headers[$col] }
    for ($r=0; $r -lt $rows.Count; $r++) {
        for ($col=0; $col -lt 8; $col++) {
            $value = $rows[$r].($headers[$col])
            if ($col -in 3,4,5,7) {
                $value = [double]::Parse($value, $culture)
                if ($value -lt 0) { throw "Negative inventory input on row $r." }
            }
            $data[($r+1),$col] = $value
        }
    }
    $last = $rows.Count + 1
    $inventory.Range("A1:J$last").Value2 = $data
    $table = $inventory.ListObjects.Add(1, $inventory.Range("A1:J$last"), $null, 1)
    $table.Name = 'InventoryData'
    $table.TableStyle = 'TableStyleMedium2'
    $inventory.Range("I2:I$last").Formula = '=[@[Current Stock]]*[@[Unit Cost]]'
    $inventory.Range("J2:J$last").Formula = '=IF([@[Current Stock]]<=[@[Reorder Level]],"Reorder","OK")'
    $inventory.Range("H2:I$last").NumberFormat = '"$"#,##0.00'
    $inventory.Columns.AutoFit() | Out-Null

    $dashboard = $book.Worksheets.Add()
    $dashboard.Name = 'Dashboard'
    $dashboard.Range('A1:F2').Merge()
    $dashboard.Range('A1').Value2 = 'Inventory performance'
    $dashboard.Range('A1:F2').Font.Size = 22
    $dashboard.Range('A1:F2').Font.Bold = $true
    $dashboard.Range('A1:F2').Interior.Color = 4401936
    $dashboard.Range('A1:F2').Font.Color = 16777215
    $dashboard.Range('A4').Value2 = 'Inventory value'
    $dashboard.Range('B4').Value2 = 'Products'
    $dashboard.Range('C4').Value2 = 'Reorder flags'
    $dashboard.Range('D4').Value2 = 'Units sold in 30 days'
    $dashboard.Range('A5').Formula = '=SUM(InventoryData[Inventory Value])'
    $dashboard.Range('B5').Formula = '=COUNTA(InventoryData[Product ID])'
    $dashboard.Range('C5').Formula = '=COUNTIF(InventoryData[Reorder Status],"Reorder")'
    $dashboard.Range('D5').Formula = '=SUM(InventoryData[Units Sold (Last 30 Days)])'
    $dashboard.Range('A5').NumberFormat = '"$"#,##0.00'
    $dashboard.Range('B5:D5').NumberFormat = '#,##0'
    $dashboard.Range('A4:D4').Font.Bold = $true
    $dashboard.Range('A5:D5').Font.Size = 15
    $dashboard.Range('A8').Value2 = 'Inventory value by category'
    $dashboard.Range('A8').Font.Bold = $true
    $base = "Inventory!R1C1:R${last}C10"
    $cache = $book.PivotCaches().Create(1, $base)
    $pivot = $cache.CreatePivotTable($dashboard.Range('A10'), 'CategoryValue')
    $pivot.PivotFields('Category').Orientation = 1
    $values = $pivot.AddDataField($pivot.PivotFields('Inventory Value'), 'Stock Value', -4157)
    $values.NumberFormat = '"$"#,##0.00'
    $pivot.TableStyle2 = 'PivotStyleMedium9'
    $dashboard.Columns.Item('A:F').ColumnWidth = 27
    $chart = $dashboard.ChartObjects().Add(450,145,535,270).Chart
    $chart.ChartType = 57
    $chart.SetSourceData($dashboard.Range('A10:B14'))
    $chart.HasTitle = $true
    $chart.ChartTitle.Text = 'Inventory value by category'
    $chart.HasLegend = $false
    $chart.Axes(2).TickLabels.NumberFormat = '"$"#,##0'
    $excel.CalculateFull()
    if ([math]::Round($dashboard.Range('A5').Value2,2) -ne 218921.88 -or
        $dashboard.Range('B5').Value2 -ne 120 -or $dashboard.Range('C5').Value2 -ne 33 -or
        $dashboard.Range('D5').Value2 -ne 9283 -or
        [math]::Round($dashboard.Range('B15').Value2,2) -ne 218921.88) {
        throw 'The workbook totals or PivotTable differ from the original report.'
    }
    $dashboard.Activate()
    $excel.ActiveWindow.DisplayGridlines = $false
    $book.SaveAs((Join-Path $PSScriptRoot 'Inventory Practice Data.xlsx'), 51)
    Write-Output 'Excel verified 120 products, 33 reorder flags, 9,283 recent unit sales and $218,921.88 in inventory.'
}
finally {
    if ($null -ne $book) { $book.Close($false) }
    $excel.Quit()
    [Runtime.InteropServices.Marshal]::FinalReleaseComObject($excel) | Out-Null
}
