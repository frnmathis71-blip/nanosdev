# Direction Artistique & Technique — « Thème Manga × Rendu Réaliste UE5 » (Serveur RP *Jujutsu Kaisen* sur nanos world)

Ce document définit **exactement** le rendu cible dans **Unreal Engine 5** pour que Claude (et les développeurs/artistes) traduise fidèlement l'univers manga (*Jujutsu Kaisen* / villages et forêts japonaises) en un **rendu 3D réaliste temps réel** optimisé pour un **serveur RP multijoueur sur nanos world**.

---

## 1. Principe fondamental : « Architecture Manga, Matières & Lumière Réalistes UE5 »

> **À éviter absolument** : cel-shading plat, contours noirs 2D (*outlines*), brume peinte façon film d'animation, textures lissées « dessin ».  
> **À viser** : esthétique réaliste temps réel à la *Ghost of Tsushima* / *Rise of the Ronin* / *Final Fantasy VII Rebirth* / démonstrations Japon photoréaliste sous UE5 — où **les lieux, proportions dramatiques, couleurs d'accent et points de repère viennent du manga**, mais **chaque surface, arbre, rocher, eau et lumière obéit au PBR réaliste d'Unreal Engine 5**.

| Dimension | Héritage Manga (*Jujutsu Kaisen*) | Traduction Réaliste UE5 |
|---|---|---|
| **Architecture & Lieux** | École d'Exorcisme cachée dans les cèdres, village rural à canaux, monolithes scellés (*shimenawa*), torii, estrade de réunion, terrain d'entraînement | Bois de cèdre vieilli haute résolution, tuiles céramiques individuelles avec mousse, crépis à micro-fissures, pierre taillée humide (Quixel Megascans / Fab PBR) |
| **Proportions & Relief** | Verticalité marquée, cèdres monumentaux (`25–45 m`), falaises escarpées, ponts et escaliers très lisibles | *Landscape* UE5 + kits de falaises rocheuses modulaires **Nanite**, vrais volumes praticables en gameplay et parkour |
| **Palette & Accents** | Contrastes forts et repères immédiats (vermillon des torii/ponts, érables rouge-orangé, turquoise de l'eau, indigo des *noren*) | Valeurs d'albédo physiquement plausibles (pas de couleurs néon saturées), contraste porté par la lumière naturelle **Lumen** et la rugosité (*Roughness*) réaliste |
| **Éclairage & Atmosphère** | Fin d'après-midi lumineuse, rayons de soleil dans les cèdres, brume légère dans les vallées | `DirectionalLight` physique + `SkyAtmosphere` + `VolumetricCloud` + `ExponentialHeightFog` subtil (pas de brouillard peint excessif qui écrase la visibilité gameplay) |
| **VFX (Énergie Occulte)** | Auras sombres/bleues/rouges très graphiques, *Rayon Noir*, techniques maudites | Niagara stylisé-graphique qui contraste volontairement sur le décor réaliste (selon la méthode couches/masques/overlay 50 % + émission locale propre) |

---

## 2. Paramètres de Rendu UE5 cibles (Temps réel RP)

### 2.1 Éclairage & Ciel (Lumen réaliste)
- **`DirectionalLight` (Soleil)** :
  - Intensité : `8.0` à `10.0 lux` (physique, évite de brûler les blancs).
  - Température : `5200K`–`5600K` (lumière naturelle chaude de fin d'après-midi, pas orange artificiel).
  - Angle source : `0.53°`–`1.2°` (ombres réalistes légèrement adoucies).
  - *Cast Volumetric Shadow* : activé, `Volumetric Scattering Intensity` modéré (`0.6`–`1.0`) pour des rayons de soleil crédibles sous les arbres sans voiler l'image.
- **`SkyAtmosphere` + `SkyLight`** :
  - `SkyLight` en *Real Time Capture*, rebond **Lumen Global Illumination** actif.
- **`ExponentialHeightFog`** :
  - *Volumetric Fog* léger, *Start Distance* `~3000–4500 cm`, densité faible (`0.008`–`0.015`) pour détacher les montagnes lointaines tout en gardant un premier plan net et réaliste.
- **`PostProcessVolume` (Unbound)** :
  - *Auto Exposure* : plage serrée (`Min EV100 = 0.0`, `Max EV100 = 1.5`) afin d'éviter l'aveuglement brutal en sortant de l'école vers le campus.
  - *Bloom* : intensité faible (`0.35`–`0.5`) pour garder des textures réalistes nettes (et réserver le glow aux lanternes et VFX d'Énergie Occulte).
  - *Color Grading* : ACES Filmic standard, très légère augmentation du contraste (`1.03`), saturation quasi neutre (`1.02`–`1.05`).

### 2.2 Matériaux PBR réalistes (Quixel Megascans / Fab / Master Materials)
- **BaseColor / Albedo** : respect strict de la plage PBR (`30–240 sRGB`, aucun noir pur ni blanc pur).
- **Roughness riche** : c'est la variation de *Roughness* qui donne le réalisme UE5 (pierres humides `0.15–0.25` près de la rivière/cascade, bois sec `0.65–0.85`, tuiles légèrement satinées `0.40–0.55`, terre battue `0.85–0.95`).
- **Vertex Paint / RVT (Runtime Virtual Texture)** :
  - Mélange sol ↔ rochers ↔ racines via *Runtime Virtual Texturing* (supprime les coupures nettes artificielles entre les meshes de falaises/arbres et le Landscape).
  - *Vertex Painting* sur murs, ponts et quais : couche mousse verte dans les zones ombragées + assombrissement humide près de l'eau.
- **Eau (`SingleLayerWater`)** :
  - Transparence réaliste laissant voir le lit de galets, réfraction physique (`IOR = 1.33`), double normal map animée dans le sens du courant, écume générée via *Distance Fields* autour des rochers et au pied des cascades.

---

## 3. Contraintes spécifiques Serveur RP **nanos world** (60 FPS multi-joueurs)

Un serveur RP accueille des dizaines de joueurs simultanés, des véhicules/effets et de longues sessions dans les mêmes lieux. La map doit être **belle ET jouable** :

1. **Lisibilité RP & Navigation** :
   - Garder des **lignes de vue propres** sur les zones de rassemblement (place commerçante du village, estrade de l'école, terrain d'entraînement, clairières de la forêt).
   - Chaque zone RP clé possède au moins **2 accès** (principal + contournement/verticalité) pour éviter les goulets d'étranglement.
2. **Budget Performance UE5 / nanos world** :
   - **Nanite** activé sur les falaises, rochers, architecture statique, ponts et troncs d'arbres (et sur le feuillage si UE 5.3+ avec masques propres, sinon **LODs + Impostors** agressifs à longue distance).
   - **HLODs / World Partition** : découpage propre par cellules (`Village`, `Sentier`, `École`, `Forêt Ouest/Nord/Est`) afin de ne pas charger les intérieurs détaillés de l'école depuis le village.
   - **Lumières dynamiques locales** (lanternes du village et de l'école) : portée courte (`250–400 cm`), *Cast Shadows* désactivé sur les petites lanternes secondaires, *Max Draw Distance* configuré (`~3500–5000 cm`).
   - **Collisions simples** : collisions complexes désactivées sur le feuillage et les petits props décoratifs ; rampes lisses sur tous les escaliers et ouvertures de portes intérieures `≥ 150 × 220 cm` (voir [`MOVEMENT_SPEC.md`](./MOVEMENT_SPEC.md)).

---

## 4. Utilisation des références visuelles avec Claude

Les images du dépôt servent **deux rôles complémentaires** pour Claude :
1. **Implantation, proportions, architecture et points de repère** : les 15 vues du village, du chemin et de l'école (`map/references/` et `map/school/references/`) fixent la **géographie exacte, les coordonnées, les hauteurs et le thème manga**.
2. **Rendu réaliste UE5 & Assets modulaires** : appliquer systématiquement les règles PBR/Lumen/Nanite de ce document (`ART_DIRECTION_UE5.md`) ainsi que les références réalistes de forêt et d'arbres (`map/forest/`) pour que le résultat final dans Unreal Engine 5 soit un **vrai environnement temps réel réaliste** et non une illustration stylisée.
