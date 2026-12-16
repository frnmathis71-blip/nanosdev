# Forêt Montagneuse & Diversité des Arbres — Spécification UE5 (Serveur RP *Jujutsu Kaisen*)

Ce document définit la **forêt périphérique entourant le village et l'école d'exorcisme**, son **relief à forte verticalité**, ses **points d'intérêt RP**, ainsi que le **catalogue des 6 espèces d'arbres** (dimensions, silhouettes, matériaux PBR réalistes et règles de placement Foliage/PCG) pour une reproduction fidèle sous **Unreal Engine 5 + nanos world**.

> **Direction artistique impérative** : appliquer [`../../docs/ART_DIRECTION_UE5.md`](../../docs/ART_DIRECTION_UE5.md) — **thème manga japonais (*Jujutsu Kaisen*) + rendu 3D réaliste UE5** (PBR haute résolution, Nanite, RVT sol/roche, Lumen temps réel, 60 FPS serveur RP).

---

## 1. Implantation globale & Verticalité autour du Village

Dans le repère unifié du monde (`(0, 0, 0)` = Pont Rouge Central du village, `+X` = Nord, `+Y` = Est, `+Z` = Haut) :

- **Ceinture forestière jouable** : couronne montagneuse s'étendant sur environ **`450 m × 450 m`** autour du village (`Z = 0`), s'élevant par paliers rocheux jusqu'aux crêtes (`Z = +18 m` à `+40 m`), et englobant naturellement le plateau de l'École d'Exorcisme (`Z ≈ +19 m` au Nord-Est).
- **Principe de relief (3 étages verticaux)** :
  1. **Niveau Bas — Fonds de gorges & Ruisseaux (`Z = -3 m` à `+4 m`)** : lits encaissés, bassins de cascades, racines géantes mouillées, fougères denses, brouillard léger au ras de l'eau. Idéal pour la **Course sur l'eau CE** et les embuscades RP.
  2. **Niveau Intermédiaire — Sentiers en corniche & Terrasses (`Z = +5 m` à `+18 m`)** : sentiers forestiers en terre/racines, escaliers taillés dans la roche, ponts suspendus en bois/cordes, terrasses de bambous, belvédères.
  3. **Niveau Haut — Crêtes, Canopée & Surplombs (`Z = +19 m` à `+38 m`)** : falaises granitiques stratifiées, grosses branches horizontales praticables, plateaux de ruines sacrées offrant une **vue plongeante directe sur le village en contrebas**.

---

## 2. Zones & Points d'Intérêt RP à intégrer dans la Forêt

Pour donner de vrais lieux de jeu, d'entraînement, d'exploration et de scènes RP *Jujutsu Kaisen* autour du village :

### POI 1 — Gorge aux Cascades & Pont Suspendu (Est / Sud-Est, en amont du torrent du village)
- **Altitude** : bassin inférieur `Z ≈ +2 m` → corniches supérieures `Z ≈ +14 m` (`+12 m` de verticalité franche).
- **Éléments UE5** :
  - Parois de canyon en granit stratifié moussu (kit de falaises modulaires Nanite), racines géantes agrippées à la roche, lianes/lierre retombants.
  - Cascade multi-niveaux (2 à 3 paliers) alimentant un bassin turquoise transparent à galets (`SingleLayerWater` + particules Niagara d'embruns).
  - **Pont suspendu en planches vieillies et cordes** (`~14 m` de portée) tendu à `~10 m` au-dessus du bassin entre deux corniches rocheuses, avec lanterne *tōrō* à l'entrée.
- **Usage RP / Gameplay** : duel spectaculaire sur le pont suspendu, plongeon sans dégâts dans le bassin profond, traversée verticale en *Double Saut + Air Dash* ou *Super Saut CE*.

### POI 2 — Clairière du Monolithe Scellé / Ruines Sacrées (Nord-Ouest, en surplomb du village)
- **Altitude** : promontoire rocheux à `Z ≈ +22 m`, offrant un panorama direct sur la vallée et les toits du village au loin.
- **Éléments UE5** :
  - Escaliers en pierre anciens partiellement envahis par les racines et la mousse menant à une terrasse dallée (`~16 m × 14 m`) ceinturée de balustrades en pierre cassées.
  - **Torii en bois vermillon très vieilli** drapé de mousse et de lierre, flanqué de lanternes en pierre *tōrō*.
  - **Monolithe sacré central** (`hauteur ~5.5 m`) entouré d'une grosse corde torsadée ***shimenawa*** avec bandelettes *shide* blanches et pris dans les racines d'arbres anciens, encadré de touches d'**érables japonais rouge-orangé (*Momiji*)**.
- **Usage RP / Gameplay** : lieu de mission d'exorcisme (fléau scellé, rituel, réunion secrète de clan, point d'observation discret sur le village).

