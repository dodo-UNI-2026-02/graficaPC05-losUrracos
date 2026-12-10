-- Paso 3 del flujo: Aseprite fija la paleta del estilo, aplica el tramado y el contorno y deja un .aseprite editable.
-- Uso: aseprite -b --script-param entrada=a.png --script-param paleta=p.gpl --script-param salida=b
--               [--script-param tramado=ordered] [--script-param contorno=#000000] --script paletizar.lua
local p = app.params
local spr = app.open(p.entrada)
if not spr then error("no se pudo abrir " .. tostring(p.entrada)) end

-- 1) paleta del estilo (la misma para todos los assets del estilo)
spr:setPalette(Palette{ fromFile = p.paleta })

-- 2) a modo indexado con esa paleta (con o sin tramado)
app.command.ChangePixelFormat{
  format = "indexed",
  dithering = (p.tramado and p.tramado ~= "") and p.tramado or "none",
  rgbmap = "rgb5a3",
}

-- 3) contorno exterior de 1 px en el color de tinta del estilo (solo si el asset tiene transparencia)
if p.contorno and p.contorno ~= "" then
  local veces = tonumber(p.grosor or "1") or 1
  for _ = 1, veces do
    app.command.Outline{
      ui = false,
      color = Color(tonumber(p.contorno:sub(2, 3), 16), tonumber(p.contorno:sub(4, 5), 16),
                    tonumber(p.contorno:sub(6, 7), 16)),
      place = "outside",
      matrix = "circle",
    }
  end
end

spr:saveAs(p.salida .. ".aseprite")
spr:saveCopyAs(p.salida .. ".png")
app.command.CloseFile()
