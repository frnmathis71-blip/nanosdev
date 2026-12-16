# Cahier des Charges — Déplacements & Animations du Joueur (UE5 + nanos world)

**Projet** : `nanosdev` — Jeu d'action-RPG 3D multijoueur dans l'univers de *Jujutsu Kaisen*  
**Moteur / Plateforme** : Unreal Engine 5 + **nanos world** (scripting Lua Client/Serveur, squelette `SKEL_Mannequin`)  
**Périphériques cibles** : Clavier / Souris (`ZQSD` AZERTY par défaut, remappable `WASD` QWERTY)  
**Version** : 1.1

---

## 1. Objectifs & Piliers de Game Feel

Le système de déplacement doit offrir des sensations **fluides, nerveuses et athlétiques** fidèles à *Jujutsu Kaisen*, tout en restant **proprement synchronisé en multijoueur** sous nanos world et directement exploitable sur nos deux environnements connectés ([`map/MAP_SPEC.md`](../map/MAP_SPEC.md) et [`map/school/SCHOOL_AND_PATH_SPEC.md`](../map/school/SCHOOL_AND_PATH_SPEC.md)) :

1. **Réactivité immédiate** : accélération franche, arrêts nets, **saut 100 % instantané à l'appui** (aucune attente de relâchement), *Coyote Time* (`0.12 s`), *Input Buffering* (`0.15 s`) et esquives directionnelles rapides.
2. **Lisibilité tactique (double ressource)** : séparation stricte entre l'**Endurance physique (Stamina)** et l'**Énergie Occulte (CE)** afin de ne jamais empêcher un joueur à court de CE de courir ou d'esquiver normalement, tout en récompensant la gestion de la CE (et l'Esquive Parfaite) pour des déplacements surnaturels.
3. **Verticalité & exploitation du décor** : franchir les murets du village et de l'école (*Vault*), bondir sur les toits ou les falaises (Double saut / Saut chargé), amortir les chutes depuis les falaises à l'Énergie Occulte, et traverser la rivière principale ou le canal en courant sur l'eau.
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
| **Recharge active / Bonus** | Repos / marche · **`+15` sur Esquive Parfaite** | Posture de concentration CE (`+18 / s`, immobile ou marche lente) · **`+15` sur Esquive Parfaite** |
| **État vide (`0`)** | **Épuisement** (`1.5 s`) : sprint et dash bloqués jusqu'à `20` de Stamina | Les bonus CE (sprint renforcé, super saut, course sur l'eau) se coupent immédiatement ; les déplacements physiques restent disponibles |

---

## 4. Spécification Détaillée des Mouvements

> **Note d'échelle UE5** : `1 m = 100 uu (cm)`. Les valeurs ci-dessous constituent les **paramètres de base** (centralisés dans un fichier de configuration `Shared/Config.lua` pour faciliter l'équilibrage en jeu).

### 4.1 Tableau récapitulatif des vitesses, coûts et cooldowns

