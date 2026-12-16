--[[
	nanosdev / Shared / movement / Config.lua
	Paramètres d'équilibrage des déplacements (docs/MOVEMENT_SPEC.md, section 4.1).
	Chargé côté serveur ET côté client. Le serveur reste la seule source de vérité :
	le client ne s'en sert que pour ses pré-vérifications et ses effets visuels.

	Échelle UE5 : 1 m = 100 uu (cm). Les multiplicateurs de vitesse partent d'une
	vitesse de course native nanos world d'environ 600 cm/s.
]]

MOVE_CFG = {
	-- Mettre à true pour afficher dans la console chaque action validée / refusée
	DEBUG = false,

	BASE_SPEED = 600, -- cm/s, vitesse native de référence

	-- Allures (multiplicateurs passés à Character:SetSpeedMultiplier)
	SPEED = {
		WALK = 0.38,          -- ~220 cm/s, marche lente (Alt)
		JOG = 0.75,           -- ~450 cm/s, allure par défaut
		SPRINT = 1.08,        -- ~650 cm/s, Shift maintenu
		CURSED_SPRINT = 1.45, -- ~880 cm/s, sprint + canalisation CE
		CROUCH = 1.0,         -- l'accroupi natif est déjà lent (~230 cm/s) : on ne le modifie pas
		SHALLOW_WATER = 0.70, -- eau entre 50 et 120 cm
		SWIM = 1.0,           -- nage native (~260 cm/s)
		SWIM_FAST = 1.3,      -- nage rapide (Shift), coûte de l'Endurance
		DOWN_LERP = 2.5,      -- baisse de multiplicateur par seconde (ex. fin de Sprint CE sans à-coup)
	},

	-- Endurance physique (Stamina)
	STAMINA = {
		MAX = 100,
		REGEN_PER_SEC = 22,
		REGEN_DELAY = 1.0,      -- secondes sans dépense avant régénération
		EXHAUST_TIME = 1.5,     -- secondes d'épuisement à 0
		EXHAUST_RECOVER = 20,   -- sprint et dash rebloqués tant qu'on n'a pas atteint cette valeur
		SPRINT_PER_SEC = 10,
		FAST_SWIM_PER_SEC = 5,
	},

	-- Énergie Occulte (CE). Si Server/energy.lua (Energy_Get / Energy_Spend / Energy_Set)
	-- est chargé, c'est lui qui garde la jauge ; sinon le module mouvement s'en charge.
	CE = {
		MAX = 100,
		REGEN_PER_SEC = 3,           -- utilisé seulement sans energy.lua
		CONCENTRATION_PER_SEC = 18,  -- posture de concentration (X)
		CONCENTRATION_MAX_SPEED = 250, -- cm/s : immobile ou marche lente
		CURSED_SPRINT_PER_SEC = 8,
		WATER_WALK_PER_SEC = 10,
		WATER_WALK_MIN = 5,
	},

	-- Saut
	JUMP = {
		Z_VELOCITY = 560,         -- ~1.6 m
		COOLDOWN = 0.2,
		COYOTE_TIME = 0.12,
		INPUT_BUFFER = 0.15,
		DOUBLE_Z_VELOCITY = 520,
		DOUBLE_STAMINA = 15,
		SUPER_MIN_HOLD = 0.35,
		SUPER_MAX_HOLD = 0.8,
		SUPER_Z_MIN = 900,        -- ~4.5 m
		SUPER_Z_MAX = 1150,       -- ~6.5 m
		SUPER_STAMINA = 15,
		SUPER_CE = 15,
		SUPER_COOLDOWN = 1.5,
	},

	-- Dash et Air Dash
	DASH = {
		TAP_MAX = 0.2,            -- Shift relâché avant 0.2 s = dash, au-delà = sprint
		GROUND_IMPULSE = 1350,
		GROUND_DURATION = 0.22,
		GROUND_STAMINA = 20,
		GROUND_COOLDOWN = 0.6,
		IFRAMES = 0.15,
		AIR_IMPULSE = 1150,
		AIR_DURATION = 0.20,
		AIR_STAMINA = 25,
		AIR_GRAVITY_FREEZE = 0.18,
		PERFECT_DODGE_STAMINA = 15,
		PERFECT_DODGE_CE = 15,
		HARDLAND_CANCEL_WINDOW = 0.15,
	},

	-- Franchissement (Vault)
	VAULT = {
		DURATION = 0.45,
		STAMINA = 12,
		COOLDOWN = 0.4,
		MAX_DISTANCE = 90,        -- obstacle à moins de 90 cm devant
		MIN_HEIGHT = 60,
		MAX_HEIGHT = 160,
		CLEARANCE = 30,           -- marge au-dessus de l'obstacle
		FORWARD_SPEED = 520,
	},

	-- Chutes et atterrissages
	FALL = {
		HARD_LAND_HEIGHT = 450,   -- cm
		DAMAGE_HEIGHT = 700,      -- cm
		DAMAGE_PER_METER = 6,     -- PV par mètre au-delà de 7 m
		DAMAGE_MAX = 100,         -- plafond (100 = potentiellement létal)
		HARD_LAND_LOCK = 0.45,
		CE_LANDING_COST = 15,
		CE_LANDING_FULL_UNTIL = 2000, -- au-delà de 20 m l'amorti CE ne retire que 75 %
		CE_LANDING_REDUCTION_HIGH = 0.75,
	},

	-- Eau. Les zones seront renseignées quand la rivière et le canal seront placés
	-- dans la map (MAP_SPEC). Chaque zone : boîte min/max en cm + hauteur de surface.
	WATER = {
		DEEP = 120,   -- au-delà : nage
		SHALLOW = 50, -- entre SHALLOW et DEEP : ralentissement
		ZONES = {
			-- { name = "Rivière principale", min = Vector(-5000, -800, -500), max = Vector(5000, 800, 200), surface_z = 0 },
			-- { name = "Canal",              min = Vector(...), max = Vector(...), surface_z = 0 },
		},
	},

	-- Caméra
	CAMERA = {
		FOV_NORMAL = 1.0,
		FOV_SPRINT = 1.05,
		FOV_CURSED_SPRINT = 1.12,
		FOV_DASH = 1.15,
		FOV_LERP_SPEED = 6,       -- plus haut = retour plus rapide
		LOCK_RANGE = 2800,        -- 28 m pour acquérir une cible
		LOCK_BREAK_RANGE = 3500,  -- 35 m pour décrocher
		LOCK_HIDDEN_TIME = 2.5,
	},

	-- Animations (SKEL_Mannequin). Laisser nil tant que l'Asset Pack n'est pas importé :
	-- le code ne joue une animation que si son chemin est renseigné.
	ANIM = {
		DASH_F = nil, DASH_B = nil, DASH_L = nil, DASH_R = nil,
		AIR_DASH_F = nil, AIR_DASH_B = nil, AIR_DASH_L = nil, AIR_DASH_R = nil,
		DOUBLE_JUMP = nil,
		SUPER_JUMP_CHARGE = nil,
		SUPER_JUMP_LAUNCH = nil,
		HARD_LAND = nil,
		HARD_LAND_CE = nil,
		VAULT_LOW = nil,
		VAULT_MEDIUM = nil,
		CE_CHARGE_LOOP = nil,
		BS_COMBAT_STANDING = nil,
		BS_EXPLORE_STANDING = nil,
	},

	-- Touches par défaut (noms de touches Unreal). Remappables dans les réglages du jeu.
	KEYS = {
		SPRINT_DASH = "LeftShift",
		DASH = "LeftControl",
		DASH_ALT = "ThumbMouseButton",
		WALK = "LeftAlt",
		JUMP = "SpaceBar",
		CE_CHANNEL = "R",
		CE_CONCENTRATE = "X",
		LOCK_ON = "Tab",
		LOCK_ON_ALT = "MiddleMouseButton",
		-- Touches de direction lues pour orienter le dash (AZERTY et QWERTY acceptés)
		FORWARD = { "Z", "W" },
		BACKWARD = { "S" },
		LEFT = { "Q", "A" },
		RIGHT = { "D" },
	},
}
