--[[
	nanosdev / Client / movement / Index.lua
	Point d'entrée client des déplacements : touches (section 6 du cahier des charges),
	direction des dash, saut instantané / coyote / buffer, Super Saut, Vault, eau, Lock-On.
	Chargé depuis Client/Index.lua.

	Rappel : le client ne décide de rien d'important, il demande au serveur
	(événements "nanosdev:move:*") qui revérifie états, coûts et délais.
]]

Package.Require("InputBuffer.lua")
Package.Require("CameraLockOn.lua")
Package.Require("Detectors.lua")
Package.Require("Feedback.lua")

local CFG = MOVE_CFG
local KEYS = CFG.KEYS
local EVT = "nanosdev:move:"

local function local_character()
	local player = Client.GetLocalPlayer()
	if not player then return nil end
	local character = player:GetControlledCharacter()
	if not character or not character:IsValid() then return nil, player end
	return character, player
end

local function any_down(list)
	for _, key in ipairs(list) do
		if Input.IsKeyDown(key) then return true end
	end
	return false
end

-- ===== Direction d'un dash =====
-- Exploration : touches ZQSD relatives à la caméra (avant du personnage si rien n'est pressé).
-- Lock-On : 4 directions franches relatives à la cible.
local function dash_direction(character)
	local f = (any_down(KEYS.FORWARD) and 1 or 0) - (any_down(KEYS.BACKWARD) and 1 or 0)
	local r = (any_down(KEYS.RIGHT) and 1 or 0) - (any_down(KEYS.LEFT) and 1 or 0)

	local fx, fy
	local target = CameraLockOn.GetTarget()
	if target and target:IsValid() then
		local a, b = character:GetLocation(), target:GetLocation()
		local dx, dy = b.X - a.X, b.Y - a.Y
		local len = math.sqrt(dx * dx + dy * dy)
		if len < 1 then dx, dy, len = 1, 0, 1 end
		fx, fy = dx / len, dy / len
		-- 4 directions franches
		if math.abs(f) >= math.abs(r) and f ~= 0 then
			r = 0
		elseif r ~= 0 then
			f = 0
		end
	else
		local yaw = math.rad(character:GetControlRotation().Yaw)
		fx, fy = math.cos(yaw), math.sin(yaw)
	end

	if f == 0 and r == 0 then
		if target then return Vector(fx, fy, 0) end
		return character:GetRotation():GetForwardVector()
	end
	-- Vecteur droit = avant tourné de 90° (UE : X avant, Y droite)
	local x = fx * f - fy * r
	local y = fy * f + fx * r
	local len = math.sqrt(x * x + y * y)
	return Vector(x / len, y / len, 0)
end

local function state_of(character)
	return character:GetValue("MovementState") or MOVE_STATE.GROUNDED
end

local function send_dash(character)
	local dir = dash_direction(character)
	local state = state_of(character)
	-- Dash ou Vault encore en cours, ou cooldown local : on mémorise l'appui 0.15 s
	if MOVE_STATE_LOCKED[state]
		or (not InputBuffer.airborne and InputBuffer.now - InputBuffer.last_dash_sent < CFG.DASH.GROUND_COOLDOWN) then
		InputBuffer.BufferDash(dir)
		return
	end
	InputBuffer.last_dash_sent = InputBuffer.now
	InputBuffer.ClearDash()
	Events.CallRemote(EVT .. "Dash", dir)
end

-- ===== Touches =====

Input.Register("nanosdev_sprint_dash", KEYS.SPRINT_DASH, "Sprint (maintien) / Dash (appui court)")
Input.Register("nanosdev_dash", KEYS.DASH, "Dash / Air Dash")
Input.Register("nanosdev_dash_alt", KEYS.DASH_ALT, "Dash / Air Dash (souris)")
Input.Register("nanosdev_walk", KEYS.WALK, "Marche lente")
Input.Register("nanosdev_jump", KEYS.JUMP, "Saut / Double saut / Vault")
Input.Register("nanosdev_ce_channel", KEYS.CE_CHANNEL, "Canalisation d'Énergie Occulte")
Input.Register("nanosdev_ce_concentrate", KEYS.CE_CONCENTRATE, "Concentration (recharge CE)")
Input.Register("nanosdev_lock_on", KEYS.LOCK_ON, "Verrouillage de cible")
Input.Register("nanosdev_lock_on_alt", KEYS.LOCK_ON_ALT, "Verrouillage de cible (souris)")

-- Shift : appui court = Dash, maintien > 0.2 s = Sprint
local shift_down_at = nil
local sprint_sent = false

Input.Bind("nanosdev_sprint_dash", InputEvent.Pressed, function()
	shift_down_at = InputBuffer.now
	sprint_sent = false
end)

Input.Bind("nanosdev_sprint_dash", InputEvent.Released, function()
	local character = local_character()
	if sprint_sent then
		Events.CallRemote(EVT .. "Sprint", false)
	elseif shift_down_at and character then
		send_dash(character)
	end
	shift_down_at = nil
	sprint_sent = false
end)

local function on_dash_key()
	local character = local_character()
	if character then send_dash(character) end
end
Input.Bind("nanosdev_dash", InputEvent.Pressed, on_dash_key)
Input.Bind("nanosdev_dash_alt", InputEvent.Pressed, on_dash_key)

local walking = false
Input.Bind("nanosdev_walk", InputEvent.Pressed, function()
	walking = not walking
	Events.CallRemote(EVT .. "Walk", walking)
end)

Input.Bind("nanosdev_ce_channel", InputEvent.Pressed, function()
	Events.CallRemote(EVT .. "Channel")
end)

Input.Bind("nanosdev_ce_concentrate", InputEvent.Pressed, function()
	Events.CallRemote(EVT .. "Concentrate", true)
end)
Input.Bind("nanosdev_ce_concentrate", InputEvent.Released, function()
	Events.CallRemote(EVT .. "Concentrate", false)
end)

Input.Bind("nanosdev_lock_on", InputEvent.Pressed, function() CameraLockOn.Toggle() end)
Input.Bind("nanosdev_lock_on_alt", InputEvent.Pressed, function() CameraLockOn.Toggle() end)

Input.Subscribe("MouseScroll", function(mouse_x, mouse_y, delta)
	if CameraLockOn.GetTarget() and delta ~= 0 then
		CameraLockOn.Switch(delta > 0 and 1 or -1)
	end
end)

-- Mouvement latéral brusque de la souris en Lock-On : change de cible
Input.Subscribe("MouseMove", function(dx, dy)
	if CameraLockOn.GetTarget() and math.abs(dx) > 40 then
		CameraLockOn.Switch(dx > 0 and 1 or -1)
	end
end)

-- Espace : le saut simple au sol est le saut natif (parti à l'appui, zéro latence).
-- Ici on gère le reste : Vault, charge du Super Saut, coyote time, double saut, buffer.
local super_charge_at = nil

Input.Bind("nanosdev_jump", InputEvent.Pressed, function()
	local character, player = local_character()
	if not character then return end
	local channeling = player:GetValue("CEChanneling") == true

	-- Super Saut : charge depuis l'accroupi avec canalisation active
	if channeling and character:GetStanceMode() == StanceMode.Crouching and not InputBuffer.airborne then
		super_charge_at = InputBuffer.now
		Events.CallRemote(EVT .. "SuperJumpCharge", true)
		return
	end

	-- Nage : sortie vers la course sur l'eau (le serveur vérifie la CE)
	local swimming = character.GetSwimmingMode and SwimmingMode and character:GetSwimmingMode() ~= SwimmingMode.None
	if swimming then
		Events.CallRemote(EVT .. "Jump", "water")
		return
	end

	if not InputBuffer.airborne then
		-- Obstacle franchissable devant soi en avançant : Vault
		if any_down(KEYS.FORWARD) then
			local height, dir = Detectors.FindVault(character)
			if height then
				Events.CallRemote(EVT .. "Vault", height, dir)
			end
		end
		return
	end

	-- En l'air : coyote time d'abord
	if InputBuffer.InCoyoteWindow() then
		InputBuffer.MarkJumped()
		Events.CallRemote(EVT .. "Jump", "coyote")
		return
	end

	-- Proche du sol en descente : on mémorise le saut pour l'atterrissage (0.15 s)
	local v = character:GetVelocity()
	if v.Z < 0 then
		local loc = character:GetLocation()
		local look = -v.Z * CFG.JUMP.INPUT_BUFFER + 20
		local ok, hit = pcall(Trace.LineSingle, loc, Vector(loc.X, loc.Y, loc.Z - 90 - look),
			CollisionChannel.WorldStatic | CollisionChannel.WorldDynamic, TraceMode.ReturnEntity, { character })
		if ok and type(hit) == "table" and hit.Success then
			InputBuffer.BufferJump()
			return
		end
	end

	-- Sinon : double saut
	Events.CallRemote(EVT .. "Jump", "air")
end)

Input.Bind("nanosdev_jump", InputEvent.Released, function()
	if super_charge_at then
		local hold = InputBuffer.now - super_charge_at
		super_charge_at = nil
		Events.CallRemote(EVT .. "SuperJump", hold)
	end
end)

-- ===== Boucle client =====

Client.Subscribe("Tick", function(delta)
	local character, player = local_character()
	if not character then return end

	local landed = InputBuffer.Update(delta, character)

	-- Sprint après 0.2 s de maintien de Shift
	if shift_down_at and not sprint_sent and InputBuffer.now - shift_down_at >= CFG.DASH.TAP_MAX then
		sprint_sent = true
		Events.CallRemote(EVT .. "Sprint", true)
	end

	-- Super Saut : déclenché tout seul au bout de la charge max
	if super_charge_at and InputBuffer.now - super_charge_at >= CFG.JUMP.SUPER_MAX_HOLD then
		super_charge_at = nil
		Events.CallRemote(EVT .. "SuperJump", CFG.JUMP.SUPER_MAX_HOLD)
	end

	-- Rejoue les appuis mémorisés à la première frame valide
	if landed and InputBuffer.TakeJump() then
		Events.CallRemote(EVT .. "Jump", "buffer")
	end
	local buffered_dir = InputBuffer.PeekDash()
	if buffered_dir and not MOVE_STATE_LOCKED[state_of(character)]
		and (InputBuffer.airborne or InputBuffer.now - InputBuffer.last_dash_sent >= CFG.DASH.GROUND_COOLDOWN) then
		InputBuffer.last_dash_sent = InputBuffer.now
		InputBuffer.ClearDash()
		Events.CallRemote(EVT .. "Dash", buffered_dir)
	end

	local channeling = player:GetValue("CEChanneling") == true
	Detectors.UpdateWater(character, channeling, player:GetValue("CursedEnergy"), InputBuffer.now)
	CameraLockOn.Update(delta, character, player)
	Feedback.Update(player)
end)

Console.Log("[nanosdev] déplacements client chargés")
