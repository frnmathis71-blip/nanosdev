"""Écrit art/CATALOGUE.md à partir de art/report.json (après build_all.py)."""
import json
import os

ART = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
rep = json.load(open(os.path.join(ART, 'report.json')))
GROUPS = [('village', 'Village'), ('path', 'Chemin de montagne'), ('school', 'École d\'exorcisme'),
          ('kit', 'Kit modulaire (murs, escaliers, clôtures)'), ('props', 'Objets'), ('decor', 'Décor intérieur'),
          ('doors', 'Portes coulissantes (un vantail ; pose : art/unreal/place_doors.py)'),
          ('nature', 'Nature : arbres, sous-bois, rochers, eau (matériaux : art/unreal/environment_setup.py)')]
out = ['# Catalogue des modèles 3D', '',
       'Généré par `art/blender/make_catalogue.py` depuis `art/report.json`. Dimensions en mètres (X nord-sud × Y est-ouest × Z hauteur), '
       'pivot au centre de l\'emprise au niveau du sol. « Fermé » et « posé » : résultat du contrôle automatique '
       '(chaque pièce est un solide fermé ; chaque pièce touche le sol ou une autre pièce qui le touche).', '']
tot = 0
for g, title in GROUPS:
    items = [(n, r) for n, r in rep.items() if r['group'] == g]
    if not items:
        continue
    out += [f'## {title}', '', '| Modèle | Description | Taille (m) | Triangles | Collisions UCX | Fermé / posé | Aperçu |',
            '|---|---|---|---:|---:|---|---|']
    for n, r in items:
        sx, sy, sz = r['size_m']
        ok = '✅' if r['open_shells'] == 0 and r['floating'] == 0 else f"⚠️ {r['open_shells']} ouvert(s), {r['floating']} flottant(s)"
        prev = f"[voir]({r['preview']})" if r.get('preview') else ''
        out.append(f"| `{n}` | {r['desc']} | {sx:g} × {sy:g} × {sz:g} | {r['tris']:,} | {r['ucx']} | {ok} | {prev} |".replace(',', ' '))
        tot += 1
    out.append('')
out.insert(4, f'**{tot} modèles.**')
out.insert(5, '')
open(os.path.join(ART, 'CATALOGUE.md'), 'w').write('\n'.join(out) + '\n')
print('CATALOGUE.md :', tot, 'modèles')
