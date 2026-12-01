"""Enregistre les exercices d'écoute (Parties 2, 3 et 4) qui n'ont pas encore de fichier audio.

Prérequis (une seule fois) :
    pip install kokoro-onnx soundfile numpy
    ffmpeg installé sur la machine
    le moteur de voix Kokoro dans source/moteur-voix/ (voir LISEZMOI.md)

Puis :  python3 source/voix.py   et   python3 source/construire.py
Les fichiers déjà présents dans audio/ ne sont jamais refaits.
"""
import sys, os, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import SOURCE, AUDIO, load, hid, h32, PERMS
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

MOTEUR = os.path.join(SOURCE, 'moteur-voix')
modele = os.path.join(MOTEUR, 'kokoro-v1.0.onnx')
if not os.path.exists(modele):
    modele = os.path.join(MOTEUR, 'kokoro-v1.0.int8.onnx')
k = Kokoro(modele, os.path.join(MOTEUR, 'voices-v1.0.bin'))
SR = 24000
# Voix américaines et britanniques ; le choix dépend de l'exercice, donc il est stable d'une fois sur l'autre
V = {'us': {'W': ['af_heart', 'af_bella', 'af_sarah', 'af_nova'], 'M': ['am_michael', 'am_fenrir', 'am_puck', 'am_adam']},
     'gb': {'W': ['bf_emma', 'bf_isabella', 'bf_alice', 'bf_lily'], 'M': ['bm_george', 'bm_fable', 'bm_daniel', 'bm_lewis']}}


def sil(s): return np.zeros(int(SR * s), dtype=np.float32)


def say(text, voice, acc):
    s, sr = k.create(text, voice=voice, speed=1.0, lang='en-us' if acc == 'us' else 'en-gb')
    return s.astype(np.float32)


def save(name, parts):
    wav = os.path.join(AUDIO, name + '.wav')
    sf.write(wav, np.concatenate(parts), SR)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-ac', '1', '-ar', '24000', '-b:a', '32k',
                    os.path.join(AUDIO, name + '.mp3')], check=True)
    os.remove(wav)


os.makedirs(AUDIO, exist_ok=True)
jobs = [(t, it) for t, pat in (('p3', 'p3_*.json'), ('p4', 'p4_*.json'), ('p2', 'p2_*.json')) for it in load(pat)]
todo = [(t, it) for t, it in jobs if not os.path.exists(os.path.join(AUDIO, f'{t}_{hid(t, it)}.mp3'))]
print(f'{len(jobs)} exercices d\'écoute, {len(todo)} à enregistrer')
t0, done = time.time(), 0
for t, it in todo:
    name = f'{t}_{hid(t, it)}'
    h = h32(t, it); acc = 'us' if h % 5 < 3 else 'gb'; w = V[acc]['W']; m = V[acc]['M']; a = (h // 7) % 4; b = (h // 29) % 4
    try:
        if t == 'p3':
            vm = {'W': w[a], 'M': m[b], 'W2': w[(a + 1) % 4], 'M2': m[(b + 1) % 4]}; parts = [sil(.3)]
            for sp, tx in it['lines']:
                parts += [say(tx, vm.get(sp, w[a] if sp.startswith('W') else m[b]), acc), sil(.45)]
        elif t == 'p4':
            parts = [sil(.3), say(it['text'], w[a] if (h // 3) % 2 else m[b], acc), sil(.3)]
        else:
            o = PERMS[h % 6]; qv, rv = (w[a], m[b]) if (h // 3) % 2 else (m[b], w[a])
            parts = [sil(.3), say(it['q'], qv, acc), sil(.9)]
            for j in range(3):
                parts += [say('ABC'[j] + '.', rv, acc), sil(.25), say(it['r'][o[j]], rv, acc), sil(.8)]
        save(name, parts); done += 1
        print(f'  {done}/{len(todo)} {name}  ({time.time() - t0:.0f} s)', flush=True)
    except Exception as e:
        print('ÉCHEC', name, e, flush=True)
print('Terminé :', done, 'enregistrement(s). Lancez maintenant : python3 source/construire.py')
