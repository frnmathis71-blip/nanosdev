--[[
	nanosdev / Shared
	Chargé par le serveur ET par les clients.
	Ne mettre ici que des constantes et des fonctions sans logique sensible.
]]

NANOSDEV = {
	VERSION = "0.2.0",

	-- Vie
	HEALTH_MAX = 100,
	RESPAWN_DELAY_MS = 5000,

	-- Énergie occulte (calculée par le serveur)
	ENERGY_MAX = 100,
	ENERGY_REGEN_PER_SECOND = 3,   -- points rendus par seconde (MOVEMENT_SPEC : +3/s)
	ENERGY_TICK_MS = 250,          -- fréquence de recharge et d'envoi au client

	-- Grade affiché tant que la progression (J6) n'existe pas
	DEFAULT_GRADE = "Grade 4",
}

-- Déplacements du personnage (docs/MOVEMENT_SPEC.md)
Package.Require("movement/Index.lua")
