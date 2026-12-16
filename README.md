# nanosdev — Serveur RP *Jujutsu Kaisen* (Unreal Engine 5 + nanos world)

Ce dépôt rassemble les **spécifications techniques Unreal Engine 5**, les **références visuelles multi-angles** et le **cahier des charges gameplay** pour construire un monde ouvert continu destiné à un **serveur RP *Jujutsu Kaisen* sur nanos world** :

1. **Un village rural japonais en vallée** traversé par une rivière principale et un canal secondaire.
2. **Une forêt montagneuse verticale** entourant le village (gorge aux cascades & pont suspendu, monolithe scellé en surplomb, terrasses de bambous, sentier de crête parkour et 6 espèces d'arbres).
3. **Un chemin forestier de montagne** (pont de pierre, cascade, marches moussues, torii en bois sombre et lacet de falaise) reliant directement le village à l'école en hauteur.
4. **Une École d'Exorcisme (*Jujutsu Kaisen*)** perchée sur un plateau boisé, avec **extérieurs complets** (portail, terrain d'entraînement, place de réunion avec estrade) et **intérieurs jouables** (couloir principal, salle de classe, bureau du directeur).

Direction artistique cible : **Thème & Architecture Manga × Rendu Réaliste Unreal Engine 5** (PBR réaliste / Megascans / Nanite / Lumen temps réel optimisé 60 FPS pour serveur RP — voir [`docs/ART_DIRECTION_UE5.md`](./docs/ART_DIRECTION_UE5.md)).

---

## Structure du dépôt

- [`docs/ART_DIRECTION_UE5.md`](./docs/ART_DIRECTION_UE5.md) — **Bible de rendu réaliste UE5** (thème manga × PBR photoréaliste, Lumen temps réel, Post-Process et budget performance serveur RP nanos world).
- [`docs/MOVEMENT_SPEC.md`](./docs/MOVEMENT_SPEC.md) — Cahier des charges complet des **déplacements joueur & animations** (v1.1 : caméra TPS/Lock-On, double jauge Endurance/Énergie Occulte, parkour JJK, course sur l'eau, dégâts de chute, Esquive Parfaite et collisions UE5).
- [`map/CLAUDE_PROMPT.md`](./map/CLAUDE_PROMPT.md) — Prompt prêt à copier-coller pour confier la création de la map complète à Claude dans UE5.
- [`map/MAP_SPEC.md`](./map/MAP_SPEC.md) — Spécification complète du **Village en vallée** + [`map/references/`](./map/references/) (**6 vues 3D** 360° + Top-Down).
- [`map/school/SCHOOL_AND_PATH_SPEC.md`](./map/school/SCHOOL_AND_PATH_SPEC.md) — Spécification du **Chemin de liaison** et de l'**École d'Exorcisme** + [`map/school/references/`](./map/school/references/) (**9 vues 3D** extérieurs + intérieurs).
- [`map/forest/FOREST_AND_TREES_SPEC.md`](./map/forest/FOREST_AND_TREES_SPEC.md) — Spécification de la **Forêt montagneuse verticale** (5 points d'intérêt RP) et **catalogue de 6 espèces d'arbres** (dimensions, matériaux PBR, PCG/Foliage).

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
