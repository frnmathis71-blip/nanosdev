# Gabarits du blockout (map VillageFeu_J1)

Généré depuis le générateur procédural (Scripts/village/gen, manifest.json). Unités Unreal : X vers le nord, Y vers l'est, Z vers le haut, en centimètres ; origine au pont rouge du village. Les emprises sont en mètres, mesurées sur les maillages (boîte englobante, toits et débords compris).

**Pivots** : sauf mention contraire, pivot au centre de l'emprise au sol, au niveau du sol fini (Z = sol du rez-de-chaussée). Les assets placés en 0 / 0 / 0 (dallages, clôtures, terrain, cours de l'école, plateforme sur piliers, pont couvert) sont en coordonnées monde : leur position est celle de la ligne du tableau. Façade d'entrée vers −X (sud) pour tous les bâtiments de l'école.

## Repères généraux

| Élément | Valeur |
|---|---|
| Village (terrain d'origine) | X −7500..10500, Y −7000..6500, sol ≈ 0 |
| Monde étendu | X −7500..47000, Y −7000..57000 |
| Chemin de montagne | 478 m, de (−300, 3100, 0) derrière l'auberge à (8500, 23000, 6000) devant le portail ; pentes 5 à 16 % |
| Pont de pierre (devant la cascade) | X = −200, tablier de Y 7250 à 8150 (9 m de long), 3,9 m de passage entre parapets |
| Torii sombre | (1300, 8950, 650), lacet 18,4° |
| Campus | X 8000..40000 (320 m), Y 9500..49500 (400 m) |
| Cour basse | Z = 6000, de X 8000 à 19000 |
| Socle de pierre / terrasse haute | mur de soutènement à X = 19000, 9 m de haut ; terrasse à Z = 6900 ; 4 escaliers de 12 m de large (Y 11800..13000, 14400..15600, 30400..31600, 40200..41400) |
| Plateforme sur piliers (butai) | X 15800..19000, Y 16000..30000, plancher à Z = 6900, 7 × 15 piliers |
| Bassin | X 9500..15500, Y 36000..46000, eau à Z = 5940 ; pont couvert le long de X à Y = 41000 |
| Arène (terrain d'entraînement) | carré de 30 × 30 m centré (13400, 13800, 6000) |

## Grand hall (SM_School_Main)

- Position du pivot (centre de l'emprise, sol du rez-de-chaussée) : (22000, 23000, 6950), lacet 0.
- Emprise : 60 m (X) × 100 m (Y), plan en U ouvert vers le sud (−X). L'aile nord fait 13 m de profondeur (X local 1700..3000), les ailes ouest et est font 13 m de large (Y local ±3700..±5000). La cour fait 47 × 74 m.
- 3 niveaux hors sol, hauteur d'étage 4,20 m (planchers à 0, 4,20 et 8,40 m), comble à 12,60 m, faîtage vers 17,8 m.
- 2 niveaux souterrains de 4,20 m : −1 sous-sol (sol à −4,20 m), −2 morgue (sol à −8,40 m). Emprise locale X 300..2950, Y −4950..4950 (26,5 × 99 m).
- Rez-de-chaussée :
  - aile nord : 3 grandes salles de cours de 27 m, couloir côté cour ;
  - aile ouest : laboratoire et salle des professeurs ;
  - aile est : bureau du directeur et infirmerie.
- Étages : grands espaces libres.
- Escaliers : 2 cages, ouest et est, en X local 1700..3000 et |Y| 4150..5000. Volées droites superposées de 6,7 m (X local 1850 → 2522), couloirs de 3,5 m en Y local −4950..−4600 et −4550..−4200 (symétriques à l'est). Elles desservent tous les niveaux, du −2 au 2e.
- Trous dans le terrain au droit des cages (monde) : X 23800..24600, Y 18000..18900 et Y 27100..28000.
- Portes du rez-de-chaussée (repère local) :
  - côté cour : Y −2100, 0 (4 m de large) et 2100 ;
  - ailes côté cour : X −2100 et 300 ;
  - pignons sud des ailes : au milieu du couloir ;
  - façade nord : Y 0 (3 m) ;
  - façades ouest et est : X −350.

## Village

| Libellé | Asset | Emprise X × Y (m) | Hauteur (m) | Position X / Y / Z (cm) | Lacet (°) |
|---|---|---|---|---|---|
|  | SM_Bridge_RedCentral | 4.1 × 12.3 | 6.0 | 0 / 0 / 0 | 0 |
| Passerelle_1 | SM_Bridge_CanalWood | 1.9 × 4.7 | 1.5 | -1500 / -1900 / 0 | 0 |
| Passerelle_2 | SM_Bridge_CanalWood | 1.9 × 4.7 | 1.5 | 300 / -1900 / 0 | 0 |
| Passerelle_3 | SM_Bridge_CanalWood | 1.9 × 4.7 | 1.5 | 2100 / -1900 / 0 | 0 |
|  | SM_Gate_SouthWood | 0.3 × 9.0 | 4.4 | -2800 / -1125 / 0 | 0 |
|  | SM_House_WestSouth | 10.7 × 8.3 | 5.4 | -900 / -2750 / 0 | 0 |
|  | SM_House_WestCenter | 11.2 × 8.6 | 5.6 | 800 / -2800 / 0 | 0 |
|  | SM_House_WestNorth | 10.3 × 8.0 | 5.3 | 2600 / -2650 / 0 | 0 |
|  | SM_House_BackA | 9.9 × 7.8 | 5.2 | 1800 / -4020 / 0 | 0 |
|  | SM_House_BackB | 9.9 × 8.0 | 5.2 | 3200 / -3820 / 0 | 0 |
|  | SM_Shed | 4.3 × 3.6 | 2.8 | -1600 / -3350 / 0 | 0 |
|  | SM_Garden | 9.1 × 6.4 | 0.4 | 0 / 0 / 0 | 0 |
|  | SM_Fences | 55.6 × 22.1 | 1.7 | 0 / 0 / 0 | 0 |
|  | SM_Inn | 13.6 × 11.4 | 10.4 | -300 / 2400 / 0 | 180 |
|  | SM_Stall_Ramen | 7.5 × 4.7 | 3.5 | 900 / 2100 / 0 | 180 |
|  | SM_Stall_Fruit | 4.1 × 3.5 | 2.4 | 1400 / 1500 / 0 | 180 |
|  | SM_Stall_Canvas | 3.6 × 3.5 | 2.4 | 900 / 900 / 0 | 200 |
|  | SM_Plaza_Paving | 29.5 × 24.1 | 0.2 | 0 / 0 / 0 | 0 |
|  | SM_Plaza_Props | 30.1 × 3.2 | 0.9 | 0 / 0 / 0 | 0 |
|  | SM_Shrine_Stairs | 21.5 × 7.2 | 8.3 | 0 / 0 / 0 | 0 |
|  | SM_Torii_Red | 0.5 × 7.6 | 5.7 | 2600 / 1500 / 350 | 0 |
|  | SM_Shrine_Main | 11.8 × 14.6 | 9.9 | 4500 / 2200 / 700 | 0 |
|  | SM_Shrine_Annex | 5.4 × 6.2 | 5.2 | 4600 / 1100 / 700 | 0 |
|  | SM_Shrine_Parvis | 15.0 × 21.5 | 0.2 | 0 / 0 / 0 | 0 |
|  | SM_StoneLantern | 0.7 × 0.8 | 1.8 | 1680 / 1080 / 0 | 0 |
|  | SM_StoneLantern | 0.7 × 0.8 | 1.8 | 1680 / 1920 / 0 | 0 |
|  | SM_StoneLantern | 0.7 × 0.8 | 1.8 | 2720 / 1180 / 350 | 0 |
|  | SM_StoneLantern | 0.7 × 0.8 | 1.8 | 2720 / 1820 / 350 | 0 |
|  | SM_StoneLantern | 0.7 × 0.8 | 1.8 | 3880 / 1080 / 700 | 0 |
|  | SM_StoneLantern | 0.7 × 0.8 | 1.8 | 3880 / 1920 / 700 | 0 |
|  | SM_StoneLantern | 0.7 × 0.8 | 1.8 | 3900 / 1740 / 700 | 0 |
|  | SM_StoneLantern | 0.7 × 0.8 | 1.8 | 3900 / 2660 / 700 | 0 |

## Chemin de montagne

| Libellé | Asset | Emprise X × Y (m) | Hauteur (m) | Position X / Y / Z (cm) | Lacet (°) |
|---|---|---|---|---|---|
|  | SM_Path_Props | 77.3 × 150.0 | 60.9 | 0 / 0 / 0 | 0 |
|  | SM_Bridge_Stone | 6.9 × 12.2 | 6.9 | 0 / 0 / 0 | 0 |
|  | SM_Torii_Dark | 0.5 × 7.6 | 5.6 | 1300 / 8950 / 650 | 18 |

## École

| Libellé | Asset | Emprise X × Y (m) | Hauteur (m) | Position X / Y / Z (cm) | Lacet (°) |
|---|---|---|---|---|---|
|  | SM_School_Grounds | 320.1 × 400.1 | 16.6 | 0 / 0 / 0 | 0 |
|  | SM_School_Gate | 8.5 × 15.8 | 8.5 | 8040 / 23000 / 6000 | 0 |
| GrandHall | SM_School_Main | 64.3 × 104.6 | 27.3 | 22000 / 23000 / 6950 | 0 |
|  | SM_School_Butai | 32.3 × 140.1 | 10.4 | 0 / 0 / 0 | 0 |
| Pagode | SM_School_Pagoda | 16.6 × 16.6 | 32.9 | 13200 / 31800 / 6000 | 0 |
|  | SM_School_Dojo | 36.8 × 19.3 | 10.6 | 16900 / 13800 / 6000 | 90 |
|  | SM_School_Stage | 17.2 × 23.6 | 9.6 | 12800 / 27900 / 6000 | 0 |
|  | SM_School_CoveredBridge | 67.2 × 6.1 | 8.7 | 0 / 0 / 0 | 0 |
|  | SM_Water_Pond | 62.4 × 102.4 | 0.0 | 0 / 0 / 0 | 0 |
| Dortoir_Garcons | SM_School_Dorm | 18.9 × 47.4 | 15.1 | 23200 / 12600 / 6900 | 0 |
| Dortoir_Filles | SM_School_Dorm | 18.9 × 47.4 | 15.1 | 27600 / 12600 / 6900 | 0 |
| Gymnase_DojoCouvert | SM_School_Gym | 28.9 × 39.4 | 18.1 | 32800 / 13800 / 6900 | 0 |
| Refectoire | SM_School_Refectory | 22.9 × 39.4 | 13.9 | 29000 / 23000 / 6900 | 0 |
| Bibliotheque | SM_School_Library | 24.9 × 33.4 | 17.6 | 33600 / 23000 / 6900 | 0 |
| SalleDuConseil | SM_School_Council | 22.9 × 31.4 | 14.4 | 27600 / 37600 / 6900 | 0 |
| LogementsProfesseurs | SM_School_TeacherHouse | 16.9 × 29.4 | 14.4 | 32800 / 36400 / 6900 | 0 |
| SanctuaireDesBarrieres | SM_School_BarrierShrine | 16.9 × 21.4 | 12.0 | 37600 / 23000 / 6900 | 0 |
| ReserveArmesMaudites | SM_School_Storehouse | 13.1 × 15.4 | 9.3 | 36600 / 41800 / 6900 | 0 |
| ArchivesScellees | SM_School_Storehouse | 13.1 × 15.4 | 9.3 | 36600 / 45000 / 6900 | 0 |
## Halls de l'école (terrasse haute, Z = 6900)

| Libellé | Emprise X × Y (m) | Niveaux × hauteur |
|---|---|---|
| Dortoir_Garcons, Dortoir_Filles | 16 × 44 | 2 × 4,20 m |
| Gymnase_DojoCouvert | 26 × 36 | 1 × 8,20 m |
| Refectoire | 20 × 36 | 1 × 6,00 m |
| Bibliotheque | 22 × 30 | 2 × 4,50 m |
| SalleDuConseil | 20 × 28 | 1 × 6,50 m |
| LogementsProfesseurs | 14 × 26 | 2 × 4,20 m |
| SanctuaireDesBarrieres | 14 × 18 | 1 × 6,00 m |
| ReserveArmesMaudites, ArchivesScellees (kura) | 10 × 12 | 1 |

Hors toit, ces dimensions sont celles des murs ; le tableau École ci-dessus donne les boîtes englobantes avec débords de toit.
