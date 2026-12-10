-- Arma un .aseprite con capas: "1 base" (lo de partida) y "2 retoque" (solo los píxeles que cambiaron).
-- aseprite -b --script-param base=a.png --script-param out=b.aseprite --script-param retoques=r1.png;r2.png
--          [--script-param nombres=normal;hablando] [--script-param grid=32x48] --script capas.lua
local p = app.params
local spr
if p.base and p.base ~= "" then
  spr = Sprite{ fromFile = p.base }
  spr.layers[1].name = "1 base"
else
  local primero = Image{ fromFile = (p.retoques:match("[^;]+")) }
  spr = Sprite(primero.width, primero.height, ColorMode.RGB)
  spr.layers[1].name = "1 base (vacía: dibujo desde cero)"
end
local capa = spr:newLayer()
capa.name = "2 retoque"
local nombres = {}
for n in (p.nombres or ""):gmatch("[^;]+") do nombres[#nombres + 1] = n end
local i = 0
for ruta in p.retoques:gmatch("[^;]+") do
  i = i + 1
  if i > 1 then
    spr:newFrame()                         -- copia la base al cuadro nuevo
  end
  spr:newCel(capa, spr.frames[i], Image{ fromFile = ruta }, Point(0, 0))
  if nombres[i] then
    local tag = spr:newTag(i, i)
    tag.name = nombres[i]
  end
end
if p.grid and p.grid ~= "" then
  local gw, gh = p.grid:match("(%d+)x(%d+)")
  spr.gridBounds = Rectangle(0, 0, tonumber(gw), tonumber(gh))
end
app.command.ColorQuantization{ ui = false, withAlpha = false, maxColors = 64 }   -- paleta = colores usados
spr:saveAs(p.out)
