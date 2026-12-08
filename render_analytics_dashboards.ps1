$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
[Threading.Thread]::CurrentThread.CurrentCulture = [Globalization.CultureInfo]::GetCultureInfo('en-US')
$root = $PSScriptRoot
$navy = '#102B43'
$ink = '#18334B'
$muted = '#547085'
$teal = '#087E80'
$blue = '#255ECC'
$coral = '#B74B40'
$paper = '#EDF4F8'
$brushes = @{}
$fonts = @{}

function Brush($hex) {
    if (!$brushes.ContainsKey($hex)) {
        $brushes[$hex] = [Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($hex))
    }
    $brushes[$hex]
}
function Box($x, $y, $width, $height, $color) {
    $script:g.FillRectangle((Brush $color), [single]$x, [single]$y, [single]$width, [single]$height)
}
function Label($value, $x, $y, $size, $color = $ink, [switch]$Bold) {
    $key = "$size/$Bold"
    if (!$fonts.ContainsKey($key)) {
        $style = if ($Bold) { [Drawing.FontStyle]::Bold } else { [Drawing.FontStyle]::Regular }
        $fonts[$key] = [Drawing.Font]::new('Segoe UI', [single]$size, $style, [Drawing.GraphicsUnit]::Pixel)
    }
    $script:g.DrawString([string]$value, $fonts[$key], (Brush $color), [single]$x, [single]$y)
}
function Line($x1, $y1, $x2, $y2, $color, $width = 1) {
    $pen = [Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml($color), [single]$width)
    try { $script:g.DrawLine($pen, [single]$x1, [single]$y1, [single]$x2, [single]$y2) }
    finally { $pen.Dispose() }
}
function Render($config, $path) {
    $bmp=[Drawing.Bitmap]::new(1400,820)
    $script:g=[Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode=[Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $g.TextRenderingHint=[Drawing.Text.TextRenderingHint]::AntiAliasGridFit
    Box 0 0 1400 820 $paper
    Box 0 0 1400 160 $navy
    Box 54 29 23 3 '#72D1CB'
    Label 'ANALYTICS PORTFOLIO' 86 21 14 '#B4E2E4' -Bold
    Label $config.title 52 49 50 '#FFFFFF' -Bold
    Label $config.subtitle 54 114 19 '#D3E3EE'
    for($i=0;$i -lt $config.cards.Count;$i++){
        $x=52+$i*439
        Box $x 182 418 106 '#FFFFFF'
        Label $config.cards[$i][0] ($x+16) 195 19 $muted -Bold
        Label $config.cards[$i][1] ($x+16) 225 32 $ink -Bold
    }
    $four=$config.panels.Count -gt 2
    for($i=0;$i -lt $config.panels.Count;$i++){
        $panel=$config.panels[$i]
        $x=52+($i%2)*657
        $y=312+[math]::Floor($i/2)*229
        $height=if($four){209}else{452}
        $step=if($four){31}else{62}
        $barY=if($four){8}else{15}
        Box $x $y 637 $height '#FFFFFF'
        Label $panel.title ($x+15) ($y+12) 23 $ink -Bold
        $maximum=[double]($panel.rows | ForEach-Object {$_[1]} | Measure-Object -Maximum).Maximum
        for($j=0;$j -lt $panel.rows.Count;$j++){
            $row=$panel.rows[$j]
            $rowY=$y+51+$j*$step
            $width=230*[double]$row[1]/$maximum
            Label $row[0] ($x+15) $rowY 16 $muted
            Box ($x+221) ($rowY+$barY) $width 11 $teal
            $format=if($panel.suffix -eq '%'){'N1'}else{'N0'}
            Label (([double]$row[1]).ToString($format,[cultureinfo]'en-US')+$panel.suffix) ($x+231+$width) $rowY 15
        }
    }
    Label $config.note 54 785 14 $muted
    $g.Dispose()
    $bmp.Save($path,[Drawing.Imaging.ImageFormat]::Png)
    $bmp.Dispose()
}
$pairs=@(
    @{Data='01-SQL/customer-churn-analysis/reports/dashboard-data.json'; Image='01-SQL/customer-churn-analysis/reports/churn-dashboard.png'}
    @{Data='01-SQL/zepto-analysis/dashboard-data.json'; Image='01-SQL/zepto-analysis/zepto-dashboard.png'}
)
foreach($entry in $pairs){
    $config=Get-Content (Join-Path $root $entry.Data) -Raw -Encoding UTF8 | ConvertFrom-Json
    Render $config (Join-Path $root $entry.Image)
}
foreach($asset in @($brushes.Values)+@($fonts.Values)){$asset.Dispose()}
