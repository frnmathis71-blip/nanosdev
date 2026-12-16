--[[
	nanosdev / Server
	Logique serveur : seule source de vérité (vie, énergie occulte, rôles, commandes).
	Ce fichier n'est jamais envoyé aux joueurs.
	Shared/Index.lua (table NANOSDEV) est chargé automatiquement avant ce fichier.
]]

-- Point d'apparition provisoire, en attendant les 8 spawns du village (MAP_SPEC)
local SPAWN_LOCATION = Vector(0, 0, 100)

-- Fait apparaître un personnage pour chaque joueur qui se connecte
Player.Subscribe("Spawn", function(player)
	local character = Character(SPAWN_LOCATION, Rotator(0, 0, 0), "nanos-world::SK_Male")
	character:SetMaxHealth(NANOSDEV.HEALTH_MAX)
	character:SetHealth(NANOSDEV.HEALTH_MAX)
	player:Possess(character)
end)

-- Supprime le personnage quand le joueur quitte le serveur
Player.Subscribe("Destroy", function(player)
	local character = player:GetControlledCharacter()
	if character then
		character:Destroy()
	end
end)

Console.Log("[nanosdev] serveur chargé, version " .. NANOSDEV.VERSION)

-- Déplacements du personnage (docs/MOVEMENT_SPEC.md)
Package.Require("movement/Index.lua")
