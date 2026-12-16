--[[
	nanosdev / Server / movement / MovementManager.lua
	Validation et exécution des déplacements (docs/MOVEMENT_SPEC.md, sections 4 et 5) :
	allures et Sprint CE, sauts (coyote, double, super saut), Dash / Air Dash / Esquive Parfaite,
	Vault, chutes et dégâts de chute, eau (nage, ralentissement, course sur l'eau), Lock-On.

	Le client ne fait que demander ; chaque demande est revérifiée ici (état, coûts, délais).
]]

local CFG = MOVE_CFG
local S = MOVE_STATE
local GRAVITY = 980 -- cm/s², gravité UE5 par défaut

local EVT = "nanosdev:move:"

-- ===== Outils =====

local function is_airborne(character)
	return character:GetFallingMode() ~= FallingMode.None
end

local function is_swimming(character)
	local mode = Move_Call(character, "GetSwimmingMode")
	return mode ~= nil and SwimmingMode ~= nil and mode ~= SwimmingMode.None
end

local function is_crouching(character)
	return character:GetStanceMode() == StanceMode.Crouching
end

-- Direction horizontale normalisée ; nil si nulle
local function flat_dir(v)
	if not v then return nil end
	local len = math.sqrt(v.X * v.X + v.Y * v.Y)
	if len < 0.01 then return nil end
	return Vector(v.X / len, v.Y / len, 0)
end

-- Force la vitesse du personnage à "target" (changement de vitesse instantané)
local function set_velocity(character, target)
	local v = character:GetVelocity()
	character:AddImpulse(Vector(target.X - v.X, target.Y - v.Y, target.Z - v.Z), true)
end

local function play_anim(character, path, slot_name)
	if path then
		Move_Call(character, "PlayAnimation", path, AnimationSlotType[slot_name or "FullBody"])
	end
end

local function feedback(data, kind, ...)
	if data.player and data.player:IsValid() then
		Events.CallRemote(EVT .. "Feedback", data.player, kind, ...)
	end
end

-- Choisit l'animation 4 directions (Avant / Arrière / Gauche / Droite) d'un dash
local function dir_anim(character, dir, prefix)
	local fwd = character:GetRotation():GetForwardVector()
	local right = character:GetRotation():GetRightVector()
	local f = dir.X * fwd.X + dir.Y * fwd.Y
	local r = dir.X * right.X + dir.Y * right.Y
	local key
	if math.abs(f) >= math.abs(r) then
		key = f >= 0 and "F" or "B"
	else
		key = r >= 0 and "R" or "L"
	end
	return CFG.ANIM[prefix .. key]
end

-- Zone d'eau configurée contenant la position (nil si aucune)
function Move_WaterZoneAt(pos)
	for _, zone in ipairs(CFG.WATER.ZONES) do
		if pos.X >= zone.min.X and pos.X <= zone.max.X
			and pos.Y >= zone.min.Y and pos.Y <= zone.max.Y
			and pos.Z >= zone.min.Z and pos.Z <= zone.max.Z then
			return zone
		end
	end
	return nil
end

local function water_depth(character)
	local pos = character:GetLocation()
	local zone = Move_WaterZoneAt(pos)
	if not zone then return 0 end
	local feet_z = pos.Z - 90 -- demi-hauteur de capsule du mannequin
	return math.max(0, zone.surface_z - feet_z)
end

-- ===== Initialisation d'un personnage =====

local function setup_character(character, player)
	MOVE_DATA[character] = Move_NewData(character, player)

	Move_Call(character, "SetCameraMode", CameraMode.TPSOnly)
	Move_Call(character, "SetCanSprint", false)          -- le sprint est piloté par ce module
	Move_Call(character, "SetJumpZVelocity", CFG.JUMP.Z_VELOCITY)
	Move_Call(character, "SetFallDamageTaken", 0)        -- dégâts de chute calculés ici
	Move_Call(character, "SetSpeedMultiplier", CFG.SPEED.JOG)
	if CFG.ANIM.BS_EXPLORE_STANDING then
		Move_Call(character, "SetAnimationIdleWalkRunStanding", CFG.ANIM.BS_EXPLORE_STANDING, false)
	end

	player:SetValue("Stamina", CFG.STAMINA.MAX, true)
	player:SetValue("CEChanneling", false, true)
	character:SetValue("MovementState", S.GROUNDED, true)
	character:SetValue("WaterWalkAllowed", false, true)
	character:SetValue("AirDashUsed", false, true)
	Move_Log("personnage initialisé pour %s", player:GetName())
end

Character.Subscribe("Possess", function(character, player)
	setup_character(character, player)
end)

Character.Subscribe("UnPossess", function(character)
	MOVE_DATA[character] = nil
end)

Character.Subscribe("Destroy", function(character)
	MOVE_DATA[character] = nil
end)

-- Rechargement à chaud : reprendre les personnages déjà possédés
for _, character in pairs(Character.GetAll()) do
	local player = character:GetPlayer()
	if player then
		setup_character(character, player)
	end
end

-- Récupère personnage + données d'un joueur pour les événements réseau
local function get(player)
	local character = player:GetControlledCharacter()
	if not character or not character:IsValid() then return nil end
	local data = MOVE_DATA[character]
	if not data then return nil end
	return character, data
end

-- ===== Actions =====

local function start_action(data, state, duration)
	data.action_state = state
	data.action_until = MOVE_NOW + duration
	data.state = state
end

local function reset_fall(character, data)
	data.fall_start_z = character:GetLocation().Z
end

local function do_dash(character, data, dir, from_hardland)
	local air = is_airborne(character) and not data.water_walking
	dir = flat_dir(dir) or character:GetRotation():GetForwardVector()
	dir = flat_dir(dir)

	if air then
		if data.air_dash_used then return false end
		if not Stamina_Spend(data, CFG.DASH.AIR_STAMINA) then return false end
		data.air_dash_used = true
		character:SetValue("AirDashUsed", true, true)

		-- Fige brièvement la gravité et projette à plat
		Move_Call(character, "SetGravityScale", 0)
		data.gravity_restore_at = MOVE_NOW + CFG.DASH.AIR_GRAVITY_FREEZE
		set_velocity(character, Vector(dir.X * CFG.DASH.AIR_IMPULSE, dir.Y * CFG.DASH.AIR_IMPULSE, 0))
		reset_fall(character, data)
		start_action(data, S.DASHING, CFG.DASH.AIR_DURATION)
		data.dash_speed = CFG.DASH.AIR_IMPULSE / CFG.BASE_SPEED
		play_anim(character, dir_anim(character, dir, "AIR_DASH_"))
	else
		if MOVE_NOW - data.last_dash < CFG.DASH.GROUND_COOLDOWN then return false end
		if not Stamina_Spend(data, CFG.DASH.GROUND_STAMINA) then return false end
		data.last_dash = MOVE_NOW

		local v = character:GetVelocity()
		set_velocity(character, Vector(dir.X * CFG.DASH.GROUND_IMPULSE, dir.Y * CFG.DASH.GROUND_IMPULSE, v.Z))
		start_action(data, S.DASHING, CFG.DASH.GROUND_DURATION)
		-- Relève le plafond de vitesse pendant le dash pour que l'impulsion ne soit pas écrêtée
		data.dash_speed = CFG.DASH.GROUND_IMPULSE / CFG.BASE_SPEED
		play_anim(character, dir_anim(character, dir, "DASH_"))
	end

	data.iframes_until = MOVE_NOW + CFG.DASH.IFRAMES
	data.pending_dash_dir = nil
	feedback(data, "Dash", air)
	Move_Log("%s%s", air and "air dash" or "dash", from_hardland and " (annule le Hard Land)" or "")
	return true
end

local function do_double_jump(character, data)
	if data.air_jump_used then return false end
	if not Stamina_Spend(data, CFG.JUMP.DOUBLE_STAMINA) then return false end
	data.air_jump_used = true
	local v = character:GetVelocity()
	set_velocity(character, Vector(v.X, v.Y, CFG.JUMP.DOUBLE_Z_VELOCITY))
	reset_fall(character, data)
	play_anim(character, CFG.ANIM.DOUBLE_JUMP)
	feedback(data, "DoubleJump")
	return true
end

local function do_ground_jump(character, data)
	if MOVE_NOW - data.last_jump < CFG.JUMP.COOLDOWN then return false end
	data.last_jump = MOVE_NOW
	character:Jump()
	return true
end

-- Saut demandé par le client. kind :
--   "buffer" : appui mémorisé juste avant l'atterrissage, rejoué au contact du sol ;
--   "coyote" : premier saut peu après avoir quitté un rebord ;
--   "air"    : double saut ;
--   "water"  : sortie de l'eau vers la course sur l'eau.
-- (Le saut simple au sol est le saut natif : il part à l'appui sans aller-retour réseau.)
Events.SubscribeRemote(EVT .. "Jump", function(player, kind)
	local character, data = get(player)
	if not character then return end
	if MOVE_STATE_LOCKED[data.state] or data.state == S.HARD_LANDING then return end

	if kind == "water" then
		if is_swimming(character) and data.channeling and CE_Get(data) > CFG.CE.WATER_WALK_MIN then
			local v = character:GetVelocity()
			set_velocity(character, Vector(v.X, v.Y, CFG.JUMP.Z_VELOCITY))
		end
		return
	end

	if kind == "buffer" then
		if is_airborne(character) then
			-- Le serveur n'a pas encore vu l'atterrissage : on rejoue dès qu'il arrive
			data.pending_jump_at = MOVE_NOW
		else
			do_ground_jump(character, data)
		end
		return
	end

	if not is_airborne(character) then
		-- Le serveur ne voit pas encore le personnage quitter le rebord : saut normal
		if kind == "coyote" then do_ground_jump(character, data) end
		return
	end

	-- Coyote Time (marge de 0.15 s pour la latence réseau)
	if kind == "coyote" then
		if not data.jumped_since_ground and MOVE_NOW - data.left_ground_at <= CFG.JUMP.COYOTE_TIME + 0.15 then
			data.jumped_since_ground = true
			data.last_jump = MOVE_NOW
			local v = character:GetVelocity()
			set_velocity(character, Vector(v.X, v.Y, CFG.JUMP.Z_VELOCITY))
			reset_fall(character, data)
		end
		return
	end

	do_double_jump(character, data)
end)

-- Super Saut : relâchement d'Espace après une charge depuis l'accroupi, canalisation active
Events.SubscribeRemote(EVT .. "SuperJump", function(player, hold_time)
	local character, data = get(player)
	if not character then return end
	hold_time = tonumber(hold_time) or 0
	if not is_crouching(character) or not data.channeling then return end
	if hold_time < CFG.JUMP.SUPER_MIN_HOLD then return end
	if MOVE_NOW - data.last_super < CFG.JUMP.SUPER_COOLDOWN then return end
	if data.exhausted or data.stamina < CFG.JUMP.SUPER_STAMINA or CE_Get(data) < CFG.JUMP.SUPER_CE then return end
	if not CE_Spend(data, CFG.JUMP.SUPER_CE) then return end
	Stamina_Spend(data, CFG.JUMP.SUPER_STAMINA)
	data.last_super = MOVE_NOW

	local t = math.min(1, (hold_time - CFG.JUMP.SUPER_MIN_HOLD) / (CFG.JUMP.SUPER_MAX_HOLD - CFG.JUMP.SUPER_MIN_HOLD))
	local z = CFG.JUMP.SUPER_Z_MIN + (CFG.JUMP.SUPER_Z_MAX - CFG.JUMP.SUPER_Z_MIN) * t

	Move_Call(character, "SetStanceMode", StanceMode.Standing)
	local v = character:GetVelocity()
	set_velocity(character, Vector(v.X, v.Y, z))
	data.jumped_since_ground = true
	play_anim(character, CFG.ANIM.SUPER_JUMP_LAUNCH)
	feedback(data, "SuperJump", t)
end)

Events.SubscribeRemote(EVT .. "SuperJumpCharge", function(player, charging)
	local character, data = get(player)
	if not character then return end
	if charging and is_crouching(character) and data.channeling then
		play_anim(character, CFG.ANIM.SUPER_JUMP_CHARGE)
	end
end)

Events.SubscribeRemote(EVT .. "Dash", function(player, dir)
	local character, data = get(player)
	if not character then return end
	if data.state == S.STAGGERED or data.state == S.VAULTING or data.state == S.DASHING then return end

	-- Hard Land : le dash l'annule seulement dans la fenêtre de 0.15 s
	if data.state == S.HARD_LANDING then
		if MOVE_NOW <= (data.hardland_cancel_until or 0) then
			data.action_state = nil
			do_dash(character, data, dir, true)
		end
		return
	end

	-- En l'air sans Air Dash restant : on garde la demande pour annuler un éventuel Hard Land
	if is_airborne(character) and data.air_dash_used then
		data.last_dash_request = MOVE_NOW
		data.pending_dash_dir = dir
		return
	end

	do_dash(character, data, dir, false)
end)

-- Vault : le client a trouvé un obstacle de 60 à 160 cm devant lui (3 raycasts)
Events.SubscribeRemote(EVT .. "Vault", function(player, height, dir)
	local character, data = get(player)
	if not character then return end
	height = tonumber(height) or 0
	if not MoveState_CanDo(data.state, "Vault") then return end
	if height < CFG.VAULT.MIN_HEIGHT or height > CFG.VAULT.MAX_HEIGHT then return end
	if MOVE_NOW - data.last_vault < CFG.VAULT.COOLDOWN then return end
	if not Stamina_Spend(data, CFG.VAULT.STAMINA) then return end
	data.last_vault = MOVE_NOW

	dir = flat_dir(dir) or flat_dir(character:GetRotation():GetForwardVector())
	-- Trajectoire parabolique : juste assez de vitesse verticale pour passer l'obstacle
	local vz = math.sqrt(2 * GRAVITY * (height + CFG.VAULT.CLEARANCE))
	local speed = math.max(CFG.VAULT.FORWARD_SPEED, Move_Speed2D(character:GetVelocity()))
	set_velocity(character, Vector(dir.X * speed, dir.Y * speed, vz))
	data.jumped_since_ground = true
	start_action(data, S.VAULTING, CFG.VAULT.DURATION)
	play_anim(character, height < 100 and CFG.ANIM.VAULT_LOW or CFG.ANIM.VAULT_MEDIUM)
end)

Events.SubscribeRemote(EVT .. "Sprint", function(player, held)
	local character, data = get(player)
	if not character then return end
	data.sprint_held = held == true
end)

Events.SubscribeRemote(EVT .. "Walk", function(player, enabled)
	local character, data = get(player)
	if not character then return end
	data.walk_toggle = enabled == true
end)

Events.SubscribeRemote(EVT .. "Channel", function(player)
	local character, data = get(player)
	if not character then return end
	if data.channeling then
		CE_StopChanneling(data, "touche")
	elseif CE_Get(data) > 0 then
		data.channeling = true
		player:SetValue("CEChanneling", true, true)
	end
end)

Events.SubscribeRemote(EVT .. "Concentrate", function(player, active)
	local character, data = get(player)
	if not character then return end
	data.concentrating = active == true
	if data.concentrating then
		play_anim(character, CFG.ANIM.CE_CHARGE_LOOP, "UpperBody")
	elseif CFG.ANIM.CE_CHARGE_LOOP then
		Move_Call(character, "StopAnimation", CFG.ANIM.CE_CHARGE_LOOP)
	end
end)

-- Course sur l'eau : le client pose son support local, le serveur autorise et facture
local function stop_water_walk(character, data, reason)
	if not data.water_walking then return end
	data.water_walking = false
	character:SetValue("WaterWalkAllowed", false, true)
	Move_Log("course sur l'eau arrêtée (%s)", reason)
end

Events.SubscribeRemote(EVT .. "WaterWalk", function(player, wanted)
	local character, data = get(player)
	if not character then return end
	if not wanted then
		stop_water_walk(character, data, "client")
		return
	end
	local zone = Move_WaterZoneAt(character:GetLocation())
	if not zone or not data.channeling or CE_Get(data) <= CFG.CE.WATER_WALK_MIN then
		character:SetValue("WaterWalkAllowed", false, true)
		return
	end
	if math.abs(character:GetLocation().Z - 90 - zone.surface_z) > 250 then return end
	data.water_walking = true
	character:SetValue("WaterWalkAllowed", true, true)
end)

-- Lock-On : le client choisit la cible (centre de l'écran + ligne de vue), le serveur valide
Events.SubscribeRemote(EVT .. "LockOn", function(player, target)
	local character, data = get(player)
	if not character then return end
	if target and target:IsValid() and target ~= character and target:GetHealth() > 0
		and Move_Dist(character:GetLocation(), target:GetLocation()) <= CFG.CAMERA.LOCK_RANGE + 100 then
		data.lock_target = target
		player:SetValue("LockTarget", target, true)
		if CFG.ANIM.BS_COMBAT_STANDING then
			Move_Call(character, "SetAnimationIdleWalkRunStanding", CFG.ANIM.BS_COMBAT_STANDING, false)
		end
	else
		data.lock_target = nil
		player:SetValue("LockTarget", nil, true)
		if CFG.ANIM.BS_EXPLORE_STANDING then
			Move_Call(character, "SetAnimationIdleWalkRunStanding", CFG.ANIM.BS_EXPLORE_STANDING, false)
		end
	end
end)

-- ===== Esquive Parfaite & coups reçus =====

Character.Subscribe("TakeDamage", function(character, damage, bone, damage_type, from_direction, instigator, causer)
	local data = MOVE_DATA[character]
	if not data then return end
	if DamageType and damage_type == DamageType.Fall then return end

	if MOVE_NOW <= data.iframes_until then
		Stamina_Add(data, CFG.DASH.PERFECT_DODGE_STAMINA)
		CE_Add(data, CFG.DASH.PERFECT_DODGE_CE)
		data.iframes_until = 0
		feedback(data, "PerfectDodge")
		Move_Log("Esquive Parfaite")
		return false -- annule les dégâts
	end

	-- Un coup fait tomber de l'eau
	stop_water_walk(character, data, "coup reçu")
end)

-- ===== Atterrissage et dégâts de chute =====

local function on_land(character, data)
	local height = (data.fall_start_z or character:GetLocation().Z) - character:GetLocation().Z
	data.fall_start_z = nil
	data.air_jump_used = false
	data.air_dash_used = false
	character:SetValue("AirDashUsed", false, true)

	-- Eau profonde ou course sur l'eau : aucun dégât
	if is_swimming(character) or data.water_walking or Move_Call(character, "IsInWater") == true
		or water_depth(character) > CFG.WATER.DEEP then
		return
	end

	if height < CFG.FALL.HARD_LAND_HEIGHT then
		return -- Soft Land
	end

	-- Dash pressé dans les 0.15 s avant l'impact : roulade au lieu du Hard Land
	if data.pending_dash_dir and MOVE_NOW - data.last_dash_request <= CFG.DASH.HARDLAND_CANCEL_WINDOW + 0.1 then
		if do_dash(character, data, data.pending_dash_dir, true) then
			return
		end
	end
	data.pending_dash_dir = nil

	local damage = 0
	if height > CFG.FALL.DAMAGE_HEIGHT then
		damage = math.min(CFG.FALL.DAMAGE_MAX, (height - CFG.FALL.DAMAGE_HEIGHT) / 100 * CFG.FALL.DAMAGE_PER_METER)
	end

	-- Atterrissage renforcé CE
	local ce_landing = false
	if damage > 0 and data.channeling and CE_Get(data) >= CFG.FALL.CE_LANDING_COST
		and CE_Spend(data, CFG.FALL.CE_LANDING_COST) then
		ce_landing = true
		if height > CFG.FALL.CE_LANDING_FULL_UNTIL then
			damage = damage * (1 - CFG.FALL.CE_LANDING_REDUCTION_HIGH)
		else
			damage = 0
		end
	end

	start_action(data, S.HARD_LANDING, CFG.FALL.HARD_LAND_LOCK)
	data.hardland_cancel_until = MOVE_NOW + CFG.DASH.HARDLAND_CANCEL_WINDOW
	play_anim(character, ce_landing and CFG.ANIM.HARD_LAND_CE or CFG.ANIM.HARD_LAND)
	feedback(data, ce_landing and "CELanding" or "HardLand", height)

	if damage > 0 then
		character:ApplyDamage(math.floor(damage + 0.5), "", DamageType and DamageType.Fall or nil)
	end
	Move_Log("atterrissage %.1f m, dégâts %.0f%s", height / 100, damage, ce_landing and " (amorti CE)" or "")
end

-- ===== Boucle principale =====

local function target_speed(character, data, delta, moving)
	if data.action_state == S.DASHING then return data.dash_speed or 1 end
	if data.action_state == S.HARD_LANDING then return 0 end

	if is_swimming(character) and not data.water_walking then
		data.state = S.SWIMMING
		if data.sprint_held and moving and Stamina_Drain(data, CFG.STAMINA.FAST_SWIM_PER_SEC * delta) then
			return CFG.SPEED.SWIM_FAST
		end
		return CFG.SPEED.SWIM
	end

	local mult
	if is_crouching(character) then
		data.state = S.CROUCHING
		mult = CFG.SPEED.CROUCH
	elseif data.sprint_held and moving and not data.exhausted and data.stamina > 0 then
		if Stamina_Drain(data, CFG.STAMINA.SPRINT_PER_SEC * delta) then
			if data.channeling and CE_Spend(data, CFG.CE.CURSED_SPRINT_PER_SEC * delta) then
				data.state = S.CURSED_SPRINTING
				mult = CFG.SPEED.CURSED_SPRINT
			else
				data.state = S.SPRINTING
				mult = CFG.SPEED.SPRINT
			end
		else
			data.state = S.GROUNDED
			mult = CFG.SPEED.JOG
		end
	elseif data.walk_toggle then
		data.state = S.WALKING
		mult = CFG.SPEED.WALK
	else
		data.state = S.GROUNDED
		mult = CFG.SPEED.JOG
	end

	if data.water_walking then
		data.state = S.WATER_WALKING
	else
		local depth = water_depth(character)
		if depth >= CFG.WATER.SHALLOW and depth <= CFG.WATER.DEEP then
			mult = mult * CFG.SPEED.SHALLOW_WATER
		end
	end
	return mult
end

local function tick_character(character, data, delta)
	if not character:IsValid() then
		MOVE_DATA[character] = nil
		return
	end

	-- Fin d'action temporisée (Dash, Vault, Hard Land)
	if data.action_state and MOVE_NOW >= data.action_until then
		data.action_state = nil
	end
	if data.gravity_restore_at and MOVE_NOW >= data.gravity_restore_at then
		data.gravity_restore_at = nil
		Move_Call(character, "SetGravityScale", 1)
	end

	-- Suivi sol / air pour le coyote time et la hauteur de chute
	local airborne = is_airborne(character) and not data.water_walking
	local z = character:GetLocation().Z
	if airborne then
		if not data.was_airborne then
			data.was_airborne = true
			data.left_ground_at = MOVE_NOW
			data.fall_start_z = z
			-- Monte franchement = saut natif ; sinon on a quitté un rebord (coyote possible)
			data.jumped_since_ground = character:GetVelocity().Z > 50
		elseif not data.fall_start_z or z > data.fall_start_z then
			data.fall_start_z = z
		end
	elseif data.was_airborne then
		data.was_airborne = false
		data.jumped_since_ground = false
		on_land(character, data)
		if data.pending_jump_at and MOVE_NOW - data.pending_jump_at <= 0.3 and data.action_state == nil then
			do_ground_jump(character, data)
		end
		data.pending_jump_at = nil
	end

	Stamina_Tick(data, delta)
	CE_Tick(data, delta, character)

	-- Canalisation : se coupe si la CE est vide
	if data.channeling and CE_Get(data) <= 0 then
		CE_StopChanneling(data, "CE vide")
	end

	-- Course sur l'eau : 10 CE/s tant qu'on repose sur l'eau
	if data.water_walking then
		if not data.channeling or not CE_Spend(data, CFG.CE.WATER_WALK_PER_SEC * delta) then
			stop_water_walk(character, data, "CE vide ou canalisation coupée")
		end
	end

	-- Allure et état
	local moving = Move_Speed2D(character:GetVelocity()) > 50
	local wanted = target_speed(character, data, delta, moving)
	if data.action_state then
		data.state = data.action_state
	elseif airborne then
		data.state = S.AIRBORNE
	end

	local current = data.applied_speed or wanted
	local applied = wanted
	-- Baisse progressive (ex. fin de Sprint CE), mais retour franc à la fin d'un Dash / Hard Land
	if wanted < current and wanted > 0 and data.action_state == nil and not data.speed_from_action then
		applied = math.max(wanted, current - CFG.SPEED.DOWN_LERP * delta)
	end
	data.speed_from_action = data.action_state ~= nil
	if applied ~= data.applied_speed then
		data.applied_speed = applied
		character:SetSpeedMultiplier(applied)
	end

	-- Super Saut : on coupe le saut natif tant qu'on charge depuis l'accroupi (Espace sert à charger)
	local block_native_jump = data.channeling and is_crouching(character) or data.action_state == S.HARD_LANDING
	if block_native_jump ~= data.native_jump_blocked then
		data.native_jump_blocked = block_native_jump
		Move_Call(character, "SetCanJump", not block_native_jump)
	end

	-- Lock-On : décrochage si la cible meurt ou s'éloigne au-delà de 35 m
	local target = data.lock_target
	if target then
		if not target:IsValid() or target:GetHealth() <= 0
			or Move_Dist(character:GetLocation(), target:GetLocation()) > CFG.CAMERA.LOCK_BREAK_RANGE then
			data.lock_target = nil
			data.player:SetValue("LockTarget", nil, true)
		end
	end

	Resources_Replicate(character, data)
end

Server.Subscribe("Tick", function(delta)
	MOVE_NOW = MOVE_NOW + delta
	for character, data in pairs(MOVE_DATA) do
		tick_character(character, data, delta)
	end
end)
