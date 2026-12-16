# Prompt prêt à l'emploi pour Claude (Construction de la map complète dans Unreal Engine 5 — Serveur RP *Jujutsu Kaisen* sur nanos world)

Vous pouvez copier-coller le message ci-dessous à Claude en lui donnant accès à ce dépôt. Il intègre l'ensemble du **monde connecté** (Village + Forêt montagneuse verticale + Chemin de montagne + École d'Exorcisme) ainsi que la direction artistique **Thème Manga × Rendu Réaliste UE5** et les contraintes de gameplay **nanos world**.

---

```text
Je souhaite créer une map jouable continue dans Unreal Engine 5 pour un **serveur RP Jujutsu Kaisen sur nanos world**.

Direction artistique impérative (cf. `docs/ART_DIRECTION_UE5.md`) :
- **Thème & Architecture Manga** (*Jujutsu Kaisen* / villages, sanctuaires et forêts japonaises traditionnelles) **portés par un VRAI RENDU RÉALISTE Unreal Engine 5** (PBR photoréaliste / Quixel Megascans / Nanite / RVT / Lumen temps réel, 60 FPS optimisé serveur RP multijoueur — **pas de cel-shading plat ni d'effet illustration peinte**).
- Les images de référence fixent la géographie, les proportions, les angles et l'architecture ; le rendu final dans UE5 doit suivre les réglages PBR réalistes et d'optimisation définis dans `docs/ART_DIRECTION_UE5.md`.
- Map vide sans personnages ni UI.

Ressources du dépôt à analyser :
1. **Direction Artistique & Rendu UE5** : `docs/ART_DIRECTION_UE5.md`
2. **Contraintes Gameplay & Collisions nanos world** : `docs/MOVEMENT_SPEC.md` (en particulier la section 8.2 : rampes de collision lisses sur tous les escaliers, portes coulissantes ≥ `150 × 220 cm`, murets *Vault* `80–150 cm`, support course sur l'eau).
3. **Zone 1 — Village rural en vallée** :
   - Spécification : `map/MAP_SPEC.md`
   - 6 vues 3D : `map/references/01_aerial_overview.jpg` à `06_shrine_reverse_south.jpg`.
4. **Zone 2 — Chemin de montagne & École d'Exorcisme (extérieurs + intérieurs)** :
   - Spécification : `map/school/SCHOOL_AND_PATH_SPEC.md`
   - 9 vues 3D : `map/school/references/01_connecting_path_overview.jpg` à `09_interior_principal_office.jpg`.
5. **Zone 3 — Forêt montagneuse verticale & Diversité des 6 espèces d'arbres** :
   - Spécification : `map/forest/FOREST_AND_TREES_SPEC.md` (5 points d'intérêt RP, 3 étages de verticalité, catalogue de 6 espèces d'arbres et règles PCG/Foliage) + images dans `map/forest/references/` lorsqu'ajoutées.

Contraintes clés :
- Respecte le repère unifié (`(0, 0, 0)` au Pont Rouge Central du village ; sentier de montagne démarrant au sud-est de l'Auberge jusqu'au portail de l'école à `Z ≈ +1900 cm` ; forêt montagneuse s'étendant autour du village de `Z = -300 cm` à `+3800 cm`).
- Les intérieurs de l'école (couloir, salle de classe, bureau du directeur) doivent s'emboîter directement dans le bâtiment principal sans rupture visuelle avec la véranda (*engawa*), l'estrade et les cèdres.

Commence par analyser toute la documentation (`docs/` et `map/`) et les images de référence, puis propose-moi un plan d'exécution étape par étape adapté à UE5 + nanos world (Lookdev réaliste `30 × 30 m` → World Partition / Landscape unifié + splines eau/cascades → Blockout + caméras de contrôle → Kits modulaires & 6 espèces d'arbres PCG/Foliage → Intérieurs & Props RP → Lighting Lumen réaliste & optimisation 60 FPS) avant de lancer la construction.
```
