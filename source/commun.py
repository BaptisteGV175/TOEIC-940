"""Fonctions partagées par construire.py et voix.py."""
import json, glob, os

SOURCE = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(SOURCE)
DATA = os.path.join(SOURCE, 'data')
AUDIO = os.path.join(RACINE, 'audio')


def load(pat):
    """Charge et concatène tous les fichiers de data/ qui correspondent au motif (ex. 'p3_*.json')."""
    out = []
    for f in sorted(glob.glob(os.path.join(DATA, pat))):
        out += json.load(open(f, encoding='utf-8'))
    return out


def key(t, it):
    """Texte qui identifie un exercice d'écoute ; doit rester identique à keyOf() dans app.html."""
    if t == 'p2':
        return it['q'] + '|' + it['r'][0]
    if t == 'p3':
        return ' '.join(l[1] for l in it['lines'])[:240]
    return it['text']


def hid(t, it):
    """Identifiant court d'un exercice (même calcul que hid() dans app.html) : sert de nom au fichier audio."""
    h = 5381
    for c in key(t, it):
        h = ((h << 5) + h + ord(c)) & 0xFFFFFFFF
    if h == 0:
        return '0'
    s = ''
    while h:
        s = '0123456789abcdefghijklmnopqrstuvwxyz'[h % 36] + s
        h //= 36
    return s


# Ordre de lecture des trois réponses de la Partie 2 dans l'enregistrement
PERMS = [[0, 1, 2], [0, 2, 1], [1, 0, 2], [1, 2, 0], [2, 0, 1], [2, 1, 0]]


def h32(t, it):
    return int(hid(t, it), 36)