| Action | Vitesse / Impulsion cible | Coût Stamina | Coût CE | Cooldown | Conditions / Notes |
|---|---|---|---|---|---|
| **Marche lente** | `~220 cm/s` (`0.38×`) | `0` | `0` | — | Toggle (exploration calme dans l'école / village) |
| **Course (Jog)** | `~450 cm/s` (`0.75×`) | `0` | `0` | — | Vitesse par défaut en déplacement normal |
| **Sprint normal** | `~650 cm/s` (`1.08×`) | `10 / s` | `0` | — | Maintien `Shift` (> `0.2 s`), coupe si Stamina = `0` |
| **Sprint renforcé (CE)** | `~880 cm/s` (`1.45×`) | `10 / s` | `8 / s` | — | Nécessite canalisation CE active + aura VFX |
| **Accroupi (Crouch)** | `~230 cm/s` | `0` | `0` | — | Hauteur capsule réduite, permet aussi de charger le Super Saut |
| **Saut simple** | `JumpZ = 560 cm/s` (`~1.6 m` haut) | `0` | `0` | `0.2 s` | **100 % instantané** à l'appui (`Espace`), *Coyote Time* `0.12 s` |
| **Double saut** | Impulsion verticale `520 cm/s` | `15` | `0` | Reset au sol | `1` max par saut |
| **Saut chargé (Super Saut)** | `JumpZ = 900`–`1150 cm/s` (`~4.5`–`6.5 m`) | `15` | `15` | `1.5 s` | Maintien `Espace` (`0.35 s`–`0.8 s`) **depuis Accroupi (`C`)** avec CE active |
| **Dash au sol (4 dir.)** | Impulsion `1350 cm/s` sur `0.22 s` (`~4.5 m`) | `20` | `0` | `0.6 s` | `i-frames` `0.15 s` + **Esquive Parfaite** (`+15` Stamina / `+15` CE) |
| **Air Dash (4 dir.)** | Impulsion `1150 cm/s` sur `0.20 s` (`~3.8 m`) | `25` | `0` | Reset au sol | `1` max par saut, fige brièvement la gravité (`0.18 s`), reset hauteur de chute |
| **Vault (Franchissement)** | Traversée fluide `0.45 s` | `12` | `0` | `0.4 s` | Obstacle détecté entre `60 cm` et `160 cm` de haut |
| **Atterrissage renforcé CE** | Amorti d'impact haute chute | `0` | `15` | — | Annule les dégâts de chute (`> 7 m`) si CE active |
| **Nage / Eau profonde** | `~260 cm/s` | `0` (`5 / s` nage rapide) | `0` | — | Comportement aquatique standard, annule les dégâts de chute |
| **Course sur l'eau (CE)** | Identique à Marche / Jog / Sprint | Selon allure | `10 / s` | — | Surface maintenue côté client tant que CE > `0` et canalisation active |

### 4.2 Détails fonctionnels par mécanique

#### A. Locomotion au sol, Sprint renforcé & Assistance de réactivité
- **Coyote Time (`0.12 s`)** : le premier saut reste autorisé pendant `120 ms` après avoir quitté un rebord (passerelles du canal, toits du village, crête du sentier de montagne).
- **Input Buffering (`0.15 s`)** : toute pression sur `Saut` ou `Dash` effectuée jusqu'à `150 ms` avant le contact au sol ou la fin d'un cooldown / d'une action est mémorisée et exécutée immédiatement à la frame valide.
- Le passage en **Sprint normal** utilise `SetGaitMode` / `SetSpeedMultiplier` côté serveur (maintien de `Shift > 0.2 s` pour cohabiter sans conflit avec l'appui court Dash si activé).
- Lorsque le joueur active son mode **Canalisation Énergie Occulte** (toggle dédié) **et** sprinte, il passe automatiquement en **Sprint renforcé CE** :
  - Augmentation de la vitesse (`~880 cm/s`), FOV dynamique, traînée d'énergie bleue/sombre aux pieds et léger flou de vitesse.
  - Si la jauge CE atteint `0`, le personnage redescend de façon fluide en **Sprint normal** sans coupure brutale du mouvement.

#### B. Sauts, Chutes, Dégâts de chute & Verticalité
- **Saut simple (zéro latence)** : déclenché **immédiatement à l'appui (`OnPress`)** sur `Espace` en posture debout — aucune attente de relâchement.
- **Double saut** : réappui sur `Espace` en l'air → annule la vitesse verticale négative (`Z`) et applique une impulsion ascendante + effet circulaire d'air sous les pieds.
- **Saut chargé (Super Saut CE)** : déclenché uniquement en maintenant `Espace` **depuis la posture Accroupi (`C`)** avec la canalisation CE active (`0.35 s` à `0.8 s` de charge, posture fléchie avec aura concentrée aux jambes). Permet d'atteindre sans latence sur le saut normal :
  - les toits des maisons du village (`~4.5 m`) ;
  - le promontoire du sanctuaire ou les terrasses de l'école (`~3.5` à `7 m`).
- **Atterrissages & Dégâts de chute** (calibrés pour le dénivelé de `~19 m` entre le plateau de l'école et la vallée du village) :
  - Chute `< 4.5 m` : **Soft Land** (`0` dégât, n'interrompt pas la course).
  - Chute `4.5 m` à `7.0 m` : **Hard Land** (`0` dégât, `Movement_Disable` `~0.45 s`, caméra *shake* léger). **Cancel possible** : un appui sur `Dash` dans les `0.15 s` avant l'impact transforme la réception en roulade/dash fluide (coût Stamina standard).
  - Chute `> 7.0 m` (ex. saut depuis la falaise de l'école vers le sentier ou le village) : **Hard Land + dégâts de chute progressifs** (`~6 PV / mètre` au-delà de `7 m`, plafonné ou létal selon équilibrage).
  - **Annulation / Réduction des dégâts de chute** :
    - Plonger dans la **rivière principale** (eau profonde `> 120 cm`) → **`0` dégât**.
    - Déclencher son **Air Dash** ou **Double Saut** près du sol → réinitialise la hauteur de chute mesurée à partir du point d'impulsion.
    - **Atterrissage renforcé CE** (canalisation CE active + `CE ≥ 15` à l'impact) → consomme `15 CE`, déclenche une onde de choc d'énergie occulte au sol et **annule les dégâts de chute** (réduction de `100 %`, ou `75 %` au-delà de `20 m`).

#### C. Dash 4 directions, Air Dash & Esquive Parfaite (*Perfect Dodge*)
- **Calcul de direction** :
  - En **Exploration** : direction des touches ZQSD par rapport à la caméra (ou vers l'avant si aucune direction pressée).
  - En **Lock-On** : 4 directions franches relatives à la cible (`Avant`, `Arrière`, `Gauche`, `Droite`), permettant d'esquiver latéralement ou de reculer sans perdre la cible des yeux.
- **Esquive Parfaite (*Perfect Dodge*)** :
  - Si une attaque ennemie touche la hitbox du joueur pendant la fenêtre d'*i-frames* (`0.15 s`) d'un Dash, les dégâts sont annulés et l'**Esquive Parfaite** se déclenche :
    - **Récompense** : restauration immédiate de **`+15 Stamina`** et **`+15 CE`**.
    - **Feedback** : flash bref d'Énergie Occulte, son sec signature JJK et léger effet visuel (sans bloquer les autres joueurs en multijoueur).
- **Air Dash** : limite stricte à **1 Air Dash par phase aérienne** (combinable avec le Double Saut : ex. *Saut → Double Saut → Air Dash* pour franchir la rivière principale de `10 m` ou sauter d'un toit à l'autre).
- **Physique réseau** : impulsion appliquée via `AddImpulse` (ou déplacement contrôlé côté serveur + animation *In-Place*) pour éviter toute désynchronisation de Root Motion en multijoueur.

#### D. Franchissement d'obstacles (*Vault / Mantle*)
- **Détection** : lorsque le joueur appuie sur `Espace` en avançant face à un obstacle, 3 raycasts frontaux vérifient :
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
| Sprint | `Shift Gauche` (`> 0.2 s`) | `Shift Gauche` (`> 0.2 s`) | Maintien |
| Dash / Air Dash | `Shift Gauche` (appui court `< 0.2 s`), `Bouton Latéral Souris` ou `Ctrl Gauche` | Idem | Appui (buffered `0.15 s`) |
| Marche lente (RP / intérieur) | `Alt Gauche` | `Alt Gauche` | Toggle / Maintien |
| Accroupi (Crouch) | `C` | `C` | Toggle |
| Saut / Double saut / Vault | `Espace` (**100 % instantané**) | `Espace` | Appui (buffered `0.15 s`) |
| Charger Super Saut (avec CE active) | `Espace` maintenu (`0.35`–`0.8 s`) **en étant accroupi (`C`)** | Idem | Maintien depuis Crouch |
| Activer / Couper Canalisation CE (Sprint CE + Eau + Amorti chute) | `R` (ou `Caps Lock`) | `R` | Toggle |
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
| Atterrissage lourd & Amorti CE | `AM_HardLand`, `AM_HardLand_CE` | `AnimMontage` (`FullBody`) | `Footstep_Sound`, `Movement_Disable`, `Movement_Enable` | **V1** |
| Dash sol (4 dir.) & Esquive Parfaite | `AM_Dash_F`, `AM_Dash_B`, `AM_Dash_L`, `AM_Dash_R` | `AnimMontage` (`FullBody`, In-Place) | — | **MVP** |
| Air Dash (4 dir.) | `AM_AirDash_F`, `AM_AirDash_B`, `AM_AirDash_L`, `AM_AirDash_R` | `AnimMontage` (`FullBody`, In-Place) | — | **V1** |
| Franchissement (*Vault*) | `AM_Vault_Low`, `AM_Vault_Medium` | `AnimMontage` (`FullBody`) | `Movement_Disable`, `Movement_Enable` | **V1** |
| Concentration CE | `AM_CE_Charge_Loop` | `AnimMontage` (`FullBody` ou `UpperBody`) | — | **MVP** |
| Nage & Course sur l'eau | Natif nage + `BS_JJK_Explore_Standing` (Sprint CE sur eau) | Natif + VFX eau | `Footstep_Sound` | **V1** |
| Arrêt brusque (*Run Stop*) | `AM_RunStop` | `AnimMontage` (`FullBody`) | `Footstep_Sound` | **Polish** |

---

## 8. Architecture Technique nanos world (Client / Serveur) & Collisions UE5

### 8.1 Séparation des responsabilités réseau
- **Côté Client (`Client/`)** :
  - Capture des entrées clavier/souris, **Input Buffering (`0.15 s`)**, **Coyote Time (`0.12 s`)** et calcul du vecteur directionnel caméra.
  - Gestion de la caméra TPS, du **Lock-On** (interpolation douce, indicateur HUD sur cible) et du **FOV dynamique**.
  - Pré-vérification locale (raycasts `Trace.LineSingle` pour le **Vault** et détection de surface d'eau) avant envoi d'événement réseau (`Events.CallRemote`) pour éviter de spammer le serveur.
  - Affichage HUD (barres **Stamina** + **CE** + icône canalisation) et effets locaux (VFX, flash *Perfect Dodge*, caméra *shake*, sons).
- **Côté Serveur (`Server/`)** :
  - **Source de vérité** pour `Stamina`, `CursedEnergy`, cooldowns, dégâts de chute, fenêtres d'*Esquive Parfaite* et état courant du `Character` (répliqués via `character:SetValue("MovementState", ..., true)`).
  - Application des vitesses (`SetSpeedMultiplier`, `SetGaitMode`, `SetStanceMode`, `SetJumpZVelocity`), impulsions (`AddImpulse`), et déclenchement synchronisé des animations (`PlayAnimation`, `SetAnimationIdleWalkRunStanding`).
  - Anti-abus : validation serveur de la consommation de ressources et des délais entre chaque dash / saut / vault.
- **Course sur l'eau zéro jitter (optimisation réseau nanos world)** :
  - Définir les zones d'eau (rivière principale + canal) par leurs hauteurs de surface `Z_water` (ou volumes UE5 dédiés).
  - Pour le **joueur local uniquement**, le support de collision invisible placé à `Z_water` sous ses pieds est géré **localement côté Client** → **aucun tremblement ni latence réseau ressentie** en courant sur l'eau.
  - Le **Serveur** valide en continu la disponibilité de la CE (`10 CE / s`), gère la bascule de l'état répliqué `WaterWalking` et coupe immédiatement l'autorisation (forçant le Client à désactiver son support) dès que `CE = 0`, que la canalisation est coupée ou que le joueur subit un *Stagger / Knockback*. Les autres joueurs voient la position synchronisée + les VFX/sons d'ondes d'eau.

### 8.2 Exigences de Collisions UE5 sur nos Maps (à respecter lors du Level Building)
Pour garantir un confort de déplacement irréprochable sur le Village et l'École d'Exorcisme :
- **Escaliers à rampe de collision lisse** : tous les escaliers (quai sud-est du village, escalier du sanctuaire, marches courbes de la cascade, grand escalier d'entrée de l'école, marches de l'estrade, escalier intérieur d'étage) doivent avoir une **rampe de collision invisible inclinée** par-dessus la géométrie des marches afin d'éviter tout tremblement de la caméra TPS.
- **Portes coulissantes & couloirs intérieurs** : les ouvertures des portes *shoji / fusuma* de l'école (couloir, salle de classe, bureau du directeur) doivent offrir une **largeur libre minimale de `150 cm`** et une **hauteur libre minimale de `220 cm`** pour laisser passer la capsule `Character` en course ou en *strafe* sans jamais accrocher.
- **Murets franchissables (*Vault*)** : maintenir les clôtures en bois du village, les murets du canal et les murets du terrain d'entraînement dans la plage de hauteur **`80 cm`–`150 cm`** avec collision simple propre pour une détection raycast fiable à 100 %.

### 8.3 Arborescence cible du futur package Lua
```text
packages/
└── jjk-movement/
    ├── Package.toml
    ├── Shared/
    │   ├── Config.lua          # Vitesses, coûts Stamina/CE, dégâts chute, cooldowns, chemins anims
    │   └── States.lua          # Enum des états et table de transitions autorisées
    ├── Server/
    │   ├── Index.lua           # Point d'entrée serveur
    │   ├── Resources.lua       # Boucle tick Stamina + Énergie Occulte + régénération + Perfect Dodge
    │   └── MovementManager.lua # Validation & exécution Sprint CE, Dash, Jump, Chute, Vault, Eau
    └── Client/
        ├── Index.lua           # Point d'entrée client & bindings ZQSD/WASD
        ├── InputBuffer.lua     # Gestion Coyote Time (0.12s) & Input Buffering (0.15s)
        ├── CameraLockOn.lua    # Gestion caméra TPS, FOV dynamique et verrouillage cible
        ├── Detectors.lua       # Raycasts Vault & support collision local Course sur l'eau
        └── Feedback.lua        # VFX aura CE, flash Perfect Dodge, éclaboussures eau, HUD Stamina/CE
```

---

## 9. Plan de Validation (Critères d'Acceptation sur nos Maps)

Le système sera considéré **validé** lorsque tous les scénarios suivants fonctionneront sans bug ni désynchronisation à 2+ joueurs :

1. **Traversée du village & Réactivité** : courir depuis le portique sud, franchir en *Vault* une clôture du quartier résidentiel ouest, sauter en bout de passerelle grâce au *Coyote Time*, et déclencher un *Sprint renforcé CE* sur le Pont Rouge Central avec un saut instantané (`0` latence).
2. **Course sur l'eau (zéro jitter)** : activer la canalisation CE, descendre l'escalier en pierre du quai sud-est, courir de façon fluide sur la rivière principale, puis vider volontairement la jauge CE → le joueur retombe immédiatement en nage normale sans traverser le sol.
3. **Chute depuis la falaise de l'école & Amorti** : sauter depuis le plateau de l'école (`Z ≈ +19 m`) vers le chemin ou la rivière :
   - sans CE sur la terre → *Hard Land* + dégâts de chute progressifs ;
   - avec canalisation CE (`-15 CE`) ou en plongeant dans la rivière → **`0` dégât** ;
   - en déclenchant un *Air Dash* près du sol → hauteur de chute réinitialisée, atterrissage propre.
4. **Verticalité sur les toits & terrasses** : depuis la place commerçante, s'accroupir (`C`) + charger `Espace` avec CE pour monter sur le toit de l'auberge ou sur la terrasse du sanctuaire.
5. **Duel d'entraînement (Lock-On & Esquive Parfaite)** : dans l'arène du terrain d'entraînement de l'école (`05_school_training_ground.jpg`), verrouiller un autre joueur, strafer en 8 directions autour de lui, enchaîner des *Dash 4 directions* et valider une *Esquive Parfaite* (`+15` Stamina / `+15` CE).
6. **Exploration fluide en intérieur & escaliers** : monter le grand escalier de l'école sans tremblement de caméra (rampe lisse), puis circuler librement entre le couloir, la salle de classe et le bureau du directeur sans accrocher les portes *shoji*.
