# nanosdev — Map Village Naruto (Unreal Engine 5)

Ce dépôt contient les références visuelles 3D et la spécification complète d'une map **Unreal Engine 5** représentant un petit village rural du **Pays du Feu** (univers *Naruto*), traversé par une rivière principale et un canal secondaire, dans une direction artistique **3D stylisée semi-réaliste (AAA Manga / JRPG)**.

## Contenu du dossier `map/`

- [`map/MAP_SPEC.md`](./map/MAP_SPEC.md) — Spécification complète de level design pour Unreal Engine 5 (coordonnées, dimensions, topographie, réseau hydraulique, bâtiments, assets modulaires, matériaux PBR, shader d'eau, éclairage Lumen et végétation).
- [`map/CLAUDE_PROMPT.md`](./map/CLAUDE_PROMPT.md) — Prompt prêt à l'emploi pour confier la création de la map à Claude.
- [`map/references/`](./map/references/) — Pack de **6 vues 3D cohérentes** (`1344×756`, 16:9, sans personnages) couvrant le village à 360° :
  1. [`01_aerial_overview.jpg`](./map/references/01_aerial_overview.jpg) — Vue aérienne globale 3/4
  2. [`02_topdown_layout.jpg`](./map/references/02_topdown_layout.jpg) — Vue de dessus (Top-Down, Nord en haut)
  3. [`03_central_bridge.jpg`](./map/references/03_central_bridge.jpg) — Vue au sol du grand pont rouge central
  4. [`04_canal_residential.jpg`](./map/references/04_canal_residential.jpg) — Vue hauteur joueur du canal et des maisons rive ouest
  5. [`05_market_plaza.jpg`](./map/references/05_market_plaza.jpg) — Vue hauteur joueur de la place commerçante (auberge, stand de ramen, étals)
  6. [`06_shrine_reverse_south.jpg`](./map/references/06_shrine_reverse_south.jpg) — Contre-champ depuis le sanctuaire vers le sud

## Aperçu rapide

| Vue d'ensemble (3/4) | Plan de dessus (Top-Down) |
|---|---|
| ![Vue aérienne](./map/references/01_aerial_overview.jpg) | ![Vue de dessus](./map/references/02_topdown_layout.jpg) |

| Pont central | Canal & Maisons (rive ouest) |
|---|---|
| ![Pont central](./map/references/03_central_bridge.jpg) | ![Canal et maisons](./map/references/04_canal_residential.jpg) |

| Place commerçante (rive est) | Contre-champ depuis le sanctuaire (vers le sud) |
|---|---|
| ![Place commerçante](./map/references/05_market_plaza.jpg) | ![Vue depuis le sanctuaire](./map/references/06_shrine_reverse_south.jpg) |
