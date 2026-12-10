-- Al abrir un .aseprite en la ventana: cuadrícula de cuadros visible, línea de tiempo abierta y zoom para que entre todo.
-- aseprite archivo.aseprite --script vista_evidencia.lua
local spr = app.sprite
if spr then
  local pref = app.preferences.document(spr)
  pref.show.grid = spr.gridBounds.width ~= 16 or spr.gridBounds.height ~= 16
  app.command.Timeline{ open = true }
  app.command.FitScreen()
end
