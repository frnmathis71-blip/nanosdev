# Village du Pays du Feu — Spécification de Map Unreal Engine 5

Ce document rassemble l'ensemble des informations de **Level Design**, **Direction Artistique**, **Architecture**, **Matériaux** et **Éclairage** permettant de reconstruire fidèlement dans **Unreal Engine 5** le village représenté dans les 6 images de référence de [`references/`](./references/).

---

## 1. Résumé du projet

- **Univers** : *Naruto* — petit village rural du **Pays du Feu**, niché dans une vallée boisée sillonnée par une rivière principale et un canal secondaire.
- **Direction artistique** : **3D stylisée semi-réaliste (AAA Manga / JRPG)** dans l'esprit de *Granblue Fantasy: Relink*, *Tales of Arise* et *Demon Slayer: The Hinokami Chronicles* portés sous Unreal Engine 5.
  - Vrais volumes 3D, matériaux **PBR stylisés** riches (grain du bois, tuiles en relief avec mousse, crépis vieilli, pierre humide) — **pas de rendu 2D plat ni de contours noirs épais**.
  - Palette vive et harmonieuse : verts riches, eau turquoise cristalline, vermillon patiné sur le pont et le torii, bois chauds, ardoise sombre et lumière dorée de fin d'après-midi.
- **Peuplement** : **Aucun personnage / PNJ** (map environnement pure prête pour intégration gameplay).
- **Format de référence** : 6 vues 16:9 (`1344×756`) couvrant le village à **360°** ainsi qu'un plan **Top-Down**.

---

## 2. Index des 6 images de référence

Toutes les images représentent **exactement le même village** sous 6 caméras différentes :

| # | Fichier | Angle / Caméra | Rôle principal dans UE5 |
|---|---|---|---|
| 1 | [`references/01_aerial_overview.jpg`](./references/01_aerial_overview.jpg) | Aérienne 3/4 plongeante (Sud-Ouest → Nord-Est) | Vision d'ensemble des volumes, hauteurs, falaises et ambiance lumineuse |
| 2 | [`references/02_topdown_layout.jpg`](./references/02_topdown_layout.jpg) | Plan de dessus quasi vertical (**Nord en haut**) | **Carte maîtresse X/Y** : tracé exact des splines d'eau, routes, empreintes des bâtiments, arrière-cours, potager et portique sud |
| 3 | [`references/03_central_bridge.jpg`](./references/03_central_bridge.jpg) | Sol / TPS rive gauche face au pont rouge (→ Nord-Est) | Échelle humaine du pont central, berge, escalier d'accès à l'eau, vue directe sur la place et la colline du sanctuaire |
| 4 | [`references/04_canal_residential.jpg`](./references/04_canal_residential.jpg) | Hauteur joueur dans la ruelle du canal ouest (→ Nord) | Détails des 3 maisons de la rive ouest, du canal empierré, des 3 passerelles en bois naturel et du saule pleureur |
| 5 | [`references/05_market_plaza.jpg`](./references/05_market_plaza.jpg) | Hauteur joueur angle sud-est de la place (→ Nord-Ouest) | Détails rapprochés de l'auberge (2 étages), du stand de ramen, des 2 étals, du dallage moussu et du pied de l'escalier |
| 6 | [`references/06_shrine_reverse_south.jpg`](./references/06_shrine_reverse_south.jpg) | **Contre-champ** depuis le parvis du sanctuaire (→ Sud-Sud-Ouest) | Vue à 180° vers le sud : parvis et pilier du sanctuaire, dos du torii, arrière de la place/auberge, portique d'entrée sud et sortie de vallée |

---

## 3. Système de coordonnées et dimensions cibles (UE5)

