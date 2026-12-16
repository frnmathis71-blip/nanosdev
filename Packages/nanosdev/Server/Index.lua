--[[
	nanosdev / Server
	Logique serveur : seule source de vérité (vie, énergie occulte, rôles, commandes).
	Ce fichier n'est jamais envoyé aux joueurs.
	Shared/Index.lua (table NANOSDEV) est chargé automatiquement avant ce fichier.
]]

Package.Require("energy.lua")

-- Point d'apparition provisoire, en attendant les 8 spawns du village (MAP_SPEC)
local SPAWN_LOCATION = Vector(0, 0, 100)

local function spawn_character(player)
	local character = Character(SPAWN_LOCATION, Rotator(0, 0, 0), "nanos-world::SK_Male")
	character:SetMaxHealth(NANOSDEV.HEALTH_MAX)
	character:SetHealth(NANOSDEV.HEALTH_MAX)

	-- Mort : respawn après quelques secondes, sans perte, énergie pleine
	character:Subscribe("Death", function(self)
		Timer.SetTimeout(function()
			if self:IsValid() then
				self:Respawn()
				local owner = self:GetPlayer()
				if owner then Energy_Refill(owner) end
			end
		end, NANOSDEV.RESPAWN_DELAY_MS)
	end)

	player:Possess(character)
	return character
end

-- Un personnage pour chaque joueur qui se connecte
Player.Subscribe("Spawn", function(player)
	spawn_character(player)
end)

-- Supprime le personnage quand le joueur quitte le serveur
Player.Subscribe("Destroy", function(player)
	local character = player:GetControlledCharacter()
	if character then
		character:Destroy()
	end
end)

--[[
	Commandes de test dans la console du serveur, en attendant la chatbox :
	  energie <valeur>   fixe l'énergie occulte de tous les joueurs
	  degats <valeur>    retire de la vie à tous les joueurs
	  soin               remet vie et énergie au maximum pour tous
]]
if Console.RegisterCommand then
	Console.RegisterCommand("energie", function(value)
		for _, player in pairs(Player.GetAll()) do
			Energy_Set(player, tonumber(value) or 0)
		end
		Console.Log("[nanosdev] énergie fixée à " .. tostring(value))
	end, "fixe l'énergie occulte de tous les joueurs", { "valeur" })

	Console.RegisterCommand("degats", function(value)
		for _, player in pairs(Player.GetAll()) do
			local character = player:GetControlledCharacter()
			if character then
				character:SetHealth(math.max(0, character:GetHealth() - (tonumber(value) or 10)))
			end
		end
		Console.Log("[nanosdev] " .. tostring(value) .. " points de dégâts à tous les joueurs")
	end, "retire de la vie à tous les joueurs", { "valeur" })

	Console.RegisterCommand("soin", function()
		for _, player in pairs(Player.GetAll()) do
			local character = player:GetControlledCharacter()
			if character then character:SetHealth(character:GetMaxHealth()) end
			Energy_Refill(player)
		end
		Console.Log("[nanosdev] vie et énergie remises au maximum")
	end, "remet vie et énergie au maximum")
end

Console.Log("[nanosdev] serveur chargé, version " .. NANOSDEV.VERSION)

-- Déplacements du personnage (docs/MOVEMENT_SPEC.md)
Package.Require("movement/Index.lua")