### POI 3 — Terrasses de Bambous Géants (Ouest / Sud-Ouest, versant derrière le quartier résidentiel)
- **Altitude** : pente raide en gradins de `Z = +3 m` à `+16 m`.
- **Éléments UE5** :
  - Murets de soutènement en pierre moussue formant 4 à 5 paliers reliés par des escaliers étroits en pierre et des rambardes rustiques en bambou/bois.
  - Forêt dense de **bambous géants vert émeraude** (`10–18 m` de haut) laissant passer des faisceaux de lumière verticaux, tapis de feuilles sèches au sol, petite source claire ruisselant sur des rochers, lanterne isolée.
- **Usage RP / Gameplay** : traque furtive RP, combats à visibilité fragmentée, enchaînements *Vault* sur les murets en terrasses.

### POI 4 — Sentier de Crête & Canopée Parkour (Nord, entre le sanctuaire du village et l'ouest de l'école)
- **Altitude** : crête boisée à `Z = +16 m` à `+26 m`.
- **Éléments UE5** :
  - Troncs monumentaux de cèdres et de chênes anciens aux **grosses branches horizontales praticables** (`diamètre 60–90 cm`, collision simple propre) et troncs abattus formant des passerelles naturelles au-dessus des failles rocheuses.
  - Sous-bois riche (fougères, souches moussues, rochers, poteaux directionnels bois).
- **Usage RP / Gameplay** : parcours de déplacement vertical rapide (sauts de branche en branche façon anime), raccourci acrobatique entre la forêt nord et l'arrière de l'école.

### POI 5 — Clairière Sauvage / Campement d'Entraînement Oublié (Sud-Ouest, lisière forestière)
- **Altitude** : petit replat naturel à `Z ≈ +6 m` entouré de falaises basses.
- **Éléments UE5** : cercle de terre battue, tronc d'arbre entaillé/calciné (traces d'entraînement à l'énergie occulte), quelques rochers fendus, feu de camp éteint et petit abri en bois délabré.
- **Usage RP / Gameplay** : point de rendez-vous RP hors de l'école, entraînements clandestins, duels 1v1 en pleine nature.

---

## 3. Catalogue de Diversité des Arbres (6 Espèces — Assets 3D UE5)

Pour obtenir un **vrai rendu UE5 réaliste et non répétitif**, ne jamais utiliser 1 ou 2 modèles d'arbres clonés. Chaque espèce ci-dessous doit disposer de **3 à 4 variantes de mesh** (jeune/droit, mature/large, incliné/tordu, et variante rocheuse/racines apparentes) + variation aléatoire de rotation `0–360°` et d'échelle (`0.85×` à `1.25×`).

### Espèce 1 — Cèdre Japonais Géant (*Cryptomeria japonica* / *Sugi*) · **Arbre structurel majeur (45 % de la forêt)**
- **Hauteur** : `22 m` à `42 m` (diamètre tronc base : `1.2 m` à `2.4 m`).
- **Silhouette** : tronc droit et monumental, dénudé sur le tiers inférieur (excellente lisibilité gameplay au sol), puis couronne conique irrégulière par plateaux d'aiguilles denses.
- **Écorce & Racines PBR** : écorce fibreuse rouge-brun fissurée verticalement, mousse verte épaisse côté nord et sur les contreforts racinaires jusqu'à `2–3 m` de haut.
- **Placement UE5** : versants montagneux, pourtour de l'École d'Exorcisme, gorges et arrière-plan de crêtes.

### Espèce 2 — Grand Feuillu / Chêne Japonais Ancien (*Konara / Kashi*) · **Arbre de clairière & parkour (20 %)**
- **Hauteur** : `12 m` à `22 m` (envergure canopée : `12 m` à `18 m`).
- **Silhouette** : tronc trapu, noueux et divisé bas en **grosses branches maîtresses horizontales** (praticables en parkour), feuillage dense en grappes volumineuses vert profond / vert doré au soleil.
- **Écorce & Feuillage PBR** : écorce gris-brun rugueuse couverte de lichen et mousse, feuilles à *Subsurface Scattering* (translucidité réaliste en contre-jour Lumen).
- **Placement UE5** : promontoire du sanctuaire du village, clairières forestières, crête parkour.

### Espèce 3 — Érable Japonais (*Acer palmatum* / *Momiji*) · **Repère visuel & contraste chromatique (10 %)**
- **Hauteur** : `5 m` à `11 m`.
- **Silhouette** : tronc fin, multiple ou sinueux, branches élégantes en étages aériens, feuillage finement découpé **rouge vermillon / cuivre / ambre**.
- **Rôle Level Design** : sert de **repère visuel naturel** (guidage du regard vers le monolithe scellé, les sanctuaires, les ponts et les entrées de lieux importants) sans jamais surcharger la palette verte dominante.

### Espèce 4 — Pin Japonais Tortueux de Falaise (*Pinus thunbergii* / *Matsu*) · **Verticalité rocheuse (10 %)**
- **Hauteur** : `6 m` à `14 m` (souvent fortement incliné à `25°–55°`).
- **Silhouette** : tronc tordu sculpté par le vent s'agrippant directement aux parois granitiques, nuages d'aiguilles vert sombre répartis en plateaux asymétriques.
- **Écorce PBR** : écorce gris-brun en plaques écailleuses profondément crevassées, racines puissantes enserrant les rochers.
- **Placement UE5** : rebords de falaises, crêtes exposées, parois de la gorge aux cascades.

