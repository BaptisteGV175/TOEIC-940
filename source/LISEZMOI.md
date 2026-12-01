# Modifier l'application Objectif TOEIC 940

## Le principe en un coup d'œil

```
  source/data/*.json  ──┐
  (les exercices)       │
                        ├──▶  python3 source/construire.py  ──▶  index.html, sw.js   ──▶  git push  ──▶  📱 application à jour
  source/app.html  ─────┘     (contrôle + assemblage)              (à la racine)                         (1 à 2 min après)
  (écrans et design)

  🎧 Nouvel exercice d'écoute ?  python3 source/voix.py  d'abord  ──▶  audio/*.mp3
```

**Règle d'or : on ne modifie jamais `index.html` à la main.** On modifie `source/`, puis on reconstruit.

## Qu'est-ce que je modifie ?

| Je veux… | Fichier à modifier | Ensuite |
|---|---|---|
| Ajouter ou corriger un exercice de Reading, Speaking, Writing, ou du vocabulaire | `source/data/<épreuve>_*.json` | `construire.py` |
| Ajouter un exercice d'écoute (Parties 2, 3, 4) | `source/data/p2_*`, `p3_*` ou `p4_*.json` | `voix.py` **puis** `construire.py` |
| Changer un texte d'écran, une couleur, une règle de progression | `source/app.html` | `construire.py` |
| Changer l'icône | `source/icone/` (voir plus bas) | remplacer les PNG de `icons/` |

## Les fichiers d'exercices

Un fichier = une épreuve et un ou plusieurs paliers. On peut ajouter un nouveau fichier (ex. `p5_6.json`) : il est pris en compte tout seul s'il commence par le bon préfixe.

| Préfixe | Épreuve |
|---|---|
| `p2_` `p3_` `p4_` | Listening Parties 2, 3, 4 |
| `p5_` `p6_` `p7_` | Reading Parties 5, 6, 7 |
| `s_read` `s_resp` `s_info` `s_opin` | Speaking Q1-2, Q5-7, Q8-10, Q11 |
| `w_sent` `w_mail` `w_essay` | Writing Q1-5, Q6-7, Q8 |
| `voc_` | Vocabulaire |

### ⚠️ Deux règles qui valent pour tous les QCM

1. **La bonne réponse est toujours écrite en premier** dans la liste. L'application mélange l'ordre à l'affichage.
2. **`lv` = palier de difficulté**, de 1 (niveau 600) à 5 (niveau 940+).

### Exemples de format

**Partie 5** (`p5_*.json`) : la phrase contient un seul blanc `___`.
```json
{"lv":4,"c":"Connecteurs","s":"The board approved the merger, ___ the regulators still need to sign off.","o":["although","despite","however","because"],"e":"« although » + proposition ; « despite » exige un nom."}
```

**Partie 2** (`p2_*.json`) : trois réponses, la bonne en premier.
```json
{"lv":3,"q":"Who's leading the training session tomorrow?","r":["I think it's been cancelled.","It's in room 4B.","Yes, it starts at nine."],"e":"Réponse indirecte : la séance est annulée."}
```

**Partie 3** (`p3_*.json`) : interlocuteurs `W`, `M` (et `W2`, `M2` pour un troisième).
```json
{"lv":3,"t":"Déménagement","lines":[["W","Have the movers confirmed Saturday?"],["M","Only for the morning."]],
 "qs":[{"q":"What are the speakers discussing?","o":["An office move","A budget","A hiring decision","A product launch"],"e":"…"}]}
```

**Partie 4** (`p4_*.json`) : un seul locuteur.
```json
{"lv":4,"t":"Message vocal","kind":"voicemail","text":"Hello, this is Grace from Corbin Supplies…","qs":[{"q":"…","o":["…","…","…","…"],"e":"…"}]}
```

