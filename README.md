# nanosdev — Monde Connecté Naruto × Jujutsu Kaisen (Unreal Engine 5)

Ce dépôt rassemble un **pack complet de 15 références visuelles 3D cohérentes** (`1344×756`, 16:9, sans personnages) et les **spécifications techniques Unreal Engine 5** pour construire un niveau ouvert continu combinant :

1. **Un village rural du Pays du Feu (univers *Naruto*)** dans une vallée traversée par une rivière principale et un canal secondaire.
2. **Un chemin forestier de montagne** (pont de pierre, cascade, marches moussues, torii en bois sombre et lacet de falaise) reliant directement le village à l'école en hauteur.
3. **Une École d'Exorcisme (univers *Jujutsu Kaisen*)** perchée sur un plateau boisé, avec **extérieurs complets** (portail, terrain d'entraînement, place de réunion avec estrade) et **intérieurs jouables** (couloir principal, salle de classe, bureau du directeur).

Direction artistique unifiée : **3D stylisée semi-réaliste (AAA Manga / JRPG)** sous Unreal Engine 5 (matériaux PBR patinés, eau `SingleLayerWater` transparente, végétation dense et éclairage volumétrique **Lumen** de fin d'après-midi).

---

## Structure du dépôt

- [`docs/MOVEMENT_SPEC.md`](./docs/MOVEMENT_SPEC.md) — Cahier des charges complet des **déplacements joueur & animations** (UE5 + nanos world, caméra TPS/Lock-On, double jauge Endurance/Énergie Occulte, parkour JJK, course sur l'eau et architecture Lua Client/Serveur).
- [`map/CLAUDE_PROMPT.md`](./map/CLAUDE_PROMPT.md) — Prompt prêt à copier-coller pour confier la création de la map complète à Claude dans UE5.
- [`map/MAP_SPEC.md`](./map/MAP_SPEC.md) — Spécification complète du **Village Naruto** (coordonnées UE5, zones, splines d'eau, matériaux, éclairage).
- [`map/references/`](./map/references/) — **6 vues 3D** du village (couverture 360° + Top-Down).
- [`map/school/SCHOOL_AND_PATH_SPEC.md`](./map/school/SCHOOL_AND_PATH_SPEC.md) — Spécification complète du **Chemin de liaison** et de l'**École d'Exorcisme** (extérieurs + intérieurs + raccordement monde).
- [`map/school/references/`](./map/school/references/) — **9 vues 3D** (chemin village ↔ école, campus global/Top-Down, extérieurs et intérieurs).

---

## 1. Village du Pays du Feu (`map/references/`)

| Vue d'ensemble (3/4) | Plan de dessus (Top-Down) |
|---|---|
| ![Vue aérienne](./map/references/01_aerial_overview.jpg) | ![Vue de dessus](./map/references/02_topdown_layout.jpg) |

| Pont central | Canal & Maisons (rive ouest) |
|---|---|
| ![Pont central](./map/references/03_central_bridge.jpg) | ![Canal et maisons](./map/references/04_canal_residential.jpg) |

| Place commerçante (rive est) | Contre-champ depuis le sanctuaire (vers le sud) |
|---|---|
| ![Place commerçante](./map/references/05_market_plaza.jpg) | ![Vue depuis le sanctuaire](./map/references/06_shrine_reverse_south.jpg) |

---

## 2. Chemin de liaison & École d'Exorcisme (`map/school/references/`)

| Vue macro : Village ↔ Chemin ↔ École | Chemin de montagne (pont de pierre, cascade & torii) |
|---|---|
| ![Liaison village école](./map/school/references/01_connecting_path_overview.jpg) | ![Chemin au sol](./map/school/references/02_connecting_path_ground.jpg) |

| Campus de l'école (aérienne 3/4) | Campus de l'école (Top-Down) |
|---|---|
| ![Campus aérien](./map/school/references/03_school_campus_aerial.jpg) | ![Campus Top-Down](./map/school/references/04_school_campus_topdown.jpg) |

| Terrain d'entraînement (extérieur) | Place de réunion & Estrade (extérieur) |
|---|---|
| ![Terrain d'entraînement](./map/school/references/05_school_training_ground.jpg) | ![Place de réunion et estrade](./map/school/references/06_school_assembly_stage.jpg) |

| Couloir principal (intérieur) | Salle de classe (intérieur) |
|---|---|
| ![Couloir intérieur](./map/school/references/07_interior_corridor.jpg) | ![Salle de classe](./map/school/references/08_interior_classroom.jpg) |

| Bureau du directeur (intérieur) | |
|---|---|
| ![Bureau du directeur](./map/school/references/09_interior_principal_office.jpg) | |
