# Prompt prêt à l'emploi pour Claude (Construction de la map dans Unreal Engine 5)

Vous pouvez copier-coller le message ci-dessous à Claude en lui donnant accès à ce dépôt (ou en lui joignant les 6 images de `map/references/` et le fichier `map/MAP_SPEC.md`).

---

```text
Je souhaite créer une map jouable dans Unreal Engine 5 représentant un petit village rural de l'univers Naruto (Pays du Feu), sillonné par une rivière principale et un canal secondaire.

Tu trouveras dans ce dépôt :
- `map/MAP_SPEC.md` : la spécification complète de la map (coordonnées UE5, dimensions en cm/m, zones, liste des bâtiments et props, matériaux PBR stylisés, shader d'eau, éclairage Lumen et végétation).
- `map/references/` : 6 images de référence 3D cohérentes du même village sous 6 angles complémentaires :
  1. `01_aerial_overview.jpg` — vue aérienne 3/4 globale
  2. `02_topdown_layout.jpg` — vue de dessus (plan X/Y maître, Nord en haut)
  3. `03_central_bridge.jpg` — vue au sol du pont central rouge
  4. `04_canal_residential.jpg` — vue hauteur joueur du canal et des maisons rive ouest
  5. `05_market_plaza.jpg` — vue hauteur joueur de la place commerçante (auberge, stand de ramen, étals)
  6. `06_shrine_reverse_south.jpg` — contre-champ depuis le sanctuaire vers le sud

Direction artistique impérative :
- Rendu 3D stylisé semi-réaliste de jeu vidéo AAA manga/JRPG sous Unreal Engine 5 (style Granblue Fantasy: Relink / Tales of Arise / Demon Slayer: Hinokami Chronicles), avec de vrais matériaux PBR patinés, une eau 3D transparente avec reflets/galets, une végétation dense et un éclairage volumétrique Lumen de fin d'après-midi.
- Village vide (aucun personnage / PNJ).

Commence par analyser `map/MAP_SPEC.md` et les 6 images de `map/references/`, puis propose-moi un plan d'exécution étape par étape adapté à mon setup Unreal Engine 5 (Landscape + Water Splines, Blockout + 6 caméras de contrôle, Architecture modulaire, Props/Foliage, Lighting Lumen) avant de lancer la génération de la map.
```
