param(
    [string]$SourceDir = "C:\Users\erimo\.gemini\antigravity\brain\25d1c0c0-791f-4aa3-a295-cbe161f95d37\.user_uploaded",
    [string]$OutDir = "C:\Users\erimo\.gemini\antigravity\scratch\pieceofconfu.github.io\assets\img",
    [int]$MaxDimension = 1400,
    [int]$MaxBytes = 248000
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

Add-Type -AssemblyName System.Drawing

function Get-JpegEncoder {
    $codecs = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders()
    foreach ($codec in $codecs) {
        if ($codec.MimeType -eq "image/jpeg") {
            return $codec
        }
    }
    throw "JPEG encoder not found"
}

function Apply-ExifOrientation([System.Drawing.Image]$Image) {
    $orientationTag = 0x0112
    if (-not ($Image.PropertyIdList -contains $orientationTag)) {
        return
    }
    $prop = $Image.GetPropertyItem($orientationTag)
    if ($null -eq $prop -or $prop.Value.Length -lt 2) {
        return
    }
    $orientation = [System.BitConverter]::ToUInt16($prop.Value, 0)
    switch ($orientation) {
        2 { $Image.RotateFlip([System.Drawing.RotateFlipType]::RotateNoneFlipX) }
        3 { $Image.RotateFlip([System.Drawing.RotateFlipType]::Rotate180FlipNone) }
        4 { $Image.RotateFlip([System.Drawing.RotateFlipType]::Rotate180FlipX) }
        5 { $Image.RotateFlip([System.Drawing.RotateFlipType]::Rotate90FlipX) }
        6 { $Image.RotateFlip([System.Drawing.RotateFlipType]::Rotate90FlipNone) }
        7 { $Image.RotateFlip([System.Drawing.RotateFlipType]::Rotate270FlipX) }
        8 { $Image.RotateFlip([System.Drawing.RotateFlipType]::Rotate270FlipNone) }
    }
}

function Save-JpegWithBudget([System.Drawing.Bitmap]$Bitmap, [string]$DestPath, [int]$BudgetBytes) {
    $encoder = Get-JpegEncoder
    $qualityParam = [System.Drawing.Imaging.Encoder]::Quality
    $quality = 84L

    while ($quality -ge 50L) {
        $encParams = New-Object System.Drawing.Imaging.EncoderParameters(1)
        $encParams.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter($qualityParam, $quality)
        $Bitmap.Save($DestPath, $encoder, $encParams)
        $encParams.Dispose()

        $size = (Get-Item $DestPath).Length
        if ($size -le $BudgetBytes) {
            return $size
        }
        $quality -= 6L
    }

    return (Get-Item $DestPath).Length
}

function Optimize-Photo([string]$SrcPath, [string]$DestPath, [int]$MaxDim, [int]$BudgetBytes) {
    if (-not (Test-Path $SrcPath)) {
        throw "Source photo not found: $SrcPath"
    }

    $src = [System.Drawing.Image]::FromFile($SrcPath)
    try {
        Apply-ExifOrientation $src

        $scale = 1.0
        $longest = [Math]::Max($src.Width, $src.Height)
        if ($longest -gt $MaxDim) {
            $scale = [double]$MaxDim / [double]$longest
        }

        $targetW = [Math]::Max(1, [int][Math]::Round($src.Width * $scale))
        $targetH = [Math]::Max(1, [int][Math]::Round($src.Height * $scale))

        $canvas = New-Object System.Drawing.Bitmap($targetW, $targetH, [System.Drawing.Imaging.PixelFormat]::Format24bppRgb)
        try {
            $g = [System.Drawing.Graphics]::FromImage($canvas)
            try {
                $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
                $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::HighQuality
                $g.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality
                $g.CompositingQuality = [System.Drawing.Drawing2D.CompositingQuality]::HighQuality
                $g.DrawImage($src, 0, 0, $targetW, $targetH)
            } finally {
                $g.Dispose()
            }

            $finalSize = Save-JpegWithBudget $canvas $DestPath $BudgetBytes
            Write-Output ("OK {0}: {1}x{2} ({3} KB)" -f (Split-Path $DestPath -Leaf), $targetW, $targetH, [Math]::Round($finalSize / 1024, 1))
        } finally {
            $canvas.Dispose()
        }
    } finally {
        $src.Dispose()
    }
}

function Build-OgCard([string]$HeroPath, [string]$DestPath, [int]$BudgetBytes) {
    $w = 1200
    $h = 630
    $canvas = New-Object System.Drawing.Bitmap($w, $h, [System.Drawing.Imaging.PixelFormat]::Format24bppRgb)
    $hero = [System.Drawing.Image]::FromFile($HeroPath)
    try {
        $g = [System.Drawing.Graphics]::FromImage($canvas)
        try {
            $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
            $g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
            $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic

            $bgBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(13, 27, 42))
            $accentBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(200, 90, 23))
            $steelBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(27, 58, 92))
            $whiteBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(246, 247, 248))
            $mutedBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(184, 196, 208))

            $g.FillRectangle($bgBrush, 0, 0, $w, $h)
            $g.FillRectangle($accentBrush, 72, 92, 64, 5)
            $g.FillRectangle($steelBrush, 760, 0, 440, $h)

            # Center-crop portrait onto right 440x630 panel
            $panelW = 440.0
            $panelH = 630.0
            $srcRatio = [double]$hero.Width / [double]$hero.Height
            $dstRatio = $panelW / $panelH

            if ($srcRatio -gt $dstRatio) {
                $cropH = $hero.Height
                $cropW = [int][Math]::Round($cropH * $dstRatio)
                $cropX = [int](($hero.Width - $cropW) / 2)
                $cropY = 0
            } else {
                $cropW = $hero.Width
                $cropH = [int][Math]::Round($cropW / $dstRatio)
                $cropX = 0
                $cropY = [int](($hero.Height - $cropH) * 0.25)
            }

            $srcRect = New-Object System.Drawing.Rectangle($cropX, $cropY, $cropW, $cropH)
            $dstRect = New-Object System.Drawing.Rectangle(760, 0, 440, 630)
            $g.DrawImage($hero, $dstRect, $srcRect, [System.Drawing.GraphicsUnit]::Pixel)

            $fontName = New-Object System.Drawing.Font("Segoe UI", 48, [System.Drawing.FontStyle]::Bold)
            $fontRole = New-Object System.Drawing.Font("Segoe UI", 22, [System.Drawing.FontStyle]::Regular)
            $fontMeta = New-Object System.Drawing.Font("Consolas", 15, [System.Drawing.FontStyle]::Regular)

            $g.DrawString("Erim Onay", $fontName, $whiteBrush, 68, 125)
            $g.DrawString("Defense Systems & Robotics", $fontRole, $whiteBrush, 72, 224)
            $g.DrawString("Computer Engineering Senior", $fontRole, $mutedBrush, 72, 268)
            $g.DrawString("Computer Unit Lead - DART (TEKNOFEST '25)", $fontMeta, $mutedBrush, 72, 360)
            $g.DrawString("YOLOv8  |  ROS 1 / Gazebo  |  CAN Bus  |  Arduino", $fontMeta, $mutedBrush, 72, 404)
            $g.DrawString("pieceofconfu.github.io", $fontMeta, $accentBrush, 72, 520)

            $bgBrush.Dispose(); $accentBrush.Dispose(); $steelBrush.Dispose()
            $whiteBrush.Dispose(); $mutedBrush.Dispose()
            $fontName.Dispose(); $fontRole.Dispose(); $fontMeta.Dispose()
        } finally {
            $g.Dispose()
        }

        $finalSize = Save-JpegWithBudget $canvas $DestPath $BudgetBytes
        Write-Output ("OK og-card.jpg: {0}x{1} ({2} KB)" -f $w, $h, [Math]::Round($finalSize / 1024, 1))
    } finally {
        $hero.Dispose()
        $canvas.Dispose()
    }
}

New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

$mapping = @(
    @{ Src = "media_1797493588462_c4003aea.jpg"; Dst = "hero-teknofest.jpg" },
    @{ Src = "media_1797493588474_3502a05c.jpg"; Dst = "field-console-ui.jpg" },
    @{ Src = "media_1797493588430_3467b9e0.jpg"; Dst = "field-dart-team.jpg" },
    @{ Src = "media_1797493588528_9fb7314a.jpg"; Dst = "lab-turret-frame.jpg" },
    @{ Src = "media_1797493588542_734dbdaa.jpg"; Dst = "lab-bench-wiring.jpg" },
    @{ Src = "media_1797493568488_51b4ef2a.jpg"; Dst = "outreach-podium.jpg" }
)

foreach ($item in $mapping) {
    Optimize-Photo (Join-Path $SourceDir $item.Src) (Join-Path $OutDir $item.Dst) $MaxDimension $MaxBytes
}

Build-OgCard (Join-Path $OutDir "hero-teknofest.jpg") (Join-Path $OutDir "og-card.jpg") $MaxBytes
