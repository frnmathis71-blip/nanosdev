--[[
	nanosdev / Client / movement / Detectors.lua
	Pré-vérifications locales avant d'appeler le serveur (docs/MOVEMENT_SPEC.md 4.2.D, 4.2.E, 8.1) :
	- Vault : 3 raycasts frontaux (obstacle proche, hauteur 60-160 cm, espace libre derrière) ;
	- Course sur l'eau : support de collision invisible posé localement à la surface de l'eau,
	  pour le joueur local uniquement (aucun tremblement lié au réseau).
]]

local CFG = MOVE_CFG
local CAPSULE_HALF_HEIGHT = 90
local CHANNELS = CollisionChannel.WorldStatic | CollisionChannel.WorldDynamic

Detectors = {}

local function trace(from, to, ignored)
	local ok, hit = pcall(Trace.LineSingle, from, to, CHANNELS, TraceMode.ReturnEntity, ignored or {})
	if not ok or type(hit) ~= "table" then return nil end
	if hit.Success then return hit end
	return nil
end

local function flat(v)
	local len = math.sqrt(v.X * v.X + v.Y * v.Y)
	if len < 0.01 then return nil end
	return Vector(v.X / len, v.Y / len, 0)
end

-- Cherche un obstacle franchissable devant le personnage.
-- Retourne hauteur (cm), direction  ou nil.
function Detectors.FindVault(character)
	if character:GetFallingMode() ~= FallingMode.None then return nil end
	local dir = flat(character:GetRotation():GetForwardVector())
	if not dir then return nil end

	local loc = character:GetLocation()
	local feet = loc.Z - CAPSULE_HALF_HEIGHT
	local ignored = { character }
	local reach = CFG.VAULT.MAX_DISTANCE + 35 -- + rayon de la capsule

	-- 1. Un obstacle à moins de 90 cm, à hauteur de hanche
	local low = trace(Vector(loc.X, loc.Y, feet + CFG.VAULT.MIN_HEIGHT - 5),
		Vector(loc.X + dir.X * reach, loc.Y + dir.Y * reach, feet + CFG.VAULT.MIN_HEIGHT - 5), ignored)
	if not low then return nil end

	-- 2. Hauteur du dessus de l'obstacle : rayon vertical juste derrière le point touché
	local px, py = low.Location.X + dir.X * 15, low.Location.Y + dir.Y * 15
	local top = trace(Vector(px, py, feet + CFG.VAULT.MAX_HEIGHT + 40), Vector(px, py, feet), ignored)
	if not top then return nil end
	local height = top.Location.Z - feet
	if height < CFG.VAULT.MIN_HEIGHT or height > CFG.VAULT.MAX_HEIGHT then return nil end

	-- 3. Espace libre au-dessus et derrière l'obstacle pour la capsule
	local over_z = top.Location.Z + CFG.VAULT.CLEARANCE + 20
	local blocked = trace(Vector(loc.X, loc.Y, over_z),
		Vector(px + dir.X * 120, py + dir.Y * 120, over_z), ignored)
	if blocked then return nil end

	return height, dir
end

-- ===== Course sur l'eau =====

local platform = nil
local requested = false
local requested_at = 0
local retry_at = 0

local function remove_platform()
	if platform and platform:IsValid() then
		platform:Destroy()
	end
	platform = nil
end

local function zone_at(pos)
	for _, zone in ipairs(CFG.WATER.ZONES) do
		if pos.X >= zone.min.X and pos.X <= zone.max.X
			and pos.Y >= zone.min.Y and pos.Y <= zone.max.Y
			and pos.Z >= zone.min.Z and pos.Z <= zone.max.Z then
			return zone
		end
	end
	return nil
end

-- Appelée chaque frame. channeling / ce viennent des valeurs répliquées par le serveur.
function Detectors.UpdateWater(character, channeling, ce, now)
	if #CFG.WATER.ZONES == 0 then return end

	local loc = character:GetLocation()
	local zone = zone_at(loc)
	local feet = loc.Z - CAPSULE_HALF_HEIGHT
	local allowed = character:GetValue("WaterWalkAllowed") == true

	local wants = zone ~= nil and channeling and (ce == nil or ce > CFG.CE.WATER_WALK_MIN)
		and feet >= zone.surface_z - 30 and feet <= zone.surface_z + 250

	if wants and not requested and now >= retry_at then
		requested = true
		requested_at = now
		Events.CallRemote("nanosdev:move:WaterWalk", true)
	elseif not wants and requested then
		requested = false
		Events.CallRemote("nanosdev:move:WaterWalk", false)
	end

	-- Le serveur a refusé ou coupé l'autorisation (CE vide, coup reçu, ...) : on plonge,
	-- puis on ne redemande pas avant 1 s
	if requested and not allowed and (platform or now - requested_at > 0.5) then
		requested = false
		retry_at = now + 1.0
	end

	if allowed and zone then
		if not platform or not platform:IsValid() then
			platform = StaticMesh(Vector(loc.X, loc.Y, zone.surface_z - 5), Rotator(0, 0, 0), "nanos-world::SM_Cube")
			platform:SetScale(Vector(4, 4, 0.1)) -- dalle de 4 m × 4 m × 10 cm
			platform:SetVisibility(false)
		end
		platform:SetLocation(Vector(loc.X, loc.Y, zone.surface_z - 5))
	else
		remove_platform()
	end
end

function Detectors.IsWaterWalking()
	return platform ~= nil
end
