"""Registre des modèles : chaque fonction décorée produit un Mesh."""
ASSETS = {}


def asset(name, group, desc=''):
    def deco(fn):
        ASSETS[name] = dict(fn=fn, group=group, desc=desc)
        return fn
    return deco
