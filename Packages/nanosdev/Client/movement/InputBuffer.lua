--[[
	nanosdev / Client / movement / InputBuffer.lua
	Coyote Time (0.12 s) et Input Buffering (0.15 s) — docs/MOVEMENT_SPEC.md 4.2.A.
	Mémorise un appui Saut / Dash fait trop tôt et le rejoue à la première frame valide.
]]

local CFG = MOVE_CFG

InputBuffer = {
	now = 0,
	airborne = false,
	left_ground_at = -100,
	jumped_since_ground = false,
	jump_buffered_at = nil,
	dash_buffered_at = nil,
	dash_buffered_dir = nil,
	last_dash_sent = -100,
}

-- À appeler chaque frame avec l'état sol / air du personnage local.
-- Retourne true à la frame où le personnage vient de toucher le sol.
function InputBuffer.Update(delta, character)
	InputBuffer.now = InputBuffer.now + delta
	local airborne = character:GetFallingMode() ~= FallingMode.None
	local landed = false

	if airborne and not InputBuffer.airborne then
		InputBuffer.left_ground_at = InputBuffer.now
		-- Si on monte franchement, c'est un saut ; sinon on a quitté un rebord
		InputBuffer.jumped_since_ground = character:GetVelocity().Z > 50
	elseif not airborne and InputBuffer.airborne then
		landed = true
		InputBuffer.jumped_since_ground = false
	end
	InputBuffer.airborne = airborne
	return landed
end

-- Le premier saut est-il encore permis (rebord quitté depuis moins de 0.12 s) ?
function InputBuffer.InCoyoteWindow()
	return InputBuffer.airborne
		and not InputBuffer.jumped_since_ground
		and InputBuffer.now - InputBuffer.left_ground_at <= CFG.JUMP.COYOTE_TIME
end

function InputBuffer.MarkJumped()
	InputBuffer.jumped_since_ground = true
end

function InputBuffer.BufferJump()
	InputBuffer.jump_buffered_at = InputBuffer.now
end

-- Consomme un saut mémorisé s'il date de moins de 0.15 s
function InputBuffer.TakeJump()
	local t = InputBuffer.jump_buffered_at
	InputBuffer.jump_buffered_at = nil
	return t ~= nil and InputBuffer.now - t <= CFG.JUMP.INPUT_BUFFER
end

function InputBuffer.BufferDash(dir)
	InputBuffer.dash_buffered_at = InputBuffer.now
	InputBuffer.dash_buffered_dir = dir
end

-- Retourne la direction d'un dash mémorisé encore valide (sans le consommer)
function InputBuffer.PeekDash()
	local t = InputBuffer.dash_buffered_at
	if t == nil then return nil end
	if InputBuffer.now - t > CFG.DASH.HARDLAND_CANCEL_WINDOW then
		InputBuffer.dash_buffered_at = nil
		return nil
	end
	return InputBuffer.dash_buffered_dir
end

function InputBuffer.ClearDash()
	InputBuffer.dash_buffered_at = nil
	InputBuffer.dash_buffered_dir = nil
end
