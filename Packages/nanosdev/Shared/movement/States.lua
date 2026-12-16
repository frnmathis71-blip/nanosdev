--[[
	nanosdev / Shared / movement / States.lua
	États de déplacement (docs/MOVEMENT_SPEC.md, section 5) et transitions autorisées.
	L'état courant est répliqué par le serveur : character:SetValue("MovementState", état, true).
]]

MOVE_STATE = {
	GROUNDED = "Grounded",
	WALKING = "Walking",
	CROUCHING = "Crouching",
	SPRINTING = "Sprinting",
	CURSED_SPRINTING = "CursedSprinting",
	AIRBORNE = "Airborne",
	DASHING = "Dashing",
	VAULTING = "Vaulting",
	HARD_LANDING = "HardLanding",
	SWIMMING = "Swimming",
	WATER_WALKING = "WaterWalking",
	STAGGERED = "Staggered",
}

local S = MOVE_STATE

-- Depuis quel état peut-on lancer chaque action
MOVE_ACTIONS_ALLOWED = {
	Jump = { [S.GROUNDED] = true, [S.WALKING] = true, [S.SPRINTING] = true, [S.CURSED_SPRINTING] = true, [S.WATER_WALKING] = true, [S.SWIMMING] = true },
	DoubleJump = { [S.AIRBORNE] = true },
	SuperJump = { [S.CROUCHING] = true },
	Dash = { [S.GROUNDED] = true, [S.WALKING] = true, [S.CROUCHING] = true, [S.SPRINTING] = true, [S.CURSED_SPRINTING] = true, [S.HARD_LANDING] = true, [S.WATER_WALKING] = true },
	AirDash = { [S.AIRBORNE] = true },
	Vault = { [S.GROUNDED] = true, [S.WALKING] = true, [S.SPRINTING] = true, [S.CURSED_SPRINTING] = true },
	Sprint = { [S.GROUNDED] = true, [S.WALKING] = true, [S.SPRINTING] = true, [S.CURSED_SPRINTING] = true, [S.WATER_WALKING] = true },
}

-- États qui bloquent toute nouvelle action directionnelle (matrice d'interruption)
MOVE_STATE_LOCKED = {
	[S.STAGGERED] = true,
	[S.VAULTING] = true,
	[S.DASHING] = true,
}

function MoveState_CanDo(state, action)
	if MOVE_STATE_LOCKED[state] then
		return false
	end
	local allowed = MOVE_ACTIONS_ALLOWED[action]
	return allowed ~= nil and allowed[state] == true
end
