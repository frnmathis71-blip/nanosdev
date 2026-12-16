# Déplacements du personnage

Implémentation de [`docs/MOVEMENT_SPEC.md`](../../docs/MOVEMENT_SPEC.md) (v1.1) dans le package `nanosdev`.
Le module est rangé dans des dossiers `movement/` séparés et branché par une seule ligne
`Package.Require("movement/Index.lua")` à la fin de `Shared/Index.lua`, `Server/Index.lua` et `Client/Index.lua`.

```
Shared/movement/
├── Index.lua            charge Config + States, petits calculs partagés
├── Config.lua           tous les chiffres du cahier des charges (vitesses, coûts, délais, chutes, eau, touches)
└── States.lua           états de déplacement et actions autorisées par état
Server/movement/
├── Index.lua
├── Resources.lua        Endurance (Stamina) + Énergie Occulte (CE), régénération, épuisement
└── MovementManager.lua  validation et exécution : allures, sauts, dash, Esquive Parfaite, vault, chutes, eau, lock-on
Client/movement/
├── Index.lua            touches, direction des dash, saut / coyote / buffer, super saut
├── InputBuffer.lua      Coyote Time 0.12 s et Input Buffering 0.15 s
├── CameraLockOn.lua     FOV dynamique, verrouillage de cible
├── Detectors.lua        raycasts du Vault, support local de la course sur l'eau
└── Feedback.lua         retours locaux et relais vers le HUD
```

## Touches par défaut

| Action | Touche |
|---|---|
| Sprint | `Shift gauche` maintenu plus de 0.2 s |
| Dash / Air Dash | `Shift gauche` appui court, `Ctrl gauche` ou bouton latéral de la souris |
| Marche lente | `Alt gauche` (bascule) |
| Accroupi | `C` (natif) |
| Saut / Double saut / Vault | `Espace` |
| Super Saut | accroupi + canalisation active, maintenir `Espace` 0.35 à 0.8 s |
| Canalisation d'Énergie Occulte | `R` |
| Concentration (recharge CE) | `X` maintenu |
| Lock-On | `Tab` ou clic molette ; molette ou mouvement brusque de la souris pour changer de cible |

Les touches de direction lues pour orienter le dash sont `Z Q S D` et `W A S D` (configurable dans `Config.lua`).

## Ce qui est fait

- Allures : marche lente, jog par défaut, sprint (10 Stamina/s), sprint renforcé CE (+8 CE/s, retour progressif au sprint quand la CE est vide), accroupi, ralentissement en eau peu profonde, nage et nage rapide.
- Double ressource avec autorité serveur : Stamina 0-100 (+22/s après 1 s, épuisement 1.5 s puis blocage jusqu'à 20), CE via `Energy_Get / Energy_Spend / Energy_Set` de `Server/energy.lua` quand il est chargé (sinon jauge de repli à +3/s), posture de concentration +18/s.
- Sauts : saut simple natif (instantané, sans aller-retour réseau), Coyote Time, Input Buffering, double saut (15 Stamina), Super Saut chargé (900 à 1150 cm/s, 15 Stamina + 15 CE, 1.5 s de recharge).
- Dash 4 directions relatif à la caméra, ou à la cible en Lock-On (20 Stamina, 0.6 s, i-frames 0.15 s) ; Air Dash (25 Stamina, 1 par saut, gravité figée 0.18 s) ; Esquive Parfaite (dégâts annulés, +15 Stamina, +15 CE).
- Vault : 3 raycasts côté client (obstacle à moins de 90 cm, hauteur 60-160 cm, espace libre derrière), trajectoire parabolique côté serveur (12 Stamina, 0.4 s).
- Chutes : Soft Land sous 4.5 m, Hard Land entre 4.5 et 7 m (blocage 0.45 s, annulable par un dash dans la fenêtre de 0.15 s), 6 PV par mètre au-delà de 7 m, aucun dégât dans l'eau profonde, hauteur remise à zéro par le double saut et l'Air Dash, atterrissage renforcé CE (15 CE, 100 % des dégâts annulés, 75 % au-delà de 20 m). Les dégâts de chute natifs sont coupés.
- Course sur l'eau : dalle de collision invisible posée côté client sous le joueur local, autorisée et facturée 10 CE/s par le serveur, coupée quand la CE est vide, la canalisation coupée ou un coup reçu.
- Caméra : TPS seule, FOV dynamique (1.05 sprint, 1.12 sprint CE, pic 1.15 au dash), Lock-On 28 m avec ligne de vue, décrochage à 35 m, à la mort ou après 2.5 s masqué.

## Ce qui attend d'autres éléments

- **Animations** (`Config.lua` → `ANIM`) : tous les chemins sont à `nil` tant que l'Asset Pack `SKEL_Mannequin` n'est pas importé. Le code joue chaque montage dès que son chemin est renseigné, y compris les Blend Spaces Exploration / Combat pour le strafe en Lock-On.
- **Zones d'eau** (`Config.lua` → `WATER.ZONES`) : à remplir avec les boîtes de la rivière et du canal (et leur hauteur de surface) une fois placées dans la map. Sans zone, la course sur l'eau et le ralentissement en eau peu profonde restent inactifs ; la nage native et l'annulation des dégâts de chute dans l'eau fonctionnent.
- **VFX et sons** (aura CE, flash d'Esquive Parfaite, éclaboussures) : chaque retour est relayé en événement local `nanosdev:move:Feedback` (`Dash`, `DoubleJump`, `SuperJump`, `PerfectDodge`, `HardLand`, `CELanding`) pour y brancher les effets.

## Valeurs répliquées (pour le HUD)

| Où | Clé | Contenu |
|---|---|---|
| `player:GetValue` | `Stamina` | Endurance 0-100 (arrondie) |
| `player:GetValue` | `StaminaExhausted` | `true` pendant l'épuisement |
| `player:GetValue` | `CEChanneling` | canalisation active |
| `player:GetValue` | `CursedEnergy` | CE, seulement avec la jauge de repli |
| `player:GetValue` | `LockTarget` | personnage verrouillé ou `nil` |
| `character:GetValue` | `MovementState` | état courant (`States.lua`) |
| `character:GetValue` | `WaterWalkAllowed`, `AirDashUsed` | indicateurs internes |

Si le HUD définit `HUD_SetStamina(actuel, max)` et `HUD_SetChanneling(actif)`, ils sont appelés automatiquement.

## Réglages

Tous les chiffres sont dans `Shared/movement/Config.lua`. Mettre `DEBUG = true` pour voir dans la console du serveur chaque action validée.

## Méthodes nanos world à vérifier en jeu

Les appels dont la présence dépend de la version de nanos world (`SetCanJump`, `SetFallDamageTaken`, `GetSwimmingMode`, `SetFOVMultiplier`, `SetCameraRotation`, `PlayAnimation`…) passent par un appel protégé : s'ils manquent, la console affiche une seule fois `méthode indisponible : ...` et le reste continue de tourner.
