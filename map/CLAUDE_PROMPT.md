# Prompt prêt à l'emploi pour Claude (Construction de la map complète dans Unreal Engine 5)

Vous pouvez copier-coller le message ci-dessous à Claude en lui donnant accès à ce dépôt (ou en lui fournissant les fichiers de `map/`). Il couvre désormais **l'ensemble du monde connecté** : **Village Naruto** + **Chemin de montagne** + **École d'Exorcisme Jujutsu Kaisen (extérieurs + intérieurs)**.

---

```text
Je souhaite créer une map jouable continue dans Unreal Engine 5 réunissant deux zones emblématiques reliées par un chemin forestier de montagne, dans une direction artistique unifiée 3D stylisée semi-réaliste (AAA Manga / JRPG type Granblue Fantasy: Relink / Tales of Arise / Demon Slayer sous UE5, matériaux PBR patinés, Lumen doré de fin d'après-midi, sans personnages) :

1. **Zone 1 — Village rural du Pays du Feu (univers Naruto)** :
   - Spécification : `map/MAP_SPEC.md`
   - 6 images de référence : `map/references/01_aerial_overview.jpg` à `06_shrine_reverse_south.jpg` (vue aérienne, Top-Down, pont rouge, canal & maisons, place commerçante, contre-champ depuis le sanctuaire).

2. **Zone 2 — Chemin de liaison de montagne & École d'Exorcisme (univers Jujutsu Kaisen)** :
   - Spécification : `map/school/SCHOOL_AND_PATH_SPEC.md`
   - 9 images de référence dans `map/school/references/` :
     - Chemin de liaison : `01_connecting_path_overview.jpg` (vue aérienne macro Village ↔ École), `02_connecting_path_ground.jpg` (pont de pierre, cascade, marches et torii bois).
     - Campus extérieur : `03_school_campus_aerial.jpg`, `04_school_campus_topdown.jpg` (Top-Down), `05_school_training_ground.jpg` (terrain d'entraînement), `06_school_assembly_stage.jpg` (place de réunion avec estrade).
     - Intérieurs jouables : `07_interior_corridor.jpg` (couloir principal donnant sur la véranda et l'estrade), `08_interior_classroom.jpg` (salle de classe), `09_interior_principal_office.jpg` (bureau du directeur en tatamis).

Contraintes clés :
- Respecte le repère de coordonnées unifié défini dans `map/MAP_SPEC.md` et `map/school/SCHOOL_AND_PATH_SPEC.md` (origine `(0, 0, 0)` au Pont Rouge Central du village ; le sentier démarre au sud-est de l'Auberge, traverse le pont de pierre devant la cascade, passe sous le torii en bois sombre et monte en lacet jusqu'au portail de l'école à `Z ≈ +1900 cm`).
- Les intérieurs de l'école (couloir, salle de classe, bureau du directeur) doivent s'emboîter directement dans le bâtiment principal sans rupture visuelle avec la véranda extérieure (*engawa*), l'estrade et les cèdres.
- Respecte les contraintes de collisions gameplay décrites dans `docs/MOVEMENT_SPEC.md` (section 8.2) : rampes de collision invisibles lisses sur tous les escaliers, ouvertures de portes coulissantes ≥ `150 cm × 220 cm`, et murets/clôtures franchissables en *Vault* entre `80 cm` et `150 cm`.
- Map vide sans personnages ni UI.

Commence par analyser `map/MAP_SPEC.md`, `map/school/SCHOOL_AND_PATH_SPEC.md`, `docs/MOVEMENT_SPEC.md` (section 8.2) et les 15 images de référence, puis propose-moi un plan d'exécution étape par étape adapté à mon projet Unreal Engine 5 (World Partition / Landscape unifié + splines eau/cascade → Blockout + 15 caméras de contrôle → Kits modulaires extérieurs & intérieurs → Props & Foliage → Lighting Lumen & Water Shader) avant de lancer la construction.
```