### Espèce 5 — Saule Pleureur de Berge (*Yanagi*) · **Repère aquatique (5 %)**
- **Hauteur** : `9 m` à `14 m`.
- **Silhouette** : tronc légèrement penché vers l'eau, longues frondaisons retombantes vert tendre animées par le vent (*World Position Offset* / *Pivot Painter*).
- **Placement UE5** : berges de la rivière principale (dont le repère unique au nord du village), bassin inférieur des cascades.

### Espèce 6 — Bambou Géant (*Mōsō*) · **Sous-biome vertical dense (10 %, groupé)**
- **Hauteur** : `10 m` à `18 m` (en touffes/clusters de 5 à 12 tiges pour limiter les *draw calls*).
- **Aspect PBR** : chaumes lisses vert jade / jaune-vert à nœuds bien marqués (`Roughness ~0.35–0.45` légèrement satiné), feuillage fin uniquement dans le tiers supérieur.
- **Placement UE5** : exclusivement concentré dans le bosquet en terrasses (POI 3) et quelques touches ponctuelles près des ravins humides.

### Strate basse & Habillage du sol (indispensable au réalisme UE5)
- **Fougères forestières** (3 tailles), **buissons denses** (azalées/camélias sauvages), **herbes hautes & roseaux de berge**, **souches moussues**, **troncs morts creux**, **rochers granitiques** (petits galets → gros blocs de falaise), **tapis de feuilles mortes / aiguilles de pin** (decals ou couches Landscape).

---

## 4. Règles Techniques Foliage / PCG & Optimisation UE5 (nanos world)

1. **Modélisation & Packs recommandés** :
   - Utiliser **SpeedTree**, **Blender** ou des **packs Fab / Megascans Trees** réalistes (ex. *Megascans Trees*, *Japanese Cedar / Bamboo / Maple* PBR réalistes) plutôt que des sphères stylisées.
   - **Collisions arbres** : collision capsule simple **uniquement sur le tronc** (et boxes simples sur les grosses branches horizontales du POI 4) — **aucune collision** sur les branches fines, feuilles, fougères ou bambous fins (sauf gros clusters).
2. **Placement PCG (Procedural Content Generation) UE5** :
   - **Filtre de pente (*Slope Mask*)** :
     - `0°–20°` : herbes, fougères, grands feuillus, cèdres droits, sentiers.
     - `20°–45°` : cèdres inclinés, racines apparentes, bambous sur terrasses.
     - `> 45°` : rochers stratifiés + **Pins tortueux (*Matsu*)** uniquement + lierre/mousse.
   - **Exclusion des routes & POI** : spline d'exclusion automatique autour des chemins (`largeur + 1.5 m`), des escaliers, des ponts et des clairières RP.
   - **Proximité eau** : *Saules pleureurs*, fougères humides et galets moussues générés automatiquement à `< 6 m` des splines rivière/torrent.
3. **Wind & Animation végétale** :
   - Vent global cohérent (brise douce de vallée) via *Material Parameter Collection* (`MPC_Wind`) appliquée aux feuilles, bambous, lianes et bandelettes *shide*.

---

## 5. Pack d'Images Réalistes UE5 à générer (Dès reprise du quota images)

Les références visuelles réalistes UE5 de ce dossier (`map/forest/references/`) seront organisées en **2 séries complémentaires** :

### Série A — Vues réalistes UE5 de la forêt (multi-angles & verticalité)
- `01_forest_ue5_aerial_valley.jpg` — Vue aérienne réaliste UE5 du relief forestier encerclant le village
- `02_forest_ue5_ravine_waterfall.jpg` — Gorge aux cascades et pont suspendu (vue basse + vue haute)
- `03_forest_ue5_sealed_monolith.jpg` — Clairière du monolithe scellé en surplomb du village
- `04_forest_ue5_bamboo_terraces.jpg` — Bosquet de bambous géants en terrasses
- `05_forest_ue5_canopy_ridge.jpg` — Sentier de crête et branches géantes parkour

### Série B — Planches multi-angles d'arbres réalistes (format *Unreal Asset Viewer* sur fond neutre)
Chaque planche montre **l'espèce isolée en 3D réaliste** (vue entière face + vue 3/4 profil + contre-plongée canopée + gros plan écorce/racines/feuilles) pour une modélisation ou sélection d'assets Fab ultra précise :
- `06_tree_sheet_japanese_cedar.jpg` — Cèdre Japonais Géant (*Sugi*)
- `07_tree_sheet_ancient_oak.jpg` — Grand Feuillu / Chêne Ancien
- `08_tree_sheet_japanese_maple.jpg` — Érable Japonais Rouge (*Momiji*)
- `09_tree_sheet_cliff_pine.jpg` — Pin Tortueux de Falaise (*Matsu*)
- `10_tree_sheet_willow_bamboo.jpg` — Saule Pleureur + Cluster de Bambous Géants