**Partie 6** (`p6_*.json`) : quatre blancs `[1]` à `[4]` dans le texte, une question par blanc.
```json
{"lv":3,"type":"e-mail","title":"Subject: Parking closure","text":"The garage will be closed [1] maintenance… [2] …","qs":[{"o":["for","at","by","with"],"e":"…"}]}
```

**Partie 7** (`p7_*.json`) : un à trois documents.
```json
{"lv":5,"docs":[{"type":"e-mail","title":"From: … To: …","text":"…"},{"type":"invoice","title":"Invoice 4471","text":"…"}],
 "qs":[{"q":"What is the purpose of the e-mail?","o":["…","…","…","…"],"e":"…"}]}
```

**Vocabulaire** (`voc_*.json`) :
```json
{"lv":5,"t":"to waive","fr":"renoncer à, exonérer","ex":"The bank waived the late fee."}
```

Pour les formats Speaking et Writing, ouvrez un fichier existant et copiez un exercice : ils suivent tous le même modèle.

**Contrôle automatique :** `construire.py` écarte tout exercice mal formé ou en double et affiche son numéro. Lisez la sortie.

## Pas à pas

### 1. Préparer son ordinateur (une seule fois)

- Installer **Python 3** et **Git**.
- Copier le dépôt : bouton **Fork** sur GitHub, puis `git clone` de sa copie.

### 2. Modifier, reconstruire, publier

```bash
# modifier source/data/… ou source/app.html, puis :
python3 source/construire.py
git add -A
git commit -m "Ajout de 20 phrases Partie 5, palier 4"
git push
```

L'application en ligne se met à jour en une à deux minutes. Chez les utilisateurs, elle se met à jour à la prochaine ouverture avec du réseau.

### 3. Pour les exercices d'écoute : fabriquer les voix

Une seule fois :
```bash
pip install kokoro-onnx soundfile numpy
# installer aussi ffmpeg (https://ffmpeg.org)
mkdir -p source/moteur-voix && cd source/moteur-voix
curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
cd ../..
```
Le moteur pèse environ 330 Mo. Il n'est pas envoyé sur GitHub.

Ensuite, à chaque ajout :
```bash
python3 source/voix.py          # n'enregistre que les nouveaux exercices
python3 source/construire.py
```
Comptez une dizaine de secondes par exercice sur un ordinateur récent. Un exercice d'écoute sans enregistrement reste utilisable : il est lu par la voix du téléphone, ou affiché en texte.

## Le faire faire par Claude

Donnez à Claude l'accès au dépôt (ou le fichier concerné) et demandez par exemple :

> « Ajoute 20 phrases de Partie 5 au palier 4 dans `source/data/p5_4.json`, en suivant exactement le format des exercices existants, sans doublon. Puis lance `python3 source/construire.py`. »

## Autres sorties possibles

```bash
python3 source/construire.py --fichier-unique   # un seul fichier HTML avec l'audio, à ouvrir sans connexion
python3 source/construire.py --artefact         # version pour une page claude.ai
```
Les deux sont écrites dans `source/sortie/`.

## L'icône

`source/icone/icone.html` (version arrondie) et `icone-masquable.html` (version Android) dessinent l'icône. Pour la réexporter : ouvrir le fichier dans Chrome, faire une capture de 1024 × 1024 px, puis redimensionner en 192 et 512 px dans `icons/`. Si Node.js et Playwright sont installés, `node source/icone/capture.js <chemin absolu du .html> sortie.png` fait la capture.

## Ce qu'il faut savoir

- **Progression des utilisateurs** : chaque exercice est repéré par son contenu. Corriger une faute dans un exercice le fait apparaître comme nouveau pour ceux qui l'avaient déjà fait. C'est sans gravité.
- **Droits** : tous les exercices sont originaux. N'y copiez jamais de sujets officiels ETS ou d'annales du commerce, qui sont protégés.
- **Voix** : moteur Kokoro (licence Apache 2.0). **Polices** : Saira Stencil One, Barlow Semi Condensed et Share Tech Mono (licence SIL OFL).