Convention Unreal Engine 5 (`1 m = 100 cm`) :
- **`+X` = Nord** (vers la colline du sanctuaire et l'amont de la rivière)
- **`+Y` = Est** (vers la place commerçante et l'auberge)
- **`+Z` = Haut**
- **Origine `(0, 0, 0)`** : centre du tablier du **Pont Rouge Central** au niveau de la chaussée de berge (`Z = 0 cm`).
- **Surface moyenne de la rivière** : `Z ≈ -180 cm` (lit caillouteux entre `-250 cm` et `-300 cm`).

### Emprise globale
- **Cœur jouable du village** : environ **`110 m × 95 m`** (`X ∈ [-4500, +6500]`, `Y ∈ [-5500, +4000]`).
- **Vallée environnante (décor & limites naturelles)** : environ **`400 m × 400 m`** (falaises rocheuses à l'est et à l'ouest, crêtes boisées au nord et au sud).

---

## 4. Topographie et réseau hydraulique

### 4.1 Rivière principale (Spline `WaterBodyRiver`)
- **Parcours** : arrive du Nord (`+X`) dans un axe légèrement sinueux, passe sous le Pont Rouge Central à `(0, 0)` puis s'écoule vers le Sud / Sud-Est (`-X, +Y`).
- **Largeur** : `8 m` à `12 m` (`800`–`1200 cm`).
- **Berges** : murets de soutènement en gros blocs de pierre grise moussue (`hauteur ~1.6 m à 2.0 m`), base assombrie/humide à la ligne d'eau, garde-corps bas en poteaux de bois reliés par des cordes côté Est.
- **Accès à l'eau** : escalier en pierre encastré dans le quai sud-est (`X ≈ -1100, Y ≈ +1100`).
- **Lit** : galets et rochers immergés visibles par transparence, légers rapides/écume blanche autour des pierres et en aval.

### 4.2 Canal secondaire — Rive Ouest (Spline `WaterBodyRiver` / `WaterBodyCustom`)
- **Parcours** : se sépare de la rivière principale au nord (près du saule pleureur) et longe le quartier résidentiel presque parallèlement à la rivière principale à `~12–16 m` à l'ouest (`Y ≈ -1600 à -2200`).
- **Largeur** : `2.5 m` à `3.5 m` (`250`–`350 cm`), profondeur faible (`~60`–`90 cm`, galets très visibles).
- **Berges** : murets réguliers en pierres taillées moussues (`hauteur ~1.1 m`).
- **Passerelles** : franchi par **3 petites passerelles arquées en bois naturel** (sans peinture rouge), régulièrement espacées du sud au nord (`X ≈ -1500`, `X ≈ +300`, `X ≈ +2100`).

### 4.3 Relief et colline du sanctuaire
- **Plaine centrale (village)** : quasiment plate (`Z = 0` à `+50 cm`), idéale pour une navigation fluide.
- **Colline du sanctuaire (Nord-Est)** : promontoire rocheux et herbeux s'élevant de `Z = 0` jusqu'à `Z ≈ +650 à +750 cm`, structuré en terrasses rocheuses.
- **Falaises latérales** : parois rocheuses stratifiées couvertes de végétation à l'Ouest (`Y < -4500`) et à l'Est (`Y > +3500`), fermant naturellement la map.

---

## 5. Découpage par zones et placement des bâtiments

### Zone A — Axe central, Pont Rouge et Entrée Sud
1. **Pont Rouge Central** (`X = 0, Y = 0`)
   - Dimensions : `~11 m` de long × `4.0 m` de large, arche douce (`+1.2 m` au sommet).
   - Aspect : bois laqué rouge vermillon patiné, tablier en planches de bois brun vieilli, rambardes arquées, poteaux principaux coiffés de capuchons en bronze sombre (*giboshi*).
2. **Chemin en terre central (entre rivière et canal)**
   - Largeur `~4.5 m` à `5.5 m`, terre battue ocre-beige bordée de touffes d'herbe sauvage et de pierres éparses, reliant l'entrée sud, les 3 passerelles, le pont rouge et le bord nord jusqu'au saule pleureur.
3. **Portique d'entrée Sud** (`X ≈ -2800, Y ≈ -700`, visible sur les images 2 et 6)
   - Simple portique traditionnel en bois brut non peint marquant l'entrée sud du village sur le chemin central.

### Zone B — Place commerçante (Rive Est)
- **Sol** : dallage organique en grandes pierres plates grises irrégulières avec herbe et mousse dans les joints (`~26 m × 18 m`, `X ∈ [-1200, +1600]`, `Y ∈ [+700, +3000]`).
- **Bâtiments & Stands** :
  1. **Auberge traditionnelle (2 étages)** (`X ≈ -300, Y ≈ +2400`)
     - Emprise : `~12 m × 9 m`, hauteur `~8.5 m`.
     - Rez-de-chaussée : façade bois sombre, fenêtres à croisillons *shoji*, entrée ouverte habillée d'un rideau **noren bleu indigo** laissant voir un intérieur chaud en tatami avec tables basses, 2 jarres en céramique, caisses en bois et petite affiche murale.
     - Étage : balcon filant en bois avec garde-corps, fenêtres *shoji*, 3 lanternes en papier rondes allumées (lueur chaude) sous les avant-toits.
     - Toit : double niveau en tuiles japonaises gris ardoise avec légères plaques de mousse.
  2. **Stand de ramen** (`X ≈ +900, Y ≈ +2100`, accolé au nord-ouest de l'auberge)
     - Emprise : `~6 m × 3.5 m`, toit en bardeaux/planches de bois en pente.
     - Détails : rideaux **noren bleu indigo** à motifs, comptoir en bois avec bols, **4 tabourets ronds en bois**, **2 lanternes chaudes** suspendues de chaque côté, tonneaux en bois.
  3. **Étal de produits / fruits** (`X ≈ +1400, Y ≈ +1500`)
     - Emprise : `~3.5 m × 2.5 m`, structure bois avec auvent en toile beige, paniers et caisses de marchandises.
  4. **Étal marchand à bâche** (`X ≈ +900, Y ≈ +900`, près de la rive et du pied de l'escalier)
     - Emprise : `~3.0 m × 2.5 m`, structure bois légère avec bâche beige tendue et présentoir.
  5. **Props de place** : caisses en bois et baquet près de la barrière à cordes au sud-ouest de la place.

### Zone C — Quartier résidentiel et Canal (Rive Ouest)
Toutes les maisons reprennent l'architecture typique de *Naruto* rural : **colombages en bois brun foncé**, **murs en crépi beige/crème légèrement patiné**, **tuyaux d'évacuation métalliques extérieurs**, **clôtures en planches verticales en bois**, **fenêtres rondes ou à barreaux bois**.
1. **Maison Ouest-Sud (premier plan gauche)** (`X ≈ -900, Y ≈ -2700`)
   - Toit tuiles gris ardoise, 2 fenêtres rondes caractéristiques, tuyau de gouttière métallique, 3 jarres en terre cuite devant l'entrée, cour clôturée abritant un **petit cabanon en bois** au sud-ouest.
2. **Maison Ouest-Centre** (`X ≈ +800, Y ≈ -2700`)
   - Toit **tuiles terre cuite brune**, tuyau métallique vertical + petit boîtier mural (signature architecturale Naruto), massif fleuri devant la clôture.
   - À l'arrière-ouest (`Y ≈ -3800`) : **potager clôturé** en rangs de culture.
3. **Maison Ouest-Nord** (`X ≈ +2600, Y ≈ -2400`)
   - Toit tuiles gris ardoise, fenêtre ronde en pignon, située juste avant le **grand saule pleureur** marquant la jonction nord canal/rivière.
4. **Deux maisons en retrait (ruelle ouest)** (`X ≈ +1800, Y ≈ -4000` et `X ≈ +3200, Y ≈ -3800`, visibles sur les images 2 et 6)
   - L'une à toit gris ardoise, l'autre à toit terre cuite brune, donnant de la profondeur au quartier résidentiel.
5. **3 Passerelles en bois naturel** sur le canal (`~4.5 m × 1.8 m`, arche légère, garde-corps en bois brut non peint).

### Zone D — Sanctuaire sur la colline (Nord-Est)
1. **Escalier monumental en pierre (2 volées)** (`X ≈ +1800 → +3800, Y ≈ +1200 → +1800`)
   - Marches de pierre grise usées bordées de murets bas et de rochers moussus.
   - **Lanternes en pierre sculptées (*Tōrō*)** disposées symétriquement au pied, près du torii et en haut sur le parvis.
2. **Torii rouge laqué vieilli** (`X ≈ +2600, Y ≈ +1450`, à mi-hauteur de l'escalier)
   - Hauteur `~5.5 m`, bois verni rouge vermillon légèrement patiné assorti au pont central.
3. **Pavillon principal du sanctuaire** (`X ≈ +4500, Y ≈ +2200, Z ≈ +700`)
   - Emprise : `~11 m × 8 m`, posé sur une terrasse en dalles de pierre.
   - Architecture traditionnelle soignée : toiture courbe complexe en tuiles gris ardoise, charpente et piliers bois massifs, véranda surélevée avec garde-corps, escalier central court.
4. **Petit pavillon annexe / autel** (`X ≈ +4600, Y ≈ +1100, Z ≈ +680`, à gauche/ouest du pavillon principal)
   - Emprise : `~4.0 m × 3.5 m`, même style bois sombre et toit tuiles ardoise.
5. **Arbres repères du promontoire** : un grand arbre feuillu majestueux à gauche du sanctuaire, et de hauts cèdres japonais à droite et en arrière-plan.

### Zone E — Sortie Sud et Enveloppe naturelle
- Au sud du pont rouge (`X < -1500`), la rivière principale continue vers la vallée avec de légers rapides, longée à l'ouest par le chemin passant sous le portique en bois et à l'est par un sentier qui contourne l'auberge vers la forêt.
- Arrière-plan 360° : crêtes montagneuses successives couvertes de conifères et feuillus pour une ligne d'horizon continue sans coupure.

---

## 6. Liste des assets modulaires recommandés (UE5)

Pour accélérer la création et optimiser les performances (Nanite + Instanced Static Meshes) :

- **Architecture modulaire** :
  - Kit murs crépis beige / colombages bois (plein, fenêtre rectangulaire, fenêtre ronde, porte coulissante, angle).
  - Kit toitures tuiles japonaises (2 variantes de Material Instance : **Ardoise gris foncé** et **Terre cuite brune**) avec faîtières, avant-toits et tuiles courbes pour le sanctuaire.
  - Kit clôtures en planches verticales en bois (segment droit, angle, portillon) + barrière basse poteaux & corde.
  - Kit quais en pierres moussues + marches en pierre (escalier de quai et volées du sanctuaire).
- **Hero Assets (uniques)** :
  - Pont rouge central arqué (`SM_Bridge_RedCentral`)
  - Passerelle en bois naturel (`SM_Bridge_CanalWood`, instanciée ×3)
  - Torii rouge (`SM_Torii_Red`)
  - Portique bois sud (`SM_Gate_SouthWood`)
  - Auberge 2 étages (`BP_Building_Inn`)
  - Stand de ramen (`BP_Stall_Ramen`)
  - Pavillon principal du sanctuaire (`BP_Shrine_Main`) + Annexe (`BP_Shrine_Annex`)
- **Props & Habillage** :
  - Lanternes papier suspendues (emissive chaud + Point Light optionnelle)
  - Lanternes en pierre *Tōrō*
  - Rideaux *noren* bleu indigo (avec léger *World Position Offset* de vent)
  - Tabourets bois, bols de ramen, caisses en bois, tonneaux, jarres en céramique, paniers de produits, tuyaux métalliques muraux, cabanon bois, planches de potager.

---

## 7. Matériaux PBR stylisés, Eau et Éclairage (UE5)

### 7.1 Matériaux PBR stylisés
- **Approche** : textures peintes/semi-réalistes à faible bruit haute fréquence (lisibilité manga/JRPG) mais vrais canaux **BaseColor, Roughness, Normal, AO**.
- **Vertex Painting** sur les quais, escaliers et dalles :
  - Canal R : mousse verte dans les interstices et bases humides.
  - Canal G : assombrissement + baisse de roughness (`0.15`–`0.25`) sur les `40 cm` au-dessus de la ligne d'eau.
- **Palette clé** :
  - Vermillon patiné (pont + torii) : `#A83226` à `#C44332`
  - Tuiles ardoise : `#3B424A` avec touches de mousse `#4E6238`
  - Tuiles terre cuite : `#8B4F37`
  - Crépis beige : `#D6C7A9`
  - Bois structures : `#5B402D` à `#73523A`
  - Eau turquoise : absorption peu profonde `#2C8E9B`, profondeur `#164F5E`

### 7.2 Shader d'eau (`SingleLayerWater`)
- **Transparence** élevée pour voir les galets et cailloux posés sur le lit de la rivière et du canal.
- **Réfraction** douce (`IOR ~ 1.33`), double défilement de normal maps suivant la direction de la spline de courant.
- **Écume blanche** générée via *Distance to Nearest Surface* autour des rochers immergés et des berges + légers rapides dans les zones plus pentues.
- **Spéculaire** vif pour capter les reflets dorés du soleil de fin d'après-midi.

### 7.3 Éclairage Lumen, Ciel et Post-Process
- **Soleil (`DirectionalLight`)** : fin d'après-midi lumineuse, azimut Sud-Ouest / Ouest-Sud-Ouest (cohérent avec les rayons chauds frappant la falaise nord-est et le sanctuaire), élévation `~28°–35°`, température `~4800K–5200K`, intensité `~8–10 lux`, *Volumetric Scattering Intensity* `~1.5` pour de légers rayons de lumière dans les arbres.
- **Ciel (`SkyAtmosphere` + `SkyLight` Real-Time Capture + `VolumetricCloud`)** : ciel bleu clair lumineux, gros nuages blancs volumétriques légèrement dorés sur les bords.
- **Brouillard (`ExponentialHeightFog`)** : brume atmosphérique légère à dominante bleu-doré (`Fog Density` faible, *Start Distance* `~3500 cm`) afin de détacher les plans de montagnes lointaines sans ternir le village.
- **Lumières locales** : `PointLight` chaudes (`2700K–3000K`, faible rayon `250–400 cm`, sans ombres lourdes si besoin de perf) dans les lanternes de l'auberge, du stand de ramen et l'intérieur de l'auberge.
- **Post-Process Volume (Unbound)** :
  - Lumen GI & Lumen Reflections actifs.
  - Exposition verrouillée/douce (`EV100` stable) pour éviter les variations brusques entre zones d'ombre et soleil.
  - Color Grading : légère vibrance sur les verts, le turquoise et le vermillon, ombres légèrement refroidies (bleu-vert doux) pour rappeler la direction artistique anime/JRPG.

### 7.4 Végétation (Foliage / PCG)
- **Arbres** : cèdres japonais élancés (flancs de colline et fond de vallée), arbres feuillus à houppiers denses (style Pays du Feu), **1 saule pleureur unique** en repère visuel au nord de la rive ouest.
- **Sol** : touffes d'herbe stylisée le long des chemins de terre, entre les dalles de la place et au sommet des murets de berge, buissons fleuris près des clôtures, roseaux discrets au bord de l'eau.

---

## 8. Plan de construction recommandé dans UE5

1. **Landscape & Splines d'eau** : sculpter la vallée, la colline du sanctuaire (`+7 m`), le lit de la rivière principale et du canal ouest en se calant sur [`02_topdown_layout.jpg`](./references/02_topdown_layout.jpg).
2. **Blockout (Greybox)** : poser les volumes exacts du pont rouge, des 3 passerelles, de l'auberge, du stand de ramen, des 2 étals, des 5 maisons ouest, de l'escalier, du torii et du sanctuaire.
3. **Validation des 6 caméras** : placer 6 `CineCameraActor` correspondant aux 6 images de `references/` et vérifier les lignes de vue, proportions et silhouettes avant de détailler.
4. **Remplacement modulaire & Water Shader** : appliquer les kits architecturaux, quais empierrés, dallage de la place et shader `SingleLayerWater`.
5. **Foliage, Props & Micro-détails** : ajouter clôtures, lanternes, noren, jarres, caisses, potager, saule pleureur, cèdres, herbes et rochers moussus.
6. **Lighting Lumen & Polish** : régler le soleil doré de fin d'après-midi, la brume atmosphérique, les lumières chaudes des lanternes et le Post-Process Volume.
