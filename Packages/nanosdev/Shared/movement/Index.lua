--[[
	nanosdev / Shared / movement / Index.lua
	Point d'entrée commun du module de déplacement (serveur + client).
	Chargé depuis Shared/Index.lua.
]]

Package.Require("Config.lua")
Package.Require("States.lua")

-- Petits calculs partagés (sans dépendre des méthodes de Vector de la version installée)
function Move_Dist(a, b)
	local dx, dy, dz = a.X - b.X, a.Y - b.Y, a.Z - b.Z
	return math.sqrt(dx * dx + dy * dy + dz * dz)
end

function Move_Speed2D(v)
	return math.sqrt(v.X * v.X + v.Y * v.Y)
end
