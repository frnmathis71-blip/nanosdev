# École d'Exorcisme (Jujutsu Kaisen) & Chemin de liaison — Spécification UE5

Ce document complète [`../MAP_SPEC.md`](../MAP_SPEC.md) (village rural *Naruto*) et décrit la **liaison géographique continue** ainsi que le **campus complet (extérieurs + intérieurs)** de l'**École d'Exorcisme** inspirée de *Jujutsu Kaisen* (esthétique *Tokyo Jujutsu High*), dans exactement la même direction artistique **3D stylisée semi-réaliste Unreal Engine 5** (AAA manga/JRPG, matériaux PBR patinés, éclairage **Lumen** doré de fin d'après-midi, zéro personnage).

---

## 1. Index des 9 images de référence (`map/school/references/`)

| # | Fichier | Angle / Caméra | Rôle principal dans UE5 |
|---|---|---|---|
| 1 | [`references/01_connecting_path_overview.jpg`](./references/01_connecting_path_overview.jpg) | Vue aérienne macro Village ↔ Chemin ↔ École | **Plan directeur de raccordement** : montre l'altitude relative entre le village (bas-gauche), le chemin en lacet avec pont de pierre/cascade/torii (centre) et le campus perché sur le plateau (haut-droite) |
| 2 | [`references/02_connecting_path_ground.jpg`](./references/02_connecting_path_ground.jpg) | Hauteur joueur devant le pont de pierre du sentier | Détail à échelle humaine du pont arqué en pierre, de la cascade, des marches moussues, du torii en bois sombre et de la vue ascendante vers l'école |
| 3 | [`references/03_school_campus_aerial.jpg`](./references/03_school_campus_aerial.jpg) | Aérienne 3/4 globale du campus de l'école | Volumes 3D, terrasses en gradins, toitures courbes, cèdres géants et falaises |
| 4 | [`references/04_school_campus_topdown.jpg`](./references/04_school_campus_topdown.jpg) | Plan de dessus quasi vertical (**Nord en haut**) | **Carte maîtresse X/Y du campus** : empreintes exactes des bâtiments, murs d'enceinte, terrain d'entraînement, place de réunion et estrade |
| 5 | [`references/05_school_training_ground.jpg`](./references/05_school_training_ground.jpg) | Hauteur joueur — Terrain d'entraînement (→ Nord-Ouest) | Détail de l'arène en terre battue (marquage blanc carré + cercle), râteliers d'armes, poteaux de frappe, panneau et pavillon dojo ouvert |
| 6 | [`references/06_school_assembly_stage.jpg`](./references/06_school_assembly_stage.jpg) | Hauteur joueur — Place de réunion & Estrade (→ Nord-Nord-Est) | Détail du dallage géométrique, de l'estrade en bois (3 escaliers, pupitre, auvent à tuiles) et de la façade du bâtiment principal derrière |
| 7 | [`references/07_interior_corridor.jpg`](./references/07_interior_corridor.jpg) | Hauteur joueur — Couloir principal intérieur | **Jonction Extérieur ↔ Intérieur** : véranda (*engawa*) donnant sur l'estrade à gauche, portes coulissantes de classe à droite, double porte vers le bureau du directeur au fond, escalier d'étage |
| 8 | [`references/08_interior_classroom.jpg`](./references/08_interior_classroom.jpg) | Hauteur joueur — Salle de classe | Détail complet de la classe : tableau vert à tracés de barrières, estrade professeur, bureaux/chaises en bois, étagères, lanternes suspendues et grandes baies sur la véranda |
| 9 | [`references/09_interior_principal_office.jpg`](./references/09_interior_principal_office.jpg) | Hauteur joueur — Bureau du directeur | Détail complet du bureau : sol en tatamis, estrade basse (*jōdan*) avec bureau massif sculpté, *tokonoma* (rouleau + bonsaï), bibliothèques, table basse + *zabuton* et portes *shoji* sur la véranda |

---

## 2. Raccordement géographique avec le village (`World Coordinates` UE5)

On conserve le **même repère monde** que dans [`../MAP_SPEC.md`](../MAP_SPEC.md) (`1 m = 100 cm`, `+X = Nord`, `+Y = Est`, `+Z = Haut`, origine `(0, 0, 0)` = Pont Rouge Central du village) :

### Parcours continu du chemin de liaison (~`130 m` à `160 m` de dénivelé doux praticable à pied)
1. **Départ côté village** (`X ≈ -900, Y ≈ +3000, Z = 0`) :
   - Le chemin en terre prolonge directement le passage longeant le côté sud-est de l'**Auberge à 2 étages** (visible sur [`01_connecting_path_overview.jpg`](./references/01_connecting_path_overview.jpg)).
2. **Pont arqué en pierre & Cascade de montagne** (`X ≈ -1100, Y ≈ +4800, Z ≈ +50`) :
   - Largeur du chemin `~3.5 m` à `4.0 m`, bordé de barrières basses en bois brut et de **lanternes en pierre moussues (*Tōrō*)** aux culées du pont.
   - Le pont arqué en pierres taillées moussues franchit un **torrent turquoise** qui chute en **cascade** depuis la falaise nord-est pour rejoindre la rivière principale du village en aval.
3. **Escalier courbe en pierre & Torii en bois sombre** (`X ≈ +200, Y ≈ +6200, Z ≈ +650`) :
   - Juste après le pont, le chemin monte par une volée courbe de larges marches en pierre usée le long de la paroi rocheuse.
   - Un **torii traditionnel en bois sombre vieilli** (`hauteur ~5.2 m`) marque la frontière sacrée / l'entrée du domaine de l'école au sommet de cette première montée, juste au-dessus de la cascade.
4. **Lacet supérieur de falaise** (`X ≈ +1200 → +2600, Y ≈ +5600 → +4800, Z ≈ +650 → +1400`) :
   - Le sentier effectue un virage en épingle vers le nord-ouest, longeant la falaise boisée de grands cèdres derrière un garde-corps rustique en bois, jusqu'au pied de l'escalier monumental de l'école.
5. **Arrivée au portail de l'école** (`X ≈ +3200, Y ≈ +5200, Z ≈ +1900`) :
   - Large escalier droit en pierre moussue (`~15–18 marches`, dénivelé `+4.5 à +5 m`) encadré de lanternes *tōrō*, débouchant sous le grand **portail d'entrée couvert en bois et tuiles ardoise**.

---

## 3. Plan des extérieurs du campus de l'École d'Exorcisme

Le campus est aménagé sur un plateau montagneux en **3 terrasses** (emprise utile ~`85 m × 70 m`, décalage d'altitude entre parvis bas et bâtiment principal `~+3.5 m`) :

### 3.1 Portail d'entrée et Parvis central (`Z ≈ +1900 cm`)
- **Mur d'enceinte** : maçonnerie épaisse en blocs de pierre grise moussue (`hauteur ~1.5–1.8 m` côté cour, soutenant les falaises côté extérieur).
- **Portail principal (`SM_School_MainGate`)** : double battant bois sombre ouvert, toiture japonaise en tuiles gris ardoise encadrée de murs crépis bas avec tuiles de chaperon.
- **Parvis en terre battue** : distribue directement :
  - à gauche (Ouest) : petit escalier de pierre (5–6 marches) vers le **Terrain d'entraînement** ;
  - à droite (Est/Sud-Est) : accès de plain-pied vers la **Place de réunion & Estrade** ;
  - droit devant (Nord) : grand escalier central en pierre (`~12 marches`) flanqué de lanternes *tōrō* vers le **Bâtiment Principal**.

### 3.2 Terrain d'entraînement extérieur (`Terrasse Ouest`, `Z ≈ +2000 cm`)
- **Emprise** : ~`26 m × 20 m`, sol plat en **terre battue et gravier fin** (très lisible pour les combats gameplay).
- **Arène centrale** : grand carré tracé à la chaux blanche (`~13 m × 13 m`) avec double bordure et **cercle central** (`diamètre ~4.5 m`).
- **Pavillon dojo ouvert (Nord-Ouest)** : `~11 m × 5.5 m`, toit en tuiles gris ardoise, plateforme bois surélevée (`+0.6 m`), escalier central en bois, ouvert sur l'arène (zone de repos / observation).
- **Équipements & Props** :
  - Râteliers d'armes en bois le long des murets ouest et est (bâtons *bō*, *bokken* en bois, lances/*naginata* d'entraînement).
  - Poteaux de frappe en bois cerclés de corde (*makiwara* / mannequins rustiques).
  - Panneau d'affichage en bois couvert d'un petit auvent à l'ouest.
  - Vue dégagée par-dessus le muret ouest vers la vallée brumeuse et les cèdres géants.

### 3.3 Place de réunion de l'école & Estrade (`Terrasse Sud-Est`, `Z ≈ +1900 cm`)
- **Place pavée** : ~`24 m × 18 m`, dallage géométrique en pierres grises rectangulaires découpé en grandes zones de rassemblement séparées par des allées franches, avec herbe fine dans les bordures.
- **Estrade cérémonielle (`BP_School_Estrade`)** (adossée au mur de soutènement nord de la place) :
  - Plateforme surélevée en bois sombre (`~9.5 m` de large × `6.5 m` de profondeur, hauteur `+1.15 m`) entourée de garde-corps en bois mouluré.
  - **3 accès** : large escalier frontal en bois au centre + 2 escaliers latéraux (gauche et droite).
  - **Pupitre / Lutrin en bois** centré sur le devant de la scène.
  - **Auvent traditionnel** : toiture à pignon en tuiles gris ardoise portée par 4 piliers bois massifs avec fond en boiserie sombre, abritant la moitié arrière de l'estrade.
- **Mobilier périphérique** : bancs en bois et panneau en bois le long du muret est.

### 3.4 Bâtiment Principal (Extérieur — `Terrasse Nord`, `Z ≈ +2250 cm`)
- **Plan en U/L dissymétrique** (~`36 m` de façade × `22 m` de profondeur), 2 étages, architecture japonaise traditionnelle de temple-école (*Tokyo Jujutsu High*) :
  - **Aile Ouest / Centrale** : salles de classe et couloirs principaux bordés d'une **véranda couverte (*engawa*)** au RDC et d'un balcon filant à l'étage.
  - **Aile Est en pignon proéminent (+ petite annexe latérale)** : **Bureau du Directeur** et bureaux administratifs.
  - **Matériaux** : bois de cèdre brun foncé vieilli, crépi beige patiné, fenêtres coulissantes à croisillons bois, lanternes suspendues sous les avant-toits, toitures courbes en tuiles gris ardoise.
  - **Repères naturels** : cèdres géants centenaires encadrant l'ouest et l'est du bâtiment, falaises rocheuses boisées juste derrière au nord.

---

## 4. Plan des intérieurs jouables (Transition fluide sans chargement)

Les intérieurs sont conçus pour s'emboîter **directement dans la géométrie du bâtiment principal** (mêmes ouvertures, même *engawa* visible par les fenêtres, même orientation du soleil) afin de permettre une exploration continue dans UE5 :

### 4.1 Couloir principal (`07_interior_corridor.jpg`)
- **Emplacement** : longe la façade sud du corps central au rez-de-chaussée (accès depuis le haut du grand escalier de cour).
- **Dimensions** : ~`20 m` de long × `4.5 m` de large × `3.4 m` sous poutres.
- **Agencement** :
  - **Côté Sud (gauche sur l'image)** : succession de hautes portes-fenêtres coulissantes à croisillons ouvrant sur la véranda (*engawa*), avec vue directe sur l'estrade extérieure et les cèdres.
  - **Côté Nord (droite sur l'image)** : murs crépis à soubassement bois, plaques de salles en bois et portes coulissantes menant aux **salles de classe**, plus un **escalier bois** montant vers le 2e étage.
  - **Extrémité Est (fond du couloir)** : double porte monumentale en bois sombre flanquée de **2 lanternes de sol *andon*** donnant accès à l'aile du **Bureau du Directeur**.
- **Ambiance** : parquet bois sombre poli, poutres apparentes en cèdre, 3–4 lanternes suspendues chaudes, rayons solaires obliques traversant les croisillons.

### 4.2 Salle de classe (`08_interior_classroom.jpg`)
- **Emplacement** : aile Ouest/Centrale (accessible depuis le couloir principal par les portes coulissantes côté droit et donnant côté gauche sur la véranda ouest face aux cèdres géants).
- **Dimensions** : ~`10.5 m × 7.5 m × 3.4 m`.
- **Agencement & Props** :
  - **Mur avant** : grand tableau vert ardoise encadré de bois (craies, brosse, discrets schémas géométriques de barrières/cercles d'exorcisme à la craie — sans texte lisible), posé au-dessus d'une estrade basse en bois avec pupitre professeur, encadré d'un rouleau suspendu à gauche et d'une pendule murale bois à droite.
  - **Zone élèves** : 9 bureaux et chaises en bois traditionnel répartis en 3 rangées compactes espacées (cahiers/livres fermés ou ouverts posés sur quelques tables).
  - **Mur gauche** : grandes baies coulissantes à croisillons bois ouvertes sur le balcon/véranda (*engawa*) et la vallée boisée.
  - **Mur droit** : portes coulissantes vers le couloir + bibliothèque basse/haute en bois garnie de parchemins roulés, vieux livres, coffrets bois et objets d'étude.
  - **Éclairage** : 4 lanternes bois suspendues + rayons solaires dorés rasants avec particules de poussière (*Niagara*).

### 4.3 Bureau du Directeur (`09_interior_principal_office.jpg`)
- **Emplacement** : rez-de-chaussée de l'aile Est proéminente (accessible au bout du couloir principal, avec portes *shoji* donnant sur la véranda latérale).
- **Dimensions** : ~`11.5 m × 8.5 m × 3.6 m` (charpente bois apparente plus haute et solennelle).
- **Agencement & Props** :
  - **Sol** : **tatamis** tressés vert-doré bordés de tissu indigo foncé, avec une **estrade basse surélevée (*jōdan*, `+18 cm`)** sur toute la largeur du fond de la pièce.
  - **Poste du directeur (sur le *jōdan*)** : grand bureau massif sculpté en bois sombre, fauteuil haut en bois et cuir capitonné, lampe de bureau chaude en papier, parchemins roulés, porte-pinceaux/pierre à encre, livres reliés, service à thé.
  - **Alcôve *Tokonoma* (derrière le bureau)** : rouleau suspendu à l'encre de Chine (paysage de montagnes, sans texte) + bonsaï de pin dans un vase sombre.
  - **Bibliothèques latérales encastrées** : grimoires anciens, casiers en croisillons pour parchemins, coffres laqués scellés et quelques petites figurines artisanales discrètes en bois/tissu (clin d'œil à l'univers *Jujutsu Kaisen*).
  - **Paravent bois sculpté** à gauche du bureau + fenêtres *shoji* hautes.
  - **Coin réception (premier plan bas-gauche)** : table basse en bois sombre avec plateau à thé, entourée de **4 coussins de sol (*zabuton*) bleu indigo**, éclairée par des lanternes de sol *andon* près des portes *shoji* entrouvertes sur la véranda.

---

## 5. Direction technique UE5 (Intérieurs + Extérieurs)

- **Cohérence visuelle avec le village** : réutiliser les mêmes Master Materials (tuiles ardoise moussues, bois cèdre vieilli, crépis beige, pierre moussue, `SingleLayerWater` pour le torrent/cascade, même DirectionalLight & SkyAtmosphere).
- **Lumen Intérieur / Extérieur** :
  - Activer **Hardware Ray Tracing** (ou Lumen Software haute précision) et ajouter des **Portals / RectLights** doux aux grandes baies si besoin pour obtenir un rebond lumineux chaud et propre sans bruit sur le crépi et les tatamis.
  - Ajouter un léger système **Niagara** de grains de poussière dorés dans les rayons de lumière de la salle de classe, du couloir et du bureau du directeur.
  - Lanternes suspendues et *andon* : `Emissive` chaud (`2700K`) + `PointLight` faible portée (`250–350 cm`, ombres désactivées sur les lumières secondaires pour la performance).
- **World Partition / Streaming** :
  - La carte unifiée (Village + Chemin de montagne + Campus École + Intérieurs) s'organise idéalement en **World Partition** avec 3 cellules logiques : `Cell_Village`, `Cell_MountainTrail`, `Cell_JujutsuSchool` (+ sous-niveau ou streaming léger pour les props intérieurs).
- **Collisions gameplay (compatibilité nanos world — cf. [`../../docs/MOVEMENT_SPEC.md`](../../docs/MOVEMENT_SPEC.md))** :
  - **Escaliers lisses** : placer une rampe de collision invisible inclinée sur tous les escaliers (sentier de la cascade, grand escalier d'entrée, escalier du bâtiment principal, marches de l'estrade, escalier intérieur) afin d'éviter le tremblement de la caméra TPS.
  - **Portes intérieures** : prévoir une ouverture libre minimale de **`150 cm` de large × `220 cm` de haut** sur toutes les portes coulissantes (*shoji/fusuma*) pour le passage fluide de la capsule `Character`.
  - **Murets franchissables (*Vault*)** : garder les murets du terrain d'entraînement et les rambardes basses dans la plage **`80`–`150 cm`** avec collision simple propre.

---

## 6. Ordre de construction recommandé dans UE5

1. **Landscape unifié & Raccordement** : prolonger le terrain du village vers l'est/nord-est jusqu'au plateau de l'école (`+19 m`), sculpter la falaise de la cascade et le chemin en lacet d'après [`01_connecting_path_overview.jpg`](./references/01_connecting_path_overview.jpg).
2. **Blockout Campus & Intérieurs** : poser les 3 terrasses, le portail, le terrain d'entraînement, l'estrade, l'enveloppe du bâtiment principal et les volumes intérieurs alignés sur [`04_school_campus_topdown.jpg`](./references/04_school_campus_topdown.jpg).
3. **Validation des 9 caméras** : placer 9 `CineCameraActor` calés sur les 9 images de `map/school/references/` afin de vérifier l'échelle, la pente du sentier et les lignes de vue depuis les fenêtres intérieures.
4. **Architecture modulaire & Props** : habiller le pont de pierre, le torii bois, les râteliers d'armes, le pavillon dojo, l'estrade, puis les 3 pièces intérieures (couloir, classe, bureau du directeur).
5. **Cascade, Foliage & Lumen Polish** : configurer la cascade Niagara + torrent `SingleLayerWater`, les cèdres géants, la brume de vallée et le calibrage exposition extérieure ↔ intérieure.
