--[[
	nanosdev / Client / movement / Feedback.lua
	Retours visuels locaux (docs/MOVEMENT_SPEC.md, sections 1.4 et 8.1).

	Tant que l'Asset Pack (VFX aura CE, flash Esquive Parfaite, éclaboussures, sons) n'est pas
	importé, on se limite aux pics de FOV et on relaie chaque retour en événement local :
	  Events.Subscribe("nanosdev:move:Feedback", function(kind, ...) end)
	kind : "Dash", "DoubleJump", "SuperJump", "PerfectDodge", "HardLand", "CELanding".

	HUD : si le HUD expose HUD_SetStamina(actuel, max) et HUD_SetChanneling(bool), ils sont
	appelés automatiquement quand les valeurs répliquées par le serveur changent.
]]

local CFG = MOVE_CFG

Feedback = {
	last_stamina = nil,
	last_channeling = nil,
}

Events.SubscribeRemote("nanosdev:move:Feedback", function(kind, ...)
	if kind == "Dash" or kind == "PerfectDodge" then
		CameraLockOn.PulseFOV(CFG.CAMERA.FOV_DASH)
	elseif kind == "SuperJump" or kind == "CELanding" then
		CameraLockOn.PulseFOV(CFG.CAMERA.FOV_CURSED_SPRINT)
	end
	if CFG.DEBUG then
		Console.Log("[movement] retour : " .. tostring(kind))
	end
	Events.Call("nanosdev:move:Feedback", kind, ...)
end)

-- Transmet Endurance et canalisation au HUD quand elles changent
function Feedback.Update(player)
	local stamina = player:GetValue("Stamina")
	if stamina ~= nil and stamina ~= Feedback.last_stamina then
		Feedback.last_stamina = stamina
		if type(HUD_SetStamina) == "function" then
			HUD_SetStamina(stamina, CFG.STAMINA.MAX)
		end
	end

	local channeling = player:GetValue("CEChanneling") == true
	if channeling ~= Feedback.last_channeling then
		Feedback.last_channeling = channeling
		if type(HUD_SetChanneling) == "function" then
			HUD_SetChanneling(channeling)
		end
	end
end
