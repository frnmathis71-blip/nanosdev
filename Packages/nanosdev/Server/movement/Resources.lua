--[[
	nanosdev / Server / movement / Resources.lua
	Double ressource (docs/MOVEMENT_SPEC.md, section 3) : Endurance (Stamina) et Énergie Occulte (CE).
	- L'Endurance est gérée ici et répliquée : player:SetValue("Stamina", valeur, true).
	- L'Énergie Occulte passe par Server/energy.lua (Energy_Get / Energy_Spend / Energy_Set)
	  quand il est chargé, sinon par une jauge de repli interne (régén +3/s).
]]

local CFG = MOVE_CFG

-- Horloge du module (secondes), avancée par le Tick serveur
MOVE_NOW = 0

-- Données de mouvement par personnage : MOVE_DATA[character] = { ... }
MOVE_DATA = {}

function Move_Log(...)
	if CFG.DEBUG then
		Console.Log("[movement] " .. string.format(...))
	end
end

-- Appelle une méthode d'entité sans faire planter le script si elle n'existe pas
-- dans la version de nanos world installée (on prévient une seule fois par méthode).
local warned = {}
function Move_Call(entity, method, ...)
	if not entity or not entity:IsValid() then return nil end
	local fn = entity[method]
	if type(fn) ~= "function" then
		if not warned[method] then
			warned[method] = true
			Console.Warn("[movement] méthode indisponible : " .. method)
		end
		return nil
	end
	local ok, result = pcall(fn, entity, ...)
	if not ok then
		if not warned[method] then
			warned[method] = true
			Console.Warn("[movement] erreur sur " .. method .. " : " .. tostring(result))
		end
		return nil
	end
	return result
end

function Move_NewData(character, player)
	return {
		player = player,
		state = MOVE_STATE.GROUNDED,

		stamina = CFG.STAMINA.MAX,
		last_stamina_spend = -100,
		exhausted_until = 0,
		exhausted = false,

		ce_fallback = CFG.CE.MAX,
		channeling = false,
		concentrating = false,

		sprint_held = false,
		walk_toggle = false,

		air_jump_used = false,
		air_dash_used = false,
		fall_start_z = nil,
		left_ground_at = 0,
		was_airborne = false,

		last_jump = -100,
		last_super = -100,
		last_dash = -100,
		last_vault = -100,
		last_dash_request = -100,
		pending_dash_dir = nil,

		action_until = 0,       -- fin de Dash / Vault / Hard Land en cours
		action_state = nil,
		iframes_until = 0,
		gravity_restore_at = nil,
		jumpz_restore_at = nil,

		water_walking = false,
		lock_target = nil,

		applied_speed = nil,
		replicated_state = nil,
		replicated_stamina = nil,
	}
end

-- ===== Endurance =====

function Stamina_Get(data)
	return data.stamina
end

-- Dépense un montant ponctuel. Refuse si pas assez ou si épuisé (sprint / dash bloqués).
function Stamina_Spend(data, amount)
	if amount <= 0 then return true end
	if data.exhausted or data.stamina < amount then
		return false
	end
	data.stamina = data.stamina - amount
	data.last_stamina_spend = MOVE_NOW
	if data.stamina <= 0 then
		Stamina_Exhaust(data)
	end
	return true
end

-- Consommation continue (sprint, nage rapide). Retourne false quand la jauge est vide.
function Stamina_Drain(data, amount)
	if data.exhausted then return false end
	data.stamina = math.max(0, data.stamina - amount)
	data.last_stamina_spend = MOVE_NOW
	if data.stamina <= 0 then
		Stamina_Exhaust(data)
		return false
	end
	return true
end

function Stamina_Add(data, amount)
	data.stamina = math.min(CFG.STAMINA.MAX, data.stamina + amount)
end

function Stamina_Exhaust(data)
	data.stamina = 0
	data.exhausted = true
	data.exhausted_until = MOVE_NOW + CFG.STAMINA.EXHAUST_TIME
	Move_Log("épuisement")
end

function Stamina_Tick(data, delta)
	if MOVE_NOW - data.last_stamina_spend >= CFG.STAMINA.REGEN_DELAY then
		Stamina_Add(data, CFG.STAMINA.REGEN_PER_SEC * delta)
	end
	if data.exhausted and MOVE_NOW >= data.exhausted_until and data.stamina >= CFG.STAMINA.EXHAUST_RECOVER then
		data.exhausted = false
	end
end

-- ===== Énergie Occulte =====

local function has_energy_module()
	return type(Energy_Get) == "function" and type(Energy_Spend) == "function" and type(Energy_Set) == "function"
end

function CE_Get(data)
	if has_energy_module() and data.player and data.player:IsValid() then
		return Energy_Get(data.player) or 0
	end
	return data.ce_fallback
end

function CE_Set(data, value)
	value = math.max(0, math.min(CFG.CE.MAX, value))
	if has_energy_module() and data.player and data.player:IsValid() then
		Energy_Set(data.player, value)
	else
		data.ce_fallback = value
		if data.player and data.player:IsValid() then
			data.player:SetValue("CursedEnergy", value, true)
		end
	end
end

-- Dépense ponctuelle ou continue : refuse (et ne retire rien) si la jauge est insuffisante
function CE_Spend(data, amount)
	if amount <= 0 then return true end
	if has_energy_module() and data.player and data.player:IsValid() then
		return Energy_Spend(data.player, amount) == true
	end
	if data.ce_fallback < amount then return false end
	CE_Set(data, data.ce_fallback - amount)
	return true
end

function CE_Add(data, amount)
	CE_Set(data, CE_Get(data) + amount)
end

function CE_Tick(data, delta, character)
	-- Régénération passive seulement sans energy.lua (qui a sa propre recharge)
	if not has_energy_module() and not data.channeling then
		CE_Add(data, CFG.CE.REGEN_PER_SEC * delta)
	end

	-- Posture de concentration : immobile ou marche lente
	if data.concentrating then
		local speed = Move_Speed2D(character:GetVelocity())
		if speed <= CFG.CE.CONCENTRATION_MAX_SPEED and character:GetFallingMode() == FallingMode.None then
			CE_Add(data, CFG.CE.CONCENTRATION_PER_SEC * delta)
		end
	end
end

-- Coupe la canalisation (CE vide, coup reçu, ...) et prévient le client
function CE_StopChanneling(data, reason)
	if not data.channeling then return end
	data.channeling = false
	if data.player and data.player:IsValid() then
		data.player:SetValue("CEChanneling", false, true)
	end
	Move_Log("canalisation coupée (%s)", reason or "?")
end

-- ===== Réplication vers le HUD et les effets =====

function Resources_Replicate(character, data)
	local player = data.player
	if not player or not player:IsValid() then return end

	-- On n'envoie la Stamina que par paliers de 1 pour ne pas saturer le réseau
	local rounded = math.floor(data.stamina + 0.5)
	if rounded ~= data.replicated_stamina then
		data.replicated_stamina = rounded
		player:SetValue("Stamina", rounded, true)
		player:SetValue("StaminaExhausted", data.exhausted, true)
	end

	if data.state ~= data.replicated_state then
		data.replicated_state = data.state
		character:SetValue("MovementState", data.state, true)
	end
end
