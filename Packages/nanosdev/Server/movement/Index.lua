--[[
	nanosdev / Server / movement / Index.lua
	Point d'entrée serveur des déplacements (docs/MOVEMENT_SPEC.md).
	Chargé depuis Server/Index.lua. Le module Shared/movement est déjà chargé à ce stade.
]]

Package.Require("Resources.lua")
Package.Require("MovementManager.lua")

Console.Log("[nanosdev] module déplacements chargé")
