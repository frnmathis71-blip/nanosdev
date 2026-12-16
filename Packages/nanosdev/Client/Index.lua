--[[
	nanosdev / Client
	Affichage seulement : le client reçoit des valeurs et les montre, il ne calcule rien d'important.
	Shared/Index.lua (table NANOSDEV) est chargé automatiquement avant ce fichier.
]]

-- Page HTML du HUD (chemin relatif au dossier Client/ de ce package)
HUD = WebUI("nanosdev HUD", "file://ui/index.html", WidgetVisibility.VisibleNotHitTestable)

-- Raccourcis pour parler à la page. Les noms d'événements sont documentés dans ui/hud.js.
function HUD_SetPlayer(name, grade)
	HUD:CallEvent("HUD:SetPlayer", name, grade)
end

function HUD_SetHealth(current, max)
	HUD:CallEvent("HUD:SetHealth", current, max)
end

function HUD_SetEnergy(current, max)
	HUD:CallEvent("HUD:SetEnergy", current, max)
end

-- Quand la page a fini de charger, on lui envoie les valeurs de départ.
-- (Le branchement réel de la vie et de l'énergie arrive à l'étape 3.)
HUD:Subscribe("Ready", function()
	local player = Client.GetLocalPlayer()
	HUD_SetPlayer(player and player:GetName() or "Exorciste", "Grade 4")
	HUD_SetHealth(NANOSDEV.HEALTH_MAX, NANOSDEV.HEALTH_MAX)
	HUD_SetEnergy(NANOSDEV.ENERGY_MAX, NANOSDEV.ENERGY_MAX)
end)

-- Déplacements du personnage (docs/MOVEMENT_SPEC.md)
Package.Require("movement/Index.lua")
