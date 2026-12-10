# Abre cada .aseprite en Aseprite (con cuadrícula y línea de tiempo), guarda una captura de la ventana en
# assets_fuente/aseprite/evidencias/ y cierra esa ventana. Correr desde la raíz del repo:
#   powershell -File assets_fuente/aseprite/scripts/capturas_aseprite.ps1
param([string]$Aseprite = "D:\SteamLibrary\steamapps\common\Aseprite\Aseprite.exe",
      [int]$X = 0, [int]$Y = 0, [int]$Ancho = 1600, [int]$Alto = 1000)
$raiz = Join-Path $PSScriptRoot ".." | Resolve-Path
$lua = Join-Path $PSScriptRoot "vista_evidencia.lua"
$salida = Join-Path $raiz "evidencias"
New-Item -ItemType Directory -Force $salida | Out-Null
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Runtime.InteropServices;
public class Ventana {
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr a, int x, int y, int w, int hh, uint f);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  public struct RECT { public int L, T, R, B; }
}
"@
Get-ChildItem $raiz -Recurse -Filter *.aseprite | ForEach-Object {
    $p = Start-Process -FilePath $Aseprite -ArgumentList @("`"$($_.FullName)`"", "--script", "`"$lua`"") -PassThru
    for ($i = 0; $i -lt 60 -and $p.MainWindowHandle -eq 0; $i++) { Start-Sleep -Milliseconds 250; $p.Refresh() }
    $h = $p.MainWindowHandle
    [Ventana]::SetWindowPos($h, [IntPtr]::Zero, $X, $Y, $Ancho, $Alto, 0x0040) | Out-Null
    [Ventana]::SetForegroundWindow($h) | Out-Null
    Start-Sleep -Milliseconds 2500
    $r = New-Object Ventana+RECT
    [Ventana]::GetWindowRect($h, [ref]$r) | Out-Null
    $bmp = New-Object System.Drawing.Bitmap ($r.R - $r.L), ($r.B - $r.T)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($r.L, $r.T, 0, 0, $bmp.Size)
    $archivo = Join-Path $salida ("aseprite_" + $_.BaseName + ".png")
    $bmp.Save($archivo, [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose()
    Stop-Process -Id $p.Id
    Write-Output "ok $archivo"
}
