# Abre cada .xcf de la interfaz en GIMP, guarda una captura de la ventana (con el panel de capas a la vista) en
# assets_fuente/gimp/evidencias/ y cierra GIMP. Correr desde la raíz del repo:
#   powershell -File assets_fuente/gimp/scripts/capturas_gimp.ps1
param([string]$Gimp = "D:\GIMP\bin\gimp-3.exe",
      [int]$X = 0, [int]$Y = 0, [int]$Ancho = 1600, [int]$Alto = 1000, [int]$Espera = 12)
$raiz = Join-Path $PSScriptRoot ".." | Resolve-Path
$salida = Join-Path $raiz "evidencias"
New-Item -ItemType Directory -Force $salida | Out-Null
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Runtime.InteropServices;
public class VentanaGimp {
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr a, int x, int y, int w, int hh, uint f);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  public struct RECT { public int L, T, R, B; }
}
"@
Get-ChildItem (Join-Path $raiz "interfaz") -Filter *.xcf | ForEach-Object {
    $p = Start-Process -FilePath $Gimp -ArgumentList @("--no-splash", "`"$($_.FullName)`"") -PassThru
    Start-Sleep -Seconds $Espera                       # GIMP tarda en abrir la primera vez
    $p.Refresh()
    $h = $p.MainWindowHandle
    [VentanaGimp]::SetWindowPos($h, [IntPtr]::Zero, $X, $Y, $Ancho, $Alto, 0x0040) | Out-Null
    [VentanaGimp]::SetForegroundWindow($h) | Out-Null
    Start-Sleep -Seconds 2
    $r = New-Object VentanaGimp+RECT
    [VentanaGimp]::GetWindowRect($h, [ref]$r) | Out-Null
    $bmp = New-Object System.Drawing.Bitmap ($r.R - $r.L), ($r.B - $r.T)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($r.L, $r.T, 0, 0, $bmp.Size)
    $archivo = Join-Path $salida ("gimp_" + $_.BaseName + ".png")
    $bmp.Save($archivo, [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose()
    Stop-Process -Id $p.Id
    Write-Output "ok $archivo"
}
