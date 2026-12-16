# Package `nanosdev` (game-mode)

Package principal du serveur : HUD, chat, commandes, puis déplacement, combat et roleplay (voir le cahier des charges).

```
Packages/nanosdev/
├── Package.toml        configuration du package (type game-mode)
├── Shared/Index.lua    constantes communes (table NANOSDEV), chargé côté serveur et côté client
├── Server/Index.lua    logique serveur, seule source de vérité (jamais envoyé aux joueurs)
└── Client/
    ├── Index.lua       crée la WebUI du HUD et lui transmet les valeurs
    └── ui/             page du HUD (HTML/CSS/JS sans framework)
        ├── index.html
        ├── style.css
        └── hud.js
```

## Installer sur le serveur

1. Copier (ou lier) le dossier `Packages/nanosdev` dans le dossier `Packages/` du serveur nanos world.
2. Dans le `Config.toml` du serveur, désigner ce package comme game-mode :
   ```toml
   game_mode = "nanosdev"
   ```
3. Si le serveur se plaint de `compatibility_version` au démarrage, mettre dans `Package.toml` la version qu'il indique.

## Tester le HUD sans lancer le jeu

Ouvrir `Client/ui/index.html` dans un navigateur : la page passe en mode démo, avec des boutons pour faire baisser la vie, consommer de l'énergie occulte et afficher les emplacements de la barre de sorts et de la barre d'items.

## Événements de la page HUD

Envoyés depuis Lua avec `HUD:CallEvent(nom, ...)` :

| Événement | Arguments | Effet |
|---|---|---|
| `HUD:SetPlayer` | nom, grade | nom et grade en bas à gauche |
| `HUD:SetHealth` | actuel, max | barre de vie (traînée blanche sur les dégâts, pulsation sous 25 %) |
| `HUD:SetEnergy` | actuel, max | barre d'énergie occulte, en pourcentage |
| `HUD:SetVisible` | booléen | cache ou montre tout le HUD |

Le HUD est dessiné pour 1280×720 et s'agrandit tout seul en 1920×1080 et au-delà.
