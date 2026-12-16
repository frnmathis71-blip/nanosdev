--[[
	nanosdev / Shared
	Chargé par le serveur ET par les clients.
	Ne mettre ici que des constantes et des fonctions sans logique sensible.
]]

NANOSDEV = {
	VERSION = "0.1.0",

	-- Valeurs de base du HUD (le serveur reste la source de vérité)
	HEALTH_MAX = 100,
	ENERGY_MAX = 100,
}

-- Déplacements du personnage (docs/MOVEMENT_SPEC.md)
Package.Require("movement/Index.lua")
