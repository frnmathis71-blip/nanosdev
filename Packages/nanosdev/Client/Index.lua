--[[
	nanosdev / Client
	Affichage seulement : le client reçoit des valeurs et les montre, il ne calcule rien d'important.
	Shared/Index.lua (table NANOSDEV) est chargé automatiquement avant ce fichier.
]]

-- Page HTML du HUD (chemin relatif au dossier Client/ de ce package)
HUD = WebUI("nanosdev HUD", "file://ui/index.html", WidgetVisibility.VisibleNotHitTestable)

local hud_ready = false
local last_health, last_max_health = nil, nil

-- ---------- Envoi à la page (noms d'événements documentés dans ui/hud.js) ----------
local function hud_call(event_name, ...)
	if hud_ready then
		HUD:CallEvent(event_name, ...)
	end
end

local function send_player()
	local player = Client.GetLocalPlayer()
	hud_call("HUD:SetPlayer", player and player:GetName() or "Exorciste", NANOSDEV.DEFAULT_GRADE)
end

-- ---------- Vie : lue sur le personnage contrôlé (synchronisée par le serveur) ----------
local function update_health(force)
	local player = Client.GetLocalPlayer()
	local character = player and player:GetControlledCharacter()
	if not character or not character:IsValid() then return end

	local health, max_health = character:GetHealth(), character:GetMaxHealth()
	if force or health ~= last_health or max_health ~= last_max_health then
		last_health, last_max_health = health, max_health
		hud_call("HUD:SetHealth", health, max_health)
	end
end

-- Vérifie la vie 10 fois par seconde : simple et sans dépendre des événements de dégâts
Timer.SetInterval(function()
	update_health(false)
end, 100)

-- ---------- Énergie occulte : envoyée par le serveur ----------
Events.SubscribeRemote("NANOSDEV:Energy", function(value, max)
	hud_call("HUD:SetEnergy", value, max)
end)

-- ---------- Endurance et canalisation : appelées par le module de déplacement ----------
function HUD_SetStamina(current, max)
	hud_call("HUD:SetStamina", current, max)
end

function HUD_SetChanneling(active)
	hud_call("HUD:SetChanneling", active and true or false)
end

-- ---------- Page prête : valeurs de départ ----------
HUD:Subscribe("Ready", function()
	hud_ready = true
	send_player()
	update_health(true)
	Events.CallRemote("NANOSDEV:RequestEnergy")
end)

-- Déplacements du personnage (docs/MOVEMENT_SPEC.md)
Package.Require("movement/Index.lua")
