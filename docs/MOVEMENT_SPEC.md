# Cahier des Charges — Déplacements & Animations du Joueur (UE5 + nanos world)

**Projet** : `nanosdev` — Jeu d'action-RPG 3D multijoueur dans l'univers de *Jujutsu Kaisen*  
**Moteur / Plateforme** : Unreal Engine 5 + **nanos world** (scripting Lua Client/Serveur, squelette `SKEL_Mannequin`)  
**Périphériques cibles** : Clavier / Souris (`ZQSD` AZERTY par défaut, remappable `WASD` QWERTY)  
**Version** : 1.0

---

## 1. Objectifs & Piliers de Game Feel

Le système de déplacement doit offrir des sensations **fluides, nerveuses et athlétiques** fidèles à *Jujutsu Kaisen*, tout en restant **proprement synchronisé en multijoueur** sous nanos world et directement exploitable sur nos deux environnements connectés ([`map/MAP_SPEC.md`](../map/MAP_SPEC.md) et [`map/school/SCHOOL_AND_PATH_SPEC.md`](../map/school/SCHOOL_AND_PATH_SPEC.md)) :

1. **Réactivité immédiate** : accélération franche, arrêts nets, esquives directionnelles rapides, aucune lourdeur excessive.
2. **Lisibilité tactique (double ressource)** : séparation stricte entre l'**Endurance physique (Stamina)** et l'**Énergie Occulte (CE)** afin de ne jamais empêcher un joueur à court de CE de courir ou d'esquiver normalement, tout en récompensant la gestion de la CE pour des déplacements surnaturels.
3. **Verticalité & exploitation du décor** : franchir les murets du village et de l'école (*Vault*), bondir sur les toits ou les falaises (Double saut / Saut chargé), et traverser la rivière principale ou le canal en courant sur l'eau.
4. **Cohérence visuelle** : chaque état de déplacement possède son animation retargetée `SKEL_Mannequin`, son feedback audio (`Footstep_Sound`, *whoosh*, éclaboussures) et ses effets visuels (poussière, aura d'Énergie Occulte, ondes sur l'eau).

---

## 2. Caméra & Orientation du Personnage

### 2.1 Mode Exploration (par défaut)
- **Caméra** : 3e personne libre (`Character:SetCameraMode(CameraMode.TPSOnly)`), rotation souris 360° autour du personnage.
- **Orientation** : le personnage s'oriente naturellement dans la direction du vecteur de déplacement.
- **Effets de vitesse (FOV dynamique)** :
  - Normal : `SetFOVMultiplier(1.0)`
  - Sprint normal : `SetFOVMultiplier(1.05)`
  - Sprint renforcé (Énergie Occulte) : `SetFOVMultiplier(1.12)`
  - Dash / Air Dash : pic bref à `1.15` puis retour lissé.

### 2.2 Mode Combat / Lock-On
- **Activation** : appui sur la touche Lock-On (`Clic Molette` ou `Tab`).
- **Critères d'acquisition** : cible ennemie valide la plus proche du centre de l'écran dans un rayon max de **`28 m`** (`2800 cm`) avec ligne de vue dégagée.
- **Comportement** :
  - La caméra suit en douceur la cible verrouillée tout en gardant le joueur lisible dans le tiers inférieur.
  - Le personnage reste orienté face à la cible et bascule sur le **Blend Space 2D Combat (strafe 8 directions)** via `SetAnimationIdleWalkRunStanding(BS_Combat_Standing, false)`.
  - Changement de cible rapide : mouvement latéral brusque de la souris ou molette haut/bas.
- **Décrochage automatique** : si la cible meurt, dépasse `35 m`, ou reste masquée derrière un obstacle pendant plus de `2.5 s`.

---

## 3. Système de Double Ressource

Les déplacements s'appuient sur **deux jauges indépendantes**, gérées avec **autorité serveur** :

