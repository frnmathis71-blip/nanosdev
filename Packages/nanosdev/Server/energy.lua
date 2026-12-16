--[[
	Énergie occulte, côté serveur uniquement.
	Le serveur est la seule source de vérité : le client reçoit la valeur et l'affiche.

	Fonctions globales utilisables par les autres modules (déplacements, combat…) :
	  Energy_Get(player)            -> valeur actuelle
	  Energy_Set(player, valeur)    fixe la valeur (bornée entre 0 et ENERGY_MAX)
	  Energy_Spend(player, montant) -> true si le joueur avait assez d'énergie (et la consomme)
	  Energy_Refill(player)         remet l'énergie au maximum
]]

local energy = {}       -- [player] = valeur
local last_sent = {}    -- [player] = dernière valeur envoyée au client

local function clamp(value)
	return math.max(0, math.min(NANOSDEV.ENERGY_MAX, value))
end

local function send(player)
	local value = energy[player]
	if value == nil then return end
	local rounded = math.floor(value + 0.5)
	if last_sent[player] ~= rounded then
		last_sent[player] = rounded
		Events.CallRemote("NANOSDEV:Energy", player, rounded, NANOSDEV.ENERGY_MAX)
	end
end

function Energy_Get(player)
	return energy[player] or 0
end

function Energy_Set(player, value)
	energy[player] = clamp(tonumber(value) or 0)
	send(player)
end

function Energy_Spend(player, amount)
	amount = tonumber(amount) or 0
	local current = energy[player] or 0
	if current < amount then
		return false
	end
	Energy_Set(player, current - amount)
	return true
end

function Energy_Refill(player)
	Energy_Set(player, NANOSDEV.ENERGY_MAX)
end

-- Nouveau joueur : énergie pleine
Player.Subscribe("Spawn", function(player)
	energy[player] = NANOSDEV.ENERGY_MAX
	last_sent[player] = nil
end)

Player.Subscribe("Destroy", function(player)
	energy[player] = nil
	last_sent[player] = nil
end)

-- Le client demande sa valeur quand sa page HUD est prête
Events.SubscribeRemote("NANOSDEV:RequestEnergy", function(player)
	last_sent[player] = nil
	send(player)
end)

-- Recharge lente, pour tous les joueurs
local regen_per_tick = NANOSDEV.ENERGY_REGEN_PER_SECOND * NANOSDEV.ENERGY_TICK_MS / 1000
Timer.SetInterval(function()
	for player, value in pairs(energy) do
		-- Pas de recharge passive pendant la canalisation (gérée par le module de déplacement)
		if player:IsValid() and value < NANOSDEV.ENERGY_MAX and not player:GetValue("CEChanneling") then
			energy[player] = clamp(value + regen_per_tick)
			send(player)
		end
	end
end, NANOSDEV.ENERGY_TICK_MS)
