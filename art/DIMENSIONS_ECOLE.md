# Dimensions de l'école (modèles finaux)

Référence pour le blockout, mise à jour après la refonte du bâtiment principal en temple sur pilotis. Unités Unreal : X nord, Y est, Z haut ; positions en cm (celles du blockout, `blockout/dimensions.md`), dimensions en m. Façade d'entrée vers −X (sud) pour tous les bâtiments.

**Pivots** : bâtiment principal au centre de l'emprise, Z = sol du rez-de-chaussée ; tous les autres bâtiments au centre de l'emprise, Z = sol du terrain (leur plancher est surélevé d'environ 0,6 à 1 m sur un socle de pierre, avec marches) ; plateforme sur piliers au pied des piliers.

## Bâtiment principal : SM_School_Main

- Pivot (22000, 23000, 6950), lacet 0. La terrasse (Z 6900) est à −0,50 m sous le sol du rez-de-chaussée : marches de pierre devant chaque porte.
- Rez-de-chaussée : soubassement de pierre X ±27, Y ±39 m (54 × 78), socle débordant jusqu'à ±28,2 / ±40,2. Portes : façade sud (−X) Y 0 (6 m, entrée principale) et Y ±20 ; façade nord Y 0 ; façades est et ouest X −13.
- Niveaux 1 à 4 (planchers 4,2 / 8,4 / 12,6 / 16,8 m) : corps en retrait X ±24, Y ±36, galeries ouvertes jusqu'à la ligne des piliers (±27 / ±39), 13 × 19 piliers en façade.
- Niveau 5 (plancher 21,0 m) : murs à l'aplomb des piliers, balcon périphérique jusqu'à X ±29,5, Y ±41,5. Haut des murs 25,2 m.
- Toit irimoya : débord jusqu'à environ ±30,7 / ±42,7 m, faîtage vers 40.1 m, deux pignons avant (chidori-hafu) sur le pan sud.
- Boîte englobante totale : 61.4 × 85.4 × 40.1 m (X × Y × haut).
- Sous-sols : −1 (sol −4,2 m) et −2 (sol −8,4 m), emprise X ±24,3, Y ±36,3 m sous le bâtiment ; dalle de couverture de −1,2 à −0,6 m.
- Accès aux sous-sols : par l'intérieur uniquement, deux volées droites superposées dans le hall central (X local −3,36..3,36 ; couloirs Y −5,6..−2,1 et 2,1..5,6), du −2 au niveau 5.
- **Terrain** : creuser le Landscape (Landscape Hole ou masque de visibilité) sous toute l'emprise du rez-de-chaussée, monde X 19300..24700, Y 19100..26900, sinon la terrasse (Z 6900) recouvre les trémies d'escalier du rez-de-chaussée.

Programme : RDC 3 salles de cours et laboratoire ; 1er salle des professeurs, bureau du directeur, infirmerie, salle de réunion ; 2e archives, salle des poupées, bibliothèque des techniques, salle de méditation ; 3e dojo intérieur et salle d'entraînement ; 4e grande salle libre ; 5e salle de cérémonie. Sous-sol −1 : caves, chambre scellée, salle d'entraînement souterraine. Sous-sol −2 : morgue, salle de confinement, cachots, salle des rituels.

## Tous les bâtiments de l'école

| Libellé | Asset | Murs X × Y (m) | Position X / Y / Z (cm) | Niveaux | Boîte englobante X × Y × haut (m) |
|---|---|---|---|---|---|
| Bâtiment principal (temple) | SM_School_Main (+ _Furniture) | 54 × 78 (RDC) ; étages 48 × 72 | 22000 / 23000 / 6950 | 6 × 4,20 m + 2 sous-sols | 61.4 × 85.4 × 40.1 |
| Plateforme sur piliers | SM_School_Butai | 32 × 140 | 17400 / 23000 / 6000 | plancher à +9,0 m | 32.6 × 140.6 × 10.1 |
| Dortoir garçons | SM_School_Dorm (+ _Furniture) | 16 × 44 | 23200 / 12600 / 6900 | 2 × 4,20 m | 19.0 × 47.0 × 13.4 |
| Dortoir filles | SM_School_Dorm (+ _Furniture) | 16 × 44 | 27600 / 12600 / 6900 | 2 × 4,20 m | 19.0 × 47.0 × 13.4 |
| Gymnase / dojo couvert | SM_School_Gym | 26 × 36 | 32800 / 13800 / 6900 | 8,20 m | 32.7 × 42.7 × 18.2 |
| Réfectoire | SM_School_Refectory (+ _Furniture) | 20 × 36 | 29000 / 23000 / 6900 | 6,00 m | 26.7 × 42.7 × 14.4 |
| Bibliothèque | SM_School_Library (+ _Furniture) | 22 × 30 | 33600 / 23000 / 6900 | 2 × 4,50 m (galerie) | 28.7 × 36.7 × 17.9 |
| Salle du conseil | SM_School_Council | 20 × 28 | 27600 / 37600 / 6900 | 6,50 m | 26.7 × 34.7 × 14.9 |
| Logements des professeurs | SM_School_TeacherHouse (+ _Furniture) | 14 × 26 | 32800 / 36400 / 6900 | 2 × 4,20 m | 17.0 × 29.0 × 12.9 |
| Sanctuaire des barrières | SM_School_BarrierShrine | 14 × 18 | 37600 / 23000 / 6900 | 6,00 m | 20.6 × 24.6 × 12.7 |
| Réserve d'armes maudites | SM_School_Storehouse | 10 × 12 | 36600 / 41800 / 6900 | kura | 11.9 × 13.7 × 11.2 |
| Archives scellées | SM_School_Storehouse | 10 × 12 | 36600 / 45000 / 6900 | kura | 11.9 × 13.7 × 11.2 |
| Pagode | SM_School_Pagoda | 15 × 15 | 13200 / 31800 / 6000 | 5 étages | 17.4 × 15.0 × 35.3 |

Les halls gardent leurs positions du blockout. Leur boîte englobante dépasse un peu celle du blockout, à cause de la véranda (1,5 m) et des débords de toit ; les écarts entre bâtiments restent de plus de 20 m.