| Propriété | Endurance (**Stamina**) | Énergie Occulte (**CE**) |
|---|---|---|
| **Plage de base** | `0` → `100` | `0` → `100` (extensible via progression) |
| **Rôle** | Actions physiques athlétiques | Déplacements surnaturels + techniques JJK |
| **Régénération passive** | `+22 / s` après **`1.0 s`** sans dépense | `+3 / s` en continu (hors canalisation active) |
| **Recharge active** | Repos / marche | Posture de concentration CE (`+18 / s`, immobile ou marche lente) |
| **État vide (`0`)** | **Épuisement** (`1.5 s`) : sprint et dash bloqués jusqu'à `20` de Stamina | Les bonus CE (sprint renforcé, super saut, course sur l'eau) se coupent immédiatement ; les déplacements physiques restent disponibles |

---

## 4. Spécification Détaillée des Mouvements

> **Note d'échelle UE5** : `1 m = 100 uu (cm)`. Les valeurs ci-dessous constituent les **paramètres de base** (centralisés dans un fichier de configuration `Shared/Config.lua` pour faciliter l'équilibrage en jeu).

### 4.1 Tableau récapitulatif des vitesses, coûts et cooldowns

| Action | Vitesse / Impulsion cible | Coût Stamina | Coût CE | Cooldown | Conditions / Notes |
|---|---|---|---|---|---|
| **Marche lente** | `~220 cm/s` (`0.38×`) | `0` | `0` | — | Toggle (exploration calme dans l'école / village) |
| **Course (Jog)** | `~450 cm/s` (`0.75×`) | `0` | `0` | — | Vitesse par défaut en déplacement normal |
| **Sprint normal** | `~650 cm/s` (`1.08×`) | `10 / s` | `0` | — | Coupe si Stamina = `0` |
| **Sprint renforcé (CE)** | `~880 cm/s` (`1.45×`) | `10 / s` | `8 / s` | — | Nécessite canalisation CE active + aura VFX |
| **Accroupi (Crouch)** | `~230 cm/s` | `0` | `0` | — | Hauteur capsule réduite, discret |
| **Saut simple** | `JumpZ = 560 cm/s` (`~1.6 m` haut) | `0` | `0` | `0.2 s` | Natif au sol |
| **Double saut** | Impulsion verticale `520 cm/s` | `15` | `0` | Reset au sol | `1` max par saut |
| **Saut chargé (Super Saut)** | `JumpZ = 900`–`1150 cm/s` (`~4.5`–`6.5 m`) | `15` | `15` | `1.5 s` | Maintien saut (`0.35 s`–`0.8 s`) avec CE active |
| **Dash au sol (4 dir.)** | Impulsion `1350 cm/s` sur `0.22 s` (`~4.5 m`) | `20` | `0` | `0.6 s` | `i-frames` `0.15 s`, direction ZQSD |
| **Air Dash (4 dir.)** | Impulsion `1150 cm/s` sur `0.20 s` (`~3.8 m`) | `25` | `0` | Reset au sol | `1` max par saut, fige brièvement la gravité (`0.18 s`) |
| **Vault (Franchissement)** | Traversée fluide `0.45 s` | `12` | `0` | `0.4 s` | Obstacle détecté entre `60 cm` et `160 cm` de haut |
| **Nage / Eau profonde** | `~260 cm/s` | `0` (`5 / s` nage rapide) | `0` | — | Comportement aquatique standard |
| **Course sur l'eau (CE)** | Identique à Marche / Jog / Sprint | Selon allure | `10 / s` | — | Surface maintenue tant que CE > `0` et canalisation active |

### 4.2 Détails fonctionnels par mécanique

#### A. Locomotion au sol & Sprint renforcé
- Le passage en **Sprint normal** utilise `SetGaitMode` / `SetSpeedMultiplier` côté serveur.
- Lorsque le joueur active son mode **Canalisation Énergie Occulte** (toggle dédié) **et** sprinte, il passe automatiquement en **Sprint renforcé CE** :
  - Augmentation de la vitesse (`~880 cm/s`), FOV dynamique, traînée d'énergie bleue/sombre aux pieds et léger flou de vitesse.
  - Si la jauge CE atteint `0`, le personnage redescend de façon fluide en **Sprint normal** sans coupure brutale du mouvement.

#### B. Sauts, Atterrissages & Verticalité
- **Saut simple** : déclenché au relâchement rapide (ou appui immédiat hors mode charge) pour garantir zéro latence en plateforme.
- **Double saut** : réappui sur `Espace` en l'air → annule la vitesse verticale négative (`Z`) et applique une impulsion ascendante + effet circulaire d'air sous les pieds.
- **Saut chargé (Super Saut CE)** : en maintenant `C` (ou `Ctrl` + `Espace` / charge CE) au sol pendant `0.35 s` à `0.8 s` (posture fléchie avec aura concentrée aux jambes), le joueur déclenche un bond surhumain proportionnel au temps de charge — calibré pour atteindre :
  - les toits des maisons du village (`~4.5 m`) ;
  - le promontoire du sanctuaire ou les terrasses de l'école (`~3.5` à `7 m`).
- **Atterrissages** :
  - Chute `< 4.5 m` : **Soft Land** (n'interrompt pas la course).
  - Chute `≥ 4.5 m` (ex. saut depuis la falaise de l'école vers le chemin ou d'un toit) : **Hard Land** (`Movement_Disable` pendant `~0.45 s`, caméra *shake* léger, poussière au sol). **Cancel possible** : un appui sur `Dash` dans les `0.15 s` avant l'impact transforme la réception lourde en roulade/dash fluide (coût Stamina standard).

#### C. Dash 4 directions & Air Dash
- **Calcul de direction** :
  - En **Exploration** : direction des touches ZQSD par rapport à la caméra (ou vers l'avant si aucune direction pressée).
  - En **Lock-On** : 4 directions franches relatives à la cible (`Avant`, `Arrière`, `Gauche`, `Droite`), permettant d'esquiver latéralement ou de reculer sans perdre la cible des yeux.
- **Air Dash** : limite stricte à **1 Air Dash par phase aérienne** (combinable avec le Double Saut : ex. *Saut → Double Saut → Air Dash* pour franchir la rivière principale de `10 m` ou sauter d'un toit à l'autre).
- **Physique réseau** : impulsion appliquée via `AddImpulse` (ou déplacement contrôlé côté serveur + animation *In-Place*) pour éviter tout désynchronisation de Root Motion en multijoueur.

#### D. Franchissement d'obstacles (*Vault / Mantle*)
- **Détection** : lorsque le joueur appuie sur `Espace` en avançant face à un obstacle (ou touche dédiée), 3 raycasts frontaux vérifient :
  1. Présence d'un obstacle à `< 90 cm` devant le joueur.
  2. Hauteur de l'obstacle comprise entre **`60 cm` et `160 cm`** (couvre exactement les clôtures en bois, les murets de pierre du village, les rambardes du pont et les murets du terrain d'entraînement).
  3. Espace libre au-dessus et derrière pour la capsule du personnage.
- **Résolution** : déclenche le montage `AM_Vault`, désactive brièvement les collisions parasites ou applique une trajectoire parabolique propre par-dessus le muret, sans casser le rythme du sprint.

#### E. Interaction avec l'Eau (Rivière, Canal, Cascade)
1. **Mode normal (CE inactive)** :
   - Profondeur `< 50 cm` (bord de berge, canal peu profond) : marche normale + sons `Footstep_Sound` eau + petites éclaboussures.
   - Profondeur `50 cm` à `120 cm` : ralentissement progressif (`0.70×` vitesse).
   - Profondeur `> 120 cm` (milieu de la rivière principale) : bascule automatique en **nage** (état natif nanos world).
2. **Course sur l'eau (Canalisation CE active)** :
   - Lorsque le joueur entre en contact avec une surface d'eau tout en ayant la **Canalisation CE active** et **CE > `5`**, le personnage reste maintenu sur le plan d'eau (`Z = Z_surface_eau`).
   - Il peut **marcher, courir, sprinter, sauter et dasher** directement sur la rivière et le canal.
   - **Coût continu** : `10 CE / s` tant qu'il repose sur l'eau (maintien possible à l'arrêt quelques secondes mais toujours consommateur de CE).
   - **Feedback** : anneaux lumineux d'Énergie Occulte + gerbes d'eau stylisées à chaque pas.
   - **Chute dans l'eau** : dès que la CE atteint `0` ou que le joueur coupe sa canalisation (ou subit un *Knockback/Stagger*), le support est désactivé et le personnage plonge naturellement dans la rivière.

---

## 5. Machine à États (State Machine) & Priorités

```mermaid
stateDiagram-v2
    [*] --> Grounded
    Grounded --> Crouching : Toggle Crouch
    Crouching --> Grounded : Toggle Crouch / Jump / Dash
    Grounded --> Sprinting : Hold Shift (Stamina > 0)
    Sprinting --> CursedSprinting : CE Active (CE > 0)
    CursedSprinting --> Sprinting : CE = 0 ou CE Off
    Sprinting --> Grounded : Relâcher Shift / Stamina = 0

    Grounded --> Airborne : Jump / Chute
    Sprinting --> Airborne : Jump / Chute
    CursedSprinting --> Airborne : Jump / Super Jump

    Grounded --> Vaulting : Jump + Obstacle valide
    Sprinting --> Vaulting : Jump + Obstacle valide
    Vaulting --> Grounded : Fin Vault

    Grounded --> Dashing : Dash (Stamina >= 20)
    Sprinting --> Dashing : Dash
    CursedSprinting --> Dashing : Dash
    Airborne --> Dashing : Air Dash (1/saut, Stamina >= 25)
    Dashing --> Grounded : Fin Dash (au sol)
    Dashing --> Airborne : Fin Air Dash (en l'air)

    Airborne --> HardLanding : Impact chute >= 4.5m
    HardLanding --> Grounded : Fin anim (0.45s)
    HardLanding --> Dashing : Cancel Dash (fenêtre 0.15s)

    Grounded --> WaterWalking : Surface eau + CE Active
    WaterWalking --> Swimming : CE = 0 / CE Off / Stagger
    Swimming --> WaterWalking : CE Active + Saut sortie
    Swimming --> Grounded : Sortie berge / escalier quai
```

### Matrice d'interruption (*Cancel Rules*)
- **Priorité maximale (non annulable)** : `Staggered / Knockdown` (dégâts lourds, ragdoll).
- **Haute priorité** : `Dashing` peut annuler `Sprinting`, `Crouching`, la fin de `HardLanding` et la charge d'un `Super Jump`.
- **Blocage temporaire** : pendant `Vaulting` (`0.45 s`) et `Dashing` (`0.22 s`), aucun autre mouvement directionnel ne peut être lancé avant la fin de la fenêtre active.

---

## 6. Mapping des Contrôles (Clavier / Souris)

Toutes les entrées sont enregistrées via le système d'input nanos world (`Input.Register` / `Input.Bind`) et **remappables** :

| Action | Touche AZERTY (défaut) | Équivalent QWERTY | Type |
|---|---|---|---|
| Avancer / Reculer / Gauche / Droite | `Z` / `S` / `Q` / `D` | `W` / `S` / `A` / `D` | Maintien |
| Caméra | Souris | Souris | Continu |
| Sprint | `Shift Gauche` | `Shift Gauche` | Maintien |
| Marche lente (RP / intérieur) | `Alt Gauche` | `Alt Gauche` | Toggle / Maintien |
| Accroupi (Crouch) | `C` | `C` | Toggle |
| Saut / Double saut / Vault | `Espace` | `Espace` | Appui |
| Dash / Air Dash | `Ctrl Gauche` ou `V` (ou `Clic Droit` hors garde) | `Ctrl Gauche` / `V` | Appui |
| Activer / Couper Canalisation CE (Sprint CE + Eau) | `R` (ou `Caps Lock`) | `R` | Toggle |
| Charger Super Saut (avec CE active) | `Espace` maintenu (`> 0.35 s`) en étant accroupi ou `F` + `Espace` | Idem | Maintien |
| Concentration CE (recharger la jauge) | `X` | `X` | Maintien |
| Lock-On (Mode Combat) | `Clic Molette` ou `Tab` | `Clic Molette` / `Tab` | Toggle |
| Changer de cible Lock-On | `Molette Haut / Bas` | `Molette Haut / Bas` | Appui |

---

## 7. Référentiel des Animations associées (UE5 `SKEL_Mannequin`)

Toutes les animations sont importées via le **nanos world UE5 ADK**, retargetées sur **`SKEL_Mannequin`** (`PHYS_Mannequin`) et exportées dans l'Asset Pack du projet.

| Catégorie | Asset UE5 recommandé | Type UE5 / Slot nanos world | Notifies nanos world | Phase |
|---|---|---|---|---|
| Locomotion Exploration | `BS_JJK_Explore_Standing` | `BlendSpace2D` (`SpeedX`/`SpeedY`) | `Footstep_Sound` | **MVP** |
| Locomotion Combat (Lock-On) | `BS_JJK_Combat_Standing` | `BlendSpace2D` (`SpeedX`/`SpeedY`) | `Footstep_Sound` | **MVP** |
| Locomotion Accroupi | `BS_JJK_Crouching` | `BlendSpace2D` (`SpeedX`/`SpeedY`) | `Footstep_Sound` | **MVP** |
| Transitions Debout ↔ Accroupi | `AS_StandToCrouch`, `AS_CrouchToStand` | `AnimSequence` (natif transition) | — | **V1** |
| Saut / Chute / Atterrissage doux | `AM_JumpStart`, `AS_FallLoop`, `AM_SoftLand` | Natif / `FullBody` | `Footstep_Sound` | **MVP** |
| Double Saut & Super Saut CE | `AM_DoubleJump`, `AM_SuperJump_Charge`, `AM_SuperJump_Launch` | `AnimMontage` (`FullBody`) | — | **V1** |
| Atterrissage lourd | `AM_HardLand` | `AnimMontage` (`FullBody`) | `Footstep_Sound`, `Movement_Disable`, `Movement_Enable` | **V1** |
| Dash sol (4 dir.) | `AM_Dash_F`, `AM_Dash_B`, `AM_Dash_L`, `AM_Dash_R` | `AnimMontage` (`FullBody`, In-Place) | — | **MVP** |
| Air Dash (4 dir.) | `AM_AirDash_F`, `AM_AirDash_B`, `AM_AirDash_L`, `AM_AirDash_R` | `AnimMontage` (`FullBody`, In-Place) | — | **V1** |
| Franchissement (*Vault*) | `AM_Vault_Low`, `AM_Vault_Medium` | `AnimMontage` (`FullBody`) | `Movement_Disable`, `Movement_Enable` | **V1** |
| Concentration CE | `AM_CE_Charge_Loop` | `AnimMontage` (`FullBody` ou `UpperBody`) | — | **MVP** |
| Nage & Course sur l'eau | Natif nage + `BS_JJK_Explore_Standing` (Sprint CE sur eau) | Natif + VFX eau | `Footstep_Sound` | **V1** |
| Arrêt brusque (*Run Stop*) | `AM_RunStop` | `AnimMontage` (`FullBody`) | `Footstep_Sound` | **Polish** |

---

## 8. Architecture Technique nanos world (Client / Serveur)

### 8.1 Séparation des responsabilités réseau
- **Côté Client (`Client/`)** :
  - Capture des entrées clavier/souris et calcul du vecteur directionnel caméra.
  - Gestion de la caméra TPS, du **Lock-On** (interpolation douce, indicateur HUD sur cible) et du **FOV dynamique**.
  - Pré-vérification locale (raycasts `Trace.LineSingle` pour le **Vault** et détection de surface d'eau) avant envoi d'événement réseau (`Events.CallRemote`) pour éviter de spammer le serveur.
  - Affichage HUD (barres **Stamina** + **CE** + icône canalisation) et effets locaux (VFX, caméra *shake*, sons).
- **Côté Serveur (`Server/`)** :
  - **Source de vérité** pour `Stamina`, `CursedEnergy`, cooldowns et état courant du `Character` (répliqués via `character:SetValue("MovementState", ..., true)`).
  - Application des vitesses (`SetSpeedMultiplier`, `SetGaitMode`, `SetStanceMode`, `SetJumpZVelocity`), impulsions (`AddImpulse`), et déclenchement synchronisé des animations (`PlayAnimation`, `SetAnimationIdleWalkRunStanding`).
  - Anti-abus : validation serveur de la consommation de ressources et des délais entre chaque dash / saut / vault.
- **Course sur l'eau sous nanos world (implémentation recommandée)** :
  - Définir les zones d'eau (rivière principale + canal) par leurs hauteurs de surface `Z_water` (ou tag/volume UE5).
  - Quand `WaterWalking == true`, maintenir un proxy de collision invisible léger (ou contrainte verticale serveur/client synchronisée sur le plan `Z_water`) qui suit les coordonnées `(X, Y)` du personnage uniquement tant que `CE > 0` et que le personnage se trouve au-dessus de la surface d'eau, puis le désactiver instantanément à la coupure de CE.

### 8.2 Arborescence cible du futur package Lua
```text
packages/
└── jjk-movement/
    ├── Package.toml
    ├── Shared/
    │   ├── Config.lua          # Vitesses, coûts Stamina/CE, cooldowns, chemins d'animations
    │   └── States.lua          # Enum des états et table de transitions autorisées
    ├── Server/
    │   ├── Index.lua           # Point d'entrée serveur
    │   ├── Resources.lua       # Boucle tick Stamina + Énergie Occulte + régénération
    │   └── MovementManager.lua # Validation & exécution Sprint CE, Dash, Jump, Vault, Eau
    └── Client/
        ├── Index.lua           # Point d'entrée client & bindings ZQSD/WASD
        ├── CameraLockOn.lua    # Gestion caméra TPS, FOV dynamique et verrouillage cible
        ├── Detectors.lua       # Raycasts Vault & détection surface d'eau
        └── Feedback.lua        # VFX aura CE, éclaboussures eau, HUD Stamina/CE
```

---

## 9. Plan de Validation (Critères d'Acceptation sur nos Maps)

Le système sera considéré **validé** lorsque tous les scénarios suivants fonctionneront sans bug ni désynchronisation à 2+ joueurs :

1. **Traversée du village** : courir depuis le portique sud, franchir en *Vault* une clôture du quartier résidentiel ouest, sauter par-dessus le canal et déclencher un *Sprint renforcé CE* sur le Pont Rouge Central.
2. **Course sur l'eau** : activer la canalisation CE, descendre l'escalier en pierre du quai sud-est, courir le long de la rivière principale, puis vider volontairement la jauge CE → le joueur retombe immédiatement en nage normale sans traverser le sol.
3. **Ascension vers l'école** : emprunter le chemin de montagne, sauter de la falaise vers le sentier en déclenchant un *Hard Land*, puis retenter en l'annulant proprement par un *Dash* juste avant l'impact.
4. **Verticalité sur les toits & terrasses** : depuis la place commerçante, monter sur le toit de l'auberge ou sur la terrasse du sanctuaire avec un *Saut chargé CE* ou *Double Saut + Air Dash*.
5. **Duel d'entraînement (Lock-On)** : dans l'arène du terrain d'entraînement de l'école (`05_school_training_ground.jpg`), verrouiller un autre joueur, strafer en 8 directions autour de lui et enchaîner des *Dash 4 directions* sans perte de cible ni glissade d'animation.
6. **Exploration calme en intérieur** : marcher lentement (`Alt`) dans le couloir, la salle de classe et le bureau du directeur sans collision bloquante aux portes coulissantes.
