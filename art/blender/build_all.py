"""Construit tous les modèles : contrôle qualité, export FBX, aperçus, rapport.

Usage (depuis art/blender) :
    python3 build_all.py                 # tout
    python3 build_all.py SM_Village_Inn  # un ou plusieurs modèles
    python3 build_all.py --no-render     # sans aperçus
Fonctionne avec le module Python `bpy` (pip install bpy) ou dans Blender :
    blender -b -P build_all.py -- [noms]
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from kit import core, textures  # noqa: E402
from kit.registry import ASSETS  # noqa: E402
import assets.doors, assets.props, assets.props_ext, assets.decor, assets.trees, assets.water, assets.village, assets.path, assets.furniture, assets.school_main, assets.school_misc  # noqa: E402,F401

ART = os.path.normpath(os.path.join(HERE, '..'))


def main(argv):
    if '--' in argv:
        argv = argv[argv.index('--') + 1:]
    render = '--no-render' not in argv
    names = [a for a in argv if not a.startswith('--')] or list(ASSETS)
    textures.generate(os.path.join(ART, 'textures'))
    from kit import bio
    rep_path = os.path.join(ART, 'report.json')
    report = json.load(open(rep_path)) if os.path.exists(rep_path) else {}
    for n in names:
        a = ASSETS[n]
        t0 = time.time()
        m = a['fn']()
        chk = core.check(m)
        st = m.stats()
        mn, mx = m.bounds()
        fbx = os.path.join(ART, 'fbx', a['group'], n + '.fbx')
        bio.export_fbx(m, fbx)
        prev = None
        if render:
            p = os.path.join(ART, 'previews', n + '.png')
            os.makedirs(os.path.dirname(p), exist_ok=True)
            outs = bio.render(m, p, views=[('3q', 35, 24)], samples=16, res=(800, 450))
            from PIL import Image
            jpg = outs[0][:-4] + '.jpg'
            Image.open(outs[0]).convert('RGB').save(jpg, quality=85)
            os.remove(outs[0])
            prev = os.path.relpath(jpg, ART).replace('\\', '/')
        report[n] = dict(group=a['group'], desc=a['desc'], tris=st['tris'], shells=st['shells'], ucx=st['ucx'],
                         materials=st['mats'], size_m=[round(float(x), 2) for x in (mx - mn)],
                         min_m=[round(float(x), 2) for x in mn], max_m=[round(float(x), 2) for x in mx],
                         open_shells=len(chk['open_shells']), floating=len(chk['floating']),
                         fbx=os.path.relpath(fbx, ART).replace('\\', '/'), fbx_bytes=os.path.getsize(fbx),
                         preview=prev or report.get(n, {}).get('preview'))
        print(f"{n:36s} {st['tris']:8d} tris  ucx {st['ucx']:4d}  ouvert {len(chk['open_shells'])}  flottant {len(chk['floating'])}"
              f"  {os.path.getsize(fbx) / 1e6:6.1f} Mo  {time.time() - t0:5.1f}s", flush=True)
        json.dump(report, open(rep_path, 'w'), indent=1, ensure_ascii=False)
        _write_doors(n, m)


def _write_doors(n, m):
    """art/doors/doors.json : vantaux à poser pour chaque bâtiment (repère local du bâtiment, cm et degrés)."""
    from assets import doors as D
    p = os.path.join(ART, 'doors', 'doors.json')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    data = json.load(open(p)) if os.path.exists(p) else {}
    if not m.doors:
        data.pop(n, None)
    else:
        rows = []
        for d in m.doors:
            if (d['w'], d['h']) not in [(round(a, 3), round(b, 3)) for a, b in D.DOOR_SIZES]:
                print(f'  ! porte {d["w"]} x {d["h"]} sans vantail dans DOOR_SIZES ({n})')
                continue
            for l in D.placements(d):
                rows.append(dict(leaf=l['leaf'], loc_cm=[round(l['x'] * 100, 1), round(l['y'] * 100, 1), round(l['z'] * 100, 1)],
                                 yaw=round(l['yaw'], 2), slide_cm=[round(v * 100, 1) for v in l['slide']]))
        data[n] = rows
    json.dump(data, open(p, 'w'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    main(sys.argv[1:])
