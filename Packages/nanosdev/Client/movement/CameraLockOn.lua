--[[
	nanosdev / Client / movement / CameraLockOn.lua
	Caméra TPS, FOV dynamique et verrouillage de cible (docs/MOVEMENT_SPEC.md, section 2).
]]

local CFG = MOVE_CFG

CameraLockOn = {
	target = nil,
	hidden_for = 0,
	fov = CFG.CAMERA.FOV_NORMAL,
	fov_pulse = 0,
	last_switch = -100,
	last_set = -100,
	now = 0,
}

local warned = {}
local function try(obj, method, ...)
	if not obj then return nil end
	local fn = obj[method]
	if type(fn) ~= "function" then
		if not warned[method] then
			warned[method] = true
			Console.Warn("[movement] méthode client indisponible : " .. method)
		end
		return nil
	end
	local ok, res = pcall(fn, obj, ...)
	if ok then return res end
	if not warned[method] then
		warned[method] = true
		Console.Warn("[movement] erreur client sur " .. method .. " : " .. tostring(res))
	end
	return nil
end

local function local_character()
	local player = Client.GetLocalPlayer()
	return player and player:GetControlledCharacter(), player
end

local function aim_point(target)
	local loc = target:GetLocation()
	return Vector(loc.X, loc.Y, loc.Z + 40)
end

local function has_line_of_sight(from, target, me)
	local ok, hit = pcall(Trace.LineSingle, from, aim_point(target),
		CollisionChannel.WorldStatic | CollisionChannel.WorldDynamic, TraceMode.ReturnEntity, { me, target })
	if not ok or type(hit) ~= "table" then return true end
	return not hit.Success
end

-- Candidats : personnages vivants à portée, visibles, triés par distance au centre de l'écran
local function candidates(me, player)
	local list = {}
	local cam = try(player, "GetCameraLocation") or me:GetLocation()
	local size = Viewport.GetViewportSize()
	local cx, cy = size.X / 2, size.Y / 2
	for _, other in pairs(Character.GetAll()) do
		if other ~= me and other:IsValid() and other:GetHealth() > 0
			and Move_Dist(me:GetLocation(), other:GetLocation()) <= CFG.CAMERA.LOCK_RANGE then
			local screen = Viewport.ProjectWorldToScreen(aim_point(other))
			if screen and screen.X > 0 and screen.Y > 0 and screen.X < size.X and screen.Y < size.Y
				and has_line_of_sight(cam, other, me) then
				table.insert(list, { char = other, dx = screen.X - cx, dist = (screen.X - cx) ^ 2 + (screen.Y - cy) ^ 2 })
			end
		end
	end
	table.sort(list, function(a, b) return a.dist < b.dist end)
	return list
end

local function set_target(target)
	CameraLockOn.target = target
	CameraLockOn.hidden_for = 0
	CameraLockOn.last_set = CameraLockOn.now
	Events.CallRemote("nanosdev:move:LockOn", target)
end

function CameraLockOn.Toggle()
	if CameraLockOn.target then
		set_target(nil)
		return
	end
	local me, player = local_character()
	if not me then return end
	local list = candidates(me, player)
	if list[1] then
		set_target(list[1].char)
	end
end

-- Change de cible vers la gauche (-1) ou la droite (+1) de l'écran
function CameraLockOn.Switch(side)
	if not CameraLockOn.target then return end
	if CameraLockOn.now - CameraLockOn.last_switch < 0.3 then return end
	local me, player = local_character()
	if not me then return end
	local best, best_dx
	for _, c in ipairs(candidates(me, player)) do
		if c.char ~= CameraLockOn.target and c.dx * side > 0 then
			if not best or math.abs(c.dx) < math.abs(best_dx) then
				best, best_dx = c.char, c.dx
			end
		end
	end
	if best then
		CameraLockOn.last_switch = CameraLockOn.now
		set_target(best)
	end
end

function CameraLockOn.GetTarget()
	return CameraLockOn.target
end

-- Petit pic de FOV (dash, esquive parfaite) qui retombe en douceur
function CameraLockOn.PulseFOV(value)
	CameraLockOn.fov_pulse = math.max(CameraLockOn.fov_pulse, value)
end

local function shortest_angle(from, to)
	local d = (to - from) % 360
	if d > 180 then d = d - 360 end
	return d
end

function CameraLockOn.Update(delta, me, player)
	CameraLockOn.now = CameraLockOn.now + delta

	-- FOV dynamique selon l'état répliqué par le serveur
	local state = me:GetValue("MovementState")
	local wanted = CFG.CAMERA.FOV_NORMAL
	if state == MOVE_STATE.SPRINTING then
		wanted = CFG.CAMERA.FOV_SPRINT
	elseif state == MOVE_STATE.CURSED_SPRINTING then
		wanted = CFG.CAMERA.FOV_CURSED_SPRINT
	end
	if CameraLockOn.fov_pulse > wanted then
		wanted = CameraLockOn.fov_pulse
	end
	CameraLockOn.fov_pulse = math.max(0, CameraLockOn.fov_pulse - delta * 0.8)
	local k = math.min(1, delta * CFG.CAMERA.FOV_LERP_SPEED)
	local new_fov = CameraLockOn.fov + (wanted - CameraLockOn.fov) * k
	if math.abs(new_fov - CameraLockOn.fov) > 0.0005 then
		CameraLockOn.fov = new_fov
		try(me, "SetFOVMultiplier", new_fov)
	end

	-- Lock-On
	local target = CameraLockOn.target
	if not target then return end

	-- Le serveur a décroché (cible morte ou à plus de 35 m)
	local server_target = player:GetValue("LockTarget")
	if not target:IsValid() or target:GetHealth() <= 0
		or Move_Dist(me:GetLocation(), target:GetLocation()) > CFG.CAMERA.LOCK_BREAK_RANGE
		or (server_target ~= target and CameraLockOn.now - CameraLockOn.last_set > 1.0) then
		set_target(nil)
		return
	end

	-- Cible masquée plus de 2.5 s
	local cam = try(player, "GetCameraLocation") or me:GetLocation()
	if has_line_of_sight(cam, target, me) then
		CameraLockOn.hidden_for = 0
	else
		CameraLockOn.hidden_for = CameraLockOn.hidden_for + delta
		if CameraLockOn.hidden_for > CFG.CAMERA.LOCK_HIDDEN_TIME then
			set_target(nil)
			return
		end
	end

	-- La caméra suit la cible en douceur ; léger angle vers le bas pour garder
	-- le joueur lisible dans le tiers inférieur
	local from = me:GetLocation()
	local to = aim_point(target)
	local dx, dy, dz = to.X - from.X, to.Y - from.Y, to.Z - from.Z
	local yaw = math.deg(math.atan(dy, dx))
	local pitch = math.deg(math.atan(dz, math.sqrt(dx * dx + dy * dy))) - 12

	local current = try(player, "GetCameraRotation")
	if current then
		local s = math.min(1, delta * 8)
		local new_rot = Rotator(
			current.Pitch + shortest_angle(current.Pitch, pitch) * s,
			current.Yaw + shortest_angle(current.Yaw, yaw) * s,
			0)
		try(player, "SetCameraRotation", new_rot)
	end
end
