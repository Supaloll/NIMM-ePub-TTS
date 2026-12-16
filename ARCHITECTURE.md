# NIMM ePub — Architecture

_Décrit la logique en vigueur. À mettre à jour quand une logique change._

**Comment se servir de ce document** — c'est la **mémoire technique** du
projet (comment chaque pièce fonctionne, et pourquoi elle est ainsi). Les
tâches à faire vivent dans `BACKLOG.md`, pas ici. Pour s'y retrouver :

- **le sommaire ci-dessous suit l'ordre du fichier** : il y a **10 parties**
  (`##`), et chacune porte ses **sujets** (`###`) ;
- **le bloc « Aujourd'hui » en tête d'un sujet** est l'**état actuel**, court et
  vérifiable (fichiers, fonctions, routes, colonnes, réglages) : c'est ce qu'il
  faut lire en premier. Tout ce qui suit est la **chronique datée** — pourquoi on
  l'a fait, les mesures, les leçons ;
- **la carte d'orientation** (`CARTE_DU_CODE.md`, 16/12/2026) va droit au but :
  « je cherche quoi → je regarde où », avec le fichier et le **nom exact** de la
  fonction, de la route, de la colonne ou de l'élément de page — ses repères sont
  vérifiés par `test_voix/test_carte_du_code.py`. Ce document-ci dit **pourquoi** ;
  la carte dit **où** ;
- **une date entre parenthèses** marque la session où le sujet a été livré ; les
  noms de code qui n'existent plus y sont écrits « ex-… » ou « les anciennes … » ;
- **les identifiants du code** (fonction, route, colonne de table) sont entre
  accents graves : c'est par eux qu'une recherche tombe juste, et c'est ce que
  les outils de contrôle vérifient ;
- **les deux outils qui surveillent ce document** (lecture seule, rien ne
  s'allume, rien n'est facturé) : `test_voix/_auditer_documentation.py` (les noms
  et les références) et `_verifier_faits_architecture.py` (les faits).

**Sommaire**

- **🧭 Le projet — vue d'ensemble**
  - Structure du dossier
  - Principe général
  - Flux principal
  - Dépendances Python
  - Workflow de développement
  - Ordre de développement des fichiers
- **🖥️ Le serveur : main.py et la base**
  - main.py — Routes HTTP
  - data/nimm_epub.db — Base SQLite
  - Profils familiaux (multi-utilisateurs) — main.py + index.html + app.js + styles.css
- **🎬 La page (frontend) et la lecture**
  - frontend/ — Interface
  - Logique TTS — app.js
  - Recherche dans le livre — main.py + app.js
  - Effet glitch — styles.css
  - Mode RSVP (lecture mot-à-mot) — app.js + styles.css
  - Cache busting (mises à jour mobile/PWA)
  - START.bat — Lancement
  - Temps de lecture restant
  - 🧹 Cache HTTP (no-store) — bibliothèque + API — session du 20/08/2026
  - 🔌 Serveurs fantômes sur le port 8081 — le piège, et son garde-fou (18/09/2026)
  - 📝 Deux idées RSVP à l'étude — déménagées
- **🔤 Le texte lu : extraction, nettoyage, découpage**
  - core/epub_parser.py — Parseur EPUB
  - modules/tts.py — Synthèse vocale
- **🎭 Le casting : qui parle, avec quelle voix**
  - 🎭 Distribution de voix par personnage (IA)
  - Report des notes d'écoute dans les catalogues — étape 3 du listener
  - Module voice_casting.py — détail technique
  - 🎭 Fenêtre du casting (visuel) — session du 20/08/2026
  - ♻️ Re-cast d'un livre déjà casté (gratuit) — session du 12/09/2026
  - 🎭 Les petits rôles : une voix par genre (Jessica / Pierre) — 21/09/2026
  - 🧩 Regroupement des alias (doublons d'écriture) — session du 12/09/2026
  - 🧬 Bug corrigé — la fiche de personnages qui rétrécissait entre chapitres
  - 🎯 Gard déterministe — citations coupées par le découpage automatique
  - 🔀 Système multi-moteur — Gemini / Mistral / DeepSeek (session du 21/08/2026)
  - 🎭 Filtres du casting : âge de la voix et genre du personnage — 21/09/2026
  - 🎭 En-tête compact de la fenêtre du casting — 22/09/2026
  - 🎧 Fenêtre « Écouter les voix » (le listener) — session du 14/09/2026
  - Critères FIXES d'annotation (16/09/2026)
  - Attribution des voix par critères (16/09/2026)
- **🎙️ Les voix : les pools et les notes d'écoute**
  - Voix du narrateur : par livre, sans héritage entre livres (20/09/2026)
  - 🎭 Le narrateur d'un chapitre est le personnage qui raconte (15/10/2026)
  - 🎧 Le mode de lecture : voix multiples ou lecteur unique (16/12/2026)
  - 🔊 Banque de voix (session du 08/09/2026 — pool élargi aux Kokoro)
  - 🔼 Règle des paliers d'étoiles — session du 15/09/2026
  - 🎭 Les voix à rôle réservé passent en dernier — 21/11/2026
  - Symboles ♀️ / ♂️ de genre devant les prénoms — session du 20/09/2026.
  - Noms des voix : jamais d'identifiant technique dans les menus
  - Ordre du pool automatique (session du 12/09/2026 — Kyutai en tête)
  - 🎨 NIMM Voix — fournisseur de voix externes (session du 11/09/2026)
  - 🎚️ Nouvel ordre du pool automatique de casting — session du 14/09/2026
- **🗣️ Les moteurs de voix**
  - 🗣️ Intégration Kokoro TTS — accents forcés par personnage (livré, session du 21/08/2026)
  - 🗣️ Prononciation française imposée — Kokoro et Piper (21/09/2026)
  - 🎙️ Voix « écoutables » selon le moteur allumé — session du 14/09/2026
  - 🎛️ Changer de moteur de voix : un seul à la fois — session du 15/09/2026
  - 🛠️ Réparer les moteurs de voix, et un moteur qui ne se perd plus — 21/09/2026
  - 🎙️ Moteur XTTS v2 installé comme service séparé — session du 14/09/2026
  - Extraits de voix libres de droits pour XTTS — chantier du 15/09/2026
  - 🎙️ Moteur de voix NeuTTS (livré le 16/09/2026)
  - 🎒 Moteur de voix Pocket TTS (livré le 21/09/2026)
- **✂️ Le mode dialogue : narration et répliques**
  - ✂️ Mode dialogue : la narration séparée des répliques — 21/09/2026
- **🔒 Écouter dans de bonnes conditions**
  - 🔒 Lecture écran éteint (Media Session) — session du 20/08/2026
  - 🔒 Lire écran verrouillé : la « réserve à bloc », et le lecteur (20/09/2026)
  - 💾 Cache audio serveur — session du 08/09/2026
  - ✂️ Rognage des silences de bord — session du 08/09/2026
- **📜 Journal des sessions passées**
  - 🎬 Pistes ouvertes de la session du 21/08/2026 — déménagées
  - ✅ Validation terrain complète — session du 21/08/2026

---

## 🧭 Le projet — vue d'ensemble

### Structure du dossier

```
nimm-epub/
├── main.py                — Serveur FastAPI, toutes les routes HTTP
├── core/
│   └── epub_parser.py     — Extraction chapitres, métadonnées, images de couverture
├── modules/
│   ├── tts.py             — Synthèse vocale : EDGE, KOKORO, PIPER, KYUTAI, XTTS, NEUTTS, POCKET (+ leurs catalogues)
│   ├── tts_cache.py       — Cache audio disque (quota réglable, purge des plus anciens)
│   ├── decoupage.py       — Le découpage en PHRASES : une seule règle, + celle du mode dialogue (18/09/2026)
│   ├── incises.py         — Retrait des incises de parole (« dit-il ») avant le moteur (18/09/2026)
│   ├── silence.py         — Un silence court pour la phrase qui n'est QU'UNE incise (18/09/2026)
│   ├── majuscules.py      — Mots TOUT EN MAJUSCULES remis en casse normale, sigles préservés (19/09/2026)
│   ├── prononciation.py   — Prononciation française imposée à Kokoro et Piper (20/09/2026)
│   ├── audio_trim.py      — Rognage des silences de bord (ffmpeg embarqué)
│   ├── audio_rate.py      — Vitesse par post-traitement ffmpeg (moteurs sans réglage natif)
│   ├── audio_gain.py      — Niveau de la parole ramené à celui des autres moteurs (Kyutai)
│   ├── audio_queue.py     — Rognage du silence de queue des phrases Kyutai (0,20 s)
│   ├── voice_casting.py   — Casting IA : analyse, fiche de personnages, attribution des voix
│   ├── nombres.py         — Les NOMBRES en lettres avant le moteur (« à 180 degrés », 03/10/2026)
│   ├── diagnostic.py      — Trace d'une phrase à CHAQUE étape du traitement (mode NIMM_DIAGNOSTIC, 03/10/2026)
│   ├── pov.py             — La carte des POV : QUI raconte chaque chapitre, règle écrite UNE SEULE FOIS (15/10/2026) + les désignations explicites (table pov_narrateurs, 14/12/2026)
│   ├── corrections.py     — Le JOURNAL des corrections de locuteur (phrase, avant, après, source, date) : la mémoire des écoutes (08/12/2026)
│   ├── morceaux.py        — Les MORCEAUX de phrase dits par un AUTRE locuteur (la queue « bouche ouverte »), journal (08/12/2026)
│   ├── signalements.py    — Les SIGNALEMENTS d'écoute : un signet posé sur une phrase pendant la lecture, avec son motif (12/12/2026)
│   ├── echanges.py        — La PASSE ÉCHANGES : repérer un échange de répliques incohérent (deux personnages dans un même paragraphe-réplique) et le faire relire par l'IA (15/12/2026)

│   └── config.py          — Clés API (data/config.json, hors Git)
├── kyutai_service/        — Moteur de voix Kyutai, lancé À PART (Python 3.12 + PyTorch)
│   ├── servir_kyutai.py   — Service HTTP local (127.0.0.1:8082)
│   ├── INSTALLER_KYUTAI.bat — Installation unique (environnement, voix, modèle)
│   ├── DEMARRER_KYUTAI.bat  — Allume le moteur
│   ├── tester_service.py  — Écoute de contrôle du branchement
│   ├── tester_toutes_voix.py — Lot d'écoute des 35 voix (étiquetage H/F, étoiles)
│   ├── voix_fr/cml-tts/fr/ — Les 35 voix françaises libres de la banque Kyutai (hors Git)
│   └── LIRE_MOI.md        — Mode d'emploi + ATTRIBUTION.md (licences)
├── xtts_service/          — Moteur XTTS v2 (voix clonées depuis des extraits), lancé À PART (port 8083)
│   ├── servir_xtts.py     — Service HTTP local (127.0.0.1:8083)
│   ├── INSTALLER_XTTS.bat — Installation unique (environnement, modèle, voix)
│   ├── DEMARRER_XTTS.bat  — Allume le moteur
│   └── LIRE_MOI.md        — Mode d'emploi + ATTRIBUTION.md (licences)
├── neutts_service/        — Moteur NeuTTS (voix décrites par un extrait + son texte), À PART (port 8084)
│   ├── servir_neutts.py   — Service HTTP local (127.0.0.1:8084)
│   ├── INSTALLER_NEUTTS.bat — Installation unique (environnement, torch épinglé)
│   ├── DEMARRER_NEUTTS.bat  — Allume le moteur
│   └── LIRE_MOI.md        — Mode d'emploi + ATTRIBUTION.md (licences)
├── pocket_tts_service/    — Moteur Pocket TTS (28 voix, tourne sur le processeur), À PART (port 8085)
│   ├── servir_pocket_tts.py — Service HTTP local (127.0.0.1:8085)
│   ├── INSTALLER_POCKET_TTS.bat — Installation unique (environnement, modèle, voix)
│   ├── DEMARRER_POCKET_TTS.bat  — Allume le moteur, dans SA fenêtre (l'arrêt se fait là)
│   └── LIRE_MOI.md        — Mode d'emploi + ATTRIBUTION.md (licences)
├── qwentts_service/       — Moteur Qwen3-TTS **qwentts.cpp** (C++/GGML ; **processeur par défaut**, **carte graphique en option** depuis le 01/10/2026), port 8086
│   ├── servir_qwentts_cpp.py — Service HTTP local (127.0.0.1:8086), même contrat que les autres moteurs
│   ├── DEMARRER_QWENTTS_CPP.bat — Allume le moteur sur le PROCESSEUR, dans SA fenêtre
│   ├── DEMARRER_QWENTTS_CPP_GPU.bat — Allume le moteur sur la CARTE GRAPHIQUE (c'est lui que START.bat lance)
│   ├── models/            — Les deux GGUF du moteur (1,2 Go, hors Git)
│   └── LIRE_MOI.md        — Mode d'emploi + ATTRIBUTION.md (licences)
├── qwen_tts_service/      — ANCIEN service Qwen3-TTS (Transformers, Python 3.12 + PyTorch, 3,8 Go de carte) : **plus branché** depuis le 28/09/2026, gardé pour l'historique
│   ├── servir_qwen_tts.py — Service HTTP local (ancien port 8086, tenu aujourd'hui par qwentts)
│   ├── DEMARRER_QWEN_TTS.bat  — Allume le moteur, dans SA fenêtre (l'arrêt se fait là)
│   ├── tester_service.py  — Écoute de contrôle (le rapport au temps réel compris)
│   ├── voix/              — Les 35 extraits + leur texte exact (`references.csv`, hors Git)
│   └── LIRE_MOI.md        — Mode d'emploi + ATTRIBUTION.md (licences)
├── test_voix/             — L'atelier : les tests, les mesures, les bancs d'écoute (voir son LIRE_MOI.md)
├── Extraits de voix/      — Les extraits de voix libres de droits, sources des clonages (hors Git)
├── copie_pour_Claude/     — La « copie pour Claude » : copies plates des fichiers à relire (hors Git, regénérable)
├── frontend/
│   ├── index.html         — Interface unique : bibliothèque + lecteur (+ version de cache `?v=`)
│   ├── app.js             — Logique client : navigation, lecture, casting, RSVP, mode dialogue
│   ├── styles.css         — UI mobile-first, PWA-ready, animations (glitch, cadenas)
│   └── manifest.json      — Déclaration PWA (icône, nom, affichage plein écran)
├── data/                  — Tout ce qui est local (hors Git)
│   ├── library/           — Les EPUBs stockés sur le PC
│   ├── nimm_epub.db       — SQLite : livres, profils, progression, voix, attributions
│   ├── tts_cache/         — Le cache audio (regénérable, purgé au-delà du quota)
│   ├── config.json        — Les clés API
│   ├── moteur_voix.txt    — Le moteur de voix retenu pour le prochain démarrage
│   └── annotations_voix.json — Les notes d'écoute (genre, étoiles, remarque)
├── START.bat              — Lance le lecteur (port 8081) et le moteur de voix choisi
├── README.md              — Présentation du projet
├── BACKLOG.md             — Ce qui reste à faire, par priorité
├── CONTRIBUER.md          — Les règles de travail entre Laurent et Cline
├── requirements.txt       — Les bibliothèques Python du lecteur
└── ARCHITECTURE.md        — Ce fichier : la mémoire technique
```

---

### Principe général

NIMM ePub est un serveur local Python (FastAPI) accessible depuis n'importe quel
appareil connecté au même réseau Tailscale. Le navigateur du téléphone sert de
lecteur — les fichiers EPUB restent sur le PC.

Aucun module ne parle directement à un autre. main.py orchestre tout.

---

### Flux principal

1. L'utilisateur ouvre NIMM ePub dans le navigateur (http://[IP-Tailscale]:8081)
2. Il upload un EPUB depuis son téléphone → stocké dans data/library/
3. Il sélectionne un livre dans sa bibliothèque
4. Le texte est extrait chapitre par chapitre par epub_parser.py
5. Le chapitre est découpé en phrases et paragraphes côté client (app.js)
6. Il lit dans le navigateur, avec TTS Edge si souhaité
7. Sa progression (chapitre + position) est sauvegardée automatiquement en SQLite

---

### Dépendances Python

Environnement du **lecteur** (Python 3.14, installation globale) :

```
fastapi
uvicorn
ebooklib
beautifulsoup4
edge-tts
httpx          — casting IA + appel du service Kyutai
pydantic
kokoro-onnx    (+ onnxruntime)   — moteur Kokoro
piper-tts                        — moteur Piper
soundfile                        — écriture des WAV
pedalboard                       — décalage de hauteur (Rubber Band)
imageio-ffmpeg                   — ffmpeg embarqué (rognage des silences, vitesse)
```

Environnement du **moteur Kyutai** (`kyutai_service/.venv`, Python 3.12,
séparé et non versionné) :

```
torch 2.9.1+cu128   — PyTorch, CUDA 12.8 (≈ 2,9 Go téléchargés)
moshi 0.2.13        — code d'inférence de Kyutai (poids tts-1.6b-en_fr)
sounddevice, sphn, sentencepiece, safetensors, einops, aiohttp (dépendances de moshi)
```

**Depuis le 12/09/2026, les dépendances sont figées** dans deux fichiers :

- `requirements.txt` (racine) — l'environnement du **lecteur** (Python 3.14) :
  versions exactes relevées sur l'installation qui fonctionne ;
- `kyutai_service/requirements.txt` — l'environnement **séparé** du moteur
  Kyutai (Python 3.12 + PyTorch build CUDA 12.8), avec la commande
  d'installation complète.

Deux environnements dans un même dossier de travail : VS Code analyse
`kyutai_service/` avec le Python du **lecteur**, qui ne connaît ni `moshi` ni
`torch` (ils vivent dans `.venv`) — d'où un fichier
`kyutai_service/pyrightconfig.json` (`reportMissingImports: "none"`, même
réglage que l'atelier NIMM Voix) qui évite ces faux positifs de l'éditeur.
Il n'y a donc **rien à corriger** quand VS Code souligne ces deux imports.

Réinstallation sur une autre machine : `python -m pip install -r
requirements.txt`, puis `START.bat` (et `INSTALLER_KYUTAI.bat` si on veut le
moteur de voix). Contrôle automatique de cohérence :
`test_voix/test_requirements.py` compare les deux fichiers aux environnements
réellement installés (paquet par paquet, sans réseau).

---

### Workflow de développement

#### Rôles
- **Laurent** — product owner, valide chaque choix avant production de code
- **Claude** — analyse, propose, produit les blocs sur confirmation
- **Cline (VSCode + DeepSeek)** — exécute les blocs dans le projet

#### Règles strictes
- Analyse et discussion sans limite — le code, c'est du sur-mesure validé
- Aucun bloc de code produit sans confirmation explicite de Laurent
- Un bloc à la fois, confirmation entre chaque
- Les blocs sont copiables directement dans Cline (FIND/REPLACE)

#### Format des blocs

```
⚠️ ## Bloc #XX
➡️ fichier cible : [filename]
**FIND**
[texte exact à trouver — ou "(fichier existant — remplacer tout le contenu)" / "(fichier inexistant — créer)"]
**REPLACE**
[remplacement complet]
```

---

### Ordre de développement des fichiers
1. ARCHITECTURE.md ✅
2. main.py ✅
3. core/epub_parser.py ✅
4. modules/tts.py ✅
5. data/nimm_epub.db (créé automatiquement au démarrage) ✅
6. frontend/index.html ✅
7. frontend/styles.css ✅
8. frontend/app.js ✅
9. manifest.json ✅
10. START.bat ✅

---

## 🖥️ Le serveur : main.py et la base

### main.py — Routes HTTP

| Route | Méthode | Rôle |
|---|---|---|
| `/` | GET | Sert index.html |
| `/api/books` | GET | Liste les livres de la bibliothèque |
| `/api/books/upload` | POST | Upload d'un EPUB depuis le téléphone |
| `/api/books/{id}` | GET | Métadonnées + liste des chapitres |
| `/api/books/{id}/chapter/{n}` | GET | Texte brut du chapitre N |
| `/api/books/{id}/cover` | GET | Image de couverture |
| `/api/progress/{id}` | GET | Récupère la progression sauvegardée |
| `/api/progress/{id}` | POST | Sauvegarde chapitre + position scroll |
| `/api/tts` | POST | Synthèse vocale → stream audio MP3 (voix + rate + pitch) |
| `/api/voices` | GET | Liste des voix **écoutables tout de suite** (les voix d'un moteur éteint ne sont pas proposées) |
| `/api/voix_catalogue` | GET | **Toutes** les voix du catalogue (moteurs éteints compris) : sert à **nommer** une voix déjà attribuée, avec sa famille et un drapeau `dispo` |
| `/api/moteurs` | GET | État des moteurs de voix lourds : Kyutai (8082), XTTS v2 (8083) → `{actif, pret, nom}` |
| `/api/moteur/basculer` | POST | **Change de moteur de voix** (`xtts`, `kyutai` ou `aucun`) : éteint l'autre **avant** d'allumer, note le choix pour le prochain démarrage, renvoie l'état frais. Appelée par le bouton en bas de la fenêtre de lecture |
| `/api/annotations_voix` | GET | Notes d'écoute prises dans la fenêtre « Écouter les voix » (genre, étoiles, remarque) |
| `/api/annotations_voix` | POST | Enregistre — ou **efface** si la note est vide — la note d'une voix |
| `/api/books/{id}/search` | GET | Recherche d'un mot exact dans tout le livre |
| `/api/books/{id}/cast` | POST | Démarre l'analyse voix multiples (1er chapitre en direct, suite en tâche de fond) |
| `/api/books/{id}/cast/status` | GET | Avancement du traitement (`none`/`processing:n/N`/`done`/`error`) |
| `/api/books/{id}/cast/voice` | PUT | Change manuellement la voix attribuée à un personnage |
| `/api/books/{id}/cast/lock` | PUT | Verrouille/déverrouille une voix (à conserver lors d'un re-cast) |
| `/api/books/{id}/cast/reassign` | POST | Re-cast gratuit : redistribue les voix non verrouillées sans appel IA |
| `/api/books/{id}/cast/autogroup` | POST | Détecte/regroupe les doublons d'écriture (accents, tirets, article) |
| `/api/books/{id}/cast/ungroup` | POST | Détache un alias de sa fiche (redevient indépendant) |

**Middleware global** : toute route commençant par `/api/` reçoit
automatiquement l'en-tête `Cache-Control: no-store` (voir section Cache
HTTP plus bas) — évite d'avoir à le déclarer route par route.

---

### data/nimm_epub.db — Base SQLite

#### Tables

**books**
```
books (id, filename, title, author, cover_path, date_added)
```

**progress**
```
progress (book_id, chapter_index, scroll_position, cursor_idx, last_read)
```

**books** — gagne 2 colonnes pour le chantier voix multiples :
```
multi_voice_enabled INTEGER DEFAULT 0   -- toggle par livre
cast_status          TEXT DEFAULT 'none' -- none / processing:n/N / done / error
```

**books** — gagne une colonne pour la barre de progression de la bibliothèque
(08/12/2026) :
```
chapter_words TEXT DEFAULT ''   -- nombre de mots de chaque chapitre : "1200,3400,..."
```
Vide = pas encore rempli (la barre reste alors à 0). Écrite **une fois** : à
l'import d'un livre (`upload_book`), et par l'outil `_remplir_chapitres_livres.py`
pour les livres déjà en base. Elle sert à calculer le pourcentage d'avancee
affiché sur les cartes de livres — voir « La barre de progression des cartes de
livres » plus bas.

**voices** (nouvelle, session voix multiples) — voix + pitch définitifs
par personnage, un livre à la fois :
```
voices (book_id, character_name, voice_id, pitch, genre, line_count)
PRIMARY KEY (book_id, character_name)
```
`genre` (H/F) et `line_count` (nombre de répliques sur tout le livre)
sont utilisés uniquement pour l'affichage dans la fenêtre du casting
(voir section dédiée plus bas) — aucun impact sur la lecture TTS
elle-même, qui n'a besoin que de `voice_id`/`pitch`.

**speaker_attribution** (nouvelle, session voix multiples) — locuteur de
chaque phrase, chapitre par chapitre :
```
speaker_attribution (book_id, chapter_index, sentence_idx, speaker)
PRIMARY KEY (book_id, chapter_index, sentence_idx)
```
`sentence_idx` correspond exactement au `data-idx` utilisé côté
`app.js` — correspondance directe, aucune conversion nécessaire à la
lecture.

**corrections_locuteur** (nouvelle, 08/12/2026) — le JOURNAL des corrections de
locuteur, c'est-à-dire ce que l'oreille a tranché là où aucune règle ne savait
le faire :
```
corrections_locuteur (id, book_id, chapter_index, sentence_idx, texte,
                      avant, apres, source, note, date)
```
`avant` / `apres` portent la décision, `source` dit d'où elle vient (`humain`,
`ia` pour une passe ciblée, `regle`), et `texte` garde la PHRASE elle-même :
sans elle, une correction deviendrait inutilisable dès qu'un re-découpage
déplace les numéros (leçon du 18/09/2026). C'est un **journal, pas un état** :
on ajoute, on n'écrase jamais — deux corrections successives de la même phrase
laissent deux lignes, et c'est cette chaîne qui raconte l'histoire (« l'IA disait
X, Laurent a dit Y »). **Le lecteur ne la lit pas** : `speaker_attribution` reste
la référence de la lecture ; une correction s'écrit dans les deux, via
`modules/corrections.py` (`corriger_phrase`), qui remet aussi à jour
`voices.line_count`. Outil qui s'en sert : `test_voix/_corriger_locuteur.py`
(lanceur `CORRIGER_UN_MORCEAU.bat`) ; test sur base jetable :
`test_voix/test_memoire_corrections.py`. La table est créée au démarrage par
`init_db()` (`memoire_corrections.assurer_table`), et par le module lui-même au
premier usage (idempotent).

**sentence_parts** (nouvelle, 08/12/2026) — les MORCEAUX de phrase : la partie
d'une phrase qui doit être **lue par quelqu'un d'autre** que son locuteur
principal :
```
sentence_parts (id, book_id, chapter_index, sentence_idx, debut, fin,
                locuteur, texte, source, note, date)
```
`debut` / `fin` sont des **positions dans la phrase** (comme les incises), et
`locuteur` dit qui doit lire ce morceau (`narration` en général). Le cas type est
la **queue d'incise** : `– Aa arhh…, fit Virgil, bouche ouverte.` — l'incise est
retirée par `modules/incises.py`, mais « bouche ouverte » reste, et **aucune
règle ne peut trancher** qu'il s'agit de récit (« pas ça » est prononcé, « bouche
ouverte » est raconté : même forme). D'où une décision **par morceau**, écrite
par une IA ciblée (`source = 'ia'`) ou par l'oreille (`humain`).
Comme `corrections_locuteur`, c'est un **journal** : on ajoute, on n'écrase
jamais, et la lecture prend la **dernière** décision de chaque intervalle ;
`oublier()` n'efface rien, il écrit une décision « annulé » qui n'est jamais lue
(le morceau revient au locuteur de la phrase). `texte` garde la **phrase
entière**, à laquelle les positions se rapportent : le morceau reste
reconnaissable après un re-découpage. **La lecture n'a aucune mécanique nouvelle à
apprendre** : le lecteur découpe déjà une phrase aux positions reçues et confie
le morceau au narrateur (réglage « incises lues par le narrateur ») — ce sont les
mêmes positions. Module : `modules/morceaux.py` ; test sur base jetable :
`test_voix/test_morceaux.py` ; créée par `init_db()`.

**Ce que la lecture en fait** (08/12/2026) : la page demande les décisions du
chapitre au point d'entrée **`GET /api/books/{id}/chapter/{n}/morceaux`** (contrat
séparé de celui des incises, qui ne bouge pas), le charge **toujours** — quel que
soit le réglage « incises » — et coupe la phrase aux positions reçues dans
`_morceauxDeLaPhrase` : le morceau part chez le **narrateur**, le reste chez le
personnage. Les deux sources (incises décidées + incises de parole) sont
**cumulées**, triées, et tout intervalle qui se recouperait est ignoré (garde-fou
repris de `modules/incises.py`). Si le point d'entrée ne répond pas, ou si le
livre n'a aucune décision, la page retombe **exactement** sur la lecture d'avant.
Vérifié par parité Python/JavaScript (`_test_morceaux_incises.py`, 24 cas, aucun
caractère perdu).

---

### Profils familiaux (multi-utilisateurs) — main.py + index.html + app.js + styles.css

#### Rôle
Permet à plusieurs membres de la famille (Laurent, Maya, Nadia) d'utiliser
NIMM ePub depuis leurs propres téléphones via Tailscale, chacun avec sa
bibliothèque et ses progressions de lecture totalement séparées. Pas de
mot de passe — simple écran "Qui lit ?" au démarrage de l'app.

#### Base de données

**Table `users`** (nouvelle) :
```
users (id, name)
```
Remplie automatiquement si vide par `init_db()` : **Laurent**, **Maya** et
**Nadia** — chacun gardé par un test d'existence (`SELECT COUNT(*)`), pour que
la liste puisse s'allonger sans jamais créer de doublon.

**Table `books`** : gagne une colonne `user_id INTEGER NOT NULL` —
chaque livre appartient à un seul profil dès sa création (pas de partage
entre profils, chacun uploade indépendamment, y compris pour un même
roman lu par les deux).

**Table `progress`** : la clé primaire passe de `book_id` seul à
**`(user_id, book_id)`** composite. Permet en théorie à deux profils
d'avoir chacun leur progression sur un même `book_id` (même si dans la
pratique actuelle, un livre n'appartient qu'à un profil).

#### Routes API
Toutes les routes liées aux livres et à la progression exigent
maintenant un paramètre `user_id` (query string) et filtrent leurs
requêtes SQL en conséquence : `/api/books`, `/api/books/upload`,
`/api/books/{id}`, `/api/books/{id}/chapter/{n}`, `/api/books/{id}/cover`,
`/api/progress/{id}` (GET/POST), `/api/books/{id}/search`, `delete_book`.

Sans le bon `user_id`, ces routes renvoient 404 — un profil ne peut pas
accéder aux livres d'un autre, même en devinant un ID (sécurité simple,
cohérente avec l'absence de mot de passe : empêche le croisement
accidentel, pas une attaque délibérée).

Nouvelle route : `GET /api/users` → liste les profils disponibles
(`[{"id":1,"name":"Laurent"}, {"id":2,"name":"Maya"}, {"id":3,"name":"Nadia"}]`).

#### Frontend — écran "Qui lit ?"
Nouvelle vue `#view-profile`, affichée **en premier** au chargement de
la page (avant la bibliothèque). Contient un bouton par profil
(`.profile-card`, juste le prénom en texte, pas d'avatar), généré
dynamiquement par `renderProfiles()` à partir de `/api/users`.

Au clic sur un profil → `selectProfile(userId)` stocke l'ID dans
`_currentUserId` (variable globale JS, en mémoire uniquement, jamais
persistée), puis bascule vers la bibliothèque.

**Pas de bouton "changer de profil"** — comportement volontaire et
validé : pour changer de profil, il faut fermer et rouvrir l'app. Toute
nouvelle vue ajoutée doit penser à `showView()` (cf. point d'attention
déjà documenté dans la section RSVP plus haut — `#view-profile` y a été
ajoutée comme les autres).

`_currentUserId` est ensuite systématiquement transmis en query string
(`?user_id=...`) par toutes les fonctions JS qui appellent l'API :
`loadLibrary`, `openBook`, `loadChapter`, `saveProgress`, l'upload, la
suppression de livre, et `_runSearch`.

#### Migration
Aucune migration automatique des anciennes données (`books`/`progress`
sans `user_id`) — décision validée : on est repartis d'une base SQLite
vidée manuellement (suppression de `data/nimm_epub.db` et des fichiers
dans `data/library/`) avant le premier démarrage avec la nouvelle
structure.



---

## 🎬 La page (frontend) et la lecture

### frontend/ — Interface

**Aujourd'hui — l'état actuel en clair** (vérifié contre le code le 23/09/2026) :
- **une seule page, quatre vues** : `frontend/index.html` porte `view-profile`
  (« Qui lit ? », la vue **active** au chargement), `view-library`, `view-reader`
  et `view-rsvp` ; `showView(name)` est le seul aiguillage — il pose `.hidden` /
  `.active` sur les quatre, et applique le tiroir du menu à l'entrée dans le
  lecteur (`_appliquerTiroirLecteur()`) ;
- **trois fichiers, aucun framework** : `index.html`, `app.js` (HTML/CSS/JS
  vanilla) et `styles.css`, servis par `main.py`
  (`app.mount("/static", StaticFiles(directory=FRONTEND_DIR))`) ; la feuille porte
  la version de cache `?v=20261216-1`, **une seule valeur** pour toute la page ;
- **service worker** : `frontend/sw.js` — sans lui, rien ne s'installe ;
- **PWA** : `frontend/manifest.json` (`id` et `start_url` `/`,
  `display: standalone`, `orientation: portrait`, thème `#0d0d0d`) et **un fichier
  d'icône par taille** — `icon-192.png`, `icon-512.png`, `apple-touch-icon.png`
  (180×180) et `icon-maskable-512.png` (marge de sécurité, pour le lanceur
  Android) ; `icon.png` (512×512) reste en place pour les raccourcis déjà
  installés ; le logo maître est `image_NIMM_ePub.png` (1523×1523) et les icônes
  se régénèrent par `test_voix/_generer_icones_pwa.py --ecrire` ;
- **bouton « Installer l'application »** (`#installer-btn`, note
  `#installer-note`, clic porté par `_proposerInstallation()`) : il ouvre
  l'invitation du navigateur (`beforeinstallprompt`), et sinon il **explique** où
  chercher en nommant le navigateur (`_nomNavigateur()`) ; il s'efface quand
  l'application tourne déjà comme une application installée
  (`_applicationInstallee()` : `display-mode: standalone`, ou `appinstalled`)
  **et sur ordinateur** — `_majBoutonInstaller()` le cache aussi si
  `!_appareilMobile()` ;
- **grille de la bibliothèque** : `#book-grid`
  (`repeat(auto-fill, minmax(140px, 1fr))`, `gap: 16px`) et surtout
  `grid-auto-rows: max-content` — c'est cette ligne qui empêche les cartes de
  s'écraser ; `.book-card`, `.book-cover` (`aspect-ratio: 2/3`,
  `object-fit: cover`), `.book-title` (3 lignes au plus) et `.book-author` (une
  ligne, ellipse) ; sous `@media (max-width: 640px)` : colonnes
  `minmax(120px, 1fr)`, `gap: 12px`, titre **en entier** (`line-clamp: unset`) et
  auteur sur plusieurs lignes ;
- **chargement d'un chapitre** : `_demanderChapitre(index)` fait la requête, et
  `loadChapter()` ne pose `_currentChapter` qu'une fois la réponse reçue ;
  `CHARGEMENT_ESSAIS = 3` et `CHARGEMENT_PAUSE_MS = 1200` ; après un échec
  définitif, `_afficherEchecChapitre()` vide `_sentences` et `_paragraphStarts` et
  propose le bouton `.chapter-retry-btn` ;
- **accès** : le serveur écoute sur **8081** (`main.py`, `uvicorn` :
  `port=8081`) ; à l'extérieur, `tailscale serve --bg --https=8081
  http://localhost:8081` expose `https://<machine>.ts.net:8081` — ne pas mélanger
  avec l'IP Tailscale brute ;
- *vérifications* : `test_voix/test_chargement_chapitre.js` (**17 contrôles**),
  `test_voix/test_ids_ecran.py` (**190** — les contrôles **exécutés** ; le fichier
  en **écrit** 83, et c'est la convention de cette phrase : les boucles des
  sections en font plus qu'il n'y paraît), `test_voix/test_pwa_manifeste.py`
  (**26**), `test_voix/test_navigateur.js` (**15** — `_appareilMobile`,
  `_nomNavigateur`) et `test_voix/test_couverture_mobile.py` (Chromium, 12 cartes
  à trois tailles de texte).

#### Quatre vues dans une seule page
- **Choix du profil** : `view-profile` — « Qui lit ? », la vue active au chargement
- **Bibliothèque** : `view-library` — grille de livres (couverture + titre +
  auteur), bouton « Ajouter » (`#upload-btn` et `#upload-input`) et bouton
  « Installer l'application » (`#installer-btn`)
- **Lecteur** : `view-reader` — texte du chapitre, navigation chapitres, barre TTS,
  curseur glitch
- **RSVP** : `view-rsvp` — la lecture mot à mot (sujet à part)
- L'aiguillage est `showView(name)` : c'est lui, et lui seul, qui décide quelle vue
  est visible.

> **Correction du 23/09/2026 (audit de la documentation).** Ce titre annonçait
> « **Deux** vues dans une seule page » et ne listait que la bibliothèque et le
> lecteur : la page en porte **quatre** depuis l'arrivée du **choix du profil**
> (20/08/2026) et du **mode RSVP** — deux sujets documentés chacun dans sa partie,
> mais jamais comptés ici. Le nombre et les noms des vues sont désormais
> **contrôlés** (section 10 de `_verifier_faits_architecture.py`).

#### Chargement d'un chapitre — jamais de chapitre sauté (18/09/2026)
Constat de Laurent : « parfois le chapitre ne se charge pas correctement, et
zappe complètement un chapitre : il passe du quatre-vingt-un au
quatre-vingt-trois, surtout après une erreur de chargement ».

Cause : `loadChapter()` posait `_currentChapter = index` **avant** la requête.
Un échec laissait donc le lecteur sur le chapitre raté, avec les phrases du
chapitre **précédent** encore en mémoire ; à la fin de leur lecture,
l'enchaînement automatique appelait `loadChapter(_currentChapter + 1)` — et le
chapitre raté était sauté.

Correction, en trois temps (`frontend/app.js`) :
- `_demanderChapitre(index)` fait la requête et renvoie `null` en cas d'échec ;
  `_currentChapter` n'est posé qu'une fois la réponse **reçue** ;
- un échec est **retenté** (`CHARGEMENT_ESSAIS = 3`, `CHARGEMENT_PAUSE_MS =
  1200`) : un échec de chargement est presque toujours passager (serveur occupé,
  réseau qui vacille) ;
- après un échec définitif, `_afficherEchecChapitre()` **vide** `_sentences` et
  `_paragraphStarts` (plus de lecture fantôme de l'ancien chapitre) et affiche un
  message ainsi qu'un bouton `.chapter-retry-btn` (« Réessayer ce chapitre »).
- Au passage, `_pause(ms, signal)` accepte désormais l'absence de signal : elle
  le supposait toujours présent, ce qui aurait fait échouer la pause entre deux
  essais.

Vérification : `test_voix/test_chargement_chapitre.js` (**17 contrôles**) —
sans navigateur, il **exécute** le vrai code de `app.js` sur un faux DOM et un
faux serveur : panne persistante, panne passagère (un seul essai), chargement
normal.

#### Cartes de livres sur mobile — titre en entier (15/09/2026)
Demande de Laurent : sur son téléphone, la **couverture était rognée** par le
cadre de la vignette et le titre, limité à deux lignes, ne disait pas toujours
de quel livre il s'agissait. Choix retenu (**option A**) : la vignette reste
**recadrée** au format 2/3 (`.book-cover`, `object-fit: cover`) pour garder une
grille régulière, et c'est le **texte sous la vignette** qui rattrape
l'information — sur mobile, `.book-title` ne se limite plus à 2 lignes :
il s'affiche **en entier**, un peu plus grand, et `.book-author` passe à la
ligne au lieu d'être tronqué (`@media (max-width: 640px)`,
`frontend/styles.css`).

#### Grille de la bibliothèque — hauteur des lignes (16/09/2026)
Constat de Laurent sur mobile : les couvertures n'apparaissaient plus que sur
une bande du tiers haut, largeur intacte, les cartes se chevauchant « comme un
jeu de cartes qu'on fait glisser ». Cause : avec assez de livres pour remplir
plusieurs lignes, le navigateur dimensionnait les pistes `auto` de `#book-grid`
sur la hauteur **minimale** d'une carte. Or cette hauteur minimale est vue
comme **nulle** : le ratio 2/3 de la vignette dépend de la largeur, qui
dépend de la colonne (référence circulaire). Les données, elles, étaient
saines (18 couvertures valides en base et sur le disque). Correctif :
`grid-auto-rows: max-content` sur `#book-grid` — chaque ligne prend la hauteur
réelle de son contenu, les vignettes conservent leur ratio 2/3.
Sur PC, l'effet est le même dès qu'il y a beaucoup de livres (titres limités à
3 lignes, donc moins de hauteur de texte, mais la grille reste concernée).
Vérification : `test_voix/test_couverture_mobile.py` (Playwright/Chromium, sans
serveur : injecte le vrai `frontend/styles.css`, 12 livres, texte normal puis
agrandi à 130 % et 200 %). Avant correctif : 12/12 cartes écrasées (115 px de
haut pour 340 à 414 px de contenu). Après : 0/12, vignette au ratio attendu.

#### La barre de progression des cartes de livres (08/12/2026)

Remarque de Laurent : « ces barres font toutes la même taille, donc elles ne
représentent pas le niveau d'avancement — elles disent juste que le livre a été
entamé ». C'était exact : `renderLibrary` (`frontend/app.js`) écrivait une
largeur **fixe** de 35 % dès que `chapter_index > 0`.

La barre reçoit maintenant un pourcentage réel, calculé côté serveur :
`list_books()` (`main.py`) ajoute **`progress_pct`** à chaque livre, et
`renderLibrary` le met directement dans `fill.style.width`. Règles du calcul
(`_pourcentage_avancee`) :

- position mesurée au **poids des mots**, pas au numéro de chapitre :
  `_liste_mots_des_chapitres()` note le nombre de mots de chaque chapitre dans
  la colonne `books.chapter_words` (`"1200,3400,..."`), et le pourcentage est la
  part des mots **avant** le chapitre en cours (`progress.chapter_index`). Sur
  un même livre les chapitres vont de 1 000 à 40 000 mots : un simple
  « chapitre 3 sur 38 » annoncerait 8 % là où le lecteur est à 3 % ;
- la position est prise **au début** du chapitre en cours — volontairement
  approximative, pas au pixel ; livre jamais ouvert (`chapter_index` NULL) →
  0 % ; résultat arrondi à l'entier et borné à 0-100 ;
- un livre à peine commencé donne 0 ou 1 % (plusieurs livres ont de faux
  chapitres de 20 à 150 mots en tête, et la lecture y repart du début). La carte
  garde alors **2 %** de barre, pour ne pas perdre le signal « entamé » ;
  l'infobulle (`bar.title`) dit « Environ N % du livre » ou « Début du livre ».

*Pourquoi une colonne, et pas un calcul à chaque affichage* : compter les
chapitres d'un livre oblige à rouvrir l'EPUB (`core/epub_parser.get_chapters`) —
mesuré le 08/12/2026 à **5,5 s pour les 18 livres**, à chaque affichage de la
bibliothèque. La liste est donc écrite **une fois** : à l'import, et pour les
livres déjà en base par l'outil `_remplir_chapitres_livres.py` (idempotent,
`--tout` pour recalculer ; il a rempli les **18/18** le 08/12/2026).

*Vérification* : `_verifier_barre_progression.py` (lecture seule) appelle la
vraie route `/api/books` et contrôle les pourcentages des livres réels plus huit
cas construits à la main (`_pourcentage_avancee`). La liste des mots ne part
**jamais** vers le navigateur : `list_books()` la retire de la réponse.

#### Pas de framework
HTML/CSS/JS vanilla. Même approche que NIMM.

#### PWA
- manifest.json déclaré dans index.html
- Installable sur l'écran d'accueil Android depuis Chrome
- Fonctionne en plein écran via Tailscale
- `frontend/icon.png` (512×512) et `frontend/apple-touch-icon.png`
  (180×180) — fichiers requis par `manifest.json` et `index.html`,
  absents lors de la création initiale du projet (cause du logo
  générique affiché par Firefox tant qu'ils manquaient). Générés à
  partir du logo NIMM ePub (livre + bouche + ondes sonores, sans texte).

#### Accès HTTPS via Tailscale Serve
NIMM (chatbot, port 8080) et NIMM ePub (port 8081) tournent sur la même
machine et partagent le même nom Tailscale (`desktop-j60c3lb.tail6ba9d3.ts.net`),
chacun exposé en HTTPS sur un port dédié via Tailscale Serve :

```
tailscale serve --bg --https=443  http://localhost:8080   # NIMM (chatbot)
tailscale serve --bg --https=8081 http://localhost:8081   # NIMM ePub
```

- NIMM (chatbot) → `https://desktop-j60c3lb.tail6ba9d3.ts.net` (port 443
  implicite, pas visible dans l'URL)
- NIMM ePub → `https://desktop-j60c3lb.tail6ba9d3.ts.net:8081`

**Adresse de référence pour NIMM ePub : la ligne du dessus.** Éviter
l'IP Tailscale brute (`http://100.x.x.x:8081`) une fois la PWA installée
en HTTPS — mélanger les deux peut déclencher des erreurs de type
"Client sent an HTTP request to an HTTPS server" (confusion HSTS/cache
navigateur sur le même port). `tailscale serve status` permet de
vérifier les règles actives à tout moment.

**Firefox vs Chrome (PWA) :** Firefox Android installe en plein écran
mais lit le manifest de façon moins fiable que Chrome dans certains cas
(icône générique si un fichier référencé est introuvable). Vérifier que
`icon.png` et `apple-touch-icon.png` existent bien physiquement dans
`frontend/` si l'icône n'apparaît pas comme prévu.

**📲 « Je n'ai pas l'option Installer l'application » — le piège des icônes
(20/09/2026).** Constat de Laurent : Chrome lui propose d'installer **NIMM** (le
chatbot) mais **pas NIMM ePub**, alors que Brave et Firefox le laissent faire.
**Cause trouvée** : le manifeste déclarait **trois fois la même image**
(`icon.png`, 512×512) en annonçant `192x192`, `512x512` **et** `2048x2048`.
Chrome **vérifie que la taille annoncée correspond au fichier** : il rejetait donc
toutes les icônes — et sans icône valide de 192 px, l'entrée d'installation
n'apparaît pas. (Brave est plus permissif, et « installer » avec Firefox Android
n'est qu'un **raccourci**, pas une application.)

*Ce qui a été corrigé* : **un fichier par taille** — `icon-192.png` (192×192),
`icon-512.png` (512×512), `apple-touch-icon.png` (180×180) et
`icon-maskable-512.png` (512×512 **avec marge de sécurité**, pour que le lanceur
Android ne rogne pas le logo) — plus les `<link rel="icon">` correspondants dans
la page, un `start_url` propre (`/`) et un `id`. Les icônes se **régénèrent**
depuis le logo maître (`frontend/image_NIMM_ePub.png`, 1523×1523) avec
`test_voix/_generer_icones_pwa.py --ecrire`.

⚠️ **Le fichier `icon.png` (512×512) est conservé** : il n'est plus déclaré par
le manifeste, mais il peut encore servir d'icône à un raccourci déjà installé sur
un téléphone. *Vérification* : `test_voix/test_pwa_manifeste.py` (le manifeste,
**la taille réelle de chaque icône**, les critères d'installation de Chrome, et
le service worker sans lequel rien ne s'installe).

**Un bouton DANS l'application (20/09/2026).** Comme Chrome ne dit jamais
*pourquoi* il refuse d'installer (et que Laurent ne trouvait pas l'entrée du
menu), la bibliothèque porte un bouton **« 📲 Installer l'application »**
(`#installer-btn`) :

- si le navigateur sait installer (`beforeinstallprompt`, les Chromium), il
  déclenche **sa** fenêtre d'installation (`prompt()`) — plus besoin de chercher
  une icône dans la barre d'adresse ;
- s'il ne propose rien (Firefox, ou navigateur qui ne juge pas l'application
  installable), il **écrit où chercher** au lieu de ne rien faire ;
- il **disparaît** quand l'application tourne déjà comme une application
  installée (`display-mode: standalone`) ou après une installation réussie
  (`appinstalled`).

*Pourquoi deux issues* : un bouton qui reste muet au clic est un bouton qu'on
croit cassé — ici, **jamais** de silence. *Vérification* :
`test_voix/test_ids_ecran.py` (§ 3 septies).

> **Correction du 23/09/2026 (audit de la documentation).** Le paragraphe
> ci-dessus donne **deux** raisons de disparaître ; le code en porte une
> **troisième**, écrite le 20/09/2026 et jamais racontée ici : le bouton est aussi
> caché **sur ordinateur** — `_majBoutonInstaller()` le masque si
> `!_appareilMobile()` (navigateur de téléphone, ou écran tactile de 900 px et
> moins). Constat de Laurent, ce jour-là : « elle s'affiche maintenant sur la
> version PC ». Les deux fonctions pures (`_appareilMobile`, `_nomNavigateur`)
> sont tenues par `test_voix/test_navigateur.js` (**15 contrôles**).

**⚠️ Le piège qui expliquait tout (20/09/2026) : le navigateur INTÉGRÉ.** Laurent
voyait bien le bouton, mais il tombait sur la note « ton navigateur n'a pas
proposé l'installation » — et son menu (⋮) ne proposait **pas** « Installer »,
mais « **Ouvrir dans le navigateur Firefox** » et « **Ouvrir NIMM** » (avec un
bref passage par le logo et le 🥨 de NIMM avant d'afficher NIMM ePub). Lecture :
il n'était **pas dans Chrome**, mais dans le **navigateur intégré à une autre
application** (page ouverte depuis l'appli NIMM ou depuis le launcher) — et
**une fenêtre intégrée ne peut pas installer d'application**, c'est une limite
d'Android. Deuxième enseignement : son **navigateur par défaut est Firefox**, et
Firefox n'installe qu'un raccourci — d'où l'absence d'application et, plus tôt,
le DNS sécurisé, le raccourci au lieu d'une application et la lecture qui
s'arrête au verrouillage. **Le remède** : ouvrir l'adresse **directement dans
Chrome ou Brave** (icône du navigateur → taper l'adresse complète, `:8081`
compris → Entrée), et non par une page ouverte depuis une autre application. La
note du bouton dit maintenant ces deux causes.

**Pourquoi préférer CHROME ou BRAVE** (les deux Chromium) pour la PWA :
`navigator.mediaSession` y est complet — donc la **couverture**, la **barre de
progression** et les **boutons de l'écran verrouillé** fonctionnent (voir
« Lire écran verrouillé » plus bas) — et une application **installée** (WebAPK)
survit bien mieux au verrouillage qu'un onglet. Firefox Android, lui, n'installe
qu'un **raccourci**, a une Media Session réduite, et il est le navigateur de la
famille qui a déjà eu le problème de **DNS sécurisé** avec `*.ts.net`.

**🔎 Mémo diagnostic — « l'appli ne s'affiche pas depuis le téléphone »
(20/09/2026).** Vécu par Laurent : chez sa mère, **NIMM et NIMM ePub ne
s'affichaient pas**, alors que le **launcher** (`http://100.75.88.88:8765`)
répondait normalement, sans que rien n'ait changé sur le PC. **Ce contraste est
la clé du diagnostic** :

| Ce qui marche | Ce qui ne marche pas | Ce que ça veut dire |
|---|---|---|
| le launcher : IP + **HTTP** | les deux apps : **nom** + HTTPS | le tunnel est **debout**, c'est le **nom** (`*.ts.net`) ou le HTTPS qui tombe **côté téléphone** |

*Côté PC, à vérifier dans l'ordre (tout en lecture seule)* :
1. `tailscale status` → le PC et les téléphones de la famille sont-ils en ligne ?
2. `tailscale serve status` → les deux règles sont-elles là (443 → 8080,
   8081 → 8081) ?
3. les ports (`Get-NetTCPConnection -State Listen`) : **8080** (NIMM) et **8081**
   (NIMM ePub) écoutés — et sur 8081, l'**adresse Tailscale appartient à
   `tailscaled`** (le relais HTTPS), donc `http://100.75.88.88:8081` répond
   **400 « Client sent an HTTP request to an HTTPS server »** : c'est normal,
   c'est documenté juste au-dessus ;
4. le certificat : `curl -sS -o NUL -w "%{http_code} %{ssl_verify_result}"
   https://…:8081/` → attendu **200** et **0** (0 = vérification OK).
   ⚠️ **Piège du 20/09/2026** : un contrôle en **Python**
   (`ssl.create_default_context()` + `getpeercert()`) annonçait
   « certificate has expired » alors que le certificat était **valide**
   (13/09 → 12/12/2026, confirmé par `curl` **et** par .NET). **Vérifier un
   certificat avec `curl` ou `Invoke-WebRequest`, pas avec le `ssl` de Python
   sur cette machine.**
5. `tailscale cert <fqdn>` **génère** un certificat à la demande — à savoir :
   la commande **écrit deux fichiers dans le dossier courant** (`.crt` et
   `.key`). Ne jamais les laisser traîner, surtout pas dans le dépôt :
   préférer `--cert-file <chemin> --key-file <chemin>`.

*Côté téléphone*, c'est presque toujours **le même coupable**, déjà documenté
plus bas (section « cache HTTP ») : le **DNS sécurisé** (DNS over HTTPS) résout
`*.ts.net` chez Cloudflare/NextDNS **au lieu de** Tailscale → le nom ne se
résout plus, **même VPN actif**. Checklist dans l'ordre :
1. **DNS sécurisé** : Firefox (Paramètres → Vie privée → DNS sécurisé →
   **Désactivé**) ; sur Android, « **DNS privé** » ne doit pas viser un
   fournisseur ;
2. **Batterie sans restriction** pour Tailscale **et** pour le navigateur/PWA ;
3. **VPN toujours actif** si l'appareil le propose ;
4. **couper/rallumer le VPN Tailscale** sur le téléphone (10 s) **avant** de
   redémarrer : le redémarrage **reconstruit** la configuration DNS/VPN de
   Tailscale, c'est pourquoi il a « réparé » le problème le 20/09.

*Plan B possible, non retenu à ce jour* : un second accès en **HTTP clair** sur
un port libre, `tailscale serve --bg --http=8082 http://localhost:8081` → le
téléphone utiliserait `http://100.75.88.88:8082`, comme le launcher, sans
dépendre du nom ni du certificat. À décider avec Laurent (le PWA perd son
« service worker » en HTTP clair).

⏰ **À surveiller** : la **clé de ce PC expire le 24/10/2026** (`Self.KeyExpiry`
de `tailscale status --json`) — à cette date, l'ordinateur **sort du tailnet**
et plus rien n'est joignable. Désactiver l'expiration de cette machine dans la
console Tailscale (Machines → … → *Disable key expiry*).

---

### Logique TTS — app.js

**Aujourd'hui — l'état actuel en clair** (vérifié contre le code le 23/09/2026) :
- **une unité de lecture = une phrase** : `_buildSentences(text, decoupeDialogue)`
  remplit `_sentences` (`{text, paraIdx}`) et `_paragraphStarts`, le curseur est
  `_cursorIdx` (`_setCursor(idx)`) ; `_buildPlaylist(startIdx, endIdx)` **fige**
  la voix, la hauteur et la vitesse de chaque phrase (`_voiceForSentence(idx)`) ;
- **la vitesse d'une phrase vient de sa fiche** : `_vitesseDeFiche(rate)`, une
  fonction **pure** — un réglage neutre rend `PERSONNAGE_RATE_DEFAUT = '+0%'` ;
  le menu du bas ne règle que le **narrateur** ;
- **préchargement** : `_runTTS(startIdx, endIdx)` et son `pump()` tiennent
  `PREFETCH_CONCURRENCY = 2` requêtes simultanées sur une fenêtre de
  `PREFETCH_MAX_AHEAD_CHARS = 5000` caractères ; quand la page passe **en
  arrière-plan** pendant une lecture (`visibilitychange`), `_prechargementBurst`
  lève le plafond à `PREFETCH_MAX_AHEAD_CHARS_BURST = 400000` — c'est la
  « réserve à bloc » qui tient l'écran verrouillé ;
- **phrases-fleuves** : au-delà de `SPLIT_SENTENCE_CHARS = 500`,
  `_splitLongSentence()` coupe aux virgules en sous-segments de
  `SPLIT_SEGMENT_CHARS = 450`, tous porteurs du même `sentIdx` ;
- **pause entre paragraphes** : `PARAGRAPH_PAUSE_MS = 800` (montée de 300 à
  600 ms le 23/09/2026, puis à **800** le 24/09/2026 au soir — voir la chronique ;
  elle était revenue à 300 le 17/09/2026), portée par la phrase qui **commence**
  le paragraphe (quand le `paraIdx` change) et matérialisée par un bloc de silence
  `_blobSilence()` inséré **à l'intérieur** du morceau collé (`_collerWav`) —
  y compris quand cette phrase ouvre le morceau (défaut corrigé le 24/09/2026).
  Le silence de queue du moteur Kyutai est, lui, **rogné à
  0,20 s** (`modules/audio_queue.py`, appelé par `synthesize_kyutai`) : les deux
  réglages se cumulent, ils ont été décidés ensemble ;
- **respiration entre deux phrases** : `SENTENCE_PAUSE_MS = 300` (29/09/2026,
  choix de Laurent à l'oreille, **dans un chapitre**). L'histoire de cette valeur
  compte, parce qu'elle a changé deux fois le même jour : d'abord **200 ms**, sur
  un banc de **trois phrases isolées** (`_essais/_banc_respiration.py`, 0 / 200 /
  300 / 450 ms) ; puis Laurent a demandé à l'éprouver « sur plusieurs phrases
  dans un chapitre », ce que le banc `_essais/_banc_respiration_chapitre.py` a
  fait sur **12 phrases réelles de Monte-Cristo**, dans l'ordre et avec leurs
  paragraphes (200 / 250 / 300 / 400 ms) — verdict : **300 ms**. *La leçon* : une
  respiration se juge dans le fil d'une lecture, pas sur des phrases isolées.
  Avant le 29/09/2026 il n'y avait **rien** entre deux phrases : la seule
  respiration après un point était la marge de queue du rognage (**0,20 s**), quel
  que soit le moteur. Elle ne tombe qu'au **changement de phrase** (`sentIdx`),
  donc jamais entre les sous-segments d'une phrase longue, et la pause de
  paragraphe reste prioritaire ;
- **fondu d'entrée du moteur Qwen** : `FONDU_ENTREE_MS = 100` ms
  (`modules/audio_gain.py`, appliqué **en dernier** par `synthesize_qwen`, après
  la normalisation) — il éteint le **transitoire d'attaque** que la
  normalisation rendait audible (le « tic », déjà noté le 27/09/2026). Choix de
  Laurent à l'oreille (0 / 25 / 50 / 100 ms, `_essais/_banc_fondu.py`) :
  100 ms enlève le tic **sans** rendre le début des mots mou ;
- **réseau** : `FETCH_TIMEOUT_MS = 20000`, porté à `MOTEUR_LENT_TIMEOUT_MS =
  90000` pour les **moteurs lents** (`VOIX_MOTEUR_LENT = ['kyutai:', 'qwen:']` —
  corrigé le 28/09/2026, voir la chronique) ; `waitUnitNetworkRetry()` retente
  et repart seule ; le message parlé
  `MESSAGE_HORS_LIGNE` part après `MESSAGE_ATTENTES_AVANT = 2` attentes, puis au
  plus une fois par `MESSAGE_RAPPEL_MS = 45000` ;
- **états** : `_ttsState` — `idle` → `loading` → `playing` ⇄ `paused` → `idle`
  (`_startTTS` / `_pauseTTS` / `_stopTTS`, dessinés par `setTTSUI(state)`) ; le
  curseur ne bouge ni à la pause ni à l'arrêt ;
- **mobile** : `_isTouchDevice` ; le **tap** ouvre le panneau « voix de cette
  phrase » (`_openVoicePanel(idx)`, `_personnageDePhrase`, `_voixDePhrase`) et ne
  lit plus ; la liste des voix est `_lignesVoixListe()` (**pure**) →
  `_peindreListeVoixPhrase()` → `_choisirVoixPhrase()`, l'aperçu
  `_apercuVoixPhrase(voixId, btn)` ;
- **navigation** : `_PAS_PARAGRAPHES = 4` pour le saut moyen, une phrase pour
  ◀ / ▶, et le casque suit la **phrase** (`previoustrack` / `nexttrack` →
  `_cursorSentPrev()` / `_cursorSentNext()`) ;
- **tiroir du bas** : `_tiroirLecteurOuvert = null` (l'écran décide tant que la
  poignée n'a pas été touchée), `_tiroirLecteurDoitEtreOuvert()` (**pure**),
  `_appliquerTiroirLecteur()` — l'état est porté par `aria-expanded` ;
- *vérifications* : `test_voix/test_voix_phrase.js` (**50 contrôles**),
  `test_voix/test_sauts_navigation.js` (**15**),
  `test_voix/test_vitesse_personnage.js` (**27**),
  `test_voix/test_tiroir_lecteur.js` (**38**),
  `test_voix/test_lecteur_media.js` (**42**),
  `test_voix/test_message_reseau.js` (**8**).

#### Structure de données
Le texte de chaque chapitre est découpé côté client en deux niveaux :

```
Chapitre
 ├── Paragraphe 0
 │    ├── Phrase 0  ← span data-idx="0"
 │    ├── Phrase 1  ← span data-idx="1"
 │    └── Phrase 2  ← span data-idx="2"
 ├── Paragraphe 1
 │    ├── Phrase 3  ← span data-idx="3"
 │    └── Phrase 4  ← span data-idx="4"
 └── ...
```

- `_sentences[]` — tableau plat de toutes les phrases `{text, paraIdx}`
- `_paragraphStarts[]` — index de la première phrase de chaque paragraphe
- `_cursorIdx` — position du curseur glitch (phrase en cours)

#### Curseur glitch
- Toujours actif sur une phrase, que le TTS soit en lecture ou non
- Sert de repère visuel au coup d'œil (pas besoin de regarder l'écran)
- Remplace le tooltip "Lire à partir d'ici" sur mobile
- Le tooltip reste disponible sur desktop (sélection de texte → clic)

#### Sélection de texte régularisée (desktop, 23/08/2026, 2e passe)
Au `mouseup` sur le lecteur, `_selectionSentenceRange()` calcule la plage
de phrases couverte par la sélection (`anchorNode`/`focusNode` → spans
`.sentence-span` → `data-idx`, min/max) et la sélection est **étendue au
début de la première phrase et à la fin de la dernière** : la sélection
est toujours un nombre entier de phrases, jamais 1 seul mot au milieu
d'une phrase.
- Clic "Lire à partir d'ici" sur **plusieurs phrases** : lecture bornée
  de la première à la dernière phrase de la sélection (`_runTTS(start, end)`)
  puis arrêt — pas de passage automatique au chapitre suivant (`endIdx` défini).
- Sélection sur **une seule phrase** : lecture continue à partir d'elle,
  comportement historique inchangé.

#### "Lire à partir d'ici" sur mobile (23/08/2026, 2e passe — **modifié le 15/09/2026**)
Sur mobile, le long-press sur le texte déclenche le menu natif du navigateur
(copier/coller) : la sélection "Lire à partir d'ici" du desktop est donc
inutilisable. Le lecteur détecte l'appareil tactile (`_isTouchDevice`,
`ontouchstart` / `maxTouchPoints`) et propose :
- **Tap simple sur une phrase** : depuis le **15/09/2026** (demande de Laurent),
  il n'entraîne **plus** la lecture : il ouvre le **panneau « voix de cette
  phrase »** (voir la section suivante). Un tap ne fait rien d'autre — la
  lecture "à partir d'ici" passe désormais par la sélection longue.
- **Sélection longue** : le tooltip "Lire à partir d'ici" s'affiche aussi
  au-dessus des poignées natives (détection via `selectionchange`, plus
  fiable que `mouseup` sur tactile), avec lecture bornée de la plage couverte.
  La sélection visuelle n'est **pas** étendue aux phrases complètes sur
  mobile (contrairement au desktop) pour ne pas casser le copier/coller
  natif — le bouton calcule quand même la plage de phrases via
  `_selectionSentenceRange()`.
- Les clics souris (desktop) sont ignorés par le tap via
  `e.pointerType === 'mouse'` pour ne pas perturber la sélection de texte
  native.

#### Panneau « voix de cette phrase » (15/09/2026)
Demande de Laurent : sur mobile, il voulait voir **à qui appartient la voix**
d'une phrase et pouvoir la changer — sans que le tap lance la lecture.

- **Ouverture** : tap sur une phrase (mobile, hors fin de sélection) ou bouton
  **« 🎭 Voir la voix »** du tooltip de sélection (PC, ajouté à côté de « Lire à
  partir d'ici »). Les deux passent par `_openVoicePanel(idx)`.
- **Contenu** : début de la phrase, **qui parle** (`_personnageDePhrase()` :
  le personnage attribué, ou *Narration* quand la phrase n'en a pas — valeur
  `narration` incluse), et **la voix** réellement utilisée
  (`_voixDePhrase()` : voix de la fiche de casting, sinon voix du lecteur).
  La voix est **nommée par le catalogue** (`_libelleCatalogue`), jamais par son
  identifiant technique, et les réglages non neutres sont rappelés
  (« vitesse +10 % · hauteur −8 Hz »).
- **Changement — la LISTE des voix (22/09/2026)** : un **menu déroulant**
  (`_remplirMenuVoixPhrase`, groupes Femmes / Hommes / Autres) occupait cette
  place. Il a été **remplacé** par une **liste de l'application** (voie **B**,
  choisie par Laurent) : la liste ouverte d'un menu déroulant est **dessinée par
  le téléphone** (fond clair, grosse police), et son libellé ne peut **pas**
  passer à la ligne sur commande — c'est **mesuré**, voir « Le saut de ligne dans
  un libellé de menu » plus haut. La liste, elle, est faite de vrais éléments de
  page : elle prend le thème, et chaque voix s'écrit sur **DEUX lignes**
  — `♀️ Anna 🇫🇷 adulte grave`, puis `🧬 · LIBRE` (état de la voix). Un **▶** par
  voix l'écoute **sans rien changer**, un **tap sur la ligne** choisit la voix
  (marquée d'un **✔** et d'un liséré doré), et un **champ de recherche** filtre
  par prénom ou provenance — jusqu'à 175 voix, là où le menu les faisait défiler
  à l'aveugle. Architecture : `_lignesVoixListe()` est une fonction **pure**
  (elle rend les lignes : groupes, tri par prénom, recherche, et la voix en place
  mais plus proposée gardée sous « ⚠️ Voix actuelle »), `_peindreListeVoixPhrase()`
  les dessine, et `_choisirVoixPhrase()` reprend **exactement** l'ancien
  gestionnaire `change`. Pour un **personnage**, l'enregistrement passe par
  `_updateCharacterVoice()` (route `PUT /api/books/{id}/cast/voice`, la même que
  la fenêtre du casting) — elle renvoie **`true`/`false`** pour que le panneau
  dise si l'enregistrement a réussi ; pour *Narration*, c'est `#voice-select`
  (voix du lecteur) qui est changé. Dans les deux cas, une lecture en cours est
  **relancée** pour que le changement s'entende tout de suite (playlist figée par
  construction, cf. la règle du 15/09/2026). *Coût assumé et annoncé* : **un tap
  de plus** pour changer une voix. Le libellé d'une voix est resté **d'une
  ligne** partout ailleurs : `_libelleVoix` est désormais l'assemblage de
  `_identiteVoix()` (symbole, prénom, drapeaux, âge, timbre) et de
  `_iconeMoteurVoix()` (l'icône du moteur).
  *(Audit de la documentation, 22/09/2026 : cette page, et le BACKLOG, nommaient
  la fonction pure « _lignesVoixPhrase() » — un nom qui n'a jamais existé dans
  `app.js`. Le nom réel, vérifié, est `_lignesVoixListe()` : corrigé aux deux
  endroits.)*
- **Aperçu** : bouton « ▶ Écouter » (`_apercuVoixPhrase()`) — la voix
  choisie dit un extrait **de la phrase ouverte**, avec la vitesse et la
  hauteur du personnage (celles du lecteur pour la narration) ; si le moteur
  est éteint, le panneau l'indique sans se bloquer. Depuis le 22/09/2026, la
  fonction prend **la voix et le bouton** (`_apercuVoixPhrase(voixId, btn)`) :
  chaque ▶ de la liste écoute **SA** voix, et le bouton du bas écoute la voix
  marquée.
- **Porte vers le casting (20/09/2026)** : bouton **« 🎭 Ouvrir dans le
  casting »** (`#voice-phrase-cast-btn`). Idée de Laurent le jour même : « cette
  modale est moins riche que Casting des voix ». Le panneau ne change qu'**une**
  voix ; pour le reste — cadenas 🔒, curseurs **vitesse et hauteur**, tiroir 🗣️
  des voix libres, badges d'état — le bouton ouvre la **vraie fenêtre** sur le
  personnage, **surligné** un instant. On n'a donc **pas remplacé** le panneau :
  il est le **seul** à savoir dire **qui parle dans cette phrase** (le casting
  est par livre, pas par phrase), et le geste fréquent (lire → taper → changer
  la voix) doit rester **léger** — la fenêtre du casting, sur un livre à
  176 personnages, ferait perdre la position de lecture. Trois garde-fous :
  le bouton est **caché pour la narration** (le narrateur n'a pas de ligne dans
  le casting : sa voix se change dans le menu du haut) ; le panneau est
  **fermé** en ouvrant le casting (jamais deux fenêtres empilées) ; et la porte
  **ramène toujours au personnage** — si un filtre d'état (« ⚠ à caster »,
  « ⧉ voix partagée », « 🔓 voix libres ») ou la recherche le cachait, on revient
  d'abord à la liste complète, sinon on ouvrirait une fenêtre où il est
  invisible **sans rien expliquer**. Le surlignage réutilise
  `_allerAuPersonnage()`, celui des noms cliquables du badge « partagée avec… » :
  même repère que le 19/09/2026, rien de nouveau à apprendre.
- **Fermeture** : croix, tap à côté de la feuille, ou touche `Échap`. Le
  panneau est aussi fermé au **changement de chapitre** (les index de phrases
  changent, il pointerait sur la mauvaise phrase).
- **Présentation** : feuille collée en bas d'écran sur mobile (avec l'animation
  `slide-up`), petite fenêtre centrée à partir de 641 px de large
  (`frontend/styles.css`). La **liste des voix** défile **elle-même**
  (`max-height: 38vh`) : les boutons du bas (« ▶ Écouter », « 🎭 Ouvrir dans le
  casting ») restent donc atteignables, même avec 175 voix. *Vérification* :
  `test_voix/test_voix_phrase.js` (**50 contrôles**, sans navigateur, dont
  **19 pour la liste des voix** — deux lignes, groupes, tri, recherche, voix hors
  liste — et **5 pour la porte** vers le casting).

#### Navigation

**Barre refaite le 20/09/2026** (demande de Laurent : « J'ai 2 boutons "retour
rapide" qui font la même chose. Si tu peux en retirer un, et mettre tous les
boutons comme des icônes […] un genre de marron foncé, flèches blanches »).
Elle est maintenant **symétrique**, avec **six flèches dessinées (SVG)** autour
du bouton de lecture, et **trois niveaux de saut** — le nombre de triangles dit
la taille du pas :

| Bouton | Action |
|---|---|
| ⏮ chapitre précédent | Chapitre précédent (`#prev-btn`, assombri au premier chapitre) |
| ⏪ retour moyen | **`_PAS_PARAGRAPHES` paragraphes d'un coup** (`#para-prev-btn`) |
| ◀ phrase précédente | **Phrase** précédente (`#sent-prev-btn`) |
| ▶️ / ⏸ | Lecture / Pause depuis le curseur |
| ▶ phrase suivante | **Phrase** suivante (`#sent-next-btn`) |
| ⏩ avance moyenne | **`_PAS_PARAGRAPHES` paragraphes d'un coup** (`#para-next-btn`) |
| ⏭ chapitre suivant | Chapitre suivant (`#next-btn`, assombri au dernier chapitre) |

*Pourquoi trois niveaux* (idée de Laurent, le même jour, après essai) : « le saut
de paragraphe correspond **très souvent** à un saut de phrase » — donc sauter
**un** paragraphe ne se distinguait pas d'un saut de phrase. Le saut moyen saute
donc **plusieurs** paragraphes (`const _PAS_PARAGRAPHES = 4;` dans `app.js` —
**une seule ligne à changer** pour ajuster), et la phrase a sa propre paire
◀ / ▶. Les trois fonctions sont **bornées** : on ne dépasse jamais la fin du
chapitre (le saut est ramené au dernier paragraphe) et on ne recule jamais avant
le début. C'est exactement ce que vérifie `test_voix/test_sauts_navigation.js`
(le pas lu dans le fichier, les trois niveaux, et les bords).

*Pourquoi des SVG et non des emojis* : **un emoji ne peut pas être blanc** — il
garde ses couleurs, ou s'affiche en petit noir et blanc selon le clavier. C'est
ce qui faisait **deux familles de boutons** dans la même barre (chevrons dessinés
pour les chapitres, emojis ⏮⏪⏭ pour les phrases). Les six partagent maintenant
une seule règle de style (`#prev-btn, #next-btn, #para-prev-btn, #para-next-btn,
#sent-prev-btn, #sent-next-btn`), avec les variables `--nav-btn` /
`--nav-btn-survol` / `--nav-btn-bord` (marron foncé dérivé de l'or du thème). La
barre **se resserre sur téléphone** (`@media (max-width: 640px)` puis `380px`) :
six boutons de 40 px et le bouton de lecture ne tiennent pas autrement.

*Historique des retouches* (utile pour ne pas refaire les allers-retours) :
**15/09** — le ⏩ « phrase suivante » est retiré, il doublonnait avec ⏭
« paragraphe suivant » ; **20/09 (matin)** — on retire les deux boutons « en
arrière » côte à côte (⏮ paragraphe et ⏪ phrase, qui semblaient faire la même
chose) au profit d'une paire symétrique, le pas devenant la phrase ; **20/09
(même jour, après essai de Laurent)** — **trois niveaux** : le paragraphe revient
comme saut **moyen** (4 d'un coup) et la phrase gagne sa paire ◀ / ▶. Le
conteneur `#tts-nav` qui enveloppait les boutons a disparu au passage.

**Le mode RSVP a quitté la barre** (même jour) : c'est un **mode de lecture**, pas
une flèche. Il rejoint la ligne des boutons d'action et s'appelle maintenant
**« 👀 Lecture Rapide »** (demande de Laurent), avec le même style que ses
voisins.

*Le casque et l'écran verrouillé* restent sur la **phrase** :
`navigator.mediaSession` (`previoustrack` / `nexttrack`) appelle
`_cursorSentPrev()` / `_cursorSentNext()` — soit exactement le pas des flèches
◀ / ▶ (et non celui des ⏪ / ⏩, qui sautent plusieurs paragraphes).

La navigation pendant la lecture coupe le TTS en cours et repart
immédiatement depuis la nouvelle position du curseur.

#### Le tiroir du menu du bas (22/09/2026)

Demande de Laurent : « Pour le menu du bas, on va faire un tiroir. Il faut
afficher uniquement les boutons de lecture […]. Dessous, tout le reste du menu
qui s'ouvre en ouvrant ce menu tiroir. »

Le pied du lecteur (`#reader-footer`) est donc coupé en deux par une **poignée**,
`#reader-tiroir-btn` (un chevron SVG et le mot « Menu »), placée **entre**
`#reader-nav` (les sept commandes de lecture) et `#reader-settings` (tout le
reste) :

| Partie | Contenu | Affichage |
|---|---|---|
| Haut | `#tts-progress-row` + `#reader-nav` | toujours visible |
| Poignée | `#reader-tiroir-btn` | visible sur téléphone, **masquée au-delà de 641 px** |
| Tiroir | `#reader-settings` : voix multiples, écouter les voix, onglets, lecture rapide, vider le cache, voix du narrateur, vitesse, voyant « Réparer » | **replié sur téléphone**, toujours ouvert sur ordinateur |

*Deux règles, les mêmes que pour le tiroir du casting* : l'état de départ est
`null` (`let _tiroirLecteurOuvert = null;`) — tant que Laurent n'a pas touché la
poignée, le tiroir **suit la taille de l'écran**
(`_tiroirLecteurDoitEtreOuvert`, fonction **pure**, éprouvée par
`test_voix/test_tiroir_lecteur.js`) ; dès qu'il la touche, **son choix l'emporte**
pour toute la session, y compris après une rotation du téléphone.

*L'état est porté par `aria-expanded`, jamais par le dessin* :
`_appliquerTiroirLecteur()` masque ou montre `#reader-settings` (classe
`hidden`), pose `aria-expanded` et le libellé d'accessibilité, et **le CSS ne
fait que dessiner cet état** — le chevron se retourne
(`#reader-tiroir-btn[aria-expanded="true"] svg { transform: rotate(180deg); }`)
et la poignée prend la couleur d'accent. Le tiroir s'ouvre **vers le haut**,
d'où le chevron qui regarde en l'air quand il est fermé. Ce qu'annonce un lecteur
d'écran ne peut donc pas contredire ce qu'on voit.

Elle est appliquée à l'**entrée dans le lecteur** (`showView('reader')`) et au
**redimensionnement** — ce dernier seulement tant que Laurent n'a pas donné son
avis.

*Mesuré* (`test_voix/test_tiroir_lecteur_rendu.py`, Playwright, le vrai pied du
lecteur sur 360 px de large) : **137 px** de pied replié contre **249 px** ouvert
— **112 px rendus au texte** —, poignée de **332 × 26 px**, les sept boutons sur
**une seule ligne**, aucun débordement ; sur ordinateur (1200 px), la poignée
**n'existe pas** et les réglages restent affichés, comme avant.

#### Préchargement audio (lecture phrase par phrase — session du 08/09/2026)
Lecture **phrase par phrase** : chaque phrase est synthétisée en un fichier
audio séparé (`_buildPlaylist`, app.js). Plus aucune fusion de phrases en
« groupes » : l'audio démarre exactement quand la voix commence la phrase,
donc la surbrillance (curseur glitch) est posée sur la frontière réelle et
n'a plus besoin d'être estimée pendant la lecture (`timeupdate` supprimé).

Un **prefetcher de fond** (`_runTTS` / `pump()`) précharge la suite du
chapitre en continu, avec un parallélisme borné
(`PREFETCH_CONCURRENCY` = 2) et une fenêtre glissante plafonnée à
`PREFETCH_MAX_AHEAD_CHARS` = 5000 caractères (~5-6 min d'audio, mémoire
maîtrisée : les voix locales Kokoro/Piper renvoient du WAV non compressé).
La fenêtre glisse au fil de la lecture : en conditions normales, la
lecture ne dépend plus du réseau au moment du passage
d'une phrase à la suivante.
**Conséquence à connaître : la voix de chaque phrase est FIGÉE au lancement**
(session du 15/09/2026). `_buildPlaylist()` calcule la voix et la hauteur de
chaque phrase **une fois pour toutes** (`units[i].voice` / `pitch`, d'après
`_voiceForSentence()`), et le prefetcher télécharge les blobs correspondants :
une playlist en cours ne « voit » donc pas un changement de voix. C'est ce qui
faisait qu'après avoir modifié la voix d'un personnage dans la fenêtre du
casting, la suite du chapitre continuait avec l'**ancienne** voix — et qu'il
fallait fermer puis rouvrir l'application sur mobile pour que le changement
prenne (constat de Laurent). D'où la règle désormais appliquée par
`_updateCharacterVoice()` : **si une lecture est en cours** (`playing` ou
`loading`), on arrête et on relance depuis la phrase en cours
(`_stopTTS()` + `_startTTS()`), ce qui reconstruit la playlist et les blobs
avec les bonnes voix ; si la lecture est **en pause**, on ne relance rien (la
pause est respectée, la prochaine lecture reconstruira la playlist).
*Garde-fou* : `test_voix/test_ids_ecran.py` (§ 7). *Piste d'amélioration
notée au BACKLOG* : appliquer le changement aux seules phrases **pas encore
lues**, sans reprendre la phrase en cours.

**La VITESSE de chaque phrase — corrigée le 20/09/2026.** Jusqu'à ce jour,
`_buildPlaylist()` mettait bien la **voix** et la **hauteur** dans chaque unité
de lecture, mais **pas la vitesse** : `_runTTS` lisait celle du menu du haut
(`#speed-select`) **une seule fois**, et l'appliquait à toutes les phrases. Les
curseurs de vitesse de la fenêtre du casting enregistraient donc leur valeur en
base **sans aucun effet audible**. Mesure faite dans la base ce jour-là :
**131 fiches sur 1 232** portaient une vitesse réglée (de −25 % à +20 %) que
personne n'avait jamais entendue ; les 594 hauteurs, elles, fonctionnaient (le
`pitch` était déjà transmis).
*Règle appliquée (clarifiée par Laurent le 20/09/2026, le soir — la première
version, livrée le matin, faisait suivre le menu aux personnages non réglés)* :
`_voiceForSentence()` renvoie aussi `rate`, par la fonction **pure**
`_vitesseDeFiche()` ; l'unité porte `rate`, et `launchFetch()` appelle
`_fetchAudio(…, u.rate || rate, …)`. Trois cas :
1. **fiche avec un vrai réglage** → la vitesse de la fiche ;
2. **fiche sans réglage** (personnage avec voix dédiée, curseur jamais touché) →
   la constante de la page `PERSONNAGE_RATE_DEFAUT = '+0%'` (le réglage nommé
   **« Normale »** dans le menu) : le menu du bas **n'est pas un réglage
   général, c'est celui du NARRATEUR**, il ne touche donc plus aux dialogues ;
3. **récit et petits rôles** (lus par le narrateur) → `rate` **nul**, donc la
   **vitesse du menu** : c'est le tempo du narrateur.
*Le neutre ne compte pas* comme un réglage : une fiche à `+0%` — le cas de
**1 101** personnages — rend `null` de `_vitesseDeFiche()`, et c'est la
constante `PERSONNAGE_RATE_DEFAUT` qui décide ensuite (« Normale »).
*Piste écartée le même jour* : une colonne `books.narrator_rate` (vitesse du
narrateur **par livre**, sur le modèle de `narrator_voice`) a été proposée puis
**abandonnée** par Laurent — le menu du bas reste un réglage **global**, donc
**aucune écriture en base ni colonne ajoutée**.
*Garde-fou* : `test_voix/test_vitesse_personnage.js` (**27 contrôles**, dont
« menu sur Lente : le personnage sans réglage reste à Normale » et le
**câblage** de l'appel dans `app.js`, puisque `_runTTS` n'est pas exécutable
sans navigateur).
*Validé à l'oreille par Laurent le **20/09/2026*** (« testé et validé ») : les
personnages réglés s'entendent enfin, et le menu du bas ne change plus que le
narrateur.
*Reste ouvert* (BACKLOG) : un changement du **menu du bas** — donc de la vitesse
du narrateur — pendant une lecture ne s'entend qu'à la reprise : le gestionnaire
de `#speed-select` ne relance rien, et la fenêtre de préchargement (jusqu'à
~5-6 min d'audio) garde l'ancienne vitesse.



Chaque requête TTS a un timeout (`FETCH_TIMEOUT_MS` = 20 s) : quand
Android suspend le réseau de la page (écran verrouillé) sans lever
d'erreur, la requête zombie est abandonnée puis relancée au lieu de rester
bloquée pour toujours. La lecture **attend patiemment le réseau**
(`waitUnitNetworkRetry`) et **repart seule** dès qu'il revient.

**Le lecteur parle pendant une coupure réseau** (session du 15/09/2026) : au
lieu de faire patienter en silence (spinner), il annonce à voix haute
« Pas de réseau, veuillez patienter… ». Le message est **préparé une fois au
lancement de la lecture** — donc pendant que le réseau fonctionne encore — avec
**la voix du narrateur**, puis conservé en mémoire sous forme de blob : il peut
être joué **réseau coupé**, ce qu'aucun appel au serveur ne permettrait à ce
moment-là. Rythme : première annonce après **~8 s** d'attente
(`MESSAGE_ATTENTES_AVANT` = 2 attentes de 4 s), puis **au plus une toutes les
45 s** (`MESSAGE_RAPPEL_MS`) ; le message est coupé à la mise en pause ou à
l'arrêt. Le texte est une constante en haut de `app.js` (`MESSAGE_HORS_LIGNE`),
faite pour être changée à volonté. Si le message n'a pas pu être préparé, la
lecture s'en passe simplement (aucune erreur) — vérifié par
`test_voix/test_message_reseau.js`.


Pour les voix des **moteurs lents**, ce délai est porté à `MOTEUR_LENT_TIMEOUT_MS`
(90 s) : Kyutai calcule une phrase en gros en deux fois sa durée de lecture, et
le cloneur Qwen (`qwen:`) est dans le même cas (×0,45-0,51 mesuré le 26/09/2026,
×0,8 annoncé par `qwentts.cpp` le 28/09) — un délai de 20 s abandonnerait une
longue phrase en plein calcul.

**Corrigé le 28/09/2026** (`VOIX_MOTEUR_LENT` dans `app.js`) : avant, **seules**
les voix `kyutai:` avaient ce délai, toutes les autres héritaient des 20 s. Or
un morceau de phrase peut atteindre `SPLIT_SEGMENT_CHARS = 450`, soit **~30 s de
parole** : la requête était abandonnée **en plein calcul** puis relancée, ce qui
s'entend comme un blanc suivi de la phrase reprise. C'est l'explication retenue
des « trop de blancs » de l'essai Qwen du 26/09/2026 — un blanc de **chronomètre**
et un moteur **lent** sont deux choses différentes, et c'est la première fois
qu'on pourra les séparer à l'oreille (à confirmer).

Et quand le
serveur répond **503** (moteur Kyutai éteint — erreur définitive, pas une
coupure réseau), la lecture s'arrête en affichant le message du serveur
(`_ttsFatalError`) au lieu d'attendre indéfiniment.

#### États TTS
`idle` → `loading` → `playing` ⇄ `paused` → `idle`

Sur pause : le curseur reste sur la phrase en cours.
Sur stop : le curseur reste en place (ne revient pas au début).

#### Persistance du curseur
`cursor_idx` est sauvegardé 3 secondes après chaque mouvement du curseur
(via `_setCursor`), en plus des événements scroll et changement de chapitre.
À l'ouverture d'un livre, le curseur glitch est restauré exactement
sur la dernière phrase lue.

#### Découpage audio — phrases et sous-segments (session du 08/09/2026)
`_buildPlaylist(startIdx, endIdx)` remplace l'ancien `_buildAudioGroups`
(fusion en groupes de ~1500 caractères, abandonnée). Une **unité de
lecture = une phrase**, jamais un paquet de phrases : le rythme est
régulier (fini les blocs « quelques mots » à côté de blocs d'un paragraphe
presque entier) et la surbrillance peut coller à la voix.

- Une phrase de plus de 500 caractères (`SPLIT_SENTENCE_CHARS`) reste
  découpée en sous-segments de synthèse aux virgules/points-virgules
  (max 450 car., `SPLIT_SEGMENT_CHARS`) : les phrases-fleuves des vieux
  romans ne produisent ni coupure en plein milieu du texte ni un seul
  bloc géant. Tous les sous-segments gardent le même index de phrase :
  le curseur reste posé sur la phrase pendant toute sa durée.
- `endIdx` optionnel : une **plage délimitée** (issue d'une sélection de
  texte) ne déclenche pas le passage automatique au chapitre suivant.
- Les phrases de voix/pitch différents (voix multiples) s'enchaînent
  naturellement, chacune avec sa voix — plus de notion de « groupe de
  même voix » à reconstruire.

Le curseur glitch est posé **au moment où l'audio de la phrase démarre**
et ne bouge plus jusqu'à la fin de la phrase (suppression du suivi estimé
`timeupdate` de l'ancien `_playBlob`) : la surbrillance reste au plus près
de la voix lue, au maximum une phrase à la fois.

#### Pause entre paragraphes
Dans la boucle de lecture `_runTTS`, avant de jouer une nouvelle unité
audio (phrase ou sous-segment), on compare le `paraIdx` de la phrase
précédente et de la phrase courante (`_sentences[...].paraIdx`). Si le
paragraphe change (ex : un titre de chapitre suivi du premier paragraphe
de texte), une pause silencieuse de `PARAGRAPH_PAUSE_MS` est insérée via
`_pause()` avant de poursuivre. La pause est interrompable immédiatement si le
TTS est stoppé pendant son écoulement (respect du signal d'abort).

> **Ce paragraphe décrit le mécanisme d'origine (avant le 20/09/2026).** Depuis
> le collage des phrases en un seul morceau, la pause n'est plus un `_pause()`
> entre deux fichiers : la phrase qui **ouvre** un paragraphe porte
> `pauseAvantMs`, et `_collerWav()` intercale un bloc de silence `_blobSilence()`
> **avant** elle, à l'intérieur du morceau collé. C'est aussi ce qui permet à
> `_jouerMorceauColle()` de compter ces pauses dans ses bornes (le curseur reste
> donc au bon endroit) — et c'est exactement là qu'un défaut se cachait, réparé le
> 24/09/2026 : voir la mise à jour en fin de sous-section.

**Mise à jour du 15/09/2026 — la pause passe à 0 (idée de Laurent, à
l'écoute d'une heure du Comte de Monte-Cristo).** La valeur avait déjà été
réduite de 500 ms à 300 ms le 23/08/2026 ; à l'usage, Laurent a constaté que
les **successions de petites répliques entre deux interlocuteurs** restaient
« hachées ». Or dans un dialogue, **chaque réplique est un paragraphe** :
la pause de 300 ms s'ajoutait donc à chaque échange, **par-dessus** le
silence de fin de phrase du moteur. La mesure faite le même jour a montré que
ce silence de queue était le vrai coupable (XTTS : 0,54 à 0,91 s, variable
d'une phrase à l'autre ; Edge : déjà ramené à 0,25 s depuis le 08/09/2026).
Une fois le silence de queue XTTS ramené lui aussi à 0,25 s (voir plus bas),
la pause ajoutée par le lecteur devenait inutile : `PARAGRAPH_PAUSE_MS` est
donc passé à **0** (mettre 300 rétablit l'ancien comportement).

> **Le retour en arrière, jamais écrit ici — corrigé le 23/09/2026.** La pause est
> **revenue à 300 ms** dès le **17/09/2026** : à l'écoute de Kyutai, Laurent a
> trouvé que « le point passe très très vite » et les sauts de ligne trop rapides
> (le commentaire de `PARAGRAPH_PAUSE_MS` dans `app.js` raconte ces deux
> révisions : 100 ms, puis 300 ms). Le passage à 0 décrit ci-dessus n'a donc tenu
> que **deux jours** — et **cette page a annoncé « 0 » pendant six jours alors que
> le code portait 300**. Relevé par l'audit de `ARCHITECTURE.md` (étape 3, le bloc
> « Aujourd'hui ») le 23/09/2026, et désormais contrôlé par
> `_verifier_faits_architecture.py`.

**Mise à jour du 23/09/2026 — la pause monte à 600 ms, et Kyutai est rogné
(0,20 s).** Retour d'écoute de Laurent, toujours sur Kyutai : les pauses après
les points restent « un peu longues », et les sauts de ligne enchaînent « trop
rapidement ». Les deux réglages **se cumulent**, donc ils ont été changés
ensemble : `PARAGRAPH_PAUSE_MS` passe de **300 à 600 ms**, pendant que le
**silence de queue du moteur** passe de 0,37 s (médiane mesurée sur les 300
fichiers du cache) à **0,20 s** (`modules/audio_queue.py`, `QUEUE_GARDEE_S`).
Sans le second, augmenter la pause n'aurait servi à rien : les sauts de ligne
auraient **perdu** de l'air au lieu d'en gagner. Détail et mesure : le sujet
« ✂️ Rognage des silences de bord ».

**Mise à jour du 24/09/2026 au soir — la pause monte à 800 ms, et un défaut du
collage est réparé.** Nouveau retour d'oreille de Laurent, toujours sur Kyutai :
les sauts de ligne sont « encore trop rapides », et il ajoute une observation qui
met sur la piste — « **parfois ça mange la phrase qui commence** ». Le réglage
passe donc de 600 à **800 ms**, et la vérification qui l'accompagne a trouvé
**mieux qu'un réglage** : un **défaut mécanique**. `_collerWav()` ne posait la
pause que si la phrase du paragraphe n'était **pas la première du morceau** collé
(`if (i > 0 && …)`). Or un morceau commence là où le préchargement s'est arrêté,
et cet endroit tombe souvent **sur un saut de ligne** — en particulier quand le
**moteur change** en pleine conversation (le narrateur en Kyutai, la réplique en
Piper : chaque réplique est un paragraphe, et deux formats ne se collent pas).
Là, le saut de ligne n'avait **aucun silence**, alors que la surbrillance, elle,
le comptait déjà dans ses bornes : le curseur partait ~0,6 s **en avance sur la
voix**. La pause est désormais posée pour la phrase qui **ouvre** le morceau
comme pour les autres.

*Mesure avant/après* — le contrôle (`test_voix/test_collage_wav.js`, section 6) a
été écrit **avant** la réparation, et il **criait** : un morceau commençant sur un
saut de ligne faisait **48 044 octets** (en-tête + son, soit **1,0 s**) au lieu de
**76 844** (en-tête + son + **0,8 s** de silence, soit **1,6 s**). Après la
réparation, il **se tait**. Effet à l'oreille : environ **1,0 s après un saut de
ligne** (0,20 s de queue Kyutai, le silence de tête du moteur, puis ces 0,80 s),
au lieu de 0,88 s — et **1,0 s** là où il n'y avait rien du tout.
*À savoir* : rien à redémarrer et rien à purger — cette pause vit dans la page
(`frontend/app.js`), elle ne passe pas par le cache audio ; il suffit de
**recharger la page** (fermer puis rouvrir l'application sur le téléphone).

Sans cette pause, deux phrases de paragraphes différents s'enchaînaient
sans aucun silence — un titre de chapitre type "La tempête" (souvent
placé dans un `<h1>` séparé dans le HTML source de l'EPUB, donc déjà bien
isolé côté texte) se faisait lire en une seule traite avec le paragraphe
suivant, sans rupture audible.

---

### Recherche dans le livre — main.py + app.js

#### Rôle
Recherche un mot exact dans l'ensemble des chapitres d'un livre (pas
seulement le chapitre en cours), insensible aux accents et à la casse.

#### Backend — `/api/books/{id}/search?q=...`
- Appelle `get_chapters()` pour récupérer tout le texte du livre
- Normalise le texte et la requête (`_normalize_for_search` : minuscules +
  suppression des accents via `unicodedata`)
- Découpe chaque chapitre en paragraphes (`\n\n+`) puis en phrases
  (`_split_sentences`, même logique que côté client)
- Recherche le mot avec bordures de mot (`\b...\b`) → mot exact uniquement,
  pas de correspondance partielle ("chat" ne trouve pas "chaton")
- Retourne pour chaque occurrence : `chapter_index`, `chapter_title`,
  `paragraph_index`, `sentence_text`

#### Frontend — panneau chapitres
- Champ `#search-input` + bouton loupe, intégré en haut du panneau chapitres
  existant (`#chapters-panel`)
- Recherche déclenchée sur validation (Entrée ou clic), pas de live-search
- Bascule entre `#chapters-list` (liste normale) et `#search-results-list`
  (résultats) selon le contexte
- Chaque résultat affiche : titre du chapitre + extrait avec le mot
  surligné (`<mark>`)
- Clic sur un résultat → `_goToSearchResult()` charge le chapitre concerné,
  puis recherche la phrase correspondante dans `_sentences[]` (matching par
  texte exact, pas par index) pour positionner le curseur glitch dessus

---

### Effet glitch — styles.css

Animation CSS `@keyframes glitch` sur la classe `.glitch-active` :
- 3 éclairs rapides (~40ms chacun) en début de cycle
- Pause ~500ms
- Cycle total : 0.8s
- Effet : décalage RGB rouge/cyan + flou + déplacement

---

### Mode RSVP (lecture mot-à-mot) — app.js + styles.css

#### Contexte
Conçu à l'origine pour aider Maya (difficultés de lecture à voix haute :
anticipation/déformation de mots comme "étant" → "était"). Le mode isole
un mot à la fois pour empêcher le cerveau de deviner la suite à partir du
contexte — elle doit décoder ce qui est réellement écrit.

#### Principe — point fixe + lettre pivot
Le repère rouge ne se déplace JAMAIS à l'écran. C'est le mot entier qui se
décale horizontalement (`marginLeft` calculé dynamiquement) pour que sa
lettre pivot tombe exactement sur ce point fixe.

Le marqueur fixe (`#rsvp-fixed-marker`) et le mot (`#rsvp-word`) sont
positionnés à `left: 15%` (au lieu de 50% à l'origine) — décalé vers la
gauche de l'écran pour laisser assez de marge à droite et permettre aux
mots longs ("traitements", "appréhendé"...) de s'afficher en entier sans
déborder du cadre visible.

- **Lettre pivot** : toujours la 2ème lettre du mot (1ère lettre si le mot
  ne fait qu'1 caractère) — règle simple, pas l'algorithme ORP complet
- **Découpage** : uniquement sur les espaces (les apostrophes restent à
  l'intérieur du mot, ex. "l'éléphant" reste un seul bloc)
- `_rsvpPivotIndex(word)` calcule l'index, `_rsvpRenderWord(word)` affiche
  le mot puis ajuste `marginLeft` via `getBoundingClientRect()` une fois
  rendu

#### Contrôle — tap pour démarrer / tap pour arrêter
~~Ancienne version : maintien du bouton (`pointerdown`/`pointerup`/
`pointerleave`/`pointercancel`).~~ Abandonné — cassait totalement sur
mobile (Android déclenchait son menu contextuel natif au "long press",
avec vibration haptique, et n'envoyait jamais l'événement au JS).

Comportement actuel : un seul `click` sur `#rsvp-push-btn` bascule entre
démarrage et arrêt (`_rsvpToggle()` → `_rsvpStart()` / `_rsvpStop()`).
Identique sur PC et mobile, plus de logique différenciée par appareil.

- 1er tap → `_rsvpStart()` : défilement automatique des mots à la
  vitesse réglée, texte du bouton → "Arrêter"
- 2ème tap → `_rsvpStop()` : arrêt immédiat sur le mot affiché, texte du
  bouton → "Lancer la lecture", affichage du fondu de contexte (inchangé)
- `-webkit-touch-callout: none` ajouté sur `#rsvp-push-btn` en sécurité
  supplémentaire contre le menu contextuel natif

- Vitesse réglable de 100 à 250 mots/minute (`#rsvp-speed-slider`)
- Pauses supplémentaires sur ponctuation (ajoutées au délai normal entre
  deux mots) :
  - Virgule `,` → +200ms
  - Point fort `. ! ? … : ; » "` → +300ms

#### Mode "secours" au relâchement — fondu de contexte
Quand le bouton est relâché, la phrase en cours apparaît en fondu
progressif (opacity 0 → 1 sur 2.5s, `#rsvp-fade-text`) :
- Affiche uniquement la phrase courante (`sentIdx` du mot en cours),
  en texte continu qui wrap normalement comme un paragraphe classique
  (`display: block`, `text-align: left`) — l'ancienne version (phrase
  précédente + phrase courante en blocs `<span>` séparés) créait des
  colonnes de texte qui se chevauchaient visuellement, jugée confuse
- Le mot en cours est affiché avec sa lettre pivot en rouge
  (`.rsvp-fade-pivot`), même logique que le mot RSVP lui-même
  (`_rsvpPivotIndex`), plutôt qu'un simple `<mark>` sur tout le mot
- Reconstruit à partir de `_rsvpWords` filtré par `sentIdx`
- Reste affiché jusqu'au prochain appui (pas de disparition automatique)
- Positionné en haut de l'écran (`#rsvp-fade-text`, `height: 38%`,
  `align-items: flex-end`) pour ne jamais chevaucher le mot RSVP affiché
  plus bas dans `#rsvp-word-zone`

#### Synchronisation avec le reste de l'appli
- `_rsvpBuildWords()` reconstruit `_rsvpWords[]` à partir de `_sentences[]`
  à chaque ouverture (chaque mot garde son `sentIdx` d'origine)
- `_rsvpFindStartWordIdx()` démarre au mot correspondant à `_cursorIdx`
- Pendant le défilement, `_setCursor(w.sentIdx)` est appelé à chaque mot →
  le curseur glitch (et donc la sauvegarde de progression) reste synchro
- Mutuellement exclusif avec le TTS : `openRSVP()` appelle `_stopTTS()`

#### Vue dédiée — `showView()`
`#view-rsvp` est une 3ème vue au même titre que bibliothèque/lecteur.
**Point d'attention** : `showView(name)` doit explicitement gérer les
3 vues (`lib`, `reader`, `rsvp`) — toute nouvelle vue ajoutée à l'avenir
doit être ajoutée dans cette fonction, sinon elle garde sa classe `hidden`
d'origine et s'affiche avec une taille de 0×0 (bug rencontré et corrigé
lors de l'implémentation du RSVP).

---

### Cache busting (mises à jour mobile/PWA)

#### Problème
Le navigateur (et plus encore une PWA installée) garde `app.js` et
`styles.css` en cache de façon agressive sur mobile. Sans mécanisme de
contournement, une modification de code peut ne jamais apparaître sur le
téléphone même après plusieurs rechargements classiques.

#### Solution — paramètre de version dans index.html
`frontend/index.html` référence les fichiers avec un suffixe `?v=...` :

```html
<link rel="stylesheet" href="/static/styles.css?v=20260630-1" />
<script src="/static/app.js?v=20260630-1"></script>
```

Le navigateur considère une URL différente (`?v=` différent) comme une
ressource différente à retélécharger, ignorant le cache de l'ancienne
version.

#### Convention de version
Format `YYYYMMDD`, avec suffixe `-1`, `-2`, etc. si plusieurs sessions de
modification ont lieu le même jour (ex: `20260630`, puis `20260630-1`
pour une deuxième session le même jour).

#### Règle de session
**En fin de session, dès que `app.js` ou `styles.css` ont été modifiés**,
monter le numéro de version dans les 2 lignes correspondantes
d'`index.html` avant de commit/push. Réflexe à appliquer systématiquement,
au même titre que la mise à jour de ce fichier `ARCHITECTURE.md`.

---

### START.bat — Lancement

Lance uvicorn sur le port 8081.
Compatible avec NIMM qui tourne simultanément sur 8080.

**Depuis le 12/09/2026, `START.bat` allume aussi un moteur de voix lourd** :
un seul lancement (double-clic, ou clic dans l'application du téléphone)
ouvre les **deux fenêtres** — le lecteur et le moteur. Trois protections :

**Quel moteur allumer ? — le DERNIER utilisé (14/09/2026).** Depuis l'arrivée
d'XTTS v2, deux moteurs lourds cohabitent sans jamais tourner ensemble. Le
choix se fait par un petit fichier de réglage, **`data\moteur_voix.txt`** :

| Valeur | Effet au démarrage |
|---|---|
| `kyutai` | allume **Kyutai** (port 8082) — **la seule valeur qui l'allume** |
| `qwen` | **n'allume rien** : Qwen3-TTS (port 8086) est allumé **toujours**, plus haut |
| `xtts` / `neutts` | **n'allument rien** : message qui renvoie à leur propre lanceur |
| `aucun` | ne lance **aucun** moteur lourd — **valeur par défaut** si le fichier n'existe pas |
| mot inconnu | ne lance rien, avec un message clair |

**Règle du 24/10/2026** (demande de Laurent : « il ne devrait y avoir que Qwen
qui se lance ») : **seule la valeur `kyutai` allume un moteur lourd**. Avant,
toute valeur autre que `aucun` allumait Kyutai — `qwen` compris, au nom d'une
« cohabitation » datée du 26/09/2026, alors que Qwen est allumé **de façon
inconditionnelle** par `START.bat` (bloc QWEN3-TTS, plus haut). Le défaut quand
le fichier manque est passé de `kyutai` à `aucun`.

Ce fichier est **écrit automatiquement** par le lanceur du moteur :
`DEMARRER_KYUTAI.bat` y met `kyutai` — donc Kyutai revient au démarrage suivant,
c'est le sens du pense-bête. `DEMARRER_XTTS.bat` y met `xtts`,
`DEMARRER_NEUTTS.bat` y met `neutts` : ces deux valeurs **n'allument plus rien**
depuis le 24/10/2026, XTTS v2 et NeuTTS se relançant à la main par leur propre
lanceur (ils ne l'ont d'ailleurs jamais été automatiquement — le document disait
le contraire). Les espaces ajoutés à la main sont ignorés.

**Chemin détournable (24/10/2026)** : la variable d'environnement
`NIMM_MOTEUR_VOIX_FICHIER` remplace le chemin du fichier de réglage. C'est par là
que `test_voix/test_start_moteur.py` écrit ses valeurs de provocation **sans
jamais toucher au vrai fichier** : avant, il écrivait dedans, et un run
interrompu y laissait `kyutai` — `START.bat` rallumait alors Kyutai à chaque
démarrage (constaté les 01/10 et 24/10/2026). *Vérification sans rien lancer :
`test_voix/test_start_moteur.py`* (les valeurs écrites par les lanceurs, les
**9** cas du fichier de réglage, les garde-fous, un piège `cmd` documenté plus
bas, et un contrôle final qui vérifie que le **vrai** fichier est intact — et le
restaure s'il a bougé).

1. **Pas de second moteur** : `START.bat` teste le port du moteur choisi
   (`curl` sur `/sante`) et saute le démarrage s'il répond déjà ;
2. **Environnement absent** : si le `.venv` du moteur n'existe pas, le
   lecteur démarre quand même (message + rappel de l'installateur) ;
3. **Garde-fou côté moteur** : `servir_kyutai.py` refuse de démarrer si un
   moteur répond déjà, **et** interdit le partage du port
   (`ServiceKyutai.allow_reuse_address = False`). C'est indispensable sous
   Windows : Python autorise par défaut deux serveurs à ouvrir le même port
   (`SO_REUSEADDR`), ce qui avait laissé **deux moteurs charger 2 × 3,8 Go**
   de carte graphique (constaté le 12/09/2026 — 7,7 Go sur 8). Depuis, le
   second démarrage s'arrête proprement.
4. **Fermer la fenêtre éteint le moteur** : `_surveiller_la_console()`
   (`servir_kyutai.py`) surveille l'entrée de la console — tant que la
   fenêtre existe, la lecture du clavier reste en attente (personne ne tape
   dans cette fenêtre) ; dès qu'elle est fermée, la lecture revient **vide**
   (fin de flux) et le moteur s'arrête proprement. Ce gardien était
   nécessaire : sous Windows, un programme qui n'écrit pas dans sa console
   ne remarque pas sa disparition — constaté le 12/09/2026, le moteur
   continuait de tourner (port occupé, 3,8 Go de carte graphique) alors que
   la fenêtre avait disparu. Il ne s'active que dans une **vraie console**
   (`sys.stdin.isatty()`), ou si `NIMM_KYUTAI_SURVEILLER_CONSOLE=1` —
   test : `test_voix/test_gardien_console.py` (fermeture de l'entrée →
   arrêt automatique, vérifié).

**Piège `cmd` à ne pas rouvrir (constaté au test le 14/09/2026)** — dans un
fichier `.bat`, à l'intérieur d'un bloc `if ... ( ... )`, une **parenthèse
présente dans un texte** ferme le bloc : `echo Moteur : AUCUN (choix
enregistre).` provoque `. était inattendu.` et **arrête tout le script**.
Les messages destinés à l'intérieur d'un bloc doivent donc s'écrire **sans
parenthèses** (`AUCUN - choix enregistre`). Deuxième leçon du même test : un
bloc `if exist ( for ... )` réparti sur plusieurs lignes déraille aussi —
la lecture du fichier de réglage utilise désormais `set /p` sur **une seule
ligne**. Les deux pièges sont surveillés par
`test_voix/test_start_moteur.py`.

Le port du moteur est **ouvert avant le chargement du modèle** (≈ 15 s) :
la détection est donc fiable dès la première seconde, et une demande de
phrase pendant le chargement reçoit un message clair (« moteur en cours de
chargement ») plutôt qu'une erreur de connexion.

**Lancement depuis le téléphone** : il passe par un petit programme séparé,
`<dossier du lanceur>\launcher.py` (lancé au démarrage de Windows par
`START_LAUNCHER.bat`, page web sur le port 8765). C'est lui qui appelle
`<dossier du projet>\START.bat` — donc rien à modifier de son côté : l'allumage du
moteur de voix en profite automatiquement, quel que soit celui choisi dans
`data\moteur_voix.txt`.

---

### Temps de lecture restant

Affiché dans deux endroits :
- **Barre TTS** : `~Xh Xmin` à droite de la barre de progression — temps
  restant depuis le curseur jusqu'à la fin du livre
- **Menu chapitres** : durée estimée de chaque chapitre

Calcul : `word_count` de chaque chapitre est inclus dans la réponse
`/api/books/{id}` (calculé à la volée depuis le texte EPUB).
Vitesse de base : 150 mots/minute, ajustée selon le sélecteur de vitesse
(`_getWPM()`). Se recalcule à chaque mouvement du curseur et changement
de vitesse.

---

### 🧹 Cache HTTP (no-store) — bibliothèque + API — session du 20/08/2026
**Problème rencontré en cascade ce soir-là :** plusieurs symptômes
différents (page non mise à jour malgré le cache-busting `?v=` sur
`app.js`/`styles.css`, couvertures de livres qui ne s'affichaient plus,
titres de livres absents) se sont révélés être la même cause générale —
le navigateur (Firefox mobile en particulier, plus agressif que Chrome/
Brave sur ce point) mettait en cache des réponses qui ne devaient
jamais l'être : la page `index.html` elle-même, les images de
couverture, et plus généralement toutes les données de l'API.

**Solution en 2 couches :**
1. `Cache-Control: no-store` explicite sur la route `/` (sert
   `index.html`) et sur `/api/books/{id}/cover`.
2. **Middleware global** (`main.py`, `no_cache_api`) : ajoute
   automatiquement `Cache-Control: no-store` sur **toute** route
   commençant par `/api/`, sans exception et sans avoir à y penser
   route par route à l'avenir — règle générale plutôt que correctifs
   au cas par cas.

**Effet secondaire découvert en cours de route (Firefox mobile
spécifiquement) :** le "DNS sécurisé" (DNS over HTTPS) de Firefox
peut résoudre les noms de domaine via son propre serveur DNS
(Cloudflare/NextDNS) plutôt que via le réseau Tailscale, empêchant la
résolution du nom `*.ts.net` même avec le VPN Tailscale actif sur le
téléphone — symptôme : message "Aucun document ne correspond aux termes
de recherche spécifiés" (Firefox interprète l'adresse comme une
recherche faute de résolution). Corrigé en désactivant le DNS sécurisé
dans Firefox (Paramètres → Vie privée et sécurité → DNS sécurisé →
Désactivé). À garder en tête si le problème resurgit sur un autre
appareil Firefox de la famille.

### 🔌 Serveurs fantômes sur le port 8081 — le piège, et son garde-fou (18/09/2026)

**Le piège, vécu le 18/09/2026 au soir** : fermer la fenêtre de commande ne tue
pas toujours le processus Python. Le port 8081 reste alors **pris par l'ancien
serveur** ; le nouveau ne peut pas démarrer (erreur affichée une seconde, puis la
fenêtre se ferme) et c'est l'**ancien** serveur qui répond — avec l'**ancien code
en mémoire**. Ce soir-là, Laurent a donc relancé plusieurs fois en croyant tester
les correctifs : rien n'était chargé (le banc d'écoute, la règle des incises, la
ponctuation des interjections). Le doute venait aussi d'un **second** serveur
oublié sur le port 8080, démarré le matin.

**Comment le diagnostiquer** : comparer l'heure de démarrage du processus qui
écoute (`Get-NetTCPConnection` → PID → `Get-CimInstance Win32_Process`) avec la
date de modification des fichiers de `modules/`. Et
`test_voix/_tester_tts_serveur.py` dit, lui, ce que le serveur renvoie vraiment.

**Garde-fou livré** : `START.bat` teste désormais le port 8081 avant de démarrer
et **arrête tout ancien serveur du lecteur**. C'est la seconde partie de l'idée
notée ci-dessous, réalisée le même soir.

⚠️ **Leçon du même soir, apprise à mes dépens** : la **première** version du
garde-fou filtrait les processus par **nom de script** (`main.py`,
`uvicorn main:app`). Or **NIMM, le chatbot de Laurent** (dossier `G:\NIMM`,
interface PC sur `localhost:8080`) utilise lui aussi un `main.py` — le garde-fou
l'a donc **arrêté par erreur**. La version corrigée cible le **PORT 8081** (la
seule signature fiable du lecteur) **et** exige un processus **Python** (pour ne
jamais toucher le relais `tailscaled`, qui écoute aussi sur 8081 mais sur
l'adresse Tailscale). Règle générale à retenir : **ne jamais identifier un
processus par le nom de son script** quand deux applications de la maison
peuvent porter le même nom.
*Essai sans risque du garde-fou* : `test_voix/_essai_garde_fou_start.py` (dit qui
serait arrêté, sans rien arrêter).

**Reste à faire (idée d'origine)** : un bouton « Arrêter » dans le launcher
(signal d'arrêt ou route `/shutdown`).


### 📝 Deux idées RSVP à l'étude — déménagées

Elles vivent dans `BACKLOG.md` depuis le **22/09/2026** (l'état actuel n'a rien à
y faire) : la **taille de police** des mots longs en RSVP (« traitements »,
« appréhendé »…) et la **clarté du fondu de contexte** à l'arrêt
(`#rsvp-fade-text`).

---

## 🔤 Le texte lu : extraction, nettoyage, découpage

### core/epub_parser.py — Parseur EPUB

#### Rôle
Ouvre un fichier EPUB (zip), en extrait les chapitres dans l'ordre,
les métadonnées (titre, auteur), et la couverture si disponible.

#### Fonctions principales
- `get_metadata(epub_path)` — titre, auteur, couverture (bytes)
- `get_chapters(epub_path)` — liste ordonnée {index, titre, texte_brut}
- `get_chapter(epub_path, n)` — texte brut du chapitre N

#### Bibliothèque utilisée
`ebooklib` + `BeautifulSoup4` pour le parsing HTML interne des EPUB.

**Résidus de balises dans le texte — nettoyés le 20/09/2026.** Constat de
Laurent, au chapitre 98 du Comte de Monte-Cristo (Tome 5) : le texte lu et
affiché contenait « **M `class="textsuperscript">`lle Danglars** ». Cause, vue
dans le fichier EPUB lui-même : une balise **cassée** par une conversion
automatique, avec le « **>** » **échappé** — donc prise pour du **texte** :

```html
M<supu0003c span=""> class="textsuperscript"&gt;<span class="ecrm">lle</span> Danglars
```

Le parseur n'était donc **pas** en faute : il recopiait fidèlement le fichier ✗.
`_html_to_text` retire maintenant ces morceaux (`re.sub(r'\s+[a-zA-Z-]+="[^"]*">')`),
juste **avant** le nettoyage des espaces : un vrai texte de roman ne contient
jamais la forme `nom="valeur">`. Effet immédiat sur **tous les livres**, puisque le
texte est extrait **à la lecture** (aucune table de chapitres en base, donc rien à
réimporter) — *mais il faut **redémarrer le lecteur** : le correctif est côté
serveur.* *Vérifications* : `test_voix/test_residus_html.py` (le cas réel nettoyé,
le texte normal intact) et l'outil `test_voix/_chercher_residus_html.py`, qui a
balayé la bibliothèque : **379 documents, 13 livres, zéro résidu** après
correction.

---

### modules/tts.py — Synthèse vocale

**Aujourd'hui — l'état actuel en clair** (vérifié contre le code le 23/09/2026) :
- **un module, huit moteurs** : `synthesize_stream()` (Edge TTS, en ligne, MP3)
  et sept moteurs en WAV — `synthesize_kokoro()`, `synthesize_piper()`,
  `synthesize_kyutai()`, `synthesize_xtts()`, `synthesize_neutts()`,
  `synthesize_pocket()`, `synthesize_qwen()`. L'aiguillage est le **préfixe du
  nom de voix**, dans la route `/api/tts` (`main.py`) : `kokoro:`, `piper:`,
  `kyutai:`, `xtts:`, `neutts:`, `pocket:`, `qwen:` — et Edge quand il n'y a
  **aucun** préfixe ;
- **cinq moteurs vivent dans leur propre service**, appelé en HTTP local :
  Kyutai (`NIMM_KYUTAI_URL`, défaut `127.0.0.1:8082`), XTTS (`NIMM_XTTS_URL`,
  8083), NeuTTS (8084) et Qwen3-TTS (`NIMM_QWEN_URL`, 8086 — arrivé le
  26/09/2026) tournent en **Python 3.12 + PyTorch**, incompatible avec le
  Python 3.14 du lecteur ; Pocket (8085) est lui aussi un service séparé, mais
  en Python 3.14 — pour ne pas charger PyTorch dans le lecteur. **`NIMM_QWEN_URL`
  est lue dans les DEUX fichiers** (`modules/tts.py` pour la synthèse, `main.py`
  pour `/sante`) depuis le 28/09/2026 : c'est ce qui permet de faire écouter le
  livre 28 par le moteur **qwentts.cpp** de NIMM Voix, qui expose le même contrat
  sur le **port 8087** et **sur le processeur** (donc sans occuper la carte) —
  lanceur `test_voix/LANCER_ESSAI_QWENTTS_CPP.bat` ; sans cette variable, le
  lecteur interrogerait `/sante` sur 8086 et **ne proposerait aucune voix
  `qwen:`**. **Depuis le 28/09/2026, c'est `START.bat` qui pose ce branchement
  tout seul** : il teste `http://127.0.0.1:8087/sante` et, si le moteur de NIMM
  Voix répond, il met `NIMM_QWEN_URL` dessus avant de lancer le lecteur ; sinon
  il garde 8086, comme avant. **Le moteur Qwen validé à l'oreille le 28/09/2026
  au soir est `qwentts.cpp`** (portage C++/GGML, **sur le processeur**, ×0,94 le
  temps réel mesuré) : il est **installé chez nous** dans `qwentts_service/`, il
  écoute sur le **port 8086** (celui que le lecteur appelle par défaut), et il est
  **cohabitant** — le veilleur le rallume comme Pocket, et START.bat l'allume en
  même temps que lui. Le branchement provisoire sur le port 8087 et le lanceur
  d'essai ont servi une seule soirée, le 28/09/2026. Les délais
  d'attente sont larges : `KYUTAI_DELAI_S` / `XTTS_DELAI_S` / `POCKET_DELAI_S`
  = 240 s, `NEUTTS_DELAI_S` = 300 s et `QWEN_DELAI_S` = 600 s (une phrase Qwen
  se calcule en gros en **deux fois** sa durée de lecture : mesuré le
  26/09/2026) ;
- **le moteur Qwen est déjà réglé au mieux côté processeur — et le « 800× » n'existe
  pas** (mesuré le **29/09/2026**, question de Laurent : « est-ce qu'on peut
  optimiser Qwen ? »). Un banc d'atelier (`test_voix/_mesurer_debit_qwentts.py`,
  lanceur `test_voix/LANCER_MESURE_DEBIT_QWENTTS.bat`) fait dire **les mêmes
  phrases réelles** au moteur en **consommant le flux** (le mode du service), sur
  quatre réglages de cœurs, **2 phrases × 3 prises**, la toute première phrase
  servant de **chauffe non comptée** : elle seule paye le démarrage à froid
  (**5,0 à 5,6 s** avant le premier son, contre **0,4 à 0,6 s** ensuite — c'est le
  `TTFA` du moteur, et c'est pourquoi le banc la met de côté). Résultat, fourchette
  en main : **6 cœurs (le réglage du service) = ×1,04** (1,02-1,06), **4 cœurs =
  ×1,04** (fourchettes qui se recoupent : **non acquis**), **8 cœurs = ×0,92**,
  **12 cœurs = ×0,25** (l'hyperthreading est un piège : le Talker passe de **19 à
  203 ms par image**). Côté « leviers du service » : **8 fils de codec = ×0,42**
  (contention : 6 + 8 threads sur 12) et **tranches de 4 images = +1 %** (non
  acquis). **Conclusion écrite : il n'y a rien à gagner côté processeur** — le
  réglage du service (6 cœurs, 4 fils de codec, tranches de 2 images) est le bon.
  Le chiffre de « **800× la vitesse de génération** » lu par Laurent n'apparaît
  dans **aucune** source officielle (le dépôt du portage n'a **aucun tableau de
  débit**) : les deux seuls repères réels sont la **latence de 97 ms** annoncée par
  Qwen pour sa version *streaming* (sur leur infrastructure), et le **RTF 0,108
  (≈ ×9)** cité par NIMM Voix — mesuré sur une **RTX 4090**, pas sur un processeur
  de 6 cœurs ;
- **le modèle allégé Q4_K_M est ADOPTÉ — l'oreille de Laurent a tranché**
  (29/09/2026 : sa demande, « il faut tester ce que ça donne à l'oreille », et son
  verdict, « **les versions Q4_K_M sont les plus jolies à l'oreille. La prosodie et
  la clarté sont un demi-cran au-dessus** »). Le banc
  `test_voix/_banc_ecoute_qwentts_q4.py` (lanceur
  `test_voix/LANCER_BANC_ECOUTE_QWENTTS_Q4.bat`) fabrique **deux WAV côte à côte**
  par voix et par phrase (**A = Q8_0**, **B = Q4_K_M**) pour **deux voix** (celle de
  Sadie et `af_kore`), avec les mesures des deux et un `RECAP.txt` ; les fichiers
  vont dans `test_voix/sortie_banc_qwentts_q4/`. **Mesuré : +20 % de débit en
  moyenne** (de +7 % à +46 % selon la phrase) avec des **durées d'audio
  cohérentes** (8,48 contre 8,48 s sur une phrase, 8,64 contre 8,08 s sur une
  autre) : le candidat ne dérapait pas. **Ce qui a changé** :
  `qwentts_service/servir_qwentts_cpp.py` charge les **GGUF Q4_K_M** (629 + 255 Mo)
  par défaut, avec **repli AUTOMATIQUE** sur les Q8_0 s'ils disparaissent (et il le
  dit dans sa fenêtre), et `NIMM_QWENTTS_MODELES=q8` pour forcer les anciens ; le
  lecteur, le contrat (`/sante`, `/voix`, `/tts`) et les **157 voix** de ce
  moment-là ne bougent pas (elles sont **158** depuis l'arrivée de `Maya_normale`
  le soir même, voir plus bas).
  *Vérifié en démarrant le moteur pour de vrai* : `/sante` annonce `qwentts.cpp
  (0.6B base Q4_K_M)`, **157 voix** (158 depuis Maya), prêt en **1,2 s** (le talker passe de **774 à
  487 Mo** en mémoire) et une phrase réelle sort en **×1,02** à chaud. Retour
  arrière : supprimer les Q4 (repli automatique), `NIMM_QWENTTS_MODELES=q8`, ou la
  copie datée `servir_qwentts_cpp.py.bak_avant_bascule_q4_20260929`. Ce que ça **ne
  règle pas** : la **première phrase d'une voix** reste lente (**9,2 à 9,5 s** avant
  le premier son pour la voix suivante, parce que les codes ICL changent la longueur
  du prompt) — contre l'attente, le vrai levier reste le **préchauffage des
  empreintes**, pas la vitesse ;
- **la voix de la famille : `Maya_normale`** (29/09/2026, déposée par l'atelier
  NIMM Voix dans `_VOIX_RECUE_MAYA_NORMALE_20260929/`). Laurent a enregistré deux
  extraits avec sa fille **Maya** ; NIMM Voix a préparé la référence (20,18 s,
  24 kHz mono, bords 100 ms, hauteur 226 Hz), l'a clonée avec qwentts.cpp (100 %
  du texte de contrôle dit, 41 mots sur 41, revérifié par Whisper) — et Laurent
  l'a **gardée** (le murmure du même lot a été écarté). Ce qui a été fait chez
  nous : la **référence est copiée** avec les 157 autres dans
  `qwen_tts_service/voix/` (le `.wav` est **hors Git**) ; son **texte de
  référence est PRIVÉ** — Maya a lu le début d'un roman du commerce, et
  `references.csv` **est versionné**, donc sa ligne vit dans
  **`qwen_tts_service/voix/references_privees.csv`**, un second fichier **hors
  Git** que le service lit **EN PLUS** (le privé gagne sur le public, et une voix
  présente dans les deux prend le texte privé) ; et son **entrée de catalogue**
  est écrite **à la main** dans `QWEN_VOICES` (`modules/tts.py`), parce qu'elle
  ne sort d'aucun catalogue source — elle n'est la jumelle de personne :
  `qwen:Maya_normale`, prénom **Maya**, région **🏠 Famille (Qwen)**, genre
  **F** (affichage et filtres), **0 étoile** — et c'est **volontaire** : Laurent
  l'a voulue **hors d'un casting automatique** (« elle peut rester, mais je ne
  l'utiliserai pas très souvent, sauf cas particulier »). *Surprise utile, et
  corrigée dans le commentaire du code* : **il n'y avait rien à faire** — le pool
  automatique (`DEDICATED_VOICES_F/M`, `modules/voice_casting.py`) ne puise que
  dans **KYUTAI, EDGE et KOKORO**, et **aucune voix Qwen n'y figure** : Maya n'a
  jamais pu être distribuée toute seule. Le cran **0 étoile** est la convention
  écrite du projet (« reste choisissable à la main, écartée du pool », comme les
  voix Piper écartées et la voix Kyutai n° 33) et il sert de **double sécurité**
  si le pool s'ouvrait un jour aux voix Qwen. Elle reste évidemment proposée **à
  la main** dans la liste de l'app. *Vérifié* : le
  service annonce **158 voix exploitables**, **Maya présente avec son texte**,
  **aucune voix sans texte** ; le catalogue compte **158 entrées** ; et la ligne
  de Maya a été **retirée de `references.csv`**, revenu **octet pour octet** à
  son état d'avant (46 240 octets, 158 lignes — contrôlé contre la sauvegarde de
  NIMM Voix). **VOIX D'UNE PERSONNE RÉELLE : usage PRIVÉ** — l'audio produit suit
  les droits de la **voix** (le port et le code sont MIT, le modèle et le codec
  Apache-2.0) ; pour la partager un jour, il faudrait l'accord de Maya **et** un
  texte de référence libre de droits. C'est aussi la raison d'être du fichier
  privé : les voix de la famille iront **toutes** là, désormais ;
- **un moteur éteint ne fait pas boucler la lecture** : chaque service a son
  exception — `KyutaiIndisponible`, `XttsIndisponible`, `NeuttsIndisponible`,
  `PocketIndisponible`, `QwenIndisponible` — que `/api/tts` transforme en
  **HTTP 503** avec un
  message qui dit quoi allumer ;
- **le texte est préparé avant le moteur** (`_clean_text()`, traversé par les
  huit branches) : vocabulaire du livre remis en casse normale
  (`modules/majuscules.py` — sinon « LUI » ou « DE » sont lus comme des sigles),
  incises de parole retirées **tout au début** (`modules/incises.py`), `;` et `:`
  changés en virgules (**sauf pour Qwen depuis le 23/10/2026** : il reçoit la
  ponctuation du livre, voir « La ponctuation du livre, donnée telle quelle au
  moteur »), suites de points ramenées à `…`, abréviations développées
  (`ABBREVIATION_RULES` : `M.` → Monsieur, `MR.` reconnu quelle que soit la
  casse), et le **point d'exclamation laissé tel quel** (depuis le 04/10/2026 :
  le moteur en service, Qwen, le lit comme un vrai « ! »). **Le texte affiché
  n'est jamais touché** ;
- **Kokoro entend des phonèmes** : `_phonemes_kokoro()` les calcule puis retire
  les marques de langue d'espeak-ng (`MARQUE_LANGUE`), et le moteur reçoit
  `is_phonemes=True` — c'est ce qui supprime les syllabes inventées. Kokoro et
  **Piper** passent en plus par `modules/prononciation.py` (`pour_lecture()`) ;
- **vitesse et hauteur** : natives pour Edge (`rate`, `pitch`), Kokoro (`speed`)
  et Piper (`length_scale`, l'**inverse** de la vitesse) ; post-traitées pour
  Kyutai, XTTS, NeuTTS et Pocket — vitesse par `modules/audio_rate.py` (ffmpeg),
  hauteur par `_apply_pitch_shift()` (**pedalboard / Rubber Band**, jamais
  librosa). Conversions communes : `_percent_to_speed()` (borné de 0,5 à 2,0) et
  `_hz_to_semitones()` (**8 Hz = 1 demi-ton**, borné à ±6) ;
- **le niveau de la parole** est ramené à la cible d'Edge
  (`_audio_gain.normaliser_wav_parole()`, `CIBLE_POURCENT = 8.5`) pour les
  **deux seuls moteurs qui s'éparpillent**, Kyutai et Pocket — après la vitesse,
  après la hauteur, et **avant** la mise en cache ;
- **cache disque** (`modules/tts_cache.py`) : la clé est texte + voix + vitesse +
  hauteur (MP3 pour Edge, WAV pour les six autres) ; Kyutai y ajoute le
  **contexte** (la fin de la phrase précédente) — la même phrase après un autre
  contexte est un autre audio. Edge est en plus **rogné de ses silences de bord**
  (`audio_trim.trim_mp3_silence()`), et `MAX_CHUNK_CHARS = 4000` garantit qu'une
  phrase part en **un seul morceau** vers Edge ;
- **les catalogues** (comptés le 23/09/2026, `_essais/_mesurer_voix_tts.py`) :
  **349 voix locales** — Kokoro 94 (dont 30 « NIMM Voix »), NeuTTS 109,
  XTTS 79, Kyutai 35, Pocket 28, Piper 4 — **plus les 12 voix Edge** de
  `FRENCH_VOICES` (`main.py`, seule liste que le casting ne lit pas dans ce
  module). Une voix notée **0 étoile** reste choisissable à la main mais
  **n'entre pas dans le pool automatique** du casting ;
- *vérifications* : `test_voix/test_nettoyage_tts.py` (**41 contrôles**),
  `test_voix/test_prononciation_kokoro.py` (**32**),
  `test_voix/test_majuscules.py` (**18**),
  `test_voix/test_nettoyage_xtts.py` (**17**),
  `test_voix/test_niveau_audio.py` (**14**),
  `test_voix/test_pretraitement_tts.py` (**12**) et
  `test_voix/test_kyutai_branchement.py` (5 étapes, jusqu'au
  « moteur éteint → message clair »).

#### Rôle
Un seul module pour les **huit moteurs de voix**, aiguillés par le préfixe
du nom de voix (branches dans `/api/tts`, `main.py`). Les comptes de voix sont
ceux des catalogues du code, mesurés les 23 et 26/09/2026 :

| Préfixe | Moteur | Où tourne-t-il | Sortie |
|---|---|---|---|
| `kokoro:` | Kokoro (94 voix, dont 30 « NIMM Voix ») | local, ONNX, CPU | WAV |
| `piper:` | Piper (3 modèles, 4 voix) | local, ONNX, CPU | WAV |
| `kyutai:` | Kyutai TTS 1.6B (35 voix françaises libres) | **service séparé** (Python 3.12), GPU | WAV |
| `qwen:` | Qwen3-TTS 0.6B (35 voix — **les mêmes extraits** que Kyutai, arrivé le 26/09/2026) | **service séparé** (Python 3.12), GPU | WAV |
| `xtts:` | XTTS v2 (79 voix clonées : les 35 extraits libres de droits de Kyutai, puis les lots versés ensuite) | **service séparé** (Python 3.12), GPU | WAV |
| `neutts:` | NeuTTS (109 voix clonées ; à graine fixe, deux synthèses du même texte donnent le même fichier à l'octet près) | **service séparé** (Python 3.12), GPU | WAV |
| `pocket:` | Pocket TTS (28 voix clonées ; 336 M de paramètres pour le modèle français `french_24l`, il tourne sur le **processeur**) | **service séparé** (Python 3.14), CPU | WAV |
| *(aucun)* | Edge TTS (12 voix) | en ligne (Microsoft) | MP3 |

Edge TTS renvoie un flux MP3 lisible directement par le navigateur ; les six
autres renvoient un WAV (mise en cache identique).

**Kyutai à part, pourquoi.** Le moteur Kyutai exige PyTorch et un
environnement Python 3.12, alors que le lecteur tourne sur Python 3.14 :
les deux ne peuvent pas cohabiter (les outils du moteur n'existent pas pour
Python 3.14). Le moteur vit donc dans son propre dossier
`kyutai_service/`, lancé par `DEMARRER_KYUTAI.bat`, et le lecteur l'appelle
en HTTP local (`NIMM_KYUTAI_URL`, défaut `http://127.0.0.1:8082`) avec
`httpx`. Conséquences : le lecteur reste léger (aucune dépendance PyTorch),
le moteur n'est chargé qu'une fois (≈ 4 s, 3,8 Go de mémoire vidéo) et
**une seule phrase est générée à la fois** (le moteur n'est pas
« thread-safe » : le service sérialise les demandes). Si le moteur n'est pas
allumé, `/api/tts` répond **503** avec un message clair que le client
affiche (il arrête la lecture au lieu de réessayer sans fin).

#### Paramètres supportés
- `voice` — identifiant de la voix (ex: fr-CH-ArianeNeural)
- `rate` — vitesse de lecture (ex: +0%, +25%)
- `pitch` — hauteur de la voix (ex: +0Hz, -10Hz, +5Hz) — exposé au frontend
  depuis l'intégration voix multiples (chaque phrase peut avoir son propre
  pitch selon le personnage qui parle)

#### Voix françaises disponibles

| Identifiant | Prénom | Région | Qualité |
|---|---|---|---|
| fr-FR-VivienneMultilingualNeural | Vivienne | France | ⭐⭐⭐ Meilleure |
| fr-FR-DeniseNeural | Denise | France | ⭐⭐⭐ |
| fr-FR-EloiseNeural | Eloïse | France | ⭐⭐ |
| fr-FR-HenriNeural | Henri | France | ⭐⭐⭐ |
| fr-FR-RemyMultilingualNeural | Rémy | France | ⭐⭐⭐ |
| fr-BE-CharlineNeural | Charline | Belgique | ⭐⭐ |
| fr-BE-GerardNeural | Gérard | Belgique | ⭐⭐ |
| fr-CA-SylvieNeural | Sylvie | Canada | ⭐⭐ |
| fr-CA-AntoineNeural | Antoine | Canada | ⭐⭐ |
| fr-CA-JeanNeural | Jean | Canada | ⭐⭐ |
| fr-CH-ArianeNeural | Ariane | Suisse | ⭐⭐ |
| fr-CH-FabriceNeural | Fabrice | Suisse | ⭐⭐ |

Voix par défaut (narrateur) : `fr-CH-ArianeNeural`. Changée depuis
Vivienne (session du 20/08/2026) — Vivienne, en tant que voix
"Multilingual", dérapait de façon aléatoire vers l'espagnol ou l'anglais
sur certaines phrases, y compris en dehors du chantier voix multiples.
Ariane n'a pas ce défaut. Par cohérence, Ariane est explicitement exclue
du pool de voix dédiées aux personnages dans `voice_casting.py`
(`DEDICATED_VOICES_F`) pour ne jamais se confondre avec le narrateur.

##### Voix Kyutai (35, libres — 12/09/2026)

`KYUTAI_VOICES` expose les **35 voix françaises libres** du moteur Kyutai
TTS 1.6B (banque `kyutai/tts-voices`, dossier `cml-tts/fr`, **CC BY 4.0**).
Elles apparaissent dans les menus **comme les voix Edge, Kokoro et Piper** :
un **prénom** relevant du genre de la voix (Adèle, Blanche… Léon, Marcel…),
le **drapeau** `🇫🇷 France (Kyutai)` et le **genre** — aucun prénom n'est
en double avec les autres familles (91 noms déjà pris au 12/09/2026) ; c'est
vérifié automatiquement par `test_voix/test_pool_casting.py`. Licences :
`kyutai_service/ATTRIBUTION.md`.

Correspondance avec la fiche d'écoute : le numéro d'origine (« Kyutai 01 » …
« Kyutai 35 ») est conservé **en commentaire** à côté de chaque entrée, et
l'identifiant stocké en base reste `kyutai:<identifiant du fichier>` — il ne
change donc jamais, même si un prénom évolue un jour.

Deux éléments étaient **à renseigner à l'écoute** : le **genre** et les
**étoiles**. C'est fait le 12/09/2026, à l'écoute de Laurent (lot d'écoute
produit par `kyutai_service/tester_toutes_voix.py`) : **17 voix féminines**,
**18 masculines**, notées de 1 à 3 étoiles ; la voix n° 33 a été **écartée**
→ `stars: 0` (elle reste choisissable à la main mais n'entre pas dans le pool
automatique, comme les voix Piper écartées).

⚠️ **Rectifié le 23/09/2026 — ce n'est plus l'état actuel** : la voix n° 33
(**Quentin**) porte **`stars: 1`** depuis le **20/09/2026**. Le constat a été
fait en écrivant l'état actuel de `modules/tts.py` ; la valeur avait changé dans
le commit **`6da7d2d`** du 20/09/2026 (« Voix allemandes, lecteur integre… »),
et **ni ce paragraphe ni le commentaire de la ligne** ne l'avaient suivie. Et
**Laurent a confirmé le 23/09/2026 qu'elle est RETENUE** (1 étoile), avec un
timbre à **accent canadien** : elle porte donc la région « **Canada (Kyutai)** »
et le drapeau 🇨🇦, dans les **trois** catalogues qui clonent ce même extrait
(`kyutai:`, `xtts:`, `neutts:`). Comme la règle du pool est `stars > 0`, elle
**entre dans le pool automatique**. Les 34 autres voix Kyutai sont inchangées.
Enseignement : la mesure automatique de hauteur (sur les enregistrements de
référence CML-TTS) avait proposé un autre genre pour **19** de ces voix —
des voix féminines au timbre grave notamment : **c'est l'écoute qui fait
foi**, la mesure ne servait qu'à proposer.

Ces voix participent au pool automatique **en priorité** depuis le
12/09/2026 (voir « Ordre du pool automatique » plus bas).

##### La banque de voix Kyutai, en entier (relevé du 12/09/2026)

`kyutai_service/_lister_banque.py` (lecture seule) donne l'inventaire :
**522 voix en 4 familles** — `cml-tts/fr` (35, françaises, CC BY 4.0, **les
seules voix françaises déclarées**), `vctk` (106, anglais, CC BY 4.0),
`ears` (153, anglais expressif, CC BY-NC 4.0 : usage privé), et
`voice-donations` (228, **CC0**, langue non déclarée). Les familles autres
que le français peuvent être essayées **sur du texte français** : c'est le
texte donné qui décide de la langue lue (Kyutai n'a pas de réglage `lang=`
comme Kokoro), la question ouverte étant l'**accent** qui en résulte. Essai
prêt : `_tester_voix_etrangeres.py`, qui range les voix d'essai dans
`kyutai_service/voix_autres/` (hors Git). Le service relit ses dossiers de
voix **sans redémarrer le moteur** (`POST /recharger`).

#### Fonctions
- `synthesize_stream(text, voice, rate, pitch)` → stream MP3 (Edge TTS)
- `synthesize_bytes(text, voice, rate)` → bytes MP3 complets (Edge TTS)
- `synthesize_kokoro(text, voice, rate, pitch)` → WAV (vitesse native, hauteur post-traitée)
- `synthesize_piper(text, voice, rate, pitch)` → WAV (idem, `length_scale`)
- `synthesize_kyutai(text, voice, rate, pitch)` → WAV (service HTTP local ; queue rognée à 0,20 s par `audio_queue.py`, puis vitesse par `audio_rate.py`, hauteur par `_apply_pitch_shift`)
- `KyutaiIndisponible` — exception levée quand le service Kyutai ne répond pas ; transformée en **HTTP 503** par `/api/tts`.

Quelle que soit la branche, l'audio final est **mis en cache disque**
(`modules/tts_cache.py`) sous la clé texte + voix + vitesse + hauteur : un
passage déjà lu ne redemande rien au moteur (voir la section « Cache audio »).

#### Nettoyage du texte avant synthèse
Chaque phrase passe par `_clean_text()` avant synthèse, quel que soit le
moteur (Edge TTS, Kokoro, Piper). Depuis le 23/08/2026, ce nettoyage
développe aussi les abréviations françaises courantes pour que la voix lise
le mot complet au lieu d'une lettre suivie d'une pause sur le point :
- `M.` → Monsieur, `MM.` → Messieurs, `Mme` → Madame, `Mlle` → Mademoiselle,
  `Dr` → Docteur, `St` → Saint, `n°` → numéro, etc.
- Le texte affiché dans le lecteur n'est pas modifié : seule la synthèse
  utilise la forme développée (`_expand_abbreviations()` appelé dans
  `_clean_text`).
- Garde-fous : les initiales enchaînées (`R.M.`), les mots commençant par
  St/Pr/Dr (`Stéphane`, `Proust`) et `St-Pétersbourg` (trait d'union) ne
  sont pas touchés.

**Passage anti-pauses (session du 23/08/2026, 2e passe)** — pour éviter
les pauses audibles au milieu ou entre les phrases, `_clean_text()` :
- Normalise les suites de points en une seule suspension (`...`, `. . .`,
  `..` → `…`) : Edge TTS marque une pause sur **chaque** point sinon.
  `…` est reconnu comme fin de phrase (pas de point ajouté après).
- Remplace les retours à la ligne par un simple espace (plus de virgule
  ajoutée, qui créait une pause artificielle au milieu d'un texte déjà
  découpé en phrases).
- Supprime les espaces parasites avant `.`/`,`/`…` mais **conserve** l'espace
  avant `?`/`:` (typographie française, prononcée naturellement) — pour `!`, voir
  la mise à jour du 18/09/2026 plus bas : il est retiré du texte envoyé au
  moteur, espace compris.
- `MAX_CHUNK_CHARS` passe de 2000 à **4000** : un envoi client (une phrase,
  ou un sous-segment de phrase trop longue — max ~450 car.) tient toujours
  en **un seul chunk** = une seule "utterance" Edge, sans couture/pause au
  milieu.
- `_split_into_chunks()` : une phrase seule plus longue que `max_chars`
  est découpée en priorité aux virgules/points-virgules (pauses
  naturelles, `_split_long_sentence()`), jamais en plein milieu d'un mot —
  c'était une source de pause nette au milieu d'un texte.
- En fin de segment, une virgule/point-virgule résiduelle (segment issu
  d'une phrase découpée) devient un vrai point final : la voix lit une
  pause de fin de phrase, pas "virgule puis point".

**Retours d'écoute du 18/09/2026 (deux réglages dans `_clean_text`)** —
après une demi-journée d'écoute, Laurent a demandé de retirer les points
d'exclamation et a signalé un silence après « M. » (lu « monsieur ») :

- **Point d'exclamation LAISSÉ TEL QUEL** dans le texte envoyé au moteur
  (décision de Laurent, 04/10/2026). Du 18/09/2026 au 03/10/2026 il était au
  contraire **retiré** et remplacé par une **VIRGULE** (phrase de 25 caractères
  ou moins) ou un **POINT** (phrase plus longue), parce que les moteurs d'ALORS
  (Kokoro, Edge) le jouaient comme une **montée de hauteur** (« Il partit ! » →
  « Il partiiiiit », « Oh ! » → « OOOOOOoooooh ») — banc d'écoute du 18/09/2026
  (lot `test_voix/ecoute_ponctuation_20260918_1937`). Le moteur en service a
  changé (Qwen3-TTS en C++, sur la carte, en Q8_0) et Laurent a demandé de
  **remettre le « ! »** ; les trois constantes de l'ancien réglage
  (`PONCTUATION_EXCLAMATION`, `PONCTUATION_EXCLAMATION_COURTE`,
  `SEUIL_INTERJECTION`) ont disparu. Le `?` reste intact (`Quoi ?!` → `Quoi ?`) :
  ce cas rare est gardé par prudence. Le banc
  `test_voix/_banc_qwen_exclamations.py` rejoue le « ! » face à la virgule et au
  point, pour revenir sur ce choix à l'oreille si besoin.
- **LA PONCTUATION DU LIVRE, DONNÉE TELLE QUELLE AU MOTEUR** — décision de
  Laurent du **23/10/2026**, après écoute. Sur le moteur en service, le texte
  part **tel que l'auteur l'a ponctué** : `;`, ` : `, les parenthèses et une
  virgule finale **ne sont plus convertis**. Le drapeau est
  `_clean_text(..., ponctuation_libre=True)` et il est **vrai seulement dans
  `synthesize_qwen`** ; son défaut reste `False`, donc **Edge, Kokoro, Piper,
  Kyutai, XTTS, NeuTTS et Pocket gardent les règles du 17/09/2026** — ils n'ont
  pas été réécoutés, et rien ne prouve que ces règles leur soient inutiles.
  *Ce qui a déclenché la décision* : constat de Laurent dans « Dialogues
  désaccordés » — « *pour les virgules, parfois elles sonnent comme si c'était
  un point* ». Le diagnostic a séparé **deux causes** : le **deux-points changé
  en virgule** venait de **nos règles** (17/09/2026, du temps d'Edge et Kokoro),
  tandis que la **virgule qui tombe** venait du **moteur**, sur une longue
  chaîne de virgules — la phrase de 398 caractères part en **une seule
  requête**, et le service n'a posé **aucune étiquette** `derivee` /
  `coupee_en_deux` : ni la règle « virgule finale → point », ni la coupe en deux
  n'étaient en cause.
  *Mesure* (banc `test_voix/_banc_qwen_ponctuation.py`, lot
  `test_voix/ecoute_ponctuation_libre_20261023_1109/`, voix Naulleau, carte
  Q8_0) : la hauteur des **100 dernières millisecondes** avant la pause, contre
  la médiane de la phrase, donne **+8,6 demi-tons sur la virgule du livre**
  (elle « reste en l'air ») et **−6,0 sur un vrai point** (elle tombe) : le
  moteur sait donc distinguer les deux. Sur les deux tirages du passage, la
  version « ponctuation du livre » dure **1,5 à 2 s de moins** (17,6 et 18,2 s
  contre 20,8 et 19,4 s) et ne tombe **qu'une fois** au milieu, contre **quatre**
  pour la version aplatie.
  **Verdict d'oreille : la variante « ponctuation du livre » est la référence**
  (B). Sur l'extrait court, Laurent a préféré le **point** à la virgule de
  l'auteur : cas isolé, **aucune règle n'en est tirée**.
  *Conséquences à savoir* : le texte envoyé change, donc **les phrases déjà
  lues se régénèrent** d'elles-mêmes (la clé du cache porte le texte — rien à
  vider, pas de `VERSION_CACHE` à monter) ; et le « ?! » → « ? » reste, **même
  en libre** (prudence du 04/10/2026, cas rare jamais réécouté).
  Vérification : `test_voix/test_nettoyage_tts.py`, **48 contrôles**, dont sept
  sur le drapeau (les deux-points, `;`, les parenthèses et la virgule finale
  conservés, le défaut inchangé).
- **Incises de parole retirées du texte parlé** (`modules/incises.py`, décision
  de Laurent du 18/09/2026 : « la voix me paraît plus fluide ») : avec une voix
  par personnage, « , dit-il, » est redondant et coupe la voix en pleine
  réplique. Mesure : **361 phrases retirées** sur le tome 5 (contre 289 à la
  première version) et **19 seulement gardées** (non fermées).
  Les incises sont retirées **en entier, complément compris** : le retrait
  s'étend jusqu'à la virgule fermante, ou jusqu'au point si la suite ressemble à
  un complément (« , dit-il au comte. »). Bornes : une virgule au plus, pas de
  ponctuation forte, ≤ 70 caractères. L'incise qui **ouvre** une phrase est
  reconnue (`MOTIF_DEBUT`) — cas fréquent depuis que le découpage sépare les
  phrases au « ! ».
  **Garde-fou vital** : si le retrait **vide** la phrase (une phrase qui n'est
  que l'incise, « ajouta Valentine en s'adressant à Noirtier. »), on ne retire
  rien — sinon la phrase disparaîtrait et le moteur refuserait un texte vide.
  **Compromis** : le complément part avec l'incise (« en donnant son flacon »),
  il n'est plus **entendu** mais reste **affiché**.
  **Dernier cas — la phrase qui n'est QUE l'incise** : le découpage sépare les
  phrases au « ! » et au « ? », donc « — Ah ! vraiment ? dit Monte-Cristo. »
  donne trois phrases, dont « dit Monte-Cristo. » seule. La vider ferait
  disparaître la phrase (le moteur refuse un texte vide) : la route `/api/tts`
  renvoie alors un **court silence** (`modules/silence.py`,
  `SILENCE_INCISE_MS = 150`, réglable). Mesure : **94 phrases** dans le tome 5.
  Vérification : `test_voix/test_incise_seule.py`.
  **La relative part avec l'incise** (`_etendre_relative`) : « , dit Cavalcanti,
  qui se grisait à ce bruit métallique de paroles dorées. » → « c'est
  magnifique. ». Garde-fous : « que » exclu (conjonction le plus souvent),
  aucune extension si la proposition immédiate est une **question** (`?` ou `!`),
  arrêt sur un **décrochage de sens** (« mais », « or », « puis »… ou le
  **point-virgule**), mais « **et qui** » n'en est pas un (relative coordonnée :
  le retrait va jusqu'au point-virgule), et la **longueur emportée** est bornée
  (200 caractères), pas la phrase entière.
  Le retrait se fait **tout au début du nettoyage**, avant la conversion
  `;` → `,` et `:` → `,` : sinon ces conversions fabriquent de **fausses
  incises** fermées (« il partit ; répondit le comte » → « … , … , … ») et le
  sujet de la phrase pouvait disparaître (défaut attrapé par un test).
  Formes couvertes : pronom (« dit-il », **« ajouta-t-il »** avec le *t*
  euphonique), nom propre (« dit Barrois »), **particule noble**
  (« dit M. de Villefort » — fréquent chez Dumas) et **nom commun avec article**
  (« dit le comte », « reprit la jeune fille »).
  La règle est **prudente** : jamais une incise suivie d'un complément
  (« , dit-il en souriant, » — il resterait « en souriant » seul), jamais une
  incise non fermée. Le texte **affiché** ne change pas.
- **Pas de point final après une abréviation développée** : la page découpe
  les phrases **après le point d'une abréviation**, donc le moteur recevait
  des morceaux finissant par l'abréviation seule (« … le temps de
  complimenter M. »). Le point final ajouté en fin de nettoyage en faisait une
  **vraie fin de phrase**, avec la respiration entendue comme un silence
  parasite (`MOTS_SANS_POINT_FINAL` : Monsieur, Messieurs, Madame, Mesdames,
  Mademoiselle(s), Monseigneur, Docteur, Professeur, Saint(e), numéro).
  Mesure : **207 coupures** de ce type dans le seul tome 5 de Monte-Cristo.
  Le correctif de fond (ne plus couper la phrase après une abréviation)
  demande de **migrer les index de `speaker_attribution`** : voir BACKLOG.

#### Niveau sonore des voix — `modules/audio_gain.py`

Le moteur Kyutai ne règle pas son niveau de sortie : mesure du 18/09/2026 sur
le cache du lecteur, **niveau de la parole** (médiane des fenêtres de 30 ms
qui contiennent vraiment du son) : **Edge 8,4 %** de la pleine échelle contre
**Kyutai 6,2 %**, et jusqu'à **3,4 %** sur certaines phrases (jusqu'à −8 dB).

`normaliser_wav_parole()` mesure ce niveau de parole et applique le gain qui
l'amène à la cible (`CIBLE_POURCENT = 8,5`, le niveau d'Edge). Garde-fous :
gain plafonné (`GAIN_MAX = 4.0`), crête de sortie bornée
(`CRETE_MAX_POURCENT = 98`), aucune atténuation, et tout format inattendu ou
tout échec renvoie l'audio d'origine. Appelé dans `synthesize_kyutai()`
**après** la vitesse et la hauteur, et **avant** la mise en cache : le niveau
définitif est celui qui part au cache. Effet mesuré sur 120 phrases réelles :
niveau de parole médian **5,4 % → 8,2 %** (≈ +3,6 dB), gain médian ×1,45.
Vérification : `test_voix/test_niveau_audio.py`.

**Révision du 21/09/2026 — la correction va maintenant dans les DEUX SENS.**
Retour d'écoute de Laurent : « le volume baisse dans un long paragraphe ».
Mesure du jour (`test_voix/_mesurer_pocket_defauts.py`, dix phrases d'un long
paragraphe de 22/11/63 demandées **une par une**, comme en lecture) : Kyutai
sort de **3,8 à 10,8 %** (médiane 6,6) et Pocket de **7,5 à 12,8 %** (médiane
9,6). L'ancienne règle **remontait** les phrases faibles vers 8,5 % — elle
faisait donc déjà l'essentiel — mais laissait les phrases **fortes** au-dessus :
chez Pocket, une phrase à 12,8 % restait **3,6 dB au-dessus** de ses voisines.

La correction est donc **bornée des deux côtés** : une phrase trop forte est
**ramenée** vers la cible, sans jamais perdre plus de `GAIN_MIN` (**−6 dB**),
pour ne rien écraser. Une *bande de ± 3 dB* a été essayée puis **abandonnée** :
elle laissait 3,7 dB d'écart, c'est-à-dire le défaut lui-même — ces variations
ne sont pas des nuances voulues, c'est l'instabilité des moteurs.

**Deux pièges corrigés le même jour, à connaître** :
1. l'ancien garde-fou « correction inaudible » (`gain <= 1.02`) rejetait
   **toutes** les atténuations, puisque le gain est désormais **inférieur** à 1 :
   il compare maintenant l'**écart** (`abs(gain − 1) < 0.02`) ;
2. l'échelle de mesure : le module mesure la **moyenne** par fenêtre de 30 ms,
   mon premier outil mesurait la **crête** — d'où un diagnostic faux au départ
   (« le module ne fait rien »). Un tableau de mesure ne vaut que par l'unité
   qu'il emploie.

**Résultat mesuré de bout en bout** (les mêmes dix phrases, demandées au
**lecteur**) : écart entre phrases **9,1 dB → 0,7 dB** (niveaux finaux de 7,9 à
8,5 %). `VERSION_CACHE` : **17** — les phrases déjà écoutées sont refaites,
sinon elles garderaient l'ancien niveau (leçon du 17/09/2026).

#### Le découpage en phrases — une seule règle, et sa migration (18/09/2026)

La règle était écrite **quatre fois** (page, casting, re-cast, recherche) et
coupait les phrases après le point d'une abréviation de civilité :
« … le temps de complimenter M. | de Morcerf ; … ». Laurent l'entendait comme un
silence après « monsieur », et le texte perdait son début à l'écran.

Elle vit désormais **une seule fois**, dans `modules/decoupage.py`, appelée par
`frontend/app.js` (`_buildSentences`, qui garde sa copie JS : le navigateur ne
lit pas le Python), `modules/voice_casting.py` (`_split_chapter_sentences`),
`main.py` (`_decouper_phrases_du_chapitre`) et la recherche
(`_split_sentences`). Le test `test_voix/test_decoupage_phrases.py` compare le
motif de coupe **et** la liste des abréviations des deux fichiers, pour qu'ils ne
puissent pas diverger en silence.

`phrases_avec_positions()` donne, pour chaque phrase, sa position dans le
chapitre — c'est ce qui a permis la **migration** des index sans rien deviner.

**La migration** (`test_voix/_migrer_index_phrases.py`) : recoller les phrases
décale tous les index, or `speaker_attribution.sentence_idx` porte « qui parle »
et `progress.cursor_idx` retient où le lecteur s'est arrêté. Chaque nouvelle
phrase étant la **réunion** d'anciennes, la correspondance se retrouve par
comparaison de positions ; quand deux locuteurs se retrouvent réunis, c'est
celui de la phrase la plus longue qui est gardé (les cas sont signalés dans le
rapport).

Bilan du 18/09/2026 : **1 075 fusions** sur 107 101 phrases (296 chapitres,
14 livres), **28 cas** à locuteurs mélangés, **0 attribution sans cible**, et
**0 index hors bornes** après écriture (option `--verifier`). Copie de la base
avant écriture : `data/nimm_epub.db.bak_avant_migration_20260918`.

**Ajout du 21/09/2026 : les civilités en CAPITALES et « Mrs ».** Un texte traduit
de l'anglais écrit `MR. CURRIE` (22/11/63, chapitre 10) — et ces formes-là
n'étaient reconnues **nulle part** : la phrase était **coupée** juste avant le
nom. Le moteur recevait alors un morceau finissant par « MR. », **seul devant
trois lettres**, et **inventait un son** (« [féè] ») ; le nom partait dans un
second morceau de **six caractères**. La liste reçoit donc **`MR`, `MRS`, `MME`,
`MMES`, `MLLE`, `MLLES`, `MGR`, `DR`, `PR`** (découpage serveur **et** page : les
deux copies restent identiques) ainsi que **`Mrs`**, et `ABBREVIATION_RULES`
(`modules/tts.py`) devient **insensible à la casse** pour ces civilités
(`MR.` → « Monsieur »).

**La pause après « Mrs », mesurée le même jour** (moteur Kyutai, la voix du
narrateur de 22/11/63, une phrase réelle lue en quatre variantes) : tel quel
**5,76 s**, **sans le point 5,84 s** (le point n'est donc **pas** coupable),
écrit « Madame » 6,24 s, et **coupé en deux morceaux 6,48 s** — le second morceau
s'ouvrant sur **0,46 s de silence**. C'est donc la **coupure** qui crée la pause
entendue : d'où l'ajout de `Mrs` à la liste.

**La migration de ce même jour** (`test_voix/_migrer_phrases_abreviations.py`,
écrit pour l'occasion : il compare la liste actuelle **privée des nouvelles
formes** à l'état actuel, et non l'ancienne règle du 18/09 — sinon il migrerait
**deux fois**) : **17 chapitres** concernés, **tous dans 22/11/63** — **42
fusions**, 13 023 → **12 981** lignes, **1 cas** à locuteurs mélangés (une
réplique de Marnie Cullum réunie à de la narration : le locuteur de la phrase la
plus longue est gardé), **1 position de lecture** recalée, et vérification
passée (autant de lignes que de phrases, index uniques et dans les bornes).
Copie de la base avant écriture :
`data/nimm_epub.db.bak_avant_migration_abreviations_20260921_1822`.

**Ce qui n'a PAS été touché, et pourquoi** : la **lecture** de « Mrs ». En
français « Mrs » = *Messieurs* ; en anglais « Mrs » = *Misses* (Madame). Le
scanner de ses livres tranche : **42 fois sur 42, c'est l'anglais** (toujours
suivi d'un nom — *Mrs. Symonds*, *Starrett*, *Levesque*, *Bowie*, *Clayton*,
*Knowles*, *Holloway*, *Oswald*, *Hall*…), et le moteur dit « Misses », ce qui
convient à Laurent. Le remède serait **une ligne dans le nettoyage** (aucun effet
sur les index) : il reste disponible, mais un livre qui mêlerait les deux usages
ne peut pas être tranché automatiquement — donc on laisse tel quel, et c'est
écrit ici.

---

## 🎭 Le casting : qui parle, avec quelle voix

### 🎭 Distribution de voix par personnage (IA)

**Aujourd'hui — l'état actuel en clair** (vérifié contre le code le
23/09/2026) :
- **quatre moteurs d'analyse, et Gemini est le défaut** : `_call_llm(prompt,
  provider)` aiguille vers **Gemini** (`GEMINI_MODEL`, format natif Google),
  **DeepSeek** (`deepseek-chat`), **Mistral** (`mistral-large-latest`) et le
  **modèle local** (Ollama) — ce dernier **gratuit**, **sans filtre de contenu**
  (il accepte une scène que Google refuse) et sans qu'aucun texte ne sorte du
  poste ; Gemini est le **défaut du serveur** (`provider: str = "gemini"`,
  `main.py`) et le bouton marqué « recommandé » de la fenêtre de sélection
  (`provider-recommended`, `frontend/index.html`) ;
- **le repli automatique** : un lot que le filtre du fournisseur refuse repart
  chez les moteurs de secours, dans l'ordre `MOTEURS_DE_SECOURS = ["deepseek",
  "local"]` (`main.py`) — DeepSeek rend un résultat quasi identique à Gemini
  (97,3 % d'accord, mesuré) pour environ 1 centime par chapitre, le modèle local
  n'est que le **dernier recours** (`_rattraper_refusees`) ;
- **le coût est annoncé avant de payer** : `GET /api/books/{id}/cast/estimate`
  (une requête par moteur, `estimate_cast_cost`, majorée ×1,5 par
  `COST_SAFETY_MARGIN`) ;
- **deux passes** : la **Passe 1** attribue un locuteur à chaque phrase,
  chapitre par chapitre, fiche de personnages en main ; la **Passe 2**
  (`consolidate_book`) fusionne les alias, recompte les répliques et attribue
  voix + hauteur + vitesse (`assign_voices`) ;
- **des paquets de 150 phrases** (`BATCH_SIZE`, et `BATCH_SIZE_LOCAL` pour le
  moteur local) — au-delà, certains moteurs tronquent leur réponse ;
- **on ne paie jamais deux fois le même chapitre** : les chapitres déjà en base
  sont relus tels quels (`_process_remaining_chapters`), l'avancement vit dans
  `books.cast_status` (`processing:n/N`, relu toutes les **4 s** par la page) et
  un livre entièrement analysé ne relance que la Passe 2 ;
- **un livre neuf est découpé AVANT l'envoi à l'IA** : `_regle_pour_casting`
  rend la règle du **mode dialogue** pour un livre jamais attribué (22/09/2026) ;
- **le pool automatique ne contient que TROIS familles** : `_index_voix()`
  (`modules/voice_casting.py`) ne connaît que **Qwen**, **Edge** et **Kokoro** —
  **Qwen depuis le 29/09/2026**, à la place de **Kyutai** (ce sont les 35
  **jumelles** des voix Kyutai : même extrait, donc même timbre et mêmes notes
  d'écoute ; le moteur que `START.bat` allume est qwentts.cpp, et une voix
  `kyutai:` ne lirait rien). XTTS et NeuTTS en avaient été retirés le 17/09/2026
  pour la **même raison** (une voix assignée chez un moteur éteint **ne lit
  rien**). **Pocket TTS n'y figure pas** (`POCKET_VOICES`
  n'apparaît nulle part dans le module) : ses voix s'assignent **à la main**.
  Conséquence à connaître : la Passe 2 **réécrit toute la table `voices`** du
  livre (`DELETE FROM voices` puis réinsertion) — un re-cast IA **remplace donc
  les voix posées à la main** du livre concerné ;
- **la table `voices` porte huit colonnes** — `book_id`, `character_name`,
  `voice_id`, `pitch`, `genre`, `line_count`, `rate`, `locked` ; les six
  premières sont d'origine, `rate` (vitesse) et `locked` (verrou manuel) ont été
  ajoutées **sans rien détruire** ;
- **la voix d'une phrase se décide à la LECTURE**, elle n'est pas gravée dans la
  page : seul `data-idx` est posé sur chaque `<span>` ; `_voiceForSentence`
  croise qui parle (`_chapterSpeakers`) et la fiche du livre
  (`_currentBookData.voices`), puis `_buildPlaylist` construit la playlist. Un
  personnage **sans voix dédiée** (petits rôles, **moins de 8 répliques**) est lu
  par le **narrateur du livre** — sa voix est enregistrée par livre
  (`books.narrator_voice`, 17/09/2026), elle n'est plus « la voix par défaut » ;
- **le bouton « 🎭 » garde ses quatre états** (à activer / en cours `n/N` /
  erreur / actif — cliquer dessus une fois actif ouvre la fenêtre du casting) ;
- **onze routes** sous `/api/books/{id}/cast` portent le casting
  (`/cast/estimate`, `/cast`, `/cast/status`, `/cast/voice`, `/cast/lock`,
  `/cast/reassign`, `/cast/reassign_ia`, `/cast/autogroup`, `/cast/ungroup`,
  `/cast/group`, `/cast/propagate-saga`), plus `GET /api/llm/local` pour l'état
  du moteur local — le sujet n'en décrivait qu'une ;
- **les clés API** : `data/config.json` (`gemini_api_key`, `mistral_api_key`,
  `deepseek_api_key`, hors Git) porte **aussi** la configuration du moteur local
  (`local_model`, `local_url`, `modules/config.py`) ;
- *vérifications* : `test_voix/test_recaste_ia.py` (**34 contrôles**, sans
  appeler l'IA), `test_voix/test_reprise_casting.py` (**18**, la reprise ne
  repaie jamais un chapitre), `test_voix/test_decoupage_auto_casting.py`
  (**11**, le découpage avant l'IA), `test_voix/test_pool_casting.py` (le pool
  automatique et ses paliers), `test_voix/test_moteur_local.py` (le moteur
  local — Ollama doit tourner) et `test_voix/test_passe1.py` (le prompt sur un
  vrai chapitre — **facturé**, hors lanceur). Le taux d'erreur réel du casting
  se mesure gratuitement : `MESURER_LE_CASTING.bat`
  (`test_voix/_mesurer_casting_erreurs.py`, lecture seule).

**Idée :** Une IA scanne le livre, identifie les personnages et leurs
dialogues, et assigne une voix Edge TTS + un pitch à chacun. Le narrateur
garde toujours la voix par défaut. Les dialogues changent de voix à la
volée pendant la lecture TTS.

*(Correction du 23/09/2026, audit de la documentation.)* Deux mots de cette idée
ont vieilli. Les voix ne sont plus « **Edge TTS** » mais **huit moteurs** (voir
le sujet « modules/tts.py »), et le narrateur ne garde pas « **la voix par
défaut** » : sa voix est **choisie par livre** depuis le 17/09/2026
(`books.narrator_voice`), et c'est elle qui lit aussi les petits rôles.

**Statut : intégration complète et multi-moteur (session du 21/08/2026).**
Prototype initial testé hors application (`test_voix/`) sur 2 extraits
réels du Comte de Monte-Cristo choisis pour leurs pièges : une scène à
5+ personnages avec dialogues sans tags explicites et une phrase
fusionnée sans séparateur (le suicide de Morrel père), et une scène
avec un personnage muet ne devant jamais recevoir de réplique (Ali) et
une identité volontairement non révélée par le texte à ce stade du
roman (Simbad le marin / Dantès).

**Système multi-moteur (Gemini / Mistral / DeepSeek), choix manuel à
chaque analyse — DeepSeek par défaut.** Suite à l'épuisement du crédit
Gemini (déclenché par un essai malheureux sur *Les Misérables*, un
pavé de 60+ chapitres), le pipeline ne dépend plus d'un seul
fournisseur. `voice_casting._call_llm(prompt, provider)` aiguille vers
`_call_gemini` (format natif Google) ou `_call_openai_compatible`
(format partagé par Mistral et DeepSeek, tous deux compatibles avec
l'API chat OpenAI) selon le choix fait dans la fenêtre de sélection
côté interface (voir section dédiée plus bas). Les 3 clés API vivent
dans `data/config.json` (`gemini_api_key`, `mistral_api_key`,
`deepseek_api_key`), hors Git.

> **Corrections du 23/09/2026 (audit de la documentation).** Ce paragraphe
> raconte la décision du 21/08/2026, et **deux de ses affirmations ne
> décrivent plus le code** :
> - **« DeepSeek par défaut »** : depuis le **23/08/2026**, c'est **Gemini**
>   qui est le choix par défaut ET le bouton « recommandé » de la fenêtre de
>   sélection (`provider-recommended`, `frontend/index.html`) ; le défaut du
>   serveur est `provider: str = "gemini"`. Le sujet voisin
>   « 🔀 Système multi-moteur » le disait déjà — cette page, non, et les deux se
>   contredisaient donc dans le même document ;
> - **le système compte QUATRE moteurs** depuis le **13/09/2026** : le **modèle
>   local** (Ollama) est venu s'ajouter aux trois fournisseurs. Il est
>   **gratuit**, **sans filtre de contenu** et **aucun texte ne sort du poste**,
>   au prix d'une qualité moindre (34 à 46 % de précision mesurée sur un roman
>   de 38 chapitres) et d'un traitement bien plus lent ; sa configuration
>   (`local_model`, `local_url`) vit dans le **même** `data/config.json`, et son
>   état est exposé par `GET /api/llm/local`.

**DeepSeek choisi comme défaut le 21/08/2026, après tests concluants en
conditions réelles** : `deepseek-chat` (pas `deepseek-reasoner`, voir piège
ci-dessous), le moins cher des 3 options. Testé sur 2 chapitres du
Comte de Monte-Cristo (897 phrases cumulées) avec 0 phrase orpheline,
tous les personnages détectés, bonne cohérence sur les répliques
fragmentées — puis validé en conditions réelles sur un tome complet
(20 chapitres, 56 voix générées, aucune erreur).

**Modèle historique : Google Gemini Flash** (`gemini-3.7-flash`).
Sans-faute sur les tests initiaux, le seul des 5 candidats testés à
l'époque (Claude Sonnet 5, Claude Haiku 4.5, Mistral Large, Gemini
Flash, DeepSeek Chat) à avoir traité un chapitre long (56 000
caractères) intégralement en un seul appel, en ~45 secondes, sans
erreur — reste disponible dans le sélecteur, et **c'est le choix par défaut
depuis le 23/08/2026** (voir la correction ci-dessus).

**Solution de repli historique : Claude Haiku 4.5.** Sans-faute lui
aussi sur le premier extrait (court), mais s'est fait tronquer puis a
timeout sur le chapitre long malgré un `max_tokens` remonté à 64000 —
débit de génération très inférieur à Gemini Flash (~48 mots/s contre
~300 mots/s mesurés). Non intégré au système multi-moteur actuel — qui compte
**Gemini, Mistral, DeepSeek et le modèle local** (23/09/2026).

**Découpage par paquets de 150 phrases (`BATCH_SIZE`), quel que soit
le moteur.** Les tout premiers tests envoyaient un chapitre entier en
un seul appel — fonctionnait avec Gemini (chapitres jusqu'à 56 000
caractères), mais DeepSeek tronque sa réponse avant la fin sur les
chapitres les plus longs/bavards (plus de 450 phrases avec beaucoup de
dialogue), même avec `max_tokens` remonté à 16000. Découvert en
conditions réelles sur le Tome II (chapitre à 477+ phrases, JSON coupé
en plein milieu). Corrigé en découpant chaque chapitre en paquets de
150 phrases envoyés séparément — la fiche de personnages voyage d'un
paquet à l'autre exactement comme elle voyage déjà d'un chapitre à
l'autre, aucun changement de comportement pour l'utilisateur, juste
plus d'appels réseau (invisibles, gérés en tâche de fond).

**Piège technique identifié — à ne jamais oublier en cas de changement
de modèle :** les modèles avec réflexion interne activée par défaut
(Claude Sonnet 5 en mode adaptive thinking, DeepSeek en version
`deepseek-reasoner`) consomment une partie invisible du budget de
tokens de sortie avant même de commencer à écrire la réponse — sur une
tâche mécanique comme celle-ci, ça ne sert à rien et ça tronque les
réponses. Toujours désactiver ce mode explicitement (`thinking: {"type":
"disabled"}` chez Anthropic) ou choisir un modèle qui ne l'active pas
par défaut (Haiku 4.5, `deepseek-chat`, Gemini Flash). C'est exactement
pour cette raison que le routage DeepSeek du systeme multi-moteur
utilise en dur `"deepseek-chat"` et jamais `"deepseek-reasoner"`.

**Règle de nommage validée pour éviter les collisions d'alias :**
jamais de nom canonique ambigu (jamais juste "Morrel" quand père et fils
sont tous deux présents dans le livre) — toujours un identifiant complet
et unique par personnage (`Morrel_pere` / `Morrel_Maximilien`). Constaté
en pratique : DeepSeek a ignoré cette consigne malgré le prompt explicite
(a utilisé "Morrel" et "Maximilien" nus) — un point de vigilance si
DeepSeek est reconsidéré un jour.

**Architecture retenue — traitement séquentiel avec fiche de
personnages :** les chapitres sont traités dans l'ordre de lecture, une
fiche de personnages (nom canonique, genre, indices d'identité) voyage
d'un chapitre à l'autre et s'enrichit au fil de l'eau, pour que l'IA
désambiguïse "le jeune homme" ou "sa fille" avec le même contexte qu'un
lecteur humain plutôt que de fusionner des alias à l'aveugle après coup.

**Principe technique (inchangé) :**
- Nouvelle route `/api/books/{id}/cast` — déclenche l'analyse IA
- Nouvelle table SQLite `voices (book_id, character_name, voice_id, pitch)`
- Analyse faite une seule fois par livre, stockée définitivement
- Chaque `<span>` reçoit `data-voice` et `data-pitch` en plus de `data-idx`
- Le moteur TTS utilise les paramètres du span en cours

> **Corrections du 23/09/2026 (audit de la documentation).** Ce bloc décrit
> l'intention de départ ; **trois de ses lignes ne décrivent plus le code** :
> - la **route unique** des débuts est devenue **onze routes** sous
>   `/api/books/{id}/cast` (voir le bloc « Aujourd'hui » en tête de ce sujet),
>   plus `GET /api/llm/local` pour l'état du moteur local ;
> - la table `voices` porte **huit colonnes** aujourd'hui — `book_id`,
>   `character_name`, `voice_id`, `pitch`, `genre`, `line_count`, `rate`,
>   `locked` : `rate` (vitesse) et `locked` (verrou manuel) ont été ajoutées
>   sans rien détruire ;
> - les `<span>` ne reçoivent **ni** `data-voice` **ni** `data-pitch` — ces deux
>   attributs n'existent **nulle part** dans `frontend/app.js` : seul `data-idx`
>   est posé, et la voix d'une phrase est décidée **à la lecture**, par
>   `_voiceForSentence`. « Analyse faite une seule fois par livre, stockée
>   définitivement » reste vrai quant au **stockage** (un chapitre payé n'est
>   jamais repayé), mais l'analyse se **reprend** après une interruption et un
>   **re-cast** reste possible (la Passe 2 seule peut être relancée).

**Paramètre pitch déjà présent** dans `tts.py` (`DEFAULT_PITCH = "+0Hz"`),
pas encore exposé au frontend — à connecter lors de l'implémentation.

*(Correction du 23/09/2026, audit de la documentation.)* Ce chantier-là est
terminé depuis longtemps : la **hauteur** ET la **vitesse** de chaque personnage
se règlent dans la fenêtre du casting, et les deux arrivent à la synthèse (la
vitesse depuis le correctif du 20/09/2026, qui a fait descendre les réglages
enregistrés jusqu'au moteur). `DEFAULT_PITCH = "+0Hz"` reste la valeur de repli
de `modules/tts.py`.

**Contrainte :** Voix françaises uniquement (usage exclusif en français).

*(Précision du 23/09/2026, audit de la documentation.)* La contrainte tient, et
elle a deux faces : les **livres** sont en français, et les **voix** des
catalogues sont des voix **françaises** — mais avec des **accents variés**
(allemand, canadien, anglais, paysan…), fabriqués dans NIMM Voix. Un accent ne
change pas la langue lue.

**✅ Passe 1 et Passe 2 implémentées et testées de bout en bout**
(session du 19/08/2026), voir section dédiée "Module voice_casting.py"
plus bas dans ce document pour le détail technique complet.

**✅ Intégration complète dans l'appli (session du 20/08/2026)**

- Route `POST /api/books/{id}/cast` : traite le 1er chapitre en direct
  (l'appelant attend — barre de progression visible côté UI via
  `cast_status = "processing:1/N"`), puis lance les chapitres suivants
  en tâche de fond (`asyncio.create_task`), même principe que le
  préchargement audio x2 déjà en place pour le TTS. Fusion des alias +
  attribution des voix (Passe 2) déclenchées automatiquement une fois
  tous les chapitres traités.
- Route `GET /api/books/{id}/cast/status` : pollée toutes les 4s côté
  frontend pendant le traitement (`_startCastPolling` / `app.js`),
  arrêt automatique sur `done` ou `error`.
- Bouton "🎭" dans `#reader-settings`, 4 états visuels : à activer / en
  cours (avec avancement `n/N`) / erreur / actif — cliquer dessus une
  fois actif ouvre la fenêtre du casting (voir section dédiée plus bas)
  au lieu de relancer une analyse.

**Barre de réglages du lecteur remaniée le 15/09/2026** (demande de Laurent :
« moins gros, plus esthétique »). Elle tient maintenant en deux rangées :
les **deux boutons d'action** compacts côte à côte (« 🎭 Voix multiples »,
libellé raccourci, et « 🎧 Écouter les voix ») puis un conteneur
`#settings-menus` avec les **deux menus** — la voix du narrateur
(`#voice-select`, prend la place restante) et la vitesse (`#speed-select`,
taille naturelle). Constat qui a motivé le changement : le bouton
**« Écouter les voix » n'avait aucun style**, il gardait donc l'apparence
native du navigateur (fond clair, taille système) au milieu du thème sombre.
Au même moment, `color-scheme: dark` a été déclaré dans `:root`
(`styles.css`) pour que les **éléments natifs** (listes déroulantes des menus,
barres de défilement) s'affichent en sombre eux aussi.
- Moteur TTS (`app.js` / `_runTTS` + `_voiceForSentence`) : chaque phrase
  détermine sa voix/pitch via `_chapterSpeakers[idx]` (qui parle) croisé
  avec `_currentBookData.voices` (voix attribuée à ce personnage). Depuis
  le 08/09/2026 chaque phrase est synthétisée séparément (plus de fusion
  en groupes : la playlist est construite par `_buildPlaylist`). Repli
  automatique et silencieux sur la voix par défaut du narrateur si le
  personnage n'a pas de voix attribuée (livre pas encore analysé,
  narration, ou personnage absent du casting).
- **Incises de dialogue** ("dit Franz", "demanda-t-elle"...) : consigne
  explicite ajoutée au prompt Gemini (Passe 1, règle 8) pour toujours
  attribuer la phrase entière (réplique + incise) au personnage qui
  parle, jamais au narrateur — évite l'alternance incohérente narrateur/
  personnage constatée sur les premiers tests réels en conditions de
  conduite.
- Script de test autonome conservé dans `test_voix/` (hors de l'app,
  scratch de développement, protégé par `.gitignore`) — pas encore
  nettoyé, sans risque (gitignore), à faire un jour sans urgence.

*(Correction du 23/09/2026, audit de la documentation.)* Le dossier `test_voix/`
**n'est pas** ignoré par Git : **204 de ses fichiers sont suivis** — ce sont les
outils d'atelier, et c'est voulu. Ce qui est ignoré, ce sont ses **résultats**
(WAV, JSON, journaux de sortie). Le script existe toujours
(`test_voix/test_passe1.py`) et il **appelle l'IA** : c'est un essai **facturé**,
à lancer exprès, avec le moteur en argument (`python test_voix/test_passe1.py
deepseek`).

**Validation terrain (conduite réelle)** : testé sur plusieurs chapitres
du Comte de Monte-Cristo (Laurent), changement de voix perceptible et
naturel entre narrateur et personnages, expérience jugée "bluffante".
Point faible identifié : certaines voix Edge TTS jugées trop
robotiques — motive le chantier Kokoro (voir backlog plus bas).

### Report des notes d'écoute dans les catalogues — étape 3 du listener

**Aujourd'hui — l'état actuel en clair** (vérifié contre le code et la base le
23/09/2026) :
- **le report des notes** : `test_voix/_appliquer_annotations_voix.py` —
  **aperçu par défaut**, l'écriture ne part qu'avec `--ecrire`, chaque fichier
  touché est **copié d'abord** (`*.bak_avant_annotations_voix`), et la conversion
  **H → M** se fait dans le sens de l'écriture (l'écoute note H/F, les catalogues
  écrivent M/F) ;
- **ce qu'il balaie** : `main.py` (les voix Edge) et `modules/tts.py` — donc les
  **cinq** catalogues lourds (Kokoro, Kyutai, XTTS, NeuTTS, Pocket) sont reportés
  par le même passage, alors que son en-tête ne nomme que les **trois** premiers
  (il date du 15/09/2026, avant NeuTTS et Pocket) ;
- **ce qu'il reporte, et ce qu'il laisse** : les **étoiles** (0 étoile = voix
  écartée du pool automatique du casting) et le **genre** ; la **remarque libre**
  reste dans `data/annotations_voix.json`, les catalogues n'ayant pas de champ
  pour elle ;
- **l'état du report, mesuré le 23/09/2026** : **360 voix annotées**, **356
  reportées** — l'aperçu répond `TOUT EST À JOUR` et ne demande aucune écriture ;
  la **seule** voix du catalogue jamais annotée est **`pocket:JEAN_EDGAR`**
  (Edgar), laissée **volontairement** à l'oreille de Laurent ; **quatre notes
  Piper** (piper:siwis:0, piper:tom:0, piper:upmc:0, piper:upmc:1, écrites ici
  sans accent grave : ce sont des **clés de notes**, pas des identifiants de
  catalogue) ne figurent dans **aucun** catalogue — ces voix ne passent pas par
  les catalogues, il n'y a donc rien à reporter pour elles ;
- **détail relevé le 23/09/2026** : **dix notes Pocket** portent leur genre en
  convention des catalogues (`M`) au lieu de celle de l'écoute (`H`) — c'est le
  lot des dix voix importées le 23/09/2026 par
  `test_voix/_importer_voix_pocket.py`, qui écrit dans la convention des
  catalogues. **Sans conséquence** aujourd'hui : la conversion ne connaît que
  `H`/`F`, donc le genre du catalogue est conservé tel quel, et la page lit `M`
  comme « homme » (`_symboleGenre`, `estHomme` dans `frontend/app.js`) ;
- **la barre d'état des personnages porte QUATRE boutons** (elle en portait trois
  le 15/09/2026) : « Tous », « ⚠ À caster », « ⧉ Voix partagée », « 🔓 Voix
  libres » — `data-etat` dans `frontend/index.html` (`#cast-etat-bar`) ;
- **le seuil des petits rôles est le même des deux côtés** :
  `_CAST_MINOR_THRESHOLD` = **8** (`frontend/app.js`) et `MINOR_THRESHOLD` = **8**
  (`modules/voice_casting.py`) ; les **deux** voix génériques concordent aussi
  (`_CAST_VOIX_GENERIQUES` = `qwen:cml6348` / `qwen:fm_hugo`, soit
  `GENERIC_VOICE_F` / `GENERIC_VOICE_M`, **depuis le 01/10/2026** — c'étaient
  ex-piper:upmc:0 / ex-piper:upmc:1 avant) ;
- **le badge « partagée » s'arrête à six noms** (`_etatVoix` : `noms.slice(0, 6)`,
  `frontend/app.js`) et renvoie ensuite à l'onglet « Voix partagée », qui les
  liste **tous**, un par ligne ;
- **les chiffres du casting**, relevés en base le 23/09/2026 (ils bougent à
  chaque re-cast) : « 22/11/63 » porte **176 personnages** ; sa plus grande
  famille de voix **hors voix génériques** en porte **3** (`kokoro:fm_papi`) —
  les 67 porteurs de la voix générique des petits rôles d'alors (ex-piper:upmc:1,
  aujourd'hui `qwen:fm_hugo`) sont comptés à part ; la plus grande famille hors
  génériques de **toute la base** en
  porte **9** (Monte-Cristo, tome 4, `kokoro:im_nicola`) ; **Jake Epping** compte
  **3 615 répliques**, il est **verrouillé**, et sa voix est celle du narrateur du
  livre (**OUI**) ;
- **la recherche du casting** : `test_voix/test_recherche_casting.js` porte
  **33 contrôles** (sans navigateur), `test_voix/test_etat_casting.js` **63** et
  `test_voix/test_tiroir_voix_libres.js` **61** — tous les trois **extraits des
  fonctions réelles** de `frontend/app.js`, donc un renommage les fait échouer ;
- *vérifications* : les trois tests JavaScript ci-dessus,
  `test_voix/test_ids_ecran.py` (les deux barres et leurs **quatre** boutons, le
  seuil, les badges, le tiroir, la recherche),
  `test_voix/test_annotations_voix.py` (les critères d'écoute, l'enregistrement
  et le refus des valeurs inconnues) et `test_voix/test_lire_moi.py`.

(15/09/2026). La fenêtre « Écouter les voix » range ses annotations dans
`data/annotations_voix.json` (fichier local, hors Git) ; l'outil
`test_voix/_appliquer_annotations_voix.py` les reporte dans les catalogues :
**aperçu par défaut**, écriture seulement avec `--ecrire`, sauvegarde
automatique des fichiers (`*.bak_avant_annotations_voix`), et conversion
**H → M** (l'écoute note H/F, les catalogues écrivent M/F). Les **étoiles** et
le **genre** sont reportés ; la **remarque libre** reste dans le fichier de
notes, les catalogues n'ayant pas de champ pour elle.

**Badges d'état dans la fenêtre du casting — session du 15/09/2026.** Une
**seconde barre de filtres** (« Personnages : Tous / ⚠ À caster / ⧉ Voix
partagée »), au même look que la barre de genre mais **pas le même rôle** :
celle du genre filtre les **voix proposées dans les menus**, la nouvelle filtre
les **lignes de personnages**. Chaque ligne reçoit un badge **seulement** dans
les deux cas qui demandent une décision :

- **⚠ à caster** : le personnage a au moins `MINOR_THRESHOLD` (8) répliques
  mais porte encore la voix générique des petits rôles — il n'a pas de voix à
  lui (c'est aussi l'état que produira un « déplacement » de voix, plus tard) ;
- **⧉ voix partagée (n)** : sa voix est portée par **n** autres personnages —
  à différencier avec la hauteur (pitch).

Un **résumé** s'affiche dans la barre : « N personnages · n à caster · n voix
partagée(s) ». Les **petits rôles** restent sans badge : leur voix générique
est voulue. La logique vit dans une fonction **pure** de `frontend/app.js`,
`_etatCasting(rows, filtre)` ; le comptage **ignore les voix génériques**,
partagées *par construction*, qui noieraient la liste sous de fausses alertes.
*Fichiers* : `frontend/index.html` (`#cast-etat-bar`, `#cast-etat-resume`),
`frontend/app.js` (`_castEtatFiltre`, `_CAST_MINOR_THRESHOLD`,
`_CAST_VOIX_GENERIQUES`, `_etatCasting`, badges), `frontend/styles.css` (barre
et badges `.cast-badge-caster` / `.cast-badge-partagee`). *Vérifications* :
`test_voix/test_etat_casting.js` (sans navigateur) et
`test_voix/test_ids_ecran.py` (les deux barres, les quatre boutons, le seuil,
les badges).

> **Correction du 23/09/2026 (audit de la documentation).** Cette barre a reçu un
> **quatrième** bouton le 19/09/2026 (« 🔓 Voix libres », le sujet suivant) :
> `test_voix/test_ids_ecran.py` vérifie les **quatre** états (`T`, `caster`,
> `partagee`, `libres`), et non trois. Le nombre de boutons est désormais
> **contrôlé** (section 12 de `_verifier_faits_architecture.py`).

**Voix libres et « partagée avec qui ? » — session du 19/09/2026.** Demande de
Laurent, sur un casting de 176 personnages : « je ne vois pas quelle voix est
libre », et l'onglet « Voix partagée » ne disait pas **par quel personnage** le
timbre était porté. Contrainte qu'il a rappelée : sur mobile il n'y a **ni
survol ni appui long** — tout ce qui compte doit donc être **écrit**, ou obtenu
au **tap** (un tap vaut un clic, y compris en PWA installée).

1. **Tiroir « Voix libres »** : un quatrième bouton dans la barre des
   personnages, qui porte son compte (« 🔓 Voix libres (68) »). La liste ne
   montre alors plus des personnages mais les voix **écoutables tout de suite**
   (`/api/voices`) qu'**aucun** personnage **ni le narrateur** ne porte, rangées
   par moteur (comme « Écouter les voix ») avec un ▶ d'écoute. Une voix dont le
   moteur est éteint ne peut pas y figurer : le tiroir le **dit** sous la barre,
   sinon ces voix sembleraient prises. **Lecture seule** — rien n'est attribué
   depuis le tiroir.
2. **Le narrateur compte comme une voix prise** (`books.narrator_voice`) : elle
   lit tout ce qui n'est pas du dialogue ; l'annoncer « libre » inviterait à lui
   donner un second rôle. **Mais le narrateur peut ÊTRE un personnage** : dans
   « 22/11/63 », Jake Epping (3 634 répliques, verrouillé) porte exactement la
   voix du narrateur, et c'est un choix de Laurent (récit à la première
   personne). Cette voix n'est donc jamais proposée comme libre, le personnage
   reçoit un badge **« 🎙 voix du narrateur »** (informatif) et la phrase de
   détail écrit **les deux rôles** (« … 1 personnage parle aussi avec : Jake
   Epping »). La référence est la voix du **menu du haut**, pas celle enregistrée
   dans le livre : un changement de voix du narrateur est vu tout de suite. À
   savoir : **le re-cast ignore `narrator_voice`** (`modules/voice_casting.py`),
   donc seule la case **🔒** protège ce couple.
3. **Le badge écrit les noms** : « ⧉ partagée avec Edmond, Busoni » (deux noms,
   puis « et N autres »), et se **déplie au tap** (rôle de bouton, `Entrée` au
   clavier) sur la phrase complète : nombre de porteurs, noms et répliques —
   plafonnée à **six noms**, puis renvoi à l'onglet « Voix partagée », qui les
   liste tous un par ligne (cas réel : une voix portée par **dix-huit**
   personnages dans « 22/11/63 »). En vue « Voix partagée », les lignes sont
   **groupées par voix**, avec un en-tête « ⧉ <voix> — n personnages ». Quand le
   badge est déplié, chaque co-porteur est un **bouton** (nom + répliques) qui
   fait **défiler la liste jusqu'à sa ligne** et la met en évidence un instant
   (`_allerAuPersonnage`) : si un filtre cache le personnage, le tap
   l'**explique** au lieu de rester sans effet.
4. **Marque d'usage dans les menus** : chaque voix porte son état au moment du
   choix (` · LIBRE`, ` · partagée (2)`, ` · narrateur`, ` · petits rôles`, ou
   ` · <nom>` s'il n'y a qu'un porteur), et le panneau « Voir la voix »
   **écrit** l'état de la voix choisie sous le menu (`#voice-phrase-usage`).
5. **Recalcul après un changement de voix** (constat de Laurent, 19/09/2026) :
   badges, groupes, marques et tiroir n'étaient calculés **qu'à l'ouverture** —
   après avoir donné une voix libre à un personnage, sa fiche continuait
   d'annoncer « Portée par 2 personnages : … ». `_rafraichirCastingApresChangement()`
   recalcule désormais après chaque changement de voix : il **attend**
   l'enregistrement (sinon il relirait l'ancienne voix), ne **recharge rien** du
   serveur, **remet la liste à sa position** et utilise un **jeton** si l'on
   change deux voix coup sur coup. Les curseurs vitesse/hauteur ne déclenchent
   aucun recalcul (ils ne changent pas *qui* porte la voix), et un échec
   d'enregistrement est maintenant **dit** à l'écran. Le panneau « Voir la
   voix » rafraîchit lui aussi la fenêtre du casting s'il la trouve ouverte, et
   son changement de voix du **narrateur** est désormais **enregistré pour le
   livre** (il ne l'était pas : l'enregistrement part du menu du haut).
6. **Prendre une voix libre depuis une fiche** (19/09/2026) : chaque ligne de
   personnage a un bouton **🗣️** (une tête qui parle — surtout pas un cadenas
   ouvert, qui dirait « déverrouillé » sur le bouton juste à côté) qui ouvre
   `#voixlibres-modal` — la liste des
   voix que **personne** ne porte (même présentation que le tiroir : rangées par
   moteur, ▶ pour écouter), avec sur chacune un bouton **« Choisir »** qui
   l'attribue au personnage en **conservant vitesse et hauteur**. Le geste part
   du **personnage**, pas du tiroir : partir d'une voix obligerait ensuite à
   chercher *qui*, parmi 175 personnages — justement ce qu'on veut éviter.

*Fichiers* : `frontend/app.js` (`_etatVoix`, `_resumeNoms` et
`_pitchPartageLibre`, fonctions **pures** ; `_lignesPersonnages`, extrait de
`_openCastModal` et **partagé** avec le panneau « Voir la voix » pour que les
deux comptent les **mêmes répliques** ; `_etatVoixLivre`, `_detailPartageVoix`,
`_allerAuPersonnage`, `_demanderPartage`, `_deplacerAutresVersGenerique`,
`_afficherVoixLibres`, `_previewVoixLibre`, `_majInfoVoixLibres`,
`_rafraichirCastingApresChangement`, `_ouvrirVoixLibres`, `_donnerVoixLibre`,
`_fermerVoixLibres`), `frontend/index.html` (`#cast-libres-info`,
`#voice-phrase-usage`, bouton `data-etat="libres"`, modales `#partage-modal` et
`#voixlibres-modal`), `frontend/styles.css` (`.cast-group`,
`.cast-partage-detail`, `.cast-partage-chip`, `.cast-voix-libre`,
`.cast-libre-btn`, badge cliquable et repliable). *Vérifications* :
`test_voix/test_etat_casting.js` (noms des porteurs, voix libres hors génériques
et hors narrateur, marques, phrases, plafond à six noms, hauteur de partage) et
`test_voix/test_tiroir_voix_libres.js` (**nouveau** : le *rendu* du tiroir, du
dépliage, de la modale Partager/Déplacer et de l'attribution d'une voix libre,
sans navigateur).

> **Corrections du 23/09/2026 (audit de la documentation).** Deux chiffres de ce
> paragraphe ont été **relevés en base** : la plus grande famille de voix **hors
> génériques** de « 22/11/63 » porte **3** personnages (le « dix-huit » datait
> d'un casting antérieur — le fait du jour est en tête de sujet, dans
> « Aujourd'hui »), et **Jake Epping** compte **3 615** répliques (et non 3 634).
> Le reste est exact : il est bien **verrouillé**, et sa voix est celle du
> narrateur du livre.

**Barre de recherche dans la fenêtre du casting** (item du BACKLOG du
14/09/2026, **livré le 20/09/2026**). Sur un livre à **175 personnages**,
retrouver un nom à la main devenait long : un champ `#cast-search` est placé **en
haut** de la fenêtre et filtre les lignes **pendant la frappe**. Trois choix,
tous dictés par l'usage réel :

1. **Comparaison indirecte** : minuscules, **sans accents**, apostrophes, tirets
   et underscores réduits à des espaces — « EDMOND », « Edmond » trouvent le
   même nom, et « jean luc » trouve **Jean-Luc**. C'est la règle de
   `normalize_character_name` (`modules/voice_casting.py`), **sauf l'article
   initial**, qui n'est pas retiré : dans une recherche en direct, taper « le »
   doit filtrer, pas s'évanouir ;
2. **Les familles restent lisibles** : un personnage trouvé **garde ses alias**
   (ses autres appellations), et taper un **alias** fait remonter **son
   personnage** — sans lui, la ligne d'alias s'afficherait seule, en retrait
   sous une fiche absente ;
3. **Elle ne laisse jamais un vide muet** : un **compteur** écrit ce que la
   liste montre (« 3 personnages sur 176 »), et une recherche sans résultat
   l'**écrit** (« Aucun personnage ne correspond à … »). Dans le **tiroir des
   voix libres**, où la liste montre des *voix* et non des personnages, la même
   barre filtre le **prénom et la provenance** — sinon elle aurait l'air morte
   dans cet onglet.

Deux détails de confort : la frappe **ne rappelle pas le serveur**
(`_openCastModal(false, true)`, argument `listeSeule`) et la recherche est gardée
dans `_castRecherche` pour **survivre aux reconstructions** de l'affichage
(filtre d'état, changement de voix). Deux garde-fous d'exactitude : les
compteurs et les badges restent calculés sur **tout le livre** (le badge
« partagée avec … » ne doit pas perdre les autres porteurs dès la première
lettre tapée), et la recherche **se combine** avec le filtre d'état
(« ⚠ À caster » **et** « edm »). Elle est **remise à zéro à la fermeture** : on
rouvre la fenêtre sur la liste complète.

*Fichiers* : `frontend/index.html` (`#cast-search-bar`, `#cast-search`,
`#cast-search-resume`), `frontend/app.js` (`_castRecherche`, `_cleRecherche`,
`_filtrerPersonnages`, `_filtrerVoixLibres`, fonctions **pures** ;
`_openCastModal` ; `_afficherVoixLibres`, `_closeCastModal`),
`frontend/styles.css` (`#cast-search-bar`, `#cast-search`,
`#cast-search-resume`). *Vérifications* : `test_voix/test_recherche_casting.js`
(33 contrôles, sans navigateur), `test_voix/test_tiroir_voix_libres.js` (le
tiroir filtré, message quand rien ne correspond) et `test_voix/test_ids_ecran.py`
(les éléments, les fonctions, le style).

> **Correction du 23/09/2026 (audit de la documentation).** Le livre de référence
> porte **176** personnages aujourd'hui (« 175 » datait de l'item du BACKLOG du
> 14/09/2026) — et c'est déjà le chiffre que cite `test_voix/test_ids_ecran.py`.

### Module voice_casting.py — détail technique
- `_split_chapter_sentences()` : découpe le chapitre en phrases
  numérotées côté serveur, identique à la logique déjà utilisée côté
  client (`_buildSentences()` dans app.js) et côté recherche
  (`_split_sentences()` dans main.py) — garantit une correspondance
  exacte avec ce qui s'affiche à l'écran
- **Principe de sécurité central** : Gemini ne reçoit et ne renvoie
  jamais le texte des phrases lui-même, seulement des numéros. Même
  verrou actif côté réception (`_call_gemini` supprime activement tout
  champ "texte" que Gemini aurait pu renvoyer par erreur/reformulation)
  — le texte affiché et lu vient toujours et uniquement d'`epub_parser.py`
- `analyze_chapter()` : Passe 1 sur un seul chapitre — découpe, appelle
  Gemini avec la fiche de personnages connue, retourne la fiche mise à
  jour + l'attribution phrase par phrase
- `analyze_chapters()` : enchaîne plusieurs chapitres à la suite, fiche
  de personnages qui voyage et s'enrichit d'un chapitre à l'autre
- `consolidate_book()` : Passe 2 — fusionne les alias/doublons détectés
  dans la fiche accumulée (ex: "Matelot"/"Matelots"), réécrit les
  attributions de tous les chapitres en conséquence, compte les
  répliques par personnage, attribue voix + pitch définitifs
- `assign_voices()` : personnages avec moins de `MINOR_THRESHOLD` (= 8
  depuis le 08/09/2026, c'était 3) répliques sur tout le livre → voix
  générique partagée par genre (`fr-FR-EloiseNeural` / `fr-CH-FabriceNeural`),
  sans consommer de voix dédiée. Les autres → voix dédiée piochée dans un
  pool par genre (Edge françaises + toutes les voix Kokoro triées par
  note), avec léger décalage de pitch supplémentaire si le pool est
  épuisé (plus de personnages principaux que de voix dédiées disponibles
  pour ce genre)
- Pitch selon l'âge du personnage : `+15Hz` (jeune), `+0Hz` (adulte),
  `-15Hz` (âgé)
- Modèle utilisé : `gemini-3.7-flash`, appelé avec
  `thinkingLevel: "LOW"` (repli automatique sur le réglage par défaut si
  erreur 400), relance automatique (3 essais, pause 10s) sur erreurs
  429/503 de surcharge
- Clé API stockée dans `data/config.json` (jamais commité, voir
  `.gitignore`), chargée via `modules/config.py`
- **Coût observé** : environ 1 à 1,50 $ par livre complet de ~35
  chapitres (tarif Gemini 3.7 Flash, promo jusqu'à fin décembre 2026) —
  nécessite un compte Google AI Studio avec facturation activée (Tier 1),
  le niveau gratuit étant vite limité par le quota de requêtes/jour
- Testé avec succès sur 3 chapitres réels du Comte de Monte-Cristo
  (extraits `data/library/`) : correspondance des id parfaite (aucun
  décalage texte/voix), fusion Matelot/Matelots détectée et appliquée
  correctement, attribution voix stable entre plusieurs runs malgré
  l'ordre de réponse variable de Gemini

### 🎭 Fenêtre du casting (visuel) — session du 20/08/2026
**Rôle :** consulter et corriger manuellement le résultat de l'analyse
voix multiples, sans attendre une réanalyse complète du livre.

**Ouverture :** clic sur le bouton "🎭" du lecteur une fois à l'état
"Voix multiples actives" (`cast_status === 'done'`) → `_openCastModal()`.

**En-tête compact (22/09/2026).** La fenêtre ne porte plus que **trois**
commandes (recherche, Filtres, fermeture) : les filtres, la saga et les boutons
de re-cast sont rangés dans un **tiroir des réglages** repliable, la fenêtre ne
dépasse plus l'écran et la liste des personnages garde une hauteur minimale.
Voir la section « En-tête compact de la fenêtre du casting ».

**Filtre par genre des voix proposées (12/09/2026).** Le catalogue ayant
atteint **135 voix** (73 femmes, 62 hommes), les menus du casting sont
désormais **organisés par genre** : un groupe **👩 Femmes** et un groupe
**👨 Hommes** (`<optgroup>`), chaque groupe trié par ordre alphabétique — le
genre n'est donc plus répété sur chaque ligne. Une barre **« Voix proposées :
Toutes / Femmes / Hommes »** en haut de la fenêtre (`#cast-gender-bar`,
mémorisée dans `_castGenreFiltre`) permet de ne montrer qu'un seul genre dans
**tous** les menus d'un coup. Deux sécurités : la **voix actuellement
attribuée** reste toujours visible (groupe « ⚠️ Voix actuelle ») même si le
filtre la masque — sinon on croirait que le personnage n'a plus de voix ; et
une voix qui n'existe plus au catalogue s'affiche dans un groupe « ⚠️ Voix
introuvable » plutôt que de laisser le menu montrer une autre voix en
silence.
**Depuis le 22/09/2026, il n'y a plus de menu déroulant du tout (voie B choisie
par Laurent)** : la liste des voix est une **liste de l'application** — de vrais
éléments de page, donc au thème — et chaque voix s'écrit sur **DEUX lignes** :
l'identité (symbole, prénom, drapeaux, âge, timbre) puis l'icône du moteur et
l'état (« · LIBRE », « · Edmond »). Les groupes `👩 Femmes` / `👨 Hommes` /
`Autres` sont devenus des **titres de ligne** (`<li class="voix-liste-groupe">`).
La construction est une fonction **pure**, `_lignesVoixPersonnage()` : les règles
énumérées ci-dessus sont **inchangées** (filtre de genre, groupes, tri
alphabétique, voix actuelle toujours visible, cas « pas de voix » et
« introuvable » distincts). Elle est peinte par `_ouvrirVoixPersonnage()`, et
c'est `_boutonVoixPersonnage()` qui remplace le `<select>` : il écrit la voix
actuelle sur une ligne et ouvre la liste au tap.
**Depuis le 24/09/2026, cette liste s'ouvre dans une MODALE**
(`#cast-voix-modal`, boîte `.voix-perso-box`) et non plus dans un **encart
glissé sous la ligne du personnage** (`.voix-liste-encart`, supprimé). Demande de
Laurent : « une genre de modale classique, qui prend plus de place sur l'écran
(mobile et pc), pour une meilleure visibilité ». L'encart héritait de la largeur
de la colonne du casting et de **240 px** de haut : quatre ou cinq voix visibles
sur un téléphone. La modale fait **560 px** de large sur un ordinateur (contre
440 pour la fenêtre du casting) et **toute la largeur de l'écran** sur un
téléphone ; ses lignes sont un cran plus aérées (**52 px** de haut, texte
0,9 rem, bouton ▶ de 40 px), et ces tailles sont **limitées à cette liste** pour
ne pas toucher au panneau « Voix de cette phrase ». Le **titre porte le nom du
personnage** : la liste n'étant plus accrochée à sa ligne, on doit pouvoir
vérifier à qui l'on donne cette voix. Elle se ferme par sa croix, son bouton
« Fermer », un clic à côté, la touche **Échap**, et **avec la fenêtre du
casting** ; le choix d'une voix la ferme **avant** d'enregistrer, pour que
l'arbitrage « Partager / Déplacer » s'affiche seul à l'écran. Le **contenu ne
change pas** : même fonction pure, mêmes groupes, mêmes deux lignes par voix,
même ▶ (il écoute sans rien changer et ne ferme rien). Mesures et contrôles :
`test_voix/test_libelle_deux_lignes_rendu.py` (section 3), sur un téléphone de
360 px **et** un écran de 1200 px.

**Contenu :** un personnage par ligne (`#cast-modal` /
`.cast-row`), triés par nombre de répliques décroissant :
- Nom du personnage (nom canonique tel qu'attribué par Gemini)
- Badge "Homme/Femme · N répliques" (`genre`/`line_count`, stockés en
  base depuis `assign_voices()` → `voice_casting.py`)
- **Bouton de voix** (un `<select>` jusqu'au 22/09/2026) listant toutes les voix
  disponibles (`_allVoices`, chargé une fois via `/api/voices`, avec tags
  nom/genre/région déjà présents dans les catalogues côté serveur), voix actuelle
  affichée dessus. Il ouvre la **liste de l'application** (voir ci-dessus) dans la
  **modale `#cast-voix-modal`** depuis le 24/09/2026 — elle était dépliée **sous
  la ligne du personnage** du 22/09 au 24/09/2026. Depuis le 12/09/2026, le
  libellé est construit par
  `_libelleVoix()` (`app.js`) : **« Prénom (F) — 🇫🇷 France (Kyutai) »** —
  le genre en clair permet de repérer d'un coup d'œil une voix féminine pour
  un personnage féminin (le narrateur utilise le même libellé). Cette aide
  remplace en partie le filtre par genre encore au backlog.

**Changement de voix :** au `change` du menu déroulant,
`_updateCharacterVoice()` appelle immédiatement
`PUT /api/books/{id}/cast/voice` (pas de bouton "Enregistrer" à
chercher) — met à jour la ligne correspondante dans la table `voices`,
effectif dès la prochaine phrase lue par ce personnage.

**Piège rencontré et corrigé :** `_currentBookData.voices` n'était
chargé qu'à l'ouverture du livre, donc encore vide au moment où le
`cast_status` passait à `done` en tâche de fond — la fenêtre s'ouvrait
sur "Aucun personnage identifié" même une fois l'analyse terminée.
Corrigé en rechargeant `GET /api/books/{id}` (donc `book.voices` à
jour) au moment précis où le polling de statut détecte `done`, avant
d'arrêter le polling (`_startCastPolling` / `app.js`).

**Pas encore fait (backlog) :** catalogue de voix limité aux 12 voix
Edge TTS françaises taguées H/F/région — l'intégration Kokoro (voir
backlog plus bas) viendra enrichir ce même menu déroulant avec des voix
à accent étranger forcé en français, sans changement structurel prévu
côté fenêtre (juste plus d'entrées dans `_allVoices`).

### ♻️ Re-cast d'un livre déjà casté (gratuit) — session du 12/09/2026
**Besoin (Laurent) :** relancer un casting sur un livre déjà casté pour
récupérer les nouvelles voix, SANS supprimer puis ré-importer le livre
(ce qui coûterait un casting complet et ferait perdre la progression).

**Principe clé — pourquoi c'est gratuit :** le pipeline de casting stocke
les deux résultats séparément. « Qui parle » est gardé **définitivement**
pour tout le livre dans `speaker_attribution` ; la liste des personnages et
leur voix sont dans `voices`. Un re-cast pour *changer les voix* n'a donc
**pas besoin de rappeler l'IA** : il suffit de redistribuer les voix dans le
catalogue courant (`assign_voices()`), ce qui est du calcul local →
**0 appel IA → 0 $**. Le seul cas qui repaie le prix plein est de refaire
l'analyse complète (Passe 1 + Passe 2), pour corriger *qui parle*.

**Mécanisme implémenté :**
- Nouvelle colonne `voices.locked` (ajout non destructif, valeur par défaut
  0) : un personnage verrouillé conserve sa voix lors d'un re-cast.
- `PUT /api/books/{id}/cast/lock` : verrouille/déverrouille une voix.
- `POST /api/books/{id}/cast/reassign` : re-cast gratuit. Rejoue
  `assign_voices()` en passant les personnages verrouillés comme
  `voix_figees` — **exactement le mécanisme déjà utilisé pour les sagas**,
  donc comportement identique et éprouvé. Seul le `voice_id` est réécrit :
  **le pitch et la vitesse existants sont conservés** (l'âge des personnages
  n'est pas stocké en base, donc on ne peut pas recalculer le pitch d'âge
  après coup — on ne l'écrase pas non plus).
- Fenêtre du casting (`#cast-modal`) : un bouton 🔒 par personnage (défaut
  « non verrouillé », donc tout est redistribué) + un bouton
  **« Re-caster (gratuit) »** en bas de fenêtre, avec confirmation.
- `GET /api/books/{id}` renvoie désormais `locked` par personnage.

**Limite assumée :** la redistribution est déterministe (tri par nombre de
répliques décroissant) ; un personnage peut donc retomber sur la même voix,
et l'appli ne peut pas distinguer un ancien choix manuel d'une ancienne
attribution automatique (l'ancien casting utilisait une autre liste de voix).
D'où le verrou explicite : c'est l'utilisateur qui désigne ce qu'il garde.

**Le cadenas du casting est un DESSIN, plus un emoji (21/09/2026).** Retour de
Laurent : « sur mobile, le cadenas apparaît avec une aura quand la voix est
verrouillée, et sans son aura quand elle ne l'est pas ; je préférerais ces deux
icônes 🔒 / 🔓, comme sur PC ». Le code envoyait bien **les deux emojis** — c'est
leur **dessin** qui change d'un appareil à l'autre (constat déjà fait pour
⏮⏪⏩⏭ le 20/09/2026), assez peu lisibles sur son téléphone pour que **seule
l'aura dorée du bouton** dise l'état. Même remède que les flèches du lecteur :
un **SVG**, qui ne dépend d'aucune police.

- `_svgCadenas(verrouille)` (`frontend/app.js`) : le corps (`rect`) et l'anse en
  `stroke="currentColor"` — **anse rabattue = verrouillé**, **anse relevée =
  déverrouillé**. Le dessin prend donc la **couleur du bouton** : accent doré
  quand la voix est verrouillée, gris sinon, avec la même géométrie partout.
- `_peindreCadenas(btn, verrouille)` peint **ensemble** le dessin, l'infobulle
  et l'`aria-label` ; le bouton n'a plus de texte propre, donc l'affichage et le
  clic ne peuvent pas se contredire. Il est appelé aux **deux** endroits :
  construction de la ligne et bascule (`_toggleCharacterLock`).
- L'aura du bouton (`.cast-lock-btn.locked`) est **conservée** : elle souligne
  l'état, elle ne le porte plus seule. `styles.css` centre les deux boutons à
  icône (`display: flex`) et donne sa taille au SVG — **16 px** sur PC, **22 px**
  sur mobile (bouton de 44 px, cible du doigt).
- Les emojis de cadenas qui sont du **TEXTE** ne changent pas : le filtre
  « 🔓 Voix libres (n) » et les phrases de confirmation du re-cast. Ils sont
  écrits, pas cliqués.

*Vérifications* : `test_voix/test_tiroir_voix_libres.js` (les deux anses, l'appel
unique `_peindreCadenas(btn, newLocked)`) et la suite complète — **36 tests,
TOUT EST OK**. Copies de retour arrière datées :
`frontend/app.js.bak_avant_cadenas_svg_20260921`, idem `styles.css` et
`index.html`.

### 🎭 Les petits rôles : une voix par genre (Jessica / Pierre) — 21/09/2026

Décision de Laurent : tout personnage de **moins de `MINOR_THRESHOLD` (8)
répliques** est joué par une **voix générique selon son genre** — **Jessica**
pour les femmes, **Pierre** pour les hommes, toutes les deux en **Piper**.

Le terrain était prêt : depuis le **15/09/2026**, cette branche renvoyait un
`voice_id` **VIDE** (les petits rôles étaient lus par le **narrateur**, après le
verdict « inaudibles, vraiment moches » porté sur les voix génériques d'alors,
Siwis/Tom), et le code gardait **deux emplacements vides exprès**
(`GENERIC_VOICE_F/M`) avec ce commentaire : « le jour où Laurent aura choisi
deux voix neutres, il suffira de les y mettre, puis de re-caster ».

- **Les deux voix** : `qwen:cml6348` = **Hortense** (femme) et `qwen:fm_hugo` =
  **Hugo** (homme), **depuis le 01/10/2026** (décision de Laurent : un re-cast
  faisait TOUJOURS retomber les petits rôles sur Piper, la source des
  gargouillis). Avant : ex-piper:upmc:0 = **Jessica** (3 étoiles à l'écoute) et
  ex-piper:upmc:1 = **Pierre** (1 étoile), dans le modèle **studio** Piper
  `fr_FR-upmc-medium` — les voix refusées (Siwis/Tom) n'étaient déjà pas elles.
- `modules/voice_casting.py` : `GENERIC_VOICE_F/M`, et `assign_voices()` appelle
  `_voix_generique(genre)`. Un genre inconnu part sur la voix **masculine**,
  comme partout ailleurs (le genre par défaut d'une fiche est `H`). La hauteur
  reste `+0Hz` (voir « reste possible »).
- `frontend/app.js` : `_CAST_VOIX_GENERIQUES = ['qwen:cml6348', 'qwen:fm_hugo']`
  — **l'ordre compte** ([0] femmes, [1] hommes, cf.
  `_deplacerAutresVersGenerique`). Sans cette mise à jour, les deux voix
  seraient comptées comme « voix partagée » des centaines de fois.
- Ces deux voix restent **hors du pool automatique** (comme Piper l'était) :
  `test_pool_casting.py` exige qu'un petit rôle ne consomme pas une voix dédiée.
  On ne prend donc PAS les jumelles Qwen des voix Kyutai (elles sont dans le pool).

**Livres déjà castés — migration ciblée (l'option choisie par Laurent).**
`test_voix/migrer_petits_roles.py`, avec son lanceur double-clic
`MIGRER_PETITS_ROLES.bat`, réécrit **une seule colonne** (`voice_id`) sur les
lignes de moins de 8 répliques, et **rien d'autre** : les lignes **verrouillées**
sont laissées telles quelles (**34** sur les 11 livres castés), les **hauteurs et
vitesses** de chaque personnage sont **conservées** — deux petits rôles d'une
même scène ne sonnent donc pas exactement pareil —, et les rôles de 8 répliques
et plus ne sont pas regardés du tout. L'outil fait d'abord un **essai** (aucune
écriture), puis, avec `--appliquer`, une **copie datée de la base avant
d'écrire** (API de sauvegarde de SQLite : copie cohérente même si le lecteur
tourne) et une **relecture de contrôle**. Appliqué le **21/09/2026** :
**643 lignes sur 11 livres** (copie
`nimm_epub.db.bak_avant_petits_roles_20260921_2128`), et l'outil est
**rejouable** (un second passage dit « Rien à faire »).

*Vérifications* : `test_voix/test_pool_casting.py` (§6 : un petit rôle homme
reçoit Pierre, une femme reçoit Jessica ; §7 : les deux listes client/serveur
doivent être **identiques et dans le même ordre**) et
`test_voix/test_attribution_criteres.py`. Ce dernier **ne tournait plus** : il
manquait à la liste `TESTS_PY` du lanceur de tests, et son contrôle « aucune voix
à 0 étoile attribuée » comptait Jessica/Pierre comme telles alors que Piper est
**hors** de l'index du pool automatique (et que Pierre est noté **1 étoile**).
Réparé **et ajouté à la suite** : **37 tests, TOUT EST OK**.

*À savoir* : le **serveur** ne prend le nouveau code qu'après un **redémarrage**
(bouton « 🔄 Redémarrer NIMM ePub » du panneau Réparer, ou `START.bat`) — la
migration, elle, est **déjà en base**.

**Les variantes de timbre (même jour).** Question de Laurent : « on a combien de
variations possibles entre la vitesse et la hauteur ? » Réponse mesurée, bornes
des curseurs du casting : **hauteur** de -20 à +20 Hz par pas de 4 → **11
crans** ; **vitesse** de -30 à +30 % par pas de 5 → **13 crans** ; soit
**11 × 13 = 143 couples (hauteur, vitesse) pour une même voix**
(`PITCH_VARIANTES`, `RATE_VARIANTES`, `NB_VARIANTES_GENERIQUES` et
`_variante_generique` dans `modules/voice_casting.py`). Chaque petit rôle reçoit
**sa propre variante**, répartie **par livre et par genre**.

- L'**ordre** des crans est choisi pour le dialogue : les hauteurs, à grands
  écarts (0, +8, -8, +16, -16, +4, -4, +12, -12, +20, -20), sont parcourues
  **avant** les vitesses — deux petits rôles **voisins** dans la liste ont donc
  toujours une hauteur différente.
- **Couverture** : le plus gros besoin mesuré le 21/09/2026 est de **85 petits
  rôles d'un même genre** (Monte-Cristo T6) : **143 suffit, avec 58 de marge**.
  Au-delà, on recommence au début — deux petits rôles partageraient alors
  exactement la même voix (accepté par Laurent).
- **Pourquoi c'était utile** : avant cette répartition, **422 petits rôles** de
  la base étaient **exactement identiques** (`+0Hz` **et** `+0%`) — une foule de
  Pierre et de Jessica interchangeables.
- Les rôles **dédiés** ne changent pas : ils gardent la vitesse neutre (`+0%`) et
  ne se distinguent que par la hauteur (`PITCH_BY_AGE`).
- Les bornes des variantes sont **volontairement** celles des curseurs : une
  valeur hors bornes serait ramenée par le curseur à l'affichage, et la fiche
  montrerait autre chose que ce qui est enregistré. Un test le verrouille
  (`test_pool_casting.py` §6b).

*À savoir sur l'outil de migration* : depuis cette répartition, il écrit **trois
colonnes** ensemble (`voice_id`, `pitch`, `rate`), et il reste **rejouable** —
une ligne déjà conforme n'est pas retouchée. Les 34 lignes verrouillées ne sont
jamais touchées.

### 🧩 Regroupement des alias (doublons d'écriture) — session du 12/09/2026
**Problème (Laurent) :** un même personnage apparaît éclaté dans le casting
selon la façon dont il est nommé dans le texte : `Gerard de Villefort` /
`Gérard de Villefort`, `Chateau-Renaud` / `Château-Renaud`, `Monte-Cristo` /
`Comte de Monte-Cristo` / `Le comte de Monte-Cristo`. Chaque variante recevait
sa propre voix.

**Étape 1 livrée — fusion automatique des doublons d'ÉCRITURE (gratuite) :**
- `voice_casting.normalize_character_name()` : minuscules, accents retirés,
  apostrophes/tirets/underscores réduits à des espaces, ponctuation retirée,
  article initial enlevé (`le/la/les/l'/un/une/des/du/de`).
- `voice_casting.find_writing_duplicate_groups()` : regroupe les noms dont la
  forme normalisée est identique ; le « principal » proposé est celui qui a le
  plus de répliques (le nom réellement lu dans ce tome).
- **Volontairement conservateur** : aucun nom de famille n'est retiré, donc
  `Baron Danglars` / `Baronne Danglars` et la famille `Villefort`
  (Gérard / Noirtier / Valentine) ne sont JAMAIS confondus.
- Route `POST /cast/autogroup` (`apply=false` = aperçu, `apply=true` =
  applique) + bouton « Regrouper doublons » dans la fenêtre du casting
  (aperçu confirmé avant application).

**Table `character_aliases (book_id, alias_name, canonical_name)`** : purement
descriptive. **Aucun nom n'est supprimé ni réécrit** — c'est ce qui rend le
regroupement réversible (`POST /cast/ungroup` = bouton ✂ dans la fenêtre).
Au moment du regroupement, la voix de base (voix + pitch + vitesse) du
principal est recopiée sur chaque alias.

**Chaque alias garde sa propre voix, modifiable indépendamment** (exigence
Laurent : Monte-Cristo doit pouvoir parler avec l'accent italien en Busoni,
avec l'accent anglais en commis « Thomson and French »...). Dans la fenêtre, les
alias sont affichés en retrait sous leur principal, chacun avec son menu de
voix et ses réglages : après regroupement, changer la voix d'un alias ne
change que lui.

**Re-cast compatible :** `POST /cast/reassign` traite désormais un groupe comme
UNE fiche (répliques additionnées) et applique la même voix à tous ses membres
(sauf ceux verrouillés individuellement) → un re-cast ne ré-éclate pas les
alias.

**Reste à faire (étape 2, backlog) :** rattachement MANUEL des vrais
pseudonymes (`l'abbé Italien` → `abbé Busoni`), que la règle d'écriture ne peut
pas deviner ; puis, en option, des propositions par l'IA validées à la main.

### 🧬 Bug corrigé — la fiche de personnages qui rétrécissait entre chapitres
**Symptôme constaté par Laurent** : un personnage identifié tôt dans le
livre (Franz, puis Maître Pastrini) disparaissait purement et
simplement du casting final, alors qu'il parle bel et bien à un moment
du livre.

**Cause réelle** : la fiche de personnages voyage d'un chapitre à
l'autre (`fiche = result["personnages"]`, `main.py` /
`_process_remaining_chapters`). Le prompt Passe 1 ne précisait pas que
le champ `"personnages"` renvoyé devait TOUJOURS contenir l'intégralité
de la fiche connue, même les personnages absents du chapitre en cours
— une consigne anti-hallucination existante ("n'invente jamais un
personnage absent du texte") était visiblement interprétée trop au
pied de la lettre par l'IA, qui ne renvoyait que les personnages du
chapitre courant. Résultat : un personnage absent d'un seul chapitre
sortait discrètement de la fiche, pour de bon.

**Correctif appliqué** (`_build_prompt`, `voice_casting.py`) : règle
explicite ajoutée — le champ `"personnages"` doit toujours contenir
l'intégralité des personnages connus, en plus des nouveaux du chapitre
courant ; ne jamais en supprimer un sous prétexte qu'il est absent du
chapitre en cours. Confirmé effectif sur une ré-analyse complète du
Tome II (Pastrini bien présent dans le casting final, aux côtés de 55
autres personnages).

**Point de méthode à retenir** : une consigne au prompt reste
probabiliste (l'IA peut s'en écarter sur des cas tordus, voir le gard
déterministe ci-dessous pour un exemple concret) — mais pour ce bug
précis, la consigne explicite a suffi à corriger le comportement de
façon fiable sur test réel.

### 🎯 Gard déterministe — citations coupées par le découpage automatique
**Symptôme** : une citation entre guillemets peut se retrouver coupée
sur 2 phrases consécutives par le découpeur automatique (partagé avec
l'affichage et la recherche, donc jamais modifié), à cause d'un `!` ou
`?` interne à la citation, avant son guillemet fermant `»`. Exemple
réel rencontré : `« Ah !` (phrase N) suivi de `si Votre Excellence
voulait, lui dit le patron...` (phrase N+1) — DeepSeek attribuait
parfois le premier fragment à un personnage différent du second, alors
que c'est une seule et même réplique.

**Deux tentatives, une seule fiable :**
1. *Consigne au prompt* (règle 9, `_build_prompt`) : demande à l'IA de
   détecter les citations non refermées et de garder le même locuteur
   sur tous les fragments. Fonctionne sur la majorité des cas, mais pas
   sur les cas les plus ambigus (ex: toute première réplique d'un
   chapitre, sans aucun contexte pour deviner qui parle).
2. *Gard déterministe côté code* (`_harmonize_open_quotes`,
   `voice_casting.py`) : compte les `«`/`»` phrase par phrase pour
   détecter les fragments d'une citation ininterrompue (fermeture du
   groupe aussi sur nouveau tiret de dialogue, nouveau `«`, ou reprise
   en majuscule — car une suite de citation après un `!`/`?` interne
   reprend toujours en minuscule). Force ensuite tous les fragments du
   groupe sur le locuteur le plus fiable (non-narration, meilleure
   confiance, dernier en cas d'égalité — porte souvent l'incise "dit
   untel" qui permet d'identifier le vrai locuteur). S'exécute après la
   réponse de l'IA, donc garanti et indépendant du moteur utilisé.

Validé sur cas réel (Franz/Gaetano, Tome II) : le fragment `« Ah !`
mal attribué à Franz par DeepSeek est corrigé automatiquement vers
Gaetano, avec `anomalie: "locuteur harmonise automatiquement"` pour
traçabilité.

**Non traité pour l'instant** : le même piège pour les répliques
introduites par un tiret de dialogue (`—`) coupées en deux par un `!`/
`?` interne — cas différent des guillemets (le tiret introduit
normalement une **nouvelle** réplique, souvent d'un personnage
différent, donc la même règle ne peut pas s'appliquer telle quelle).
Backlog, pas encore rencontré en pratique.

### 🔀 Système multi-moteur — Gemini / Mistral / DeepSeek (session du 21/08/2026)
**Déclencheur** : crédit Gemini épuisé après un essai sur *Les
Misérables* (60+ chapitres) — besoin de pouvoir basculer sur un autre
fournisseur sans refaire tout le travail d'intégration.

**Architecture** : `voice_casting._call_llm(prompt, provider)` est le
point d'entrée unique, utilisé par `analyze_chapter` et
`consolidate_book`. Deux implémentations en dessous :
- `_call_gemini` : format natif Google (`generateContent`,
  `thinkingConfig`)
- `_call_openai_compatible(prompt, url, api_key, model)` : format chat
  OpenAI standard, partagé par Mistral (`mistral-large-latest`) et
  DeepSeek (`deepseek-chat`) — même retry (5 tentatives, 15s de pause
  sur 429/503), `max_tokens: 16384`, `response_format: json_object`, et
  même verrou de sécurité (suppression du champ `"texte"` recopié)

**Choix du moteur** : fenêtre de sélection (`#provider-modal`,
`app.js`) qui s'ouvre au clic sur le bouton "🎭 Voix multiples"
(libellé raccourci le 15/09/2026) — 3
boutons (Gemini mis en avant comme recommandé/défaut depuis le
23/08/2026 — DeepSeek était le défaut avant, Mistral, Gemini). Le choix
voyage via `POST /api/books/{id}/cast?provider=...` jusqu'au bout du
pipeline (chapitre par chapitre + consolidation finale). Défaut serveur
si absent : `gemini`.

**Estimation du coût avant lancement (23/08/2026)** : au clic sur
"🎭 Voix multiples", le frontend appelle
`GET /api/books/{id}/cast/estimate?provider=...` (une requête par moteur)
et affiche le coût estimé sous chaque bouton du `#provider-modal`.
Aucun appel IA : `voice_casting.estimate_cast_cost()` découpe les
chapitres en phrases, compte les appels (Passe 1 : `ceil(phrases /
BATCH_SIZE)` par chapitre, + 1 Passe 2), approxime les tokens
(~4 caractères/token, ~45 chars JSON/phrase en entrée, ~22 tokens de
sortie par phrase) et applique les tarifs de `PROVIDER_PRICES_USD`
(configurable, à ajuster selon les grilles officielles). Le montant
affiché est majoré ×1.5 (`COST_SAFETY_MARGIN`) pour rester prudent.
Ordre de grandeur sur un tome complet de Monte-Cristo (4900 phrases,
52 appels) : ~0,30-0,50 $ selon le moteur.


**Clés API** : `data/config.json` — `gemini_api_key`, `mistral_api_key`,
`deepseek_api_key`, chacune via son propre getter dans `config.py`
(`get_gemini_api_key`, `get_mistral_api_key`, `get_deepseek_api_key`),
même erreur explicite si absente/placeholder. Fichier hors Git.

**Filet anti-phrase-sautée** (indépendant du moteur, dans
`analyze_chapter`) : après la réponse de l'IA, vérifie que chaque id de
phrase envoyée a bien reçu un locuteur ; toute phrase manquante est
comblée automatiquement avec `"narration"` (`confiance: "basse"`,
anomalie tracée) plutôt que de rester sans voix. Rencontré une seule
fois en test (1 phrase sur 462 sautée par DeepSeek sur un chapitre
dense), jamais revu depuis le passage au découpage par paquets de 150
phrases (voir plus haut) — probablement lié à la même cause que la
troncature.

**Script de test isolé** (`test_voix/test_passe1.py`) : accepte le
moteur en argument (`python test_voix/test_passe1.py deepseek`), permet
de tester le prompt sur un seul chapitre sans toucher à un vrai livre
ni consommer le crédit sur un livre entier. Contenu de
`test_voix/chapitre_test.txt` remplaçable à volonté pour varier les cas
de test.

### 🎭 Filtres du casting : âge de la voix et genre du personnage — 21/09/2026

**Demande de Laurent** : « Des boutons juste pour trier les voix par âge pour le
moment : Enfant 👦, Jeune 👨‍🦱, Adulte 🧑‍🦲, Vieux 👴 [...] On filtre selon le
critère sélectionné. Cliquer sur "jeune" n'affiche que les jeunes. Les boutons
qui sont actifs affichent la catégorie. Idéalement un filtre ; Homme / Femme et
les 4 âges. » Et sa question du même jour : « tu peux modifier dans "écouter
voix" également ? » — **oui, sans double travail** : c'est **une seule liste**
(`CRITERES_VOIX`, `main.py`) qui sert les deux fenêtres.

**Troisième barre de filtres, dans la fenêtre du casting** (`#cast-filtre-bar`,
`frontend/index.html`) — la troisième « famille » de filtres, à ne pas confondre
avec les deux autres :

| Barre | Ce qu'elle filtre | Où elle est depuis le 22/09/2026 |
|---|---|---|
| « Voix proposées : » (`#cast-gender-bar`) | les **voix des menus déroulants** | dans le **tiroir des réglages** |
| les pastilles d'état (`#cast-etat-bar`) | les **lignes** (à caster, voix partagée, voix libres) | **en haut de la fenêtre**, sur une ligne qui défile (l'étiquette « Personnages : » a disparu) |
| « Personnages : » (`#cast-filtre-bar`) | les **lignes**, par **genre du personnage** (♀️ ♂️) — l'**âge de la voix** en a été retiré le **24/09/2026** | dans le **tiroir des réglages** |

*Le détail de ce déménagement (et ses deux causes) est dans la section
« En-tête compact de la fenêtre du casting » plus bas.*

**Depuis le 24/09/2026, les filtres de VOIX ont changé de camp** — demande de
Laurent, mot pour mot : « Elle ne sert à rien ici. Elle devrait servir à
sélectionner les personnages, pas les voix. […] Donc juste Homme / Femme. On
retire Tous les âges 👦 Enfant 👨‍🦱 Jeune 🧑‍🦲 Adulte 👴 Vieux. » Ce qui lui a été
dit franchement, et qu'il a confirmé : ces cinq boutons ne **triaient** pas les
personnages, ils **filtraient** la liste sur l'**âge de la voix portée**
(« montre-moi qui parle avec une voix de vieux ») — une vérification réelle, mais
qui n'avait pas sa place sous une liste de personnages.
Il ne reste donc, dans `#cast-filtre-bar`, que le **genre du personnage**, sous
l'étiquette « **Personnages :** ». L'**âge** et le **genre des voix** se règlent
maintenant **dans la modale « Voix de *<personnage>* »** (sujet « Distribution de
voix par personnage (IA) »), sur **deux rangs de pastilles qui défilent au doigt**
— `#cast-voix-genre-actions` (Toutes / ♀️ Femmes / ♂️ Hommes) et
`#cast-voix-age-actions` (Tous / 👦 Enfant / 👨‍🦱 Jeune / 🧑‍🦲 Adulte / 👴 Vieux) —
avec un **compte** (`#cast-voix-recap`) qui dit ce que la liste montre. Le
**champ de recherche par prénom** a été **refusé** par Laurent (« je ne me
souviendrais jamais de tous ces prénoms »), ainsi que le **timbre** (« c'est
anecdotique »). Le genre de la barre « Voix proposées » du tiroir est le **même
réglage** que celui de la modale : une seule variable (`_castGenreFiltre`), deux
endroits pour la régler.

**Où chaque filtre lit ce qu'il faut** (`frontend/app.js`) :

- le **genre du personnage** vient de la **fiche du personnage** (colonne
  `genre` : `H` par défaut, `F` pour une femme). `M` est accepté comme masculin,
  parce que les **catalogues** de voix écrivent « M » là où les **fiches**
  écrivent « H » (même tolérance que `_symboleGenre`). `_lignePasseFiltres(row,
  genre)` est **pure** et ne prend **plus que deux arguments** : l'âge en est
  sorti, et le test le vérifie (`passe.length === 2`) ;
- l'**âge d'une voix** vient de ses **notes d'écoute** (`_ageDeLaVoix`, table
  `_annotationsVoix` : la fenêtre « Écouter les voix »). Il est lu **dans la liste
  des voix** (`_lignesVoixPersonnage`, fonction pure) et non plus sur les lignes
  de personnages. Une voix **jamais annotée** n'a pas d'âge, donc elle **ne passe
  aucun filtre d'âge** : c'est voulu — on cherche ce qu'on a entendu, pas ce
  qu'on ignore. **356 voix sur 360** portent une note d'âge (240 adulte, 84
  jeune, 14 vieux, 7 enfant) ;
- la **voix portée par le personnage reste toujours visible**, même quand un
  filtre la masque : elle passe alors **en tête**, sous « ⚠️ Voix actuelle »
  (règle du 14/09/2026, étendue à l'âge le 24/09/2026) ;
- le filtre de genre des **lignes** s'applique **après** l'état et la recherche,
  et il ne touche **pas** aux badges ni aux compteurs de voix : ceux-ci restent
  calculés sur **tout le livre** (sinon un badge « partagée avec … » mentirait dès
  le premier clic) ;
- un **compteur** (`#cast-filtre-resume`) dit ce que la liste montre : « 12
  personnages affichés sur 176 » ;
- **tous** ces filtres sont **remis à zéro à la fermeture** de leur fenêtre,
  comme la recherche : jamais un « jeune » oublié qui ferait croire à des
  personnages — ou à des voix — disparus. Pour la modale des voix, cela remet
  aussi la barre « Voix proposées » du tiroir sur « Toutes » (même variable).

**« mûr » disparaît des âges** (décision de Laurent : « On garde juste enfant ;
jeune ; adulte ; vieux »). Deux gestes, dans cet ordre :

1. **migration** des **73 voix** annotées « mûr » vers **« adulte »**
   (`data/annotations_voix.json`, copie datée
   `annotations_voix.json.bak_avant_4_ages_20260921_1904`). Sans elle, l'API
   aurait **refusé** d'enregistrer la moindre modification sur ces 73 fiches :
   elle rejette toute valeur hors liste. Âges après migration : **adulte 230,
   jeune 84, vieux 14, enfant 7** ;
2. **retrait de la valeur** de `CRITERES_VOIX` (`main.py`), avec le commentaire
   qui explique la migration — c'est ce qui la fait disparaître des **deux**
   fenêtres (annotation et filtre) en une seule fois.

Dans `modules/voice_casting.py`, les entrées « mur » restantes (timbres, débits)
**ne servent plus** et sont **gardées** telles quelles : elles ne gênent pas, et
elles redeviendraient utiles si la valeur revenait un jour. C'est écrit sur place.

**Vérifications** : `test_voix/test_filtre_age_casting.js` — **44 contrôles**
(l'âge lu sur la voix, le filtre par âge des **voix**, le genre des voix et sa
combinaison avec l'âge, la voix portée toujours visible, la signature réduite de
`_lignePasseFiltres`, les boutons dans la **modale**, l'absence de l'ancien groupe
dans la fenêtre du casting, le recalcul sans fermeture et la remise à zéro) ;
`test_voix/test_entete_casting.js` ; et **toute la batterie** au vert
(`python test_voix/lancer_tous_les_tests.py`).

### 🎭 En-tête compact de la fenêtre du casting — 22/09/2026

**Demande de Laurent** (21/09/2026 au soir) : « Sur mobile, le menu déroulant pour
choisir les personnages et leurs voix est minuscule. Il faudrait gagner de la
place sur le haut de la modale, par exemple les icones. » Et sur les partages de
voix : « je ne peux pas accéder aux noms qui sont cliquables, parce que souvent
la modale sort de l'écran vers le bas. »

**Les deux causes, mesurées dans le code** :

1. l'en-tête portait **21 contrôles** empilés en sept blocs (2 champs, un
   `datalist`, 15 boutons de filtre, 3 boutons de re-cast), tous en
   `flex-shrink: 0` : ils **refusaient de rétrécir**. La **liste des personnages
   était le seul élément qui pouvait céder** (`flex: 1` avec `min-height: 0`) :
   elle tombait donc à presque rien — et le menu déroulant des voix avec elle ;
2. la hauteur de la fenêtre était en **`80vh`**. `vh` se calcule sur la fenêtre
   du navigateur **sans sa barre d'adresse** : dès que cette barre est visible,
   le bas de la fenêtre passe **sous l'écran**, et rien ne défilait pour
   rattraper ça. C'est exactement là qu'était le détail « partagée avec … », avec
   ses noms cliquables.

**La nouvelle forme** (`frontend/index.html`, `frontend/styles.css`) :

| Élément | Rôle |
|---|---|
| `#cast-modal-header` / `#cast-head-actions` | le titre, puis **trois** commandes : `#cast-search-btn` (recherche), `#cast-filtres-btn` (« Filtres »), `#cast-close-btn` (fermeture) |
| `#cast-search-bar` | le champ de recherche, **caché** au départ (`class="hidden"`) |
| `#cast-etat-bar` / `#cast-etat-actions` | les **quatre pastilles d'état**, sur **une seule ligne qui défile** (`flex-wrap: nowrap` + `overflow-x: auto`) |
| `#cast-info-bar` | les **compteurs**, toujours visibles : `#cast-etat-resume`, `#cast-filtre-resume`, `#cast-libres-info` |
| `#cast-tools` | le **tiroir des réglages** : voix proposées, âge/genre, saga, re-cast. Replié au départ |
| `#cast-list` | la liste des personnages, avec `min-height: 90px` : elle ne peut plus disparaître |

**Pourquoi les compteurs sont sortis du tiroir** : ils expliquent une liste
courte (« 12 personnages affichés sur 176 ») et la disparition de certaines voix
(leur moteur est éteint). Repliés avec les filtres, un filtre resté actif aurait
fait ressembler le livre à une liste amputée, **sans rien pour l'expliquer** — et
sur mobile, aucune infobulle n'est lisible.

**Le tiroir est-il ouvert ?** `_castOutilsDoiventEtreOuverts(choix, largeur)`
(`frontend/app.js`) : tant que Laurent n'y a pas touché (`null`), on suit l'écran
— **replié à 640 px ou moins, ouvert au-delà**, la même limite que les media
queries de `styles.css`. Dès qu'il touche au bouton, **son choix est gardé** dans
`_castOutilsOuverts` et respecté : sans cela le tiroir se refermerait à chaque
clic sur un filtre ou sur une voix, puisque la fenêtre est reconstruite à chaque
fois (`_openCastModal` appelle `_appliquerEnteteCasting`). Le champ de recherche,
lui, se **replie** à la fermeture (`_castRechercheOuverte`) mais reste **ouvert
tant qu'une recherche est en cours** : on ne masque pas ce qui filtre la liste.

**Le bouton « Filtres » s'allume** (`class="actif"`) quand un **filtre de liste**
est actif — âge de la voix ou genre du personnage, `_castFiltreListeActif` — :
tiroir replié, c'est le seul repère qui dit qu'un réglage est en cause.

**La fenêtre ne peut plus sortir de l'écran** : `.cast-box` porte
`max-height: min(80vh, calc(100dvh - 44px))` — les `80vh` sont conservés sur un
ordinateur (où les deux mesures sont égales) et c'est la **hauteur réellement
visible** qui l'emporte sur téléphone ; la ligne `max-height: 80vh;` placée
**avant** sert de repli aux navigateurs qui ne connaissent pas `dvh` (sans elle,
la déclaration invalide laisserait la fenêtre grandir sans limite). Sur mobile
(`max-width: 640px`), les marges se resserrent (`#cast-modal { padding: 10px }`,
`padding: 14px` dans la boîte) et la boîte est bornée à `calc(100dvh - 24px)`.

**Le détail d'un partage** (`_detailPartageVoix`) : les **noms cliquables sont
créés AVANT l'explication** (elle fait 4 à 6 lignes sur un livre réel — une voix
portée par trente personnages — et poussait les noms hors de l'écran), et
**déplier fait défiler** la fenêtre jusqu'au détail (`scrollIntoView`, avec une
garde `typeof` pour le test node, qui n'a pas de défilement).

**Le tiroir ne peut plus être ÉCRASÉ** (22/09/2026 ; bug signalé par Laurent :
« quelque chose empêche l'ouverture de ⚙️ Filtres, sur PC et mobile »). Le
panneau s'ouvrait bien — `aria-expanded` passait à `true`, la classe `hidden`
partait — mais il ne mesurait plus que **5 px de haut sur ordinateur** et **12 px
sur téléphone**, pour un contenu de **427 px** : il était le **seul** élément
autorisé à se réduire (`min-height: 0`) face à une longue liste de personnages
(123 lignes sur « 22/11/63 »). Le bouton semblait donc mort — et sur ordinateur,
le premier appui le **refermait**, puisqu'il part ouvert. Correctif : `#cast-tools`
porte **`min-height: 240px`** et **`max-height: 55vh`**, et ses barres ne se
compriment plus (`#cast-tools > * { flex-shrink: 0 }`) — c'est le tiroir qui
défile. Mesure après correction : **240 px** sur les deux écrans, les filtres
d'âge et de genre **visibles d'emblée**, la liste gardant 202 px (ordinateur) et
338 px (téléphone).
*Garde-fou* : `test_voix/test_filtres_rendu.py` (**12 contrôles**) charge le vrai
bloc du casting et la vraie feuille de styles, avec **120 personnages** — il
échoue (14 px au lieu de 240) dès que la borne disparaît, éprouvé le même jour.
*Leçon écrite* : un **état** juste ne prouve pas qu'on **voit** quelque chose ;
il faut une mesure de RENDU.

**Vérifications** : `test_voix/test_entete_casting.js` — **45 contrôles** (les
trois commandes de l'en-tête, le tiroir et son contenu, la liste après le tiroir,
les compteurs hors du tiroir, les **quatre âges et pas cinq**, les fonctions
pures sur écran étroit ou large, la hauteur en `dvh`, la hauteur minimale de la
liste, les pastilles qui défilent, les noms avant l'explication) ;
`test_voix/test_tiroir_voix_libres.js` **adapté** (la phrase n'est plus le
premier élément du détail) ; **38 tests** au vert au total,
`test_ids_ecran.py` et `test_lire_moi.py` compris.

### 🎧 Fenêtre « Écouter les voix » (le listener) — session du 14/09/2026

Idée de Laurent. Avant, écouter une voix obligeait à passer par la fenêtre du
casting (assigner une voix, lancer un aperçu) : des astuces à répéter, et
impossible de **comparer deux voix à la suite** — or il soupçonnait deux voix
Edge d'être identiques. Un bouton **🎧 Écouter les voix** (sous les réglages
du lecteur) ouvre désormais une fenêtre qui répond à ça.

**Contenu** : **toutes les voix écoutables tout de suite**, groupées par
moteur avec leur nombre (Edge, Kokoro, Piper, Kyutai, XTTS), une **recherche
par prénom**, un **filtre par moteur**, et pour chaque voix :

- un **bouton ▶** qui lit un **texte de trois phrases**, **tiré au hasard à
  chaque écoute** (21/10/2026, demande de Laurent : « 3 séries d'une dizaine de
  phrases […] on les permute aléatoirement […] ça donnera l'impression d'un
  texte à chaque fois différent »). Trois **lots de dix phrases**
  (`LOTS_PHRASES_ECOUTE`, `frontend/app.js`), **une phrase prise dans chaque
  lot** puis **mélangée** aux deux autres :
  1. **la voix nue** — phrases courtes et simples (timbre, clarté, souffle,
     bruits d'attaque) ;
  2. **les pièges** — nombres, noms propres, homographes (« les fils »),
     liaisons ; la **phrase de référence du projet** l'ouvre (*« Le 24 février
     1815, la vigie de Notre-Dame de la Garde signala le trois-mâts le
     Pharaon, venant de Smyrne, Trieste et Naples. »*), pour ne pas perdre
     l'historique des écoutes ;
     *Piège connu (21/10/2026)* : le moteur Qwen **prononce le m muet de
     « thym »** — « de thym et de romarin » s'entend « de thym **mais** de
     romarin » sur presque toutes les voix. C'est le **modèle**, pas la voix
     (notre texte part mot pour mot ; détail et mesures : BACKLOG, question de
     Laurent du 21/10/2026). Un tel défaut n'est **pas** une raison de noter
     une voix, et comme le moteur tire au sort (température 0,9), un défaut
     entendu **une seule fois** mérite une seconde écoute ;
  3. **la prosodie** — phrases longues, virgules, question, accumulation
     (rythme, blancs, monotonie, respiration en fin).
  **1000 combinaisons × 6 ordres = 6000 textes possibles**, et le tirage
  **refuse de redonner le même texte deux fois de suite**. Le texte part en
  **un seul appel** à `/api/tts` : le moteur lit les trois phrases d'affilée,
  comme un petit paragraphe.
  *Ce qu'on y gagne* : l'oreille ne s'habitue plus à une phrase unique — et
  une phrase ne révèle pas tout (un moteur peut buter sur un nom propre et
  passer une phrase simple sans broncher). *Ce qu'on y perd* : deux voix ne
  disent plus **la même chose** ; pour une comparaison à l'identique (A/B
  avant/après réparation d'une voix), il reste les **bancs d'écoute**, qui
  imposent la même phrase.
  *Deux règles pour écrire une phrase dans ces lots* : **pas de didascalie**
  (« , dit-il, ») — le nettoyage du serveur les retire du texte parlé
  (`modules/incises.py`) et la phrase arriverait mutilée ; **pas de point
  d'exclamation** — il fait monter la voix et fausse la comparaison.
  *Garde-fou* : `test_voix/test_phrases_ecoute.js` (**20 contrôles**) ;
- **trois champs de note** : genre (**H**/F), étoiles (0 à 3), remarque libre.
  Une voix déjà annotée est **légèrement mise en valeur** dans la liste.

**Ce qui n'a pas été réinventé** — le listener s'appuie entièrement sur
l'existant :

- `POST /api/tts` (le chemin de la narration) pour produire le son : c'est le
  même mécanisme que l'aperçu de voix du casting
  (`_previewCharacterVoice`), auquel on a simplement donné une vraie phrase ;
- `GET /api/voices`, qui ne renvoie **que les voix dont le moteur est allumé
  et prêt** : aucun bouton ne peut donc échouer, et la liste se met à jour
  toute seule quand un moteur s'allume ou s'éteint ;
- le **cache audio** : une voix déjà écoutée se rejoue **instantanément**
  **quand le même tirage revient**. Depuis le 21/10/2026 c'est rare (1000
  combinaisons, et le tirage refuse deux fois de suite le même texte) : c'est
  le prix de la variété, et c'est voulu — la première écoute d'un tirage
  travaille vraiment.

**Les notes** vont dans `data/annotations_voix.json`, **hors Git** (ce sont
les observations personnelles de Laurent), via `GET`/`POST
/api/annotations_voix`. Règles : une note **entièrement vide est supprimée**
(le catalogue reprend la main), et la convention d'affichage est **H/F**
(celle de l'écoute et du casting) même si le catalogue des voix écrit **M**.

*Pourquoi ce fichier de notes est séparé du catalogue* : Laurent doit pouvoir
annoter **sans risque**. Le catalogue reste la référence du programme, ses
notes sont sa couche personnelle — le report dans le catalogue (étoiles,
genre) reste une **étape volontaire et manuelle** (voir BACKLOG, étape 3).

**Fichiers touchés** : `frontend/index.html` (bouton + fenêtre),
`frontend/app.js` (`_ouvrirEcouteurVoix`, `_rafraichirEcouteurVoix`,
`_construireLigneVoix`, `_ecouterVoix`, `_chargerAnnotationsVoix`,
`_sauverAnnotationVoix`), `frontend/styles.css`, `main.py` (deux routes).

**Vérifications** : `test_voix/test_annotations_voix.py` (12 contrôles — il
**sauvegarde et restaure** les notes de Laurent, pour ne jamais effacer un
travail d'écoute) et `test_voix/test_ids_ecran.py` (21 contrôles : chaque
élément cherché par le code existe bien dans la page — l'erreur la plus facile
à commettre en ajoutant une fenêtre, et la plus pénible à diagnostiquer,
puisqu'un identifiant manquant tue **tout** le script sans message clair).

### Critères FIXES d'annotation (16/09/2026)
Demande de Laurent : au lieu d'écrire une note en texte libre (« grave »,
« cristalline », « nazillarde »…), **on sélectionne dans des listes fermées**.
Motif : une note libre est illisible par la machine ; des annotations calibrées
pourront alimenter plus tard l'**attribution assistée des voix** (voir BACKLOG,
« Attribution des voix assistée »).

Six critères, définis dans `main.py` (**`CRITERES_VOIX`**, seule source de
vérité) : `age` (enfant / jeune / adulte / mûr / vieux), `timbre` (grave /
médium / aigu / rocailleux / cristallin / voilé), `debit` (lent / posé /
normal / vif), `accent` (neutre / paysan / canadien / anglais / allemand /
espagnol / italien / autre), `registre` (noble / neutre / populaire / savant),
`role` (narrateur / enfant / vieux / étranger / secondaire). Le **genre H/F**,
les **étoiles** et la **remarque libre** restent à part : les étoiles restent le
critère de qualité, la remarque garde les nuances que les listes ne couvrent
pas.

`GET /api/annotations_voix/criteres` sert ces listes à la page, qui construit
ses menus avec : le lecteur ne peut donc pas proposer une valeur que le serveur
refuserait. Le `POST` **refuse (400)** toute valeur hors liste — les
annotations restent exploitables par la machine. Une annotation **entièrement
vide** reste supprimée, et une annotation **d'avant** ces critères (14/09) se
relit sans erreur (critères absents = non renseignés). Le fichier
`data/annotations_voix.json` a été **sauvegardé avant** la mise en place
(`.bak_avant_criteres_20260916`).

**Fichiers touchés** : `main.py` (`CRITERES_VOIX`, route `/criteres`, modèle,
validation), `frontend/app.js` (`_chargerCriteresVoix`, `_construireLigneVoix`,
`_sauverAnnotationVoix`, `_majStyleCritere`), `frontend/styles.css`
(`.voice-criteres`).

**Les rubriques sont ÉCRITES devant leurs menus (20/09/2026).** Constat de
Laurent, 19/09/2026 : « une fois une valeur choisie, la ligne affiche "adulte"
ou "aigu" **sans dire de quelle rubrique il s'agit** ». C'est exactement ce que
faisait le code : le nom de la rubrique était porté par l'**option vide** du
menu (`[['', critere.libelle]]`), donc il **disparaissait dès le premier choix**.
Correctif : une **étiquette écrite** devant chaque menu — « Âge [– ] », « Timbre
[grave] » — qui ne dépend jamais du choix en cours, et l'option vide devient un
**tiret** (`–`), comme les menus « genre » et « étoiles ». L'étiquette et son
menu vivent dans le **même petit groupe** (`.voice-critere-champ`), pour qu'un
passage à la ligne sur téléphone ne les sépare jamais.

Deux détails qui comptent :

- les étiquettes sont **courtes** (`_libelleCourtCritere`, fonction **pure** :
  « Âge », « Timbre », « Débit », « Accent », « Registre », « Rôle ») parce que
  six menus doivent tenir sur la ligne d'un téléphone ; le libellé **complet**
  du serveur reste dans l'**infobulle** du menu. Une rubrique **inconnue**
  (ajoutée plus tard côté serveur) retombe sur son libellé complet : jamais
  d'étiquette vide ;
- les libellés de `CRITERES_VOIX` ont reçu leurs **accents** au passage
  (« Âge perçu », « Débit », « Rôle réservé » — c'étaient des chaînes sans
  accent, visibles en infobulle). **Seuls les libellés changent** : les clés
  techniques (`age`, `timbre`, `debit`, `accent`, `registre`, `role`) et les
  valeurs restent identiques, donc **aucune annotation n'est perdue**.

*Fichiers* : `frontend/app.js` (`_libelleCourtCritere`,
`_LIBELLES_COURTS_CRITERES`, `_construireLigneVoix`), `frontend/styles.css`
(`.voice-critere-champ`, `.voice-critere-label`), `main.py` (libellés).
*Vérifications* : `test_voix/test_criteres_voix.js` (les étiquettes exactes dans
l'ordre du serveur, l'étiquette et son menu **dans le même groupe**, le tiret de
l'état vide, et une **rubrique inconnue** qui affiche son libellé complet) et
`test_voix/test_ids_ecran.py` (l'étiquette produite, le groupe, le style).
**Reste ouvert** : l'écran « par thème » lui-même (BACKLOG).

**Vérifications** : `test_voix/test_annotations_voix.py` (**29 contrôles** :
listes annoncées, enregistrement, refus des valeurs inconnues, annotation
remise à zéro, annotation ancienne, redémarrage) et
`test_voix/test_criteres_voix.js` (**27 contrôles**, sans navigateur) : ce
dernier **lit les critères dans `main.py`** et vérifie que la page construit
exactement ces menus et envoie exactement ces clés — une valeur ajoutée d'un
côté sans l'autre fait échouer le test. Depuis le 19/10/2026, il vérifie aussi
que le **drapeau** est écrit devant « hindou » (🇮🇳) et « asiatique » (🌏) dans
le menu Accent.

### Attribution des voix par critères (16/09/2026)
Suite directe des annotations d'écoute : le **re-cast gratuit** (bouton
« Re-caster », `POST /api/books/{id}/cast/reassign`) ne se contente plus des
paliers d'étoiles — il **classe les voix selon les annotations de Laurent**.

Classement d'une voix pour un personnage (`_classement_voix`) : **âge** (une
voix « vieux » pour un personnage âgé, une voix « jeune » pour un jeune), puis
**timbre** attendu (grave pour les hommes âgés, cristallin/aigu pour les jeunes
femmes…), puis **étoiles**, puis **débit** ; l'identifiant départage les ex
æquo, ce qui rend le résultat **déterministe et testable**.

Règles appliquées :
- les voix notées **0 étoile** sont écartées ;
- une voix dont le **rôle** est annoté est **réservée** (narrateur, étranger,
  secondaire → hors pool automatique, comme les voix de rôle NIMM) ; « vieux »
  et « enfant » restent utilisables quand l'âge du personnage correspond ;
- **verrous** (case « garder ») et **voix figées de saga** restent
  prioritaires : ils sont passés en `voix_figees`, comme au casting, et
  comptent comme voix déjà prises ;
- les **petits rôles** (< 8 répliques) gardent une voix vide (lus par le
  narrateur) : seuls les grands rôles consomment une voix dédiée ;
- si le pool du genre est épuisé, on reprend la mieux classée et on **décale la
  hauteur** (même mécanisme que l'ancien tri).

**Ignorés volontairement** : le **registre** (137 voix « neutre » pour 1
« noble ») et l'**accent paysan** (0 voix) — trop peu renseignés pour classer.
À revoir quand ces critères seront mieux annotés, ou déduits par l'IA (voir
BACKLOG, « Étape 2 — bouton Re-caster avec l'IA »).

**Correction trouvée en chemin** : l'ancien re-cast forçait l'âge **« adulte »
en dur** pour tous les personnages ; il relit désormais la table `cast_fiche`,
sans quoi un classement par âge n'aurait rien pu faire.

**Repli** : `?par_criteres=false` sur la route redonne **exactement** l'ancien
tri par paliers — pratique pour comparer les deux sur un même livre.

**Aperçu avant application** : `test_voix/_apercu_recaste_criteres.py <book_id>`
montre, personnage par personnage, l'ancienne et la nouvelle voix (avec leurs
critères) **sans rien écrire**. Sur « Le Chevalier Errant » : **30 voix
changeraient sur 59**, et les incohérences disparaissent (Eustace Osgris, âgé,
passe sur *Victor — vieux/grave/lent* ; l'Œuf, jeune, quitte une voix grave
d'ancien).

**Fichiers touchés** : `modules/voice_casting.py` (`lire_annotations_voix`,
`_index_voix`, `_voix_reservee`, `_classement_voix`, `AGES_PAR_PERSONNAGE`,
`TIMBRES_ATTENDUS`, `DEBITS_ATTENDUS`, `assign_voices(..., par_criteres=True)`)
et `main.py` (`reassign_voices`).

**Vérifications** : `test_voix/test_attribution_criteres.py` (**27 contrôles**,
sans écriture en base : classement, rôles réservés, profils types, verrous,
déterminisme, repli, relecture de `cast_fiche`, cohérence de saga).

**Complément du 16/09/2026 — la cohérence de SAGA au re-cast.** Trouvé en
préparant le re-cast de la saga Monte-Cristo : `_fetch_saga_voix_figees()` (qui
reprend les voix des **autres tomes**, le plus ancien ajouté faisant référence)
n'était appelée que par le **casting complet** (`start_casting`). Le **re-cast
gratuit** ne reprenait que les **verrous du livre courant** : re-caster le tome 4
aurait donc donné à Monte-Cristo, Danglars ou Villefort une voix **différente**
de celle de leur tome 2 — alors que la cohérence entre tomes est protégée depuis
le 22/08/2026. `reassign_voices` reprend désormais ces voix, exactement comme le
casting complet ; les **verrous locaux restent prioritaires** (fusion en
`setdefault` : un verrou du livre re-casté n'est jamais écrasé). À savoir :
la fiche de saga est lue **avant** la fermeture de la connexion, avec la même
requête que le casting.

**Ce que le re-cast ne sait PAS faire (constat du même jour)** : deviner qu'un
personnage est **étranger**. L'attribution ne connaît que le **genre**, l'**âge**
et les **annotations d'écoute** ; `cast_fiche` n'a aucun champ de nationalité ou
d'accent. C'est pourquoi les voix dont le **rôle = étranger** sont annotées :
elles sortent du pool automatique et restent à assigner **à la main**. Pistes
étudiées (voir BACKLOG) : reléguer les voix accentuées en fin de classement, ou
laisser l'IA déduire l'accent du texte (étape 2 « Re-caster avec l'IA »).

---

## 🎙️ Les voix : les pools et les notes d'écoute

### Voix du narrateur : par livre, sans héritage entre livres (20/09/2026)

**Aujourd'hui — l'état actuel en clair** (vérifié contre le code le 22/09/2026) :
- la voix du narrateur appartient au **livre** : colonne `books.narrator_voice`,
  écrite par `PUT /api/books/{book_id}/narrator` ;
- côté page : `_restaurerVoixNarrateur()`, la constante
  `NARRATEUR_VOIX_DEFAUT = 'fr-CH-ArianeNeural'`, et la ligne d'état
  `#narrateur-etat` sous les menus — elle **dit** quand la voix enregistrée n'est
  pas disponible, sans rien écraser ;
- le **re-cast ignore** `narrator_voice` ; le menu de vitesse du bas est celui du
  **narrateur** (un personnage sans réglage lit à `PERSONNAGE_RATE_DEFAUT`) ;
- *vérifications* : `test_voix/test_narrateur_par_livre.js` (**24 contrôles**,
  avec le vrai code de `app.js` et un faux DOM) et `test_voix/test_ids_ecran.py`.

*Ce qui suit raconte la session du 20/09/2026 : les deux défauts trouvés, et
comment ils ont été corrigés.*

La voix du narrateur appartenait déjà au **livre** (`books.narrator_voice`,
17/09/2026) — mais **deux trous dans la chaîne** la faisaient « passer » d'un livre
à l'autre. Constat de Laurent : « la voix narrateur passe d'un livre à l'autre […]
En gros, chaque livre devrait avoir son narrateur, pas un même narrateur qui passe
de livre en livre. » Mesure du 20/09/2026 sur la base (**lecture seule**) :
**10 livres sur 14 n'avaient AUCUNE valeur** dans `narrator_voice`.

- **Défaut 1 — le livre sans valeur gardait la voix du précédent.** À l'ouverture
  d'un livre sans valeur, `_restaurerVoixNarrateur()` sortait immédiatement
  (`if (!sel || !voix …) return;`) : le menu `#voice-select` gardait la voix du
  livre d'avant, et **rien n'était écrit** pour le livre ouvert. *Corrigé* : le
  livre reçoit la voix **par défaut** (`NARRATEUR_VOIX_DEFAUT =
  'fr-CH-ArianeNeural'`) **et cette valeur est enregistrée** (`PUT
  /api/books/{id}/narrator`) → chacun a SA voix, et elle le suit d'un appareil à
  l'autre. L'appel de restauration est passé **après** `_currentBookId = bookId`
  dans `openBook()` : sans cela, l'écriture visait le livre précédent.
- **Défaut 2 — la voix indisponible était remplacée en silence.** Si la voix
  enregistrée n'est pas proposée (moteur éteint), le code se contentait d'un
  `console.warn` **invisible** et la lecture repartait avec la voix de l'autre
  livre. *Corrigé* : on lit au **défaut**, on **le dit** dans une ligne dédiée
  sous les menus (`#narrateur-etat`), et on **n'écrase rien** — ni en mémoire ni en
  base — pour que **SA** voix revienne dès que le moteur est rallumé.
- **Ce qui n'a pas changé** : le re-cast ignore toujours `narrator_voice` ; un
  changement de voix ne s'applique qu'au prochain chargement de chapitre ; le menu
  reste la source de vérité pour la lecture (les badges du casting suivent le
  menu, et la valeur enregistrée sert de secours quand le menu est vide).
- **Vérification** : nouveau test **`test_voix/test_narrateur_par_livre.js`**
  (**24 contrôles**, `node test_voix/test_narrateur_par_livre.js`) — il exécute le
  **vrai** code extrait de `app.js`, avec un faux DOM et un faux `fetch` (jamais
  une copie du code : renommé, le test échoue bruyamment). Les **10 autres tests
  JS** de l'atelier passent aussi, ainsi que `test_voix/test_ids_ecran.py` et
  `test_voix/test_lire_moi.py`.
- **Cache-busting** : `?v=` monté à **20260920-1** dans `frontend/index.html`
  (`app.js` *et* `styles.css` modifiés — règle de session).
- **Sauvegardes** avant modification, en
  `.bak_avant_narrateur_par_livre_20260920` : `data/nimm_epub.db`,
  `frontend/app.js`, `frontend/index.html`, `ARCHITECTURE.md`.

### 🎭 Le narrateur d'un chapitre est le personnage qui raconte — 15/10/2026

**Aujourd'hui — l'état actuel en clair** : dans une saga écrite à la **troisième personne
focalisée** (*Le Trône de Fer*), chaque chapitre est raconté du point de vue d'un personnage :
le narrateur du chapitre **est** ce personnage. Quand le réglage est **allumé**, la narration
d'un chapitre est lue par la **voix du personnage reconnu**, avec ses réglages ; un chapitre
sans personnage identifié (prologue, page de garde, surnom non relié) garde la **voix du
narrateur du livre**. Le réglage appartient au **livre**, et il est **éteint par défaut** :
aucun livre déjà casté ne change.

- **la règle de reconnaissance est écrite UNE SEULE FOIS** : `modules/pov.py` (fichier neuf)
  — `normaliser`, `est_generique`, `premiere_ligne`, `candidat_du_titre`,
  `candidat_du_texte`, `personnages_du_livre`, `rapprocher`, `carte_du_livre`,
  `compte_par_nom`, `carte_pour_api`, `sans_voix_pour_api`. Elle sert le serveur **et**
  l'outil de contrôle de l'atelier, et rien d'autre : deux copies auraient dérivé ;
- **deux points d'entrée** (`main.py`) : `GET /api/books/{id}/pov` — la carte, calculée à la
  demande et **sans cache** (donc jamais périmée par un re-cast), qui ne renvoie **que**
  `{chapitre: {nom, source}}` ; et `PUT /api/books/{id}/narrateur_par_chapitre` — le réglage
  du livre ;
- **une colonne** : `books.narrateur_par_chapitre` (`0` = un seul narrateur pour tout le
  livre, valeur des livres déjà castés ; `1` = le personnage du chapitre raconte) ;
- **la table des SURNOMS** : `pov_surnoms` (`portee` = `saga:…` ou `livre:…`, `surnom`,
  `canonical_name`, `source`, `preuve`) — elle dit à quel personnage **du casting** un
  surnom de chapitre correspond (`LE NOYÉ`, `SCHLINGUE`, `Le lord perdu`). Elle vit à la
  portée de la **saga** quand le livre en a une, ce qui évite d'écrire quinze fois les
  mêmes lignes. Sa définition est dans `modules/pov.py` (`creer_table_surnoms`), appelée
  par `init_db()` **et** par l'outil — une seule définition, donc aucune dérive. Elle est
  **vide au départ** ; un surnom qui ne pointe pas sur le casting est **ignoré** (le champ
  `sans_voix` de la carte le dit au lecteur). Elle se remplit par
  `test_voix/_proposer_surnoms_pov.py` (double-clic `PROPOSER_LES_SURNOMS.bat`) : le
  **texte d'abord** (au-delà de **3 mentions** du nom dans le chapitre, la proposition est
  **prouvée**), les **pistes** ensuite, et le LLM seulement en dernier recours ;
- **la lecture** : **un seul point de passage** est modifié, `_voixDuNarrateur()`
  (`frontend/app.js`) — il sert la narration, les incises confiées au narrateur, le repli des
  petits rôles, l'aperçu ▶ et le panneau « Voir la voix ». La voix, la hauteur et la vitesse
  sont relues **dans le casting, à chaque phrase** (`_fichePersonnage`), **jamais dans la
  carte** : c'est ce qui fait qu'un changement de voix s'entend tout de suite, dans la
  narration comme dans le dialogue ;
- **qui on change quand on change une voix** : `_cibleDeLaPhrase()` — le personnage attribué
  à la phrase, ou **celui qui raconte le chapitre**. Le panneau « Voir la voix », l'aperçu ▶,
  la porte vers le casting et la lecture suivent tous cette même règle ;
- **le bouton** : `#narrateur-chapitre-btn` (« 📖 Narrateur : unique » / « 🎭 Narrateur : par
  chapitre ») dans la barre du lecteur ; la carte n'est demandée **que si le réglage est
  allumé** (`_chargerPovDuLivre`) ;
- **la limite, dite à l'écran** : un nom reconnu **sans voix au casting** (personnage qui ne
  parle jamais dans le livre) laisse son chapitre au narrateur du livre — la page l'écrit
  sous les menus (`#narrateur-chapitre-etat`), à partir du champ `sans_voix` de la carte ;
- **la reconnaissance d'un TITRE DESCRIPTIF** (15/10/2026) : certains chapitres ne portent
  pas un nom mais une **expression** — « Le lord perdu », « Le domestique du marchand », « Le
  prince de Winterfell », « Un fantôme à Winterfell », « Le tourne-casaque ». `surnom_du_debut`
  (`modules/pov.py`) les reconnaît : un **déterminant** au début, puis des mots qui s'arrêtent
  sur la **majuscule qui ouvre la vraie phrase** — sauf après une **liaison** (« de
  Winterfell »), sinon la capture s'arrêterait à « Le prince de ». Sans cela, ces chapitres ne
  pouvaient **jamais** être reliés : la table des surnoms a besoin d'un **candidat**. Mesure :
  **5** chapitres dans les tomes 13 à 15, tous de **vrais POV**. La borne des titres est passée
  de **4 à 5 mots** le même jour, et de 30 à 34 caractères : cela n'ajoute que **deux** titres
  sur 404 chapitres (« LA FILLE DE LA SEICHE », « LA PRINCESSE EN LA TOUR »), deux vrais POV ;
- **la vérification, écrite** : `test_voix/POV_VERIFIES_Le_Trone_de_Fer.md` — **29** surnoms ou
  titres descriptifs, dont **27 prouvés** par la mesure du texte et **11 confirmés en plus par
  Wikipédia FR** (page *A Feast for Crows*, « Personnages principaux »), avec deux cas à
  confirmer (`SCHLINGUE`, que le texte ne nomme jamais « Theon », et `LA LAIDERONNE`, dont la
  mesure est faible) ;
- **l'outil de contrôle** : `test_voix/_voir_pov_chapitres.py` (double-clic
  `VOIR_LES_POV_DES_CHAPITRES.bat`) — **lecture seule**, rapport dans
  `test_voix/sortie_pov_chapitres.txt` ;
- **les tests** : `test_voix/test_voix_narrateur_chapitre.js` (28 contrôles) et
  `test_voix/test_pov_carte.py` (**36** contrôles, dont ceux des surnoms et des portées) ;
  deux contrôles de `test_voix/test_voix_phrase.js` ont été mis à jour (35 contrôles) ;
- **une seule voix, jamais de « teinte »** : la narration et le dialogue du personnage qui
  raconte sont lus par **la même voix**. La distinction dialogue / narration se fait par
  l'**attribution des phrases**, jamais par le timbre.

**Pourquoi pas un narrateur « teinté ».** Le topo d'origine (Gemini) proposait de **mélanger
deux vecteurs de voix** — 80 % de narrateur, 20 % du personnage — pour donner au narrateur une
« teinte » sonore de chaque chapitre. Écarté, pour deux raisons : le moteur en service
(`qwentts.cpp`, Qwen3-TTS) **clone une voix à partir d'un extrait audio**, il n'a donc pas de
vecteur de timbre à additionner ; et surtout la décision de Laurent, le 15/10/2026 :
« *J'ai un peu écouté un livre où le narrateur a aussi du dialogue […] J'ai essayé, le rendu
n'est pas aussi bon que lorsque le narrateur raconte ou parle. On fait bien la distinction
entre du dialogue et de la narration.* » → **une seule voix, la même**.

**Où le personnage se trouve** (mesure du 15/10/2026, les 15 tomes français, **404 chapitres**) :
tomes 01 à 09, le **prénom est le titre** du chapitre (`BRAN`, `CATELYN`, `EDDARD`…) ; tomes
10 à 12, mélange de prénoms et de **surnoms** (`LE NOYÉ`, `LA FILLE DE LA SEICHE`) ; tomes 13
à 15, le titre est « Chapitre N » mais le **prénom ouvre le texte** ; le tome 00 (Le Chevalier
Errant) n'en porte **aucun** (POV unique : Dunk, à régler à la main). Chaque tome commence par
**3 à 5 « chapitres » de bruit** (page de garde, liste des personnages, prélu, remerciements)
que la reconnaissance écarte.

**Deux pièges corrigés le jour même** : les paragraphes du **tome 13 sont séparés par des
retours chariots** — lire « la première ligne » donnait le chapitre entier, donc **26 chapitres
muets** ; et la **page de l'auteur** (« George R.R. Martin ») passait pour un personnage (les
initiales et le dialogue en tête de chapitre sont désormais écartés).

**Les surnoms de chapitre, et le cas du POV unique.** Deux familles de titres échappent à la
reconnaissance : les **surnoms** (`LE NOYÉ`, `SCHLINGUE`, `Le lord perdu`) et les titres
**muets** (`Chapitre 2`). Pour les premiers, l'outil mesure, **dans le chapitre**, combien de
fois chaque personnage du casting est nommé : « Quentyn » **48 fois** dans « Le domestique du
marchand », « Griff » **54** dans « Le lord perdu » — mais « Theon » **une seule fois** dans
les chapitres « Schlingue », parce que le livre cache volontairement qui est Reek. D'où une
**table** (`pov_surnoms`) pour ce que le texte ne prouve pas, et un **seuil de 3 mentions**
pour ce qu'il prouve. Pour un titre **muet**, la table ne peut rien : elle a besoin d'un
**candidat** à rattacher, et « Chapitre 2 » n'en fournit aucun. Le cas type est **Le
Chevalier Errant** (tome 00, POV unique) : ses cinq chapitres s'appellent « Chapitre N », et
pourtant **Dunk** y est nommé **211, 170, 209 et 175 fois**. Ce livre se règle donc par le
**menu du narrateur** (la voix de Dunk), pas par la table — le réglage « par chapitre » n'a
rien à y ajouter.

**La leçon de l'audit du 15/10/2026 (Claude.AI).** Le défaut signalé était **réel** : la
narration lisait une **copie** de la carte prise à l'ouverture du livre, alors que les répliques
lisaient le casting **en direct** — changer la voix d'un personnage s'entendait donc dans ses
répliques et **pas** dans la narration de ses chapitres, jusqu'à la réouverture du livre. Deux
voix pour la même personne, en travers de la règle « une seule voix ». La règle à retenir :
**une carte (ou un cache, une copie) qui transporte un réglage le fige** ; on y met un **fait**
(« qui raconte ce chapitre »), jamais une **valeur qui peut changer** (« quelle voix »).

**Ce qui n'est pas encore fait** : la table des **surnoms** (`SCHLINGUE`, `Le lord perdu`…),
qui ne se devinent ni par le titre ni par la première ligne — elle se reliera au casting par la
mécanique des alias (`character_aliases`, sujet « 🧩 Regroupement des alias » plus haut).

### 🎭 Quand le titre ne dit pas qui raconte — la table `pov_narrateurs` (14/12/2026)

**Aujourd'hui — l'état actuel en clair** : le réglage « 📖 Narrateur : par chapitre »
savait déjà confier la narration d'un chapitre à un personnage, mais **seulement quand
le titre (ou la première ligne) porte son nom** — le cas du *Trône de Fer*. Sur
*Terrienne*, les chapitres s'appellent « **Chapitre N** » : la règle ne trouvait rien,
et pire, elle prenait le **premier mot** du chapitre 22 (« Ferlendur », un personnage du
casting) pour son narrateur. Le livre alterne pourtant **deux instances narratives** :
**Anne Collodi** à la 1ʳᵉ personne (8 chapitres) et un **narrateur externe** à la 3ᵉ
personne (16 chapitres).

- **une table de désignation** : `pov_narrateurs` (`book_id`, `chapter_index`,
  `narrateur`, `source`, `preuve`, `ajoute_le`) — chapitre par chapitre, le nom d'un
  personnage **du casting**, ou **`externe`** = le narrateur du **livre** (celui du menu
  du bas). Sa définition vit dans `modules/pov.py` (`creer_table_narrateurs`), appelée
  par `init_db()` **et** par le script d'application : une seule définition. Elle est
  **vide au départ** : aucun livre ne change de comportement du seul fait de sa
  création ;
- **la règle, en un seul endroit** : `resoudre_chapitre(titre, texte, personnes,
  designation)` (`modules/pov.py`) — une **désignation explicite l'emporte toujours**,
  et `externe` **arrête** les deux règles automatiques (le piège « Ferlendur ») ; sinon
  la règle d'avant (titre, puis première ligne). `carte_du_livre(chemin, personnes,
  narrateurs)` n'est plus qu'une boucle sur les chapitres ; `carte_pour_api` n'a **pas
  changé** : un chapitre désigné `externe` n'entre pas dans la carte, donc il garde la
  voix du menu — **aucune ligne du lecteur (`app.js`) n'a été touchée** ;
- **la route** `GET /api/books/{id}/pov` lit la table (`narrateurs_du_livre`) et la
  passe à `carte_du_livre` ; elle tolère une base sans la table (dict vide → la règle
  d'avant) ;
- **les deux outils** (atelier `test_voix/`) : `_PAYANT_narrateur_par_chapitre.py`
  (double-clic `_PAYANT_NARRATEUR_PAR_CHAPITRE.bat`) pose **une question par chapitre**
  à Gemini — « raconté par un personnage, ou par un narrateur externe ? » — et écrit ses
  réponses dans `narrateur_par_chapitre_<Titre>_<date>.json`, **sans toucher la base** ;
  `_appliquer_narrateur_par_chapitre.py` écrit la table (simulation par défaut, copie
  datée de la base avant, `--impose <chapitre>=<valeur>` pour une décision humaine) ;
**Le même jour, la fiche est produite AUTOMATIQUEMENT par le casting** (demande de
Laurent : « donner au LLM le moyen de raisonner sur la structure de la narration ») :

- **la passe** `analyser_narration(chapitres, attributions, noms, titre_livre, provider,
  regle)` (`modules/voice_casting.py`) est lancée **après la Passe 2** (l'attribution est
  en base, les noms sont définitifs). Elle est appelée par `_process_remaining_chapters`
  (`main.py`) dans un **try/except** : une passe de plus ne fait **jamais** échouer un
  casting payé. Le résultat est écrit par `pov.enregistrer_narrateur` (`source = 'ia'`) ;
  **un chapitre déjà désigné n'est jamais réécrit** (la décision humaine du 14/12 sur le
  chapitre 25 survit à un re-cast) ;
- **le filtre gratuit** : `mesure_premiere_personne` + `alterne_narration`
  (`modules/pov.py`) — la passe n'est demandée que si le livre a au moins **deux
  chapitres** de chaque famille (≥ 20 % de 1re personne / < 20 % ; les chapitres de moins
  de 30 phrases de narration sont ignorés). Mesure du 14/12/2026 **en simulation** (appel
  IA remplacé par un faux) : *Terrienne* → **alterne**, **23 appels** (les 23 chapitres
  examinés), prompt moyen **2 200 caractères** ; *Le Trône de Fer* (38 chapitres) →
  **0 appel** — un roman à un seul narrateur ne paie **rien**. Un filtre sur le texte
  **brut** (sans attribution) a été essayé et **écarté** : il déclenchait à tort sur
  Monte-Cristo, 22/11/63 et les *Dialogues désaccordés*, où le « je » des dialogues compte ;
- **le prompt du casting lit la fiche** : `_build_prompt(fiche, sentences, narration=None)`
  ajoute **une ligne** — « NARRATION DE CE CHAPITRE : le narrateur est le personnage « X »
  (le récit est raconté de son point de vue) » ou « le narrateur n'est pas un personnage
  (narrateur externe) » — plus une **consigne 11** qui interdit de changer le format (la
  narration reste « narration »). **Sans désignation, le prompt est exactement celui
  d'avant**. Un livre neuf n'a pas encore sa fiche au moment de la Passe 1 : la ligne sert
  donc au **re-cast** (et à *Terrienne*, qui a ses 24 désignations) ;
- **l'estimation du coût** (`estimate_cast_cost`) compte prudemment **un appel de plus par
  chapitre** (`narration_calls`, `NARRATION_PROMPT_CHARS = 2 200`, `NARRATION_OUT_TOKENS =
  80`) : on annonce au plus, jamais au moins ;
- **une seule copie de la règle** : `phrases_de_narration`, `mesure_premiere_personne`,
  `extraits_de_narration`, `alterne_narration`, `enregistrer_narrateur` vivent dans
  `modules/pov.py` ; la consigne et le prompt dans `modules/voice_casting.py`. L'outil de
  l'atelier `_PAYANT_narrateur_par_chapitre.py` **les importe** (sa copie a été retirée le
  14/12/2026) et `_appliquer_narrateur_par_chapitre.py` écrit par `enregistrer_narrateur` ;
- **ce qui n'est PAS mesuré** : l'effet de la ligne sur la **qualité** de l'attribution n'a
  pas été éprouvé (il faudrait un re-cast de *Terrienne*, ≈ 26 centimes) — c'est une
  **hypothèse**, pas un acquis.

- **mesure du 14/12/2026, sur *Terrienne*** : **34 chapitres, 1 appel chacun, 1,62
  centime** ; **8 chapitres « Anne Collodi »**, **16 « externe »** (dont l'épilogue),
  **10 « incertain »** (titres de parties, remerciements, bio, table des matières,
  mentions légales) **non écrits** ; **23 accords sur 24** avec une **mesure gratuite**
  en regard (part des phrases de narration portant « je / j' / moi / mon / ma / mes » :
  **34,6 – 38,5 %** dans les chapitres d'Anne, **0 – 4,5 %** dans les autres) ;
- **le seul désaccord, expliqué** : le **chapitre 25** (« Le Saut de l'ange ») est
  **mixte** — narration à la 3ᵉ personne, puis le **journal d'Anne** (« Je suis amoureuse
  de Bran… »). L'IA y a vu la 1ʳᵉ personne ; la mesure non, parce que ces phrases sont
  **déjà attribuées à Anne Collodi** dans `speaker_attribution` (11 phrases, 213 à 223,
  sous la règle « dialogue + recollé ») → **le chapitre est désigné `externe` à la main**
  (`source = humain`), et **rien n'était à corriger** dans l'attribution ;
- **le piège du 14/12/2026, à retenir** : les numéros de phrases de
  `speaker_attribution` se comptent avec la **règle de découpage DU LIVRE**
  (`decoupe_dialogue` + `decoupe_recolle`). *Terrienne* est en « dialogue + recollé » :
  **224 phrases** au chapitre 25, contre **217** avec la règle d'origine — de quoi lire
  les locuteurs **7 phrases à côté** (et croire à tort que deux phrases du journal
  d'Anne étaient données à Bran) ;
- **les tests** : `test_voix/test_pov_carte.py` passe de **36 à 60 contrôles** (la
  désignation « externe » arrête la règle ; un nom du casting est retrouvé ; un nom
  absent ne trouve rien ; une base sans la table ne plante pas ; un chapitre `externe`
  n'entre pas dans la carte de la page ; la mesure, les extraits et le filtre
  d'alternance ; l'écriture d'une désignation ; et le **prompt du casting** : inchangé
  sans fiche, il **dit** qui raconte avec) ;
- **l'outil de contrôle de l'atelier** `_voir_pov_chapitres.py` lit désormais la table
  (`narrateurs_du_livre`) : sur *Terrienne*, il affiche `ANNE COLLODI (8)` et
  « designes 24 » ;
- **ce qui reste** : **l'écoute** (choisir la voix du Narrateur externe dans le menu —
  aujourd'hui, c'est **la voix d'Anne** —, puis allumer « Narrateur : par chapitre »),
  et **les autres livres** : la passe n'a été lancée que sur *Terrienne* (demande de
  Laurent, 14/12/2026).

### 🎧 Le mode de lecture : voix multiples ou lecteur unique — 16/12/2026

**Aujourd'hui — l'état actuel en clair** : un livre **déjà casté** peut se lire de
**deux** façons, sans rien refaire ni repayer. **Voix multiples** (`1`) : chaque
personnage est lu par SA voix, comme avant. **Lecteur unique** (`0`) : **une seule
voix** pour tout le livre — la narration ET les répliques —, celle du **narrateur**
(le menu du bas). Demande de Laurent : « ça me permettra de tester les qualités des
voix sur du long terme ».

- **le drapeau du livre** : `books.multi_voice_enabled` devient le **MODE DE
  LECTURE** (`1` = voix multiples, `0` = lecteur unique) ; il est déjà mis à `1`
  par le casting. `cast_status` reste le marqueur « **casté ou non** » — ne pas
  confondre les deux. Un livre **jamais casté** a le drapeau à `0` : là il n'y a
  rien d'autre à lire que le narrateur, et la lecture est exactement celle d'avant ;
- **la route** (`main.py`) : `PUT /api/books/{id}/multi_voice`, même forme que
  `narrateur_par_chapitre` (`{ "actif": true|false }`). Elle n'écrit **QUE** ce
  drapeau, et **refuse** (400) de passer en voix multiples un livre qui n'est pas
  casté (`cast_status != 'done'`) ;
- **ce que ça ne touche PAS** : ni `speaker_attribution`, ni `voices`, ni
  `cast_fiche`, ni `pov_narrateurs`. On rebascule en voix multiples sans rien
  refaire ; les audios déjà synthétisés restent dans le cache (chacun porte sa
  voix) — seul change ce qui est **demandé** au moteur ;
- **la règle, une seule** (`frontend/app.js`) : `_estLecteurUnique()` lit le
  drapeau. Elle est lue par la **lecture** (`_voiceForSentence` → la voix du
  narrateur pour toute phrase) et par « **qui lit cette phrase** »
  (`_cibleDeLaPhrase`, `_voixDePhrase`, `_openVoicePanel`) : ce que Laurent change
  dans le panneau d'une phrase reste ce qu'il entend ;
- **« narrateur par chapitre » est NEUTRALISÉ à la lecture** en lecteur unique
  (`_voixDuNarrateur`, `_povDuChapitre`) : « lecteur unique » veut dire **une voix
  pour tout**, y compris la narration. Le réglage en base **n'est pas modifié** —
  on le retrouve tel quel en revenant aux voix multiples. Son bouton est alors
  affiché « 📖 Narrateur : unique » et **grisé** (`_majBoutonNarrateurChapitre`) ;
- **le bouton du mode** (barre du lecteur, `#multivoice-bascule`) : `🎭 Voix
  multiples` — la **flèche** (`#multivoice-btn`) — `📖 Lecteur unique`. La flèche
  pointe vers le côté **actif** (`→` en lecteur unique, `←` en voix multiples) et le
  **clic bascule** (`_basculerModeLecture`, le `PUT`), jamais la fenêtre du casting.
  « Voix multiples » est **grisé** tant que le livre n'est pas casté (on voit d'un
  coup d'œil s'il l'est) ; la flèche lance alors le casting, comme avant. En cours
  de casting (`🎭 3/34`) et en erreur, les deux libellés s'effacent
  (`#multivoice-bascule.seul`) et le bouton reprend son texte d'avant. Un
  changement relance la lecture en cours (`_stopTTS` / `_startTTS`), comme le
  bouton « Incises » ;
- **le chemin vers le casting** : un livre casté n'ouvre plus la fenêtre du casting
  par le bouton 🎭 — un **bouton dédié** `🎭 Casting…` (`#cast-open-btn`, visible
  seulement pour un livre casté) l'ouvre (`_openCastModal(true)`), et la porte
  « Ouvrir dans le casting » du panneau d'une phrase existe toujours ;
- **les tests** : `test_voix/test_lecteur_unique.js` (**46 contrôles** — la règle,
  la playlist entière au narrateur, le POV neutralisé, le bouton et son câblage) et
  `test_voix/test_lecteur_unique.py` (la route sur une base **jetable** : le
  drapeau bascule, le livre reste casté, le casting est identique avant/après, le
  livre non casté est refusé en voix multiples). Deux décors de tests existants
  connaissaient le livre sans ce drapeau (`test_voix_narrateur_chapitre.js`,
  `test_vitesse_personnage.js`) : ils déclarent maintenant `multi_voice_enabled: 1`
  et extraient `_estLecteurUnique` ;
- **sauvegardes** avant modification : `main.py`, `frontend/app.js`,
  `frontend/index.html`, `frontend/styles.css`, `BACKLOG.md`, en
  `.bak_avant_lecteur_unique_20261216` ; version de cache `?v=` montée à
  **20261216-1** dans `frontend/index.html`.

### 🔊 Banque de voix (session du 08/09/2026 — pool élargi aux Kokoro)
Le pool d'attribution automatique était limité aux voix Edge TTS françaises
(et à quelques voix Piper). Depuis la session du 08/09/2026, les pools
dédiés (`DEDICATED_VOICES_F/M` dans `voice_casting.py`) incluent **toutes
les voix Kokoro**, triées par note décroissante : comme les personnages
sont traités du plus présent au moins présent, les voix les mieux notées
partent aux rôles principaux et les timbres exotiques restent en réserve
pour les très nombreux rôles. La vraie solution à long terme pour des
timbres encore plus variés reste le clonage vocal (Coqui XTTS-v2 ou
équivalents), noté plus bas dans le backlog — et le cache audio (livré le
08/09/2026) est le socle qui rendra cette piste utilisable.

### 🔼 Règle des paliers d'étoiles — session du 15/09/2026
(décision de Laurent ;
elle remplace l'ordre du 14/09/2026). Le pool automatique du casting ne se
parcourt plus par moteur mais par **paliers d'étoiles** : palier **3 étoiles**
d'abord, puis **2**, puis **1** ; et dans chaque palier, les moteurs se suivent
toujours dans le même ordre — **Edge, puis XTTS v2, puis Kokoro**. Autrement
dit : 3★ Edge → 3★ XTTS → 3★ Kokoro → 2★ Edge → 2★ XTTS → 2★ Kokoro, etc.
Une voix notée **0 étoile** est **écartée** des deux pools, sur les trois
moteurs (elle reste choisissable à la main) : c'est ainsi qu'on « retire une
voix du casting automatique ». Conséquence visible chez Laurent : Henri et
Denise restent en tête (3★ Edge), Rémy suit, et **Antoine, Jean et Fabrice
(0★ à l'écoute) sortent** du pool. *Fichier* : `modules/voice_casting.py`
(`_EDGE_POOL_F/M`, `_EDGE_STARS`, `_notes()`, `_edge_pool()`,
`_pool_par_paliers()`, `definir_voix_edge()`, `_recalculer_pools()` ; les
anciennes `_kokoro_pool()` et `_xtts_pool()` sont intégrées dans
`_pool_par_paliers()`, `_kyutai_pool()` est conservée mais plus appelée).
**Depuis le 29/09/2026, la première famille du pool est `_qwen_pool()`** — les
**jumelles Qwen** des voix Kyutai (`JUMELLES_QWEN_KYUTAI`, même extrait donc même
timbre), dans `_pool_par_paliers()` **et** dans `_index_voix()` (le re-cast par
critères) : `_kyutai_pool()` n'est plus appelée du tout, et revenir à Kyutai se
fait en la remettant à la place de `_qwen_pool()` (un mot).
*Vérification* : `test_voix/test_pool_casting.py` (ordre des paliers, 0★
écartées sur tous les moteurs, **Qwen en tête et Kyutai absent**, seuil des
petits rôles identique
côté client et côté serveur).

**Notes des voix Edge : une seule liste** (15/09/2026). Les étoiles des voix
Edge vivent dans `FRENCH_VOICES` (`main.py`) et **nulle part ailleurs** :
`main.py` les transmet une fois au démarrage par
`voice_casting.definir_voix_edge(FRENCH_VOICES)`, qui recompose aussitôt les
deux pools. Les valeurs de repli de `voice_casting._EDGE_STARS` ne servent
qu'aux appels qui ne passent pas par `main.py` (tests).

### Symboles ♀️ / ♂️ de genre devant les prénoms — session du 20/09/2026.

**Aujourd'hui — l'état actuel en clair** (vérifié contre le code le
23/09/2026) :
- **une seule fonction décide du signe** : `_symboleGenre(genre)`
  (`frontend/app.js`, **pure** — aucun DOM, aucun appel réseau) rend le symbole
  **femme** (`\u2640\uFE0F`) pour `'F'`, le symbole **homme** (`\u2642\uFE0F`)
  pour `'M'` **ou** `'H'`, et **rien** pour tout le reste : jamais un genre
  faux. Les deux conventions du projet sont donc acceptées — `M` pour les
  **catalogues de voix**, `H` pour les **fiches de personnage** (colonne `genre`
  de la table `voices`, défaut `'H'` en base) ;
- **trois emplacements**, dans l'ordre d'utilité : la **ligne de personnage**
  du casting (« ♀️ Femme · 33 répliques »), la **barre « Voix proposées »**
  (« Toutes » / « ♀️ Femmes » / « ♂️ Hommes ») et le **libellé d'une voix**,
  partout dans l'application ;
- **la ligne de personnage** garde le mot après le symbole, et n'écrit **ni
  signe ni mot** quand le genre est **vide** — c'était le piège : l'ancien code
  annonçait « Homme » pour tout ce qui n'était pas `F`. Une valeur inconnue
  **mais non vide** garde le mot, sans symbole ; en pratique la colonne ne porte
  que `H` et `F` ;
- **le libellé d'une voix, exactement** : `_identiteVoix` écrit le symbole, le
  prénom, le drapeau français, le **second drapeau** quand la voix en a un, puis
  l'âge et le timbre annoncés — « ♀️ Eva 🇫🇷🇩🇪 adulte médium » ; `_libelleVoix`
  y ajoute l'**icône du moteur SEULE** (« — 🎎 »). Le second drapeau suit cinq
  règles, dans cet ordre : un drapeau **déjà écrit** dans la région, un **accent
  nommé** dans la région, un **pays en clair**, l'**accent annoté** par Laurent
  (`asiatique` → globe Asie 🌏, `hindou` → 🇮🇳 ; `autre` = accent non identifié
  → **aucun** drapeau, ajoutés le 19/10/2026), puis le **rôle « étranger »**
  quand aucun pays n'est connu → globe 🌐. « paysan » est un registre : il ne
  donne **aucun** drapeau. Ni le
  pays en toutes lettres, ni la provenance « (NIMM Voix) », ni le **nom** du
  moteur n'apparaissent dans un libellé : l'icône les a remplacés le
  20/09/2026 ;
- **huit moteurs, huit icônes** : `FAMILLES_VOIX` (`frontend/app.js`) est la
  **seule** table qui porte l'information — Edge (☁️), Kokoro (🎎), Piper (🎶),
  Kyutai (⚡️), XTTS v2 (🧬), NeuTTS (🧪), **Pocket TTS (🎒)**, arrivé le
  21/09/2026, et **Qwen3-TTS (👥)**, arrivé le 26/09/2026 — les **jumeaux** : il
  lit **les mêmes 35 extraits** que Kyutai ; `_iconeFamille(cle)` rend l'icône seule et
  `_libelleFamilleIcone(cle)` l'icône **et** le nom — une famille inconnue ne
  laisse jamais un tiret orphelin ;
- **la barre « Voix proposées » a changé de place, pas de visage** : depuis le
  22/09/2026 elle vit dans le **tiroir des réglages** (`#cast-tools`, ouvert par
  le bouton « Filtres » de l'en-tête, replié par défaut sur téléphone) ; ses
  deux symboles sont écrits en **entités HTML** (`&#x2640;&#xFE0F;`,
  `&#x2642;&#xFE0F;`) pour ne pas dépendre de l'encodage du fichier ;
- **la règle de style de la barre du lecteur porte HUIT boutons**
  (`frontend/styles.css`) : « 🎭 Voix multiples », « 🎧 Écouter les voix »,
  « 🔖 Onglets », « 👀 Lecture Rapide », « 🧹 Vider le cache », « Incises »,
  **« 📖 Narrateur : unique / 🎭 Narrateur : par chapitre »**
  (`#narrateur-chapitre-btn`, arrivé le 15/10/2026) et **« 🎭 Casting… »**
  (`#cast-open-btn`, arrivé le 16/12/2026 avec le mode de lecture) — elle en
  portait **trois** le 20/09/2026, et **tout nouveau bouton de cette barre la
  rejoint** (c'est la leçon du jour, elle a déjà servi **trois** fois) ;
- **le bouton du cache** : `_libelleBoutonCache()` compose « 🧹 Vider le cache
  (604 Mo) » (`_formatOctets`, **virgule française**, jamais « undefined »), ses
  deux routes sont `GET /api/cache_audio` et `POST /api/cache_audio/vider`
  (`main.py`, `tts_cache.stats()` / `purger()`), et le quota du cache est de
  **2 Go** (`NIMM_TTS_CACHE_GB`, défaut 2 — il était de 20 Go avant le
  17/09/2026) ;
- *vérifications* : `test_voix/test_libelle_voix.js` (**23 contrôles** — les
  libellés exacts, `H` accepté, un genre vide **sans** symbole, les **deux
  points de code** du sélecteur emoji, et depuis le 19/10/2026 les accents
  « asiatique », « hindou » et « autre » ainsi que le rôle « étranger »), `test_voix/test_ids_ecran.py` (**83** —
  les contrôles **écrits** dans sa section ; le fichier entier en **exécute** 190
  — les symboles dans les deux fichiers, les deux boutons de la barre de genre,
  l'absence de l'ancien repli sur « Homme » ; ses **six** icônes de moteur
  datent du 20/09/2026, l'icône **🎒 Pocket** n'y est pas encore contrôlée),
  `test_voix/test_tiroir_voix_libres.js` (**61** — les en-têtes « 🎎 Kokoro ·
  1 »), `test_voix/test_bouton_moteur.js` (**40** — le nom du moteur reste écrit
  partout où il y a la place) et, pour le bouton du cache,
  `test_voix/test_cache_audio.py` (**12**) et `test_voix/test_cache_audio.js`
  (**15**).

Demande de Laurent, 19/09/2026 : « on laisse le prénom, mais on ajoutera les
symboles, ça sera plus simple à l'œil ». Trois emplacements, dans l'ordre
d'utilité :

1. **La ligne de personnage** (fenêtre du casting) : « ♀️ Femme · 33 répliques »
   — le symbole **devant**, puis le mot, qui reste pour l'instant (l'usage dira
   s'il devient inutile sur un casting de 175 personnages) ;
2. **La barre de filtre « Voix proposées »** : « ♀️ Femmes » / « ♂️ Hommes »
   (`#cast-gender-actions`) ;
3. **Le libellé d'une voix**, dans tous les menus et toutes les listes
   (`_libelleVoix`) : « ♀️ Eva 🇩🇪 Allemagne (NIMM Voix) … — Kokoro ». C'est le
   point que Laurent a explicitement demandé (« devant les prénoms ») : il est
   **redondant** dans les menus du casting (déjà groupés « Femmes » / « Hommes »)
   mais il est le SEUL repère dans la fenêtre « 🎧 Écouter les voix », rangée par
   **moteur**, et dans le tiroir des voix libres. On le garde partout pour que le
   même prénom se lise de la même façon dans toute l'application.

   *(Correction du 23/09/2026, audit de la documentation.)* Cet exemple a
   vieilli **le jour même** : le libellé du code ne porte **plus** le pays en
   toutes lettres (« Allemagne »), **plus** la provenance (« (NIMM Voix) ») et
   **plus** le nom du moteur (« Kokoro »). `_identiteVoix` s'arrête aux
   **drapeaux** et `_libelleVoix` écrit le moteur en **icône seule** :
   « ♀️ Eva 🇫🇷🇩🇪 adulte médium — 🎎 ». Le fond du point 3 (le symbole devant le
   prénom, partout) reste vrai.

Les symboles viennent d'**une seule fonction pure**, `_symboleGenre(genre)`
(`frontend/app.js`), qui accepte **les deux conventions** du projet : `F`/`M`
pour les **catalogues de voix**, `F`/`H` pour les **fiches de personnage**
(colonne `genre` de la table `voices`, défaut `H`). Deux pièges signalés
d'avance au BACKLOG, tous les deux évités :

- les symboles portent leur **sélecteur emoji** (`\u2640\uFE0F`, `\u2642\uFE0F`) :
  sans lui, ils s'affichent en petit noir et blanc selon les claviers ;
- un **genre inconnu** n'écrit **ni signe ni mot**. L'ancien code faisait
  `v.genre === 'F' ? 'Femme' : 'Homme'`, donc annonçait « Homme » pour **tout**
  ce qui n'était pas `F` — un genre **faux** dès que la fiche était vide. La
  ligne affiche alors simplement « 33 répliques ».

*Fichiers* : `frontend/app.js` (`_symboleGenre`, `_libelleVoix`, ligne de
personnage de `_openCastModal`), `frontend/index.html` (`#cast-gender-actions`).
*Vérifications* : `test_voix/test_libelle_voix.js` (libellés exacts, `H` accepté,
genre vide **sans** symbole, et **deux points de code** vérifiés pour le
sélecteur emoji) et `test_voix/test_ids_ecran.py` (les symboles dans les deux
fichiers, les deux boutons, et l'absence de l'ancien repli sur « Homme »).

**Icônes des moteurs de voix — session du 20/09/2026.** Demande de Laurent :
« trouver des icônes pour les moteurs, histoire d'avoir un visuel sur les
moteurs plutôt que les noms ». Une **seule table** porte l'information
(`FAMILLES_VOIX`, `frontend/app.js`) : `['kokoro', 'Kokoro', '🎎']`. Deux
fonctions **pures** en dérivent : `_iconeFamille(cle)` et
`_libelleFamilleIcone(cle)` (icône + nom, ou le nom seul si l'icône manque).

| Moteur | Icône | Pourquoi |
|---|---|---|
| Edge | ☁️ | le seul moteur **en ligne** |
| Kokoro | 🎎 | modèle **japonais** |
| Piper | 🎶 | le **joueur de flûte** |
| Kyutai | ⚡️ | moteur **local** rapide |
| XTTS v2 | 🧬 | moteur de **clonage** |
| NeuTTS | 🧪 | le plus **récent** |
| Pocket TTS | 🎒 | tient dans la **poche** (livré le 21/09/2026) |
| Qwen3-TTS | 👥 | les **jumeaux** : les **mêmes voix** que Kyutai, un autre moteur (livré le 26/09/2026) |

*(Correction du 23/09/2026, audit de la documentation.)* Ce tableau ne listait
que **six** moteurs : `FAMILLES_VOIX` en porte **sept** depuis l'arrivée de
**Pocket TTS** (🎒) le 21/09/2026, et son icône n'était **pas** contrôlée par
`test_ids_ecran.py`, qui vérifie les six autres une par une. Le fait est
désormais tenu par le contrôle des faits (section 14), qui lit la table et
réclame chaque icône dans cette page.

*(Complément du 26/09/2026.)* **Qwen3-TTS (👥)** porte la table à **huit** le
jour même de son arrivée : la page, ce tableau et le contrôle des faits ont été
mis à jour **ensemble** (le contrôle demande maintenant **huit** entrées), pour
ne pas laisser la page et sa documentation se contredire d'un moteur.

Où chaque forme sert :

- le **libellé d'une voix** (`_libelleVoix`) montre l'icône **SEULE** :
  « ♀️ Eva 🇫🇷🇩🇪 adulte médium — 🎎 ». C'est **là** que le nom gênait : les menus
  du casting sont étroits (45 % de la ligne du personnage), et « — Kokoro » y
  prenait la place du prénom, de l'âge et du timbre ;
- **partout où il y a la place**, le nom reste, précédé de son icône : la ligne
  d'une voix dans « 🎧 Écouter les voix » (`_construireLigneVoix`), les en-têtes
  de groupe du tiroir des voix libres (`_afficherVoixLibres`), la ligne
  d'information sur les moteurs éteints, le menu de **filtre** des moteurs
  (`#voices-famille`), la fenêtre de choix du moteur (cartes `provider-btn`) et
  le **bouton des moteurs** (`_libelleMoteur`).

Aucune marque ni logo sous licence : des repères **distincts** et **changeables
en une ligne**. Deux garde-fous : `_libelleMoteur` et la ligne d'information
gardent un **`typeof`** (leur test node les isole, sans la table des icônes — le
nom s'écrit alors sans icône, jamais un tiret orphelin), et un moteur **inconnu**
n'affiche aucune icône. **Corrigé au passage** : le menu de filtre des moteurs
**n'avait pas l'option NeuTTS**, alors que ses voix sont proposées par
`/api/voices` — on ne pouvait donc pas les isoler.

**Le saut de ligne dans un libellé de menu : impossible — et mesuré
(22/09/2026).** Laurent a demandé s'il était possible de **forcer** un saut de
ligne dans le libellé d'une voix, pour lire « prénom, drapeaux, âge et timbre »
sur la première ligne et « moteur, porteur de la voix / LIBRE » sur la seconde.
La réponse est **non** : un libellé qui porte un saut de ligne occupe
**exactement la même hauteur** qu'un autre — le navigateur **aplatit** le saut,
**même** avec `white-space: pre-line` sur les options (la règle s'applique bien à
l'option, la hauteur ne bouge pas). Mesure :
`test_voix/test_libelle_deux_lignes_rendu.py`. Il ne reste que le repli
**automatique** d'un libellé trop long, et il est **subi** : on ne choisit pas où
il tombe. Le `\n` et la règle CSS ont donc été **retirés le jour même**, avec une
trace écrite dans `app.js` (`_libelleVoix`) et `styles.css` — pour que l'essai ne
soit pas refait. Une seconde ligne **choisie** demande une **liste de
l'application** (de vrais éléments de page, comme le tiroir des voix libres), pas
un `<select>` : c'est l'un des deux chemins laissés au choix de Laurent (BACKLOG,
priorité 2).

*Fichiers* : `frontend/app.js` (`FAMILLES_VOIX`, `_iconeFamille`,
`_libelleFamilleIcone`, `_libelleVoix`, `_libelleMoteur`, `_construireLigneVoix`,
`_afficherVoixLibres`, `_majInfoVoixLibres`), `frontend/index.html`
(`#voices-famille`, cartes `provider-btn`). *Vérifications* :
`test_voix/test_libelle_voix.js` (libellés exacts avec l'icône),
`test_voix/test_tiroir_voix_libres.js` (en-têtes « 🎎 Kokoro · 1 »),
`test_voix/test_bouton_moteur.js` (le nom reste écrit) et
`test_voix/test_ids_ecran.py` (les 6 icônes, l'icône seule dans le libellé,
NeuTTS filtrable).

**« 🔖 Onglets » remis à la même échelle (20/09/2026).** Constat de Laurent : le
bouton des onglets n'était **pas** dans la règle de style commune
(`#multivoice-btn, #voices-open-btn`) — il gardait l'apparence native du
navigateur (plus grand, fond plus clair) à côté de « 🎭 Voix multiples » et
« 🎧 Écouter les voix ». Les trois partagent désormais la **même règle**
(`frontend/styles.css`). *Leçon à garder* : **tout nouveau bouton de la barre du
lecteur doit être ajouté à cette règle** — le bouton « vider le cache audio »
(voir BACKLOG) est le prochain concerné. *Vérification* :
`test_voix/test_ids_ecran.py` (la règle commune porte bien les trois boutons).

*(Correction du 23/09/2026, audit de la documentation.)* « Les trois » et « le
prochain concerné » ont vieilli vite : la règle commune porte aujourd'hui
**six** boutons (`#multivoice-btn`, `#voices-open-btn`, `#bookmarks-open-btn`,
`#rsvp-open-btn`, `#cache-open-btn`, `#incises-btn`) — « 👀 Lecture Rapide »,
« 🧹 Vider le cache » (le jour même) et « Incises » (22/09/2026) l'ont rejointe.
La leçon, elle, n'a pas bougé d'un mot : **tout nouveau bouton de cette barre
doit être ajouté à cette règle** — et c'est désormais le contrôle des faits
(section 14) qui compte les boutons.

**🧹 Bouton « Vider le cache audio » (20/09/2026).** Le cache se purge déjà tout
seul (quota de **2 Go**, et `VERSION_CACHE` dès que le texte envoyé au moteur
change), mais Laurent n'avait **aucun moyen de le forcer** — et c'est exactement
ce qui manque quand on doute d'un rendu (le 18/09/2026, il a fallu vider le
dossier à la main pour écarter cette piste). Deux routes et un bouton :

- **Serveur** : `GET /api/cache_audio` → `{octets, quota_octets, fichiers,
  version}` (`tts_cache.stats()`, **lecture seule**) et `POST /api/cache_audio/
  vider` → `{ok, fichiers_supprimes, octets_liberes}` (`tts_cache.purger()`).
  **Sans danger pour les données** : le cache ne contient que de l'audio **déjà
  synthétisé**, régénérable à l'identique (la synthèse est déterministe). Seule
  conséquence : la première écoute d'un passage déjà lu redemandera le calcul au
  moteur. Une **écriture en cours** (`.tmp`) n'est **jamais coupée** ;
- **Écran** : le bouton **« 🧹 Vider le cache (604 Mo) »** est dans la barre du
  lecteur, **à la même échelle et dans le même style** que « 🎭 Voix multiples »,
  « 🎧 Écouter les voix », « 🔖 Onglets » et « 👀 Lecture Rapide » (précision de
  Laurent : c'est la leçon du jour — tout nouveau bouton de cette barre rejoint
  la règle de style commune). Le libellé est composé par `_libelleBoutonCache()`
  (« 604 Mo », « 1,2 Go », « 12 Ko », **virgule française**), il **n'affiche
  jamais « undefined »** quand le serveur n'a pas encore répondu, et la purge
  demande **confirmation** en annonçant ce qui sera libéré.

*Fichiers* : `modules/tts_cache.py` (`stats`, `purger`), `main.py` (les deux
routes), `frontend/index.html` (`#cache-open-btn`), `frontend/app.js`
(`_formatOctets`, `_libelleBoutonCache`, `_chargerEtatCache`,
`_viderCacheAudio`), `frontend/styles.css` (la règle partagée).
*Vérifications* : **nouveau** `test_voix/test_cache_audio.py` (le compte et la
purge dans un **dossier temporaire** — il compare même le nombre de fichiers du
**vrai** cache avant/après pour prouver qu'il n'y a pas touché, et vérifie qu'un
`.tmp` survit à la purge) et **nouveau** `test_voix/test_cache_audio.js` (le
libellé : tailles lisibles, jamais « undefined ») ; `test_voix/test_ids_ecran.py`
(le bouton, les deux routes, la règle de style partagée).

### Noms des voix : jamais d'identifiant technique dans les menus
(15/09/2026, constat de Laurent après un re-cast d'un roman contemporain). La fenêtre
du casting affichait « `xtts:cml9804` » là où elle devait écrire
« **Alphonse** ». Cause exacte : `/api/voices` ne contient les voix XTTS (et
Kyutai) que si **leur moteur est prêt** — décision du 14/09/2026 — et cette
liste peut dater d'avant l'allumage du moteur ; le menu retombait alors sur
l'identifiant brut. Trois correctifs :

1. **Nouvelle route `/api/voix_catalogue`** : toutes les voix (Edge, Kokoro,
   Piper, Kyutai, XTTS), moteurs éteints compris, chacune avec `famille` et
   `dispo`. Elle ne sert **jamais à proposer** une voix — c'est le rôle de
   `/api/voices` — mais à la **nommer** ;
2. **Rafraîchissement à l'ouverture** : `_openCastModal(true)` recharge la
   liste des voix proposées **et** le catalogue (`loadVoices()` +
   `loadCatalogueVoix()`) ; un moteur allumé après le chargement de la page est
   donc vu tout de suite, et ses voix redeviennent **choisissables** ;
3. **Libellé** : le groupe d'avertissement d'un personnage affiche le prénom
   du catalogue — « ⚠️ Alphonse (M) — 🇫🇷 France (XTTS) — XTTS v2 éteint » — et
   l'identifiant brut n'apparaît plus que si la voix est **vraiment** absente
   du catalogue (voix retirée, livre casté avec un autre catalogue).

*Fichiers* : `main.py` (route), `frontend/app.js` (`_catalogueVoix`,
`loadCatalogueVoix`, `_libelleCatalogue`, `_lignesVoixPersonnage` — qui remplace
`_construireMenuVoix` depuis le 22/09/2026 —,
`_openCastModal(rafraichirVoix)`). *Vérifications* :
`test_voix/test_libelles_voix.py` (catalogue complet, « Alphonse » pour
`xtts:cml9804`, `dispo` comparé à `/api/moteurs`, et contrôle sur un vrai livre
casté — les 125 personnages d'un roman contemporain ont tous un nom au catalogue) et
`test_voix/test_filtre_genre.js` (cas 7 et 8 : prénom affiché, identifiant
absent).

**« Partager / Déplacer » — livré le 19/09/2026.** Choisir pour un personnage une
voix qu'un **autre** porte ouvre la modale `#partage-modal` : elle nomme la voix
et ses porteurs, **annonce la hauteur** qui serait appliquée, et propose
**Partager** (les autres gardent la voix, le personnage reçoit une hauteur
décalée automatiquement — `_pitchPartageLibre`, jamais une hauteur déjà prise,
par pas de 4 Hz — écrite dans son curseur) ou **Déplacer** (les autres repassent
« ⚠ à caster » avec la voix générique de leur genre ; un personnage 🔒 n'est
**jamais** déplacé). Annuler (bouton, ✕, tap à côté ou Échap) remet le menu comme
avant. **Reste ouvert** : le **clic pour attribuer** une voix libre depuis le
tiroir des voix libres.


**Ordre du pool automatique — session du 14/09/2026** (décision de Laurent, à
l'arrivée de XTTS v2 ; **remplacé depuis par la règle des paliers d'étoiles du
15/09/2026, décrite ci-dessus**). L'ordre était alors : **Henri et Denise**
(Edge, `_EDGE_PRIMARY_F/M`) → **60 voix XTTS v2** (`_xtts_pool()`, dont 25
notées à l'écoute par Laurent le 14/09/2026) → **Kokoro** (`_kokoro_pool()`,
inchangé) → **autres voix Edge** en réserve (`_EDGE_RESERVE_F/M` : Charline,
Sylvie, Rémy, Gérard, Antoine, Jean). **Kyutai était retiré du pool
automatique** (`_kyutai_pool()` conservée mais non appelée ; les voix Kyutai
restent choisissables à la main) ; l'item de BACKLOG porte le détail.
Garde-fous inchangés : la voix XTTS **écartée à l'écoute** (`stars: 0`) est
exclue du pool ; les **petits rôles** (moins de `MINOR_THRESHOLD` = 8
répliques) reçoivent une voix générique : **Siwis/Tom** (`piper:siwis:0` /
`piper:tom:0`) du 15/09 au 21/09/2026, puis **Jessica/Pierre** (`piper:upmc:0` /
`piper:upmc:1`) du 21/09 au 01/10/2026, et **Hortense/Hugo** (`qwen:cml6348` /
`qwen:fm_hugo`) depuis — voir « Les petits rôles : une voix par genre » plus bas.

### Ordre du pool automatique (session du 12/09/2026 — Kyutai en tête)
Décision de Laurent : les **35 voix Kyutai** (timbres français natifs,
étiquetées à l'écoute) passent **en premier** dans le pool automatique,
**avant** les voix Edge éprouvées et les voix Kokoro (timbres à accent
étranger). Ordre obtenu : `_kyutai_pool()` → `_EDGE_DEDICATED_F/M` →
`_kokoro_pool()`, chacun trié par note décroissante. Concrètement, sur un
nouveau casting, les rôles principaux (8 répliques ou plus) reçoivent
d'abord une voix Kyutai, toutes différentes. Deux garde-fous :

- la règle vaut pour **toutes** les voix : `stars: 0` = **exclue du pool**,
  comme les voix Piper écartées. Attention, la n° 33 (**Quentin**) **n'est plus
  dans ce cas** : elle porte `stars: 1` depuis le 20/09/2026, Laurent l'a
  confirmée le 23/09/2026 (accent canadien) — elle est donc **dans** le pool ;
- les **petits rôles** (moins de `MINOR_THRESHOLD` = 8 répliques) gardent la
  voix générique Edge — ils ne consomment donc jamais une voix Kyutai, ni la
  voix du narrateur (point soulevé par Laurent ; la distribution fine des
  petits rôles reste à voir).

À savoir : ces voix exigent le moteur Kyutai allumé pour être écoutées
(`DEMARRER_KYUTAI.bat`). Un livre casté automatiquement avec elles demande
donc le moteur — sinon le lecteur affiche le message clair prévu. Les
**accents étrangers** restent volontairement hors du pool : ils s'assignent
à la main (voix Kokoro, ou voix étrangères en essai).

### 🎨 NIMM Voix — fournisseur de voix externes (session du 11/09/2026)

NIMM Voix est un projet séparé (dossier <atelier NIMM Voix>\) qui fabrique des voix
Kokoro supplémentaires par mélange de timbres. Il produit un fichier
voix_generees/voices-nimm.bin qui contient les 54 voix officielles de Kokoro
+ 24 voix créées (78 au total), au même format que voices-v1.0.bin (NpzFile
numpy, tenseur (510, 1, 256) par voix).

Intégration prévue dans NIMM ePub : instancier Kokoro avec
voices-nimm.bin au lieu de voices-v1.0.bin (le modèle ONNX kokoro-v1.0.onnx
reste inchangé : c'est le fichier de voix qui est échangé à l'instanciation).
Les 78 voix deviennent immédiatement
appelables par leur nom (les 54 officielles inchangées + les 24 nouvelles :
ff_romane, ff_sarah, fm_antoine, etc.), sans aucune modification du code
frontend — la structure GET /api/voices les affichera automatiquement dans
les menus déroulants.

Détail technique : la banque est compatible bit-à-bit avec voices-v1.0.bin
(même format). Kokoro-onnx accepte soit un nom de voix, soit directement un
tenseur numpy. Les voix ajoutées sont donc indiscernables des voix
officielles du point de vue du moteur.

Objectif à terme : enrichir la banque en continu pour élargir le pool du
casting automatique (aujourd'hui limité à ~32 F + ~30 M, il pourrait
atteindre 50+ par genre), et partager la banque avec d'autres utilisateurs de
Kokoro (licence Apache-2.0).

Intégration minimale : côté modules/tts.py, il suffit de changer le chemin du
fichier de voix au moment d'instancier Kokoro(...). Aucune autre modification
n'est nécessaire — le reste du pipeline (routage par préfixe kokoro:, menu
déroulant du casting, GET /api/voices) fonctionne tel quel.

**🎚️ Ajouter des voix Kokoro au lecteur — la procédure réelle (20/09/2026).**
Faute d'avoir échangé le fichier de voix, une autre route a été suivie : les
timbres fabriqués dans NIMM Voix sont **fusionnés dans `voices-v1.0.bin`**, le
fichier de référence du lecteur — **54 voix officielles + 30 voix NIMM**
(12/09/2026), puis **+ 10 voix à accent allemand** (20/09/2026) → **94 voix**.
`KOKORO_VOICES` (`modules/tts.py`) reste la **liste** de ces voix (id, nom,
région, genre, étoiles) : un timbre présent dans le fichier mais absent de la
liste est chargé mais **jamais proposé** — et l'inverse (une ligne sans timbre)
donne une voix qui **échoue à la lecture**. Les deux vont donc **toujours
ensemble**.

1. **Le timbre** — `python test_voix/_importer_voix_kokoro.py --quoi <mot>
   --ecrire` ajoute les voix **manquantes** d'un fichier source (défaut : la
   banque à accent allemand de NIMM Voix) dans `voices-v1.0.bin`. **Aperçu par
   défaut** ; `--ecrire` **copie d'abord** la cible en
   `.bak_avant_<mot>_<date>` (ce fichier est la référence de **toutes** les
   voix : sans copie, une erreur d'écriture les emporterait toutes), refuse
   tout **nom déjà pris**, vérifie la forme `(510, 1, 256)` en `float32` et un
   timbre **non vide**, puis **relit le fichier écrit** : empreinte md5 **voix
   par voix** pour prouver qu'**aucune voix d'avant n'a changé**, compte exact,
   et relecture des voix ajoutées **par leur nom** — exactement ce que fait le
   moteur (`np.load` puis `voices[nom]`, `kokoro_onnx/__init__.py`) ;
2. **La liste** — une ligne par voix dans `KOKORO_VOICES` (`modules/tts.py`),
   **sur une seule ligne** : les outils de taggage lisent le catalogue **ligne
   par ligne** (`_appliquer_annotations_voix.py`, `_rapprocher_neutts_xtts.py`).
   Convention de nom : `<pays><genre>_<prénom>` — ici **`fa_`** = français à
   accent **allemand** (`df_`/`dm_` = allemand, comme `ff_`/`fm_` = français) —
   et région **« 🇩🇪 Allemagne (NIMM Voix) »**, pour les retrouver d'un coup
   d'œil dans les menus.

*Décision du 20/09/2026 : les voix importées entrent à **0 étoile**.* Dans la
« règle des paliers » (`voice_casting.py`), une voix notée 0 est **écartée du
casting automatique mais reste choisissable à la main** : les 10 voix
allemandes ne peuvent donc pas se glisser toutes seules dans un livre français.
Ce sont les **notes d'écoute de Laurent** (fenêtre « 🎧 Écouter les voix »),
reportées par `_appliquer_annotations_voix.py`, qui les font entrer dans le
pool — comme toutes les autres voix.

*Vérifications du 20/09/2026* : `_importer_voix_kokoro.py` (aperçu puis
écriture : « aucune voix existante n'a changé » sur les **84** voix d'avant,
**94** au total) ; **nouveau** `test_voix/_tester_voix_kokoro_importees.py` —
fait **parler le moteur par le vrai chemin du lecteur** (`modules/tts.py`) et
mesure ce qui sort : **10/10 voix**, 2,28 à 2,71 s d'audio, crête **-4,0 à
-5,7 dBFS** (jamais du silence) ; `test_voix/test_pool_casting.py` (le pool
automatique est **inchangé** : 0 étoile) et `test_voix/test_voix_ecoutables.py`
(**110 voix proposées** par `/api/voices`) ; `_appliquer_annotations_voix.py`
en **aperçu** (les lignes allemandes sont bien lues par le taggage).
*Pour écouter* : `START.bat`, fenêtre « 🎧 Écouter les voix », filtre
**Kokoro** — les 10 voix portent le drapeau 🇩🇪.

### 🎚️ Nouvel ordre du pool automatique de casting — session du 14/09/2026

Décisions de Laurent à l'arrivée de XTTS v2 dans le pool automatique
(`modules/voice_casting.py`, `assign_voices`) :

- **Henri et Denise** (Edge) en tête du pool (`_EDGE_PRIMARY_F/M`) ;
- puis les **60 voix XTTS v2** (`_xtts_pool`), triées par étoiles
  décroissantes — mêmes étoiles provisoires que Kyutai ;
- puis **Kokoro** (`_kokoro_pool`, inchangé) ;
- puis les **autres voix Edge** en réserve tout à la fin
  (`_EDGE_RESERVE_F/M` : Charline, Sylvie, Rémy, Gérard, Antoine, Jean) —
  déplacées de la 2ᵉ position à la dernière ;
- **Kyutai retiré du pool automatique** pour l'instant (reste choisissable
  à la main, rien n'est supprimé du catalogue).

**Personnages secondaires** (moins de `MINOR_THRESHOLD` = 8 répliques) :
`GENERIC_VOICE_F/M` passe d'Éloise/Fabrice (Edge) à **Siwis/Tom** (Piper) —
Piper reste hors du pool automatique principal, mais sert désormais cette
voix générique partagée. *(Changement **remplacé le 21/09/2026** : **Jessica /
Pierre**, voir « Les petits rôles : une voix par genre ».)*

Aucun livre déjà casté n'est affecté : `assign_voices` ne s'applique qu'aux
nouveaux castings (les voix déjà enregistrées ne sont jamais réécrites).

---

## 🗣️ Les moteurs de voix

### 🗣️ Intégration Kokoro TTS — accents forcés par personnage (livré, session du 21/08/2026)
**Idée validée avec Laurent, implémentée le soir même :** Kokoro (déjà
en place et apprécié dans l'autre projet NIMM de Laurent) comme moteur
TTS alternatif pour certains personnages, en forçant volontairement le
frontend texte→phonétique français sur une voix au timbre étranger —
donne un accent naturel sans recourir au clonage vocal. Usage concret
validé : Maître Pastrini et Luigi Vampa (Comte de Monte-Cristo) avec un
accent italien (`im_nicola`).

**Mécanique exacte** — tout tient dans un seul paramètre forcé en dur,
quel que soit le timbre choisi (`modules/tts.py`,
`synthesize_kokoro`) :
```python
samples, sr = kokoro.create(texte, voice=voice_id, speed=1.0, lang="fr-fr")
```
`voice=` choisit le timbre/locuteur, `lang="fr-fr"` force la
prononciation française quel que soit ce timbre — c'est ce qui produit
l'accent tout en gardant une prononciation française compréhensible
(testé et confirmé, pas de charabia).

**Catalogue implémenté : 54 voix**, regroupées par pays d'origine du
timbre avec drapeau emoji dans `region` (🇺🇸 Etats-Unis ×20, 🇬🇧
Royaume-Uni ×8, 🇨🇳 Chine ×8, 🇯🇵 Japon ×5, 🇮🇳 Inde ×4, 🇪🇸 Espagne ×3,
🇵🇹 Portugal/Brésil ×3, 🇮🇹 Italie ×2, 🇫🇷 France ×1). Chaque id est
préfixé `kokoro:` (ex: `kokoro:im_nicola`) pour permettre le routage.
Liste des 54 identifiants vérifiée empiriquement via
`Kokoro(...).get_voices()` sur la machine de Laurent avant intégration
— aucun id inventé.

**Routage par préfixe, transparent pour le frontend** :
- `GET /api/voices` renvoyait `FRENCH_VOICES + KOKORO_VOICES` — **Kokoro en a
  été RETIRÉ le 29/09/2026** (demande de Laurent : « il faudrait débrancher
  Kokoro, sinon je vais me retrouver avec des doublons »). POURQUOI : les **94**
  voix Kokoro portent **exactement le même identifiant** que 94 des 157 voix
  Qwen (`kokoro:af_nicole` / `qwen:af_nicole` : même extrait, donc même timbre et
  même prénom) — les menus proposaient donc les mêmes prénoms **deux fois**. Ce
  qui n'est PAS touché : le **catalogue complet** (`/api/voix_catalogue`), qui
  sert à **nommer** un personnage déjà casté en `kokoro:`, et le moteur Kokoro
  (chargement à la demande) — aucun livre déjà casté ne perd sa voix. Les notes
  d'écoute des 94 Kokoro ont été **recopiées** sur leurs jumelles Qwen le même
  jour (`test_voix/_heriter_annotations_kokoro_vers_qwen.py`), sinon Laurent
  aurait vu les voix Qwen **sans ses étoiles ni ses critères**. Pour revenir en
  arrière : `+ KOKORO_VOICES` dans `main.py`.
- `POST /api/tts` : si `voice` commence par `kokoro:` → `synthesize_kokoro`
  (sortie WAV) ; sinon comportement Edge TTS inchangé (sortie MP3).

**Chargement** : modèles (`kokoro-v1.0.onnx` ~325 Mo,
`voices-v1.0.bin` ~28 Mo) copiés à la racine du projet depuis
l'installation NIMM existante de Laurent (pas de re-téléchargement).
**Depuis le 29/09/2026, Kokoro n'est plus préchargé au démarrage**
(demande de Laurent : « débrancher Kokoro et Kyutai du démarrage, on ne
garde que les moteurs dont j'ai besoin ») : la ligne
`ensure_kokoro_loaded()` est mise en commentaire dans `lifespan()`
(`main.py`), ce qui libère ~357 Mo de mémoire et quelques secondes de
processeur à chaque lancement du lecteur. Le chargement est désormais
**paresseux à la première phrase Kokoro** : `synthesize_kokoro` appelle
lui-même `_load_kokoro()` quand `_kokoro_ready` est faux — quelques
secondes, une seule fois, et jamais pendant Edge TTS ni le reste de
l'appli. Retour arrière : retirer le `#` de la ligne, ou reprendre
`main.py.bak_avant_debrancher_kokoro_20260929`. **Exclus de Git**
(`.gitignore`) : ~350 Mo à eux deux, à recopier manuellement d'une
machine à l'autre si besoin.

**Limite connue** : Kokoro n'a pas de paramètre de pitch (contrairement
à Edge TTS) — le réglage de pitch envisagé pour la fenêtre du casting
(backlog, voir plus bas) ne pourra s'appliquer qu'aux voix Edge TTS,
pas aux voix Kokoro.

### 🗣️ Prononciation française imposée — Kokoro et Piper (21/09/2026)

**Le défaut, tel que Laurent l'a entendu** : « quand Kokoro prononce un prénom,
genre Andréa, j'entends `[énAndréa fe]` — il invente des syllabes. » Cause établie
le 20/09/2026 à l'atelier NIMM Voix (mesure et verdict d'oreille dans son
`ARCHITECTURE.md`) : pour `lang=fr-fr`, Kokoro **n'a pas** de phonémiseur
français, il appelle **espeak-ng**, un moteur **multi-langues**. Quand un mot est
reconnu dans le dictionnaire **anglais**, espeak-ng **change de langue** et
**marque la frontière** : `(en)ˈandɹiə(fr)`. Le tokenizer de **kokoro-onnx**
garde ces caractères (ils sont dans son vocabulaire) → le moteur **prononce la
marque** : « én » … « fe ».

**Deux conséquences à ne pas confondre** : la marque lue à voix haute est un
défaut **en plus** du mauvais son ; même quand elle est retirée, le mot reste
**prononcé à l'anglaise** — c'est le cas de **Piper**, qui la retire
(`Marthe` → *marth*, `Nathan` → *néythane*).

**Ce qui a été livré, en deux mécanismes** :

| Mécanisme | Où | Ce qu'il corrige |
|---|---|---|
| **les phonèmes au moteur** : on phonémise nous-mêmes, on retire les marques de langue (`MARQUE_LANGUE`, motif **volontairement étroit** — `(en)`, `(fr)`, `(en-us)`… : un motif large mangerait ce qu'il y a entre deux parenthèses du texte), puis `create(..., is_phonemes=True)` | `modules/tts.py`, `_phonemes_kokoro` | les syllabes inventées, **partout** — même sur les mots que la table ne connaît pas |
| **la table de prononciation** : le mot est réécrit dans la version **PARLÉE seule**, jamais dans le texte affiché (même patron que les abréviations et les majuscules) | `modules/prononciation.py`, appelé par Kokoro **et** Piper | le **son** : `Andrea → Andréa`, `Marthe → Marte`, `Arthur → Artur`, `Nathan → Natan` (validés à l'oreille le 20/09), plus cinq propositions en attente de verdict |

**Trois garde-fous, appris des pièges déjà payés** :

1. la table ne touche que des **mots entiers** : « Andreas » et « dosages » ne
   sont pas touchés par les entrées « andrea » et « dos » ;
2. un mot **tout en majuscules** est ramené en casse de titre, jamais laissé en
   capitales : espeak-ng **épelle** les mots en capitales ;
3. la **clé du cache porte sur le texte transformé** : changer la table ne peut
   donc pas resservir un ancien audio. `VERSION_CACHE` passe quand même à **15**,
   car le changement des phonèmes, lui, n'apparaît pas dans le texte.

**Mesure** (`test_voix/sortie_ecoute_prononciation/mesure_phonemes.txt`) : les
neuf mots passent d'un son **anglais marqué** à un son **français** —
`andrea : (en)ˈandɹiə(fr)` → `ɑ̃dʁeˈa`, `dos : (en)dˈɒs(fr)` → `dˈoː`,
`maëlys : (en)mˈaɛliz(fr)` → `maelˈi`. Et dans le lot, la phrase qui contient
tous les mots **maigrit de 35 %** (368 Ko → 238 Ko) : c'est le temps des syllabes
en trop qui disparaît.

**Vérifications** : `test_voix/test_prononciation_kokoro.py` — **31 contrôles**,
dont un **garde-fou de la table** : chaque graphie doit cesser de basculer en
anglais **et** son mot d'origine doit basculer, sinon l'entrée ne sert à rien et
le test le signale (règle : on n'ajoute une entrée **qu'après l'avoir mesurée**).
Le phonémiseur seul est utilisé : le modèle de 300 Mo n'est **pas** chargé, donc
le test tourne en une seconde.

**Ce qui reste** : le **verdict d'oreille** de Laurent sur les cinq entrées
proposées (`test_voix/ECOUTER_PRONONCIATION.bat`, lot A/B avec la vraie voix
Kokoro), puis l'**étape 2** : un scanner qui parcourt un livre et propose les mots
à corriger (il existe côté NIMM Voix).

### 🎙️ Voix « écoutables » selon le moteur allumé — session du 14/09/2026

Demande de Laurent : les menus ne doivent proposer que des voix qu'on peut
écouter **tout de suite**. Avant, les 35 voix Kyutai étaient listées en
permanence : on pouvait en choisir une, moteur éteint, et ne le découvrir
qu'en plein chapitre (erreur 503 claire, mais au mauvais moment). Le problème
allait **doubler** avec l'arrivée d'XTTS v2, puisque les deux moteurs lourds
**ne tournent jamais ensemble** (une seule carte graphique).

**Ce qui décide de la disponibilité.** Les moteurs **légers** n'ont aucun
service à allumer → leurs voix sont toujours proposées (Edge en ligne, Kokoro
et Piper sur processeur). Les moteurs **lourds** doivent être **allumés ET
prêts** — Kyutai sur le port 8082, XTTS v2 sur 8083 : leur `/sante` renvoie
`pret: false` pendant le chargement du modèle (10 à 12 s pour Kyutai), et
c'est seulement une fois prêt que le moteur sait vraiment parler.

**Côté serveur (`main.py`)** :
- `MOTEURS_VOIX` : table des moteurs lourds (`kyutai`, `xtts`) avec leur nom
  lisible (affiché à l'écran), l'URL de leur `/sante`, et — depuis le
  15/09/2026 — leur **dossier, leur lanceur et les motifs de leur ligne de
  commande** (voir « Changer de moteur » plus bas) ;
- `_sante_moteur(url)` → `{actif, pret}` : `actif` = le service répond,
  `pret` = le modèle est chargé ;
- `etat_moteurs_voix(force=False)` : état des deux moteurs, **gardé 5 s en
  mémoire** — les menus ne doivent pas interroger les services à chaque
  affichage, et un moteur éteint fait attendre 1 s avant d'abandonner ;
- `GET /api/voices` : renvoie `FRENCH_VOICES + PIPER_VOICES` toujours (Kokoro en
  a été **retiré le 29/09/2026** : mêmes identifiants que 94 voix Qwen, donc
  doublons dans les menus — voir le sujet Kokoro), et `+ KYUTAI_VOICES`
  **seulement** si `_moteur_voix_pret(etat, "kyutai")` ;
- `GET /api/moteurs` (nouvelle route) : renvoie l'état des moteurs, pour le
  voyant affiché à l'écran.

**Côté écran (`frontend/app.js`, `index.html`, `styles.css`)** :
- `loadMoteurs()` charge `/api/moteurs` **avant** de construire un menu de
  voix (le moteur a pu être éteint ou démarré depuis l'affichage de la page),
  avec la même mémoire de 5 s côté navigateur ;
- **voyant** `#reparer-open-btn` sous les réglages du lecteur : « ⚠️ Pocket TTS
  éteint — appuyer pour réparer » / « ⏳ … : chargement en cours… » /
  « 🛠️ Moteurs de voix : … en marche ». Il ne parle **que des moteurs
  ATTENDUS** (`attendu`, calculé par le serveur : Pocket TTS, qui cohabite, et
  le moteur lourd retenu dans `data/moteur_voix.txt`) — sinon il crierait en
  permanence pour XTTS éteint **volontairement**. Depuis le **21/09/2026** il
  ouvre le panneau « Réparer les moteurs de voix » : il ne CHANGE plus de moteur
  (voir « 🛠️ Réparer les moteurs de voix » plus bas) ;
- dans la fenêtre du casting, `_lignesVoixPersonnage()` distingue désormais
  **trois** cas au lieu de deux : la voix est proposée normalement ; la voix
  appartient à un moteur **non prêt** → groupe « ⚠️ Pas de voix (Kyutai
  eteint) » ou « (Kyutai en chargement) » ; la voix a réellement **disparu**
  du catalogue → « ⚠️ Voix introuvable ». Dans tous les cas la voix
  enregistrée **reste sélectionnée** : jamais de substitution silencieuse ;
- `_openCastModal()` est devenue `async` (rafraîchissement de l'état avant
  l'affichage) — de ce fait, `test_voix/test_filtre_genre.js` a été adapté :
  son repère de fin de tranche recule d'un éventuel `async `, et échoue
  toujours bruyamment si la fonction est renommée ou déplacée.

**Décision de Laurent (14/09/2026, option A)** : les voix indisponibles
**disparaissent** des menus, et un personnage qui en portait une affiche
**« Pas de voix »**, à corriger **à la main** dans la fenêtre du casting —
aucun remplacement automatique.

**Ce qui n'est PAS touché, volontairement** : la voix enregistrée d'un
personnage n'est jamais modifiée ni effacée. Un chapitre **déjà écouté** se
réécoute donc même moteur éteint (le cache disque répond avant tout appel au
moteur), et un choix de voix fait à l'oreille n'est jamais écrasé en douce.

**Reste à faire** (voir BACKLOG) : le **pool automatique** suit désormais les
paliers d'étoiles (Edge, puis XTTS v2, puis Kokoro) et **XTTS v2 est installé
ici** (service séparé, port 8083, voir `MEMO_XTTS_v2_pour_Cline.md`) ; le
**bouton de bascule** entre les deux moteurs est livré (voir ci-dessous). En
revanche, rien ne **remplace en silence** la voix d'un personnage.

**Vérifications livrées** : `test_voix/test_voix_ecoutables.py` (12 contrôles
côté serveur, sans navigateur) et `test_voix/test_voix_ecoutables.js`
(13 contrôles sur les menus, avec un faux DOM et l'état des moteurs réel de
`/api/moteurs`). Contrôle de bout en bout effectué le 14/09/2026, moteur
éteint : `/api/moteurs` → les deux moteurs « eteint », `/api/voices` → 100 voix
dont **0 Kyutai**, Ariane (narrateur) toujours proposée.

### 🎛️ Changer de moteur de voix : un seul à la fois — session du 15/09/2026

**Aujourd'hui — l'état actuel en clair** (vérifié contre le code le 22/09/2026) :
- **Edge, Kokoro et Piper** vivent dans le lecteur (toujours disponibles) ;
  les **quatre moteurs « lourds »** tournent dans leur propre service HTTP
  local : Kyutai **8082**, XTTS v2 **8083**, NeuTTS **8084**, Pocket TTS **8085** ;
- **un seul moteur lourd allumé à la fois** : `POST /api/moteur/basculer` éteint
  l'autre **avant** d'allumer le nouveau, et note le choix dans
  `data/moteur_voix.txt` (lu par `START.bat` au démarrage suivant) ;
- `GET /api/moteurs` dit l'état des quatre (`actif`, `pret`, `nom`) ;
  `POST /api/moteurs/relancer` est le bouton **« Relancer les moteurs »** ;
  `_moteur_voix_pret()` répond à « ce moteur est-il utilisable ? » ;
- un **veilleur** (`_veiller_moteurs()`) passe toutes les 30 secondes — c'est lui
  qui rallume un moteur tombé, **sauf** si l'arrêt était volontaire ;
- *vérifications* : `test_voix/test_bascule_moteur.py` et
  `test_voix/test_start_moteur.py`.

> **REMPLACÉ À L'ÉCRAN le 21/09/2026.** Ce bouton n'existe plus dans la page :
> Laurent l'a retiré après avoir éteint un moteur **par erreur**, d'un simple
> clic, et vu les 18 voix Pocket TTS disparaître du casting (voir
> « 🛠️ Réparer les moteurs de voix » ci-dessous). La **règle** décrite ici et la
> **route** `POST /api/moteur/basculer` restent vraies et en service : elles sont
> simplement appelées autrement — par le panneau « Réparer », qui ne sait que
> **rallumer**, et par les lanceurs des moteurs, sur le PC.

Demande de Laurent : « un bouton sur le message qui est aujourd'hui en bas de la
fenêtre, qui ferait office de switch sur un moteur ou l'autre ». Raison
technique : les deux moteurs lourds occupent chacun environ 3,8 Go de carte
graphique (**7,6 Go sur 8** mesurés le 15/09/2026 quand les deux tournaient
ensemble). Le bouton répond aussi au constat du même jour — **le mauvais moteur
s'était lancé tout seul** au démarrage.

**Ce que fait le bouton** (il remplace le voyant, au même endroit) :
1. il affiche l'état — « Voix de personnages : XTTS v2 pret — changer »,
   « ⏳ … : chargement en cours… », « … moteur eteint — en allumer un » ;
2. au clic, trois choix : **XTTS v2**, **Kyutai**, **Aucun moteur** ;
3. pendant le chargement (10 à 20 s), il se rafraîchit **tout seul** toutes les
   3 s jusqu'à « pret », puis les voix du moteur apparaissent dans les menus.
   Si une écoute est en cours, la fenêtre prévient qu'elle sera arrêtée.

**Côté serveur — `POST /api/moteur/basculer`** (`basculer_moteur_voix()`) :
1. **éteint l'autre moteur** s'il tourne, et **attend** que son port soit fermé
   (`_attendre_extinction`, 20 s au maximum) avant d'aller plus loin ;
2. **allume** celui qui est demandé (`_relancer_moteur_voix` : même dossier,
   même lanceur et même titre de fenêtre que `START.bat`) ; un moteur **déjà
   prêt** ou **en cours de chargement** n'est **pas relancé** ;
3. **note le choix** dans `data/moteur_voix.txt` — c'est ce fichier que
   `START.bat` relit au prochain démarrage ;
4. renvoie l'**état frais** (sans la mémoire de 5 s), pour que le bouton se
   mette à jour immédiatement.

**Les refus, volontairement bruyants** (le bouton affiche le message) : un
moteur **non installé** (`_moteur_voix_installe`, même contrôle que `START.bat`)
n'est pas lancé ; et si l'**autre refuse de s'éteindre**, **rien n'est allumé**
et le choix n'est pas noté — on ne prend jamais le risque des deux moteurs
ensemble.

**Pilotage des processus** : `_pids_moteur_voix()`, `_arreter_moteur_voix()` et
`_relancer_moteur_voix()` ont remplacé les trois fonctions qui ne connaissaient
que Kyutai — celles-ci restent, sous forme d'enveloppes, pour l'analyse locale
en repli. On **cible la ligne de commande** (`servir_xtts` / `DEMARRER_XTTS`,
`servir_kyutai` / `DEMARRER_KYUTAI`) : jamais un python au hasard, et la fenêtre
du moteur est fermée avec ses enfants (`taskkill /F /T`).

**Garde-fou au démarrage (`START.bat`)** : chaque moteur est testé **avant**
d'être lancé (port **8085** pour Pocket TTS, **8082** pour Kyutai) : s'il tourne
déjà, rien n'est lancé et la fenêtre le dit. **Depuis le 21/09/2026, Pocket TTS
est testé et lancé AVANT le choix du moteur lourd** : son bloc vivait après les
`goto lecteur` de Kyutai et n'était donc **jamais atteint** — c'est la panne du
matin (voir « 🛠️ Réparer les moteurs de voix », plus bas). Le test
`test_voix/test_start_moteur.py` vérifie désormais que le port **8085 est testé
avant le 8082**, et qu'aucun `goto lecteur` ne saute ce bloc.

**Vérifications livrées** : `test_voix/test_bascule_moteur.py` (50 contrôles,
**sans rien lancer** — les deux moteurs sont simulés en mémoire et le fichier de
réglage est redirigé vers un témoin, remis en place à la fin) et
`test_voix/test_bouton_moteur.js` (31 contrôles : libellé extrait du **vrai**
`app.js`, présence du voyant et de la fenêtre dans `index.html`, branchements —
**réécrit le 21/09/2026** pour le voyant « Réparer », voir plus bas).

### 🛠️ Réparer les moteurs de voix, et un moteur qui ne se perd plus — 21/09/2026

**Ce qui a déclenché le chantier.** Laurent, après une écoute de 6 h : « j'ai
cliqué par erreur sur la ligne tout en bas, qui me permet de changer de
serveur, apparemment ça a coupé le moteur POCKET TTS. Je ne trouve plus les
voix à l'intérieur du casting. » Deux constats, tirés de l'état réel de la
machine :

1. le clic n'avait **rien cassé** (`data/moteur_voix.txt` contenait bien
   `kyutai`) ;
2. **`START.bat` n'a jamais allumé Pocket TTS** : son bloc était **après** le
   bloc Kyutai, dont **tous** les chemins se terminent par `goto lecteur`. Il
   était donc **inatteignable**. Le PC avait redémarré à **05:53**, et à
   **09:46** `START.bat` a lancé Kyutai puis sauté Pocket (les processus portent
   ces heures).

**Pourquoi c'est grave, et pas seulement désagréable** : la page ne propose que
les voix **écoutables tout de suite** (`/api/voices`). Moteur éteint, ses
18 voix **disparaissent des menus** — donc **aucune demande** ne peut plus
partir vers lui : un « rallumage à la demande » est **impossible par
construction**. C'est cette impasse que le chantier ferme.

**Les quatre pièces livrées** :

| Pièce | Ce qu'elle fait |
|---|---|
| `START.bat` | le bloc **Pocket TTS passe AVANT le choix du moteur lourd** (label `:pocket_pret`) : il démarre à chaque lancement, sans fenêtre. Le commentaire explique le piège, pour qu'il ne revienne pas |
| le **veilleur** (`main.py`, `_veiller_moteurs`) | un fil de fond, lancé avec le lecteur : toutes les 30 s il regarde Pocket TTS et le **rallume** s'il est éteint (modèle chargé en **1,7 s** mesurés, et ce moteur tourne sur le **processeur**). Garde-fous : repos de 60 s entre deux essais, 10 min après 6 échecs, message clair dans la console |
| le **voyant « 🛠️ Réparer »** | remplace le bouton de bascule. Il ne parle que des moteurs **attendus** et ouvre un panneau à deux gestes |
| l'**endormissement à 3 h** | `NIMM_POCKET_TTS_INACTIF` passe de 30 min à **180** : à 30 min, le moteur s'endormait **en pleine journée d'écoute** |

**Le panneau « Réparer » — deux gestes, aucun ne peut éteindre :**

1. **🛠️ Relancer les moteurs** → `POST /api/moteurs/relancer` : rallume Pocket
   TTS (`_assurer_pocket_vivant`, lancé **sans fenêtre**, sortie redirigée vers
   ses journaux) **et** le moteur lourd **retenu** s'il est éteint (via
   `basculer_moteur_voix`, donc toujours **un seul** moteur lourd). La lecture
   en cours **n'est pas coupée** ;
2. **🔄 Redémarrer NIMM ePub** → `POST /api/serveur/redemarrer` : lance
   `START.bat` **comme un double-clic**, après confirmation. Le serveur
   **répond d'abord**, et `START.bat` part **1,5 s plus tard**
   (`_lancer_start_bat_apres_reponse`) : sinon le garde-fou de `START.bat` tue
   le serveur avant qu'il ait envoyé sa réponse. La page affiche un **voile de
   redémarrage** (`#redemarrage-voile`), puis **se recharge toute seule** dès
   que le serveur répond (toutes les 2 s, 90 s au maximum, avec un message clair
   si ça ne revient pas).

**Pourquoi ce geste manquait vraiment** : le lanceur du PC
(`G:\NIMM_LAUNCHER`) **refuse** de relancer quand le port est occupé (« NIMM
ePub est déjà en marche : rien à lancer »). Or le cas où l'on a besoin de
relancer est justement celui où le lecteur tourne… mais mal.

**« Attendu », la notion qui fait taire le voyant à bon escient**
(`moteurs_attendus()`) : sont attendus **Pocket TTS** (il cohabite) et le
**moteur lourd retenu** (`data/moteur_voix.txt`). XTTS ou NeuTTS éteints **par
choix** ne font donc plus crier le voyant — un voyant qui crie en permanence ne
dit plus rien. `/api/moteurs` renvoie désormais `cohabite` et `attendu` pour
chaque moteur, et `_moteur_lourd_retenu()` tolère un **BOM** en tête du fichier
(piège PowerShell).

**Deux pièges d'atelier corrigés au passage** (`test_start_moteur.py`) :

- sa « copie neutre » de `START.bat` **tuait le lecteur en marche** : le
  garde-fou du 18/09/2026 (« on arrête le serveur qui écoute sur 8081 ») n'était
  pas neutralisé. Deux motifs de remplacement ne matchaient plus rien (ils
  dataient de l'époque NeuTTS) : le test **lançait aussi le lanceur de Kyutai**
  pour de vrai, sept fois. Il neutralise maintenant **tout** et **vérifie**
  (section « 2 bis ») qu'aucun lancement ne reste possible ;
- **un nom court ne suffit plus pour lancer un `.bat`** : depuis Python 3.11,
  les processus enfants reçoivent `NoDefaultCurrentDirectoryInExePath=1`, donc
  `cmd /c _test.bat` échoue là où le **chemin complet** fonctionne.

**Le geste fort, testé pour de vrai — et deux défauts trouvés là** :

1. **Le nom court ne se résout plus dans un `cmd` lancé par le lecteur.** Le
   bouton ouvrait une fenêtre qui disait « `START.bat` n'est pas reconnu », et
   le lecteur n'était **jamais** relancé (même cause que ci-dessus, héritée par
   l'enfant). Corrigé **aux deux endroits** — `_lancer_start_bat_apres_reponse`
   **et** `_relancer_moteur_voix` (défaut latent depuis le 15/09/2026) : le
   lanceur est appelé par son **chemin complet**, avec `CREATE_NEW_CONSOLE`,
   soit le double-clic exact. *Vérifié* : lecteur relancé, **PID changé**
   (12876 → 11380), Pocket TTS intact.
2. **Un `.bat` écrit en LF seul fait dérailler cmd.** Une copie de diagnostic
   écrite par Python (donc en LF, parce que `read_text()` convertit les CRLF en
   LF) a été lue « de travers » par cmd : il a **exécuté le texte de ses propres
   commentaires**, jusqu'à lancer `neutts_service\DEMARRER_NEUTTS.bat` — donc le
   moteur **NeuTTS**, que personne n'avait demandé (il a même écrit `neutts`
   dans `data/moteur_voix.txt`, remis à la main ensuite). **Règle** : un `.bat`
   s'écrit **toujours en CRLF** ; `START.bat` est sain (178 lignes CRLF,
   vérifié).

**Vérifications** : `test_voix/test_reparer_moteurs.py` (**30 contrôles**, rien
à lancer : `START.bat`, « attendu », veilleur, commande de lancement, routes,
réglages) ; `test_voix/test_bouton_moteur.js` réécrit (voyant, disparition de
l'ancien dispositif, câblage des deux gestes) ; `test_voix/test_start_moteur.py`
remis au goût du jour (il décrivait encore la règle NeuTTS du 16/09/2026).
**Contrôle en vrai** : `START.bat` relancé → port **8085** ouvert, `pocket
actif=true pret=true attendu=true`, `/api/voices` → **163 voix dont 18 Pocket
TTS** ; puis le **geste fort** joué depuis la page → nouveau lecteur, moteurs
intacts.

### 🎙️ Moteur XTTS v2 installé comme service séparé — session du 14/09/2026

Deuxième moteur lourd de NIMM ePub, après Kyutai : **XTTS v2** (clonage de
voix, 17 langues dont le français). Il est installé **à côté** du lecteur,
comme l'exige la règle du projet — Python 3.12 + PyTorch ne peuvent pas
cohabiter avec le lecteur (3.14). Le mémo de l'atelier
(`MEMO_XTTS_v2_pour_Cline.md`) décrit la préparation ; cette section décrit ce
qui a été livré ici.

**Ce qui a été ajouté** — dossier `xtts_service/`, calqué sur
`kyutai_service/` :

| Fichier | Rôle |
|---|---|
| `servir_xtts.py` | le service HTTP : `GET /sante`, `GET /voix`, `POST /tts`, `POST /recharger` — une génération à la fois, gardien de fenêtre, refus de deux moteurs |
| `INSTALLER_XTTS.bat` | installation en 5 étapes : venv Python 3.12, pip, PyTorch 2.8 CUDA 12.8, coqui-tts, voix + modèle |
| `DEMARRER_XTTS.bat` | allume le moteur seul (et note `xtts` dans `data\moteur_voix.txt`, pour que `START.bat` le rallume ensuite) |
| `_telecharger.py` | copie les 35 extraits de voix (repli : banque Hugging Face) et fait charger le modèle |
| `_verifier_installation.py` | contrôle l'environnement **sans rien lancer** |
| `tester_service.py` | écoute de contrôle (3 phrases × N voix ; `--longue` teste le découpage) |
| `LIRE_MOI.md`, `ATTRIBUTION.md`, `requirements.txt`, `pyrightconfig.json` | documentation, licences, paquets |

**Réglages** : port **8083** (`NIMM_XTTS_PORT`), écoute locale
(`NIMM_XTTS_HOST`), langue lue (`NIMM_XTTS_LANGUE`, `fr`).

**Découpage du texte, dans le service** : XTTS refuse **plus de 273
caractères en français** (il le dit lui-même et **tronque l'audio**). Le
service découpe donc tout seul, selon la logique validée à l'oreille à
l'atelier : ponctuation forte ; recollage des fragments qui commencent par une
minuscule ; recollage après les abréviations courantes ; redécoupage au-delà
de **250 caractères** en préférant les virgules (ces morceaux se recollent
**sans silence**) ; et un silence de **0,35 s uniquement entre deux vraies
phrases**.
**Nettoyage de la ponctuation de dialogue, dans le service** (session du
15/09/2026). Contrairement à Edge, Kokoro et Piper, **XTTS ne sait pas
ignorer** la ponctuation de dialogue : il essaie de la prononcer. L'écoute
comparative de Laurent (`xtts_service/_ecouter_guillemets.py`, 9 fichiers,
voix Bertrand — verdict conservé dans
`xtts_service/sortie_ecoute_guillemets/avant_remede/verdict_laurent.txt`) a
établi :

- avec les **guillemets** `« »`, le moteur **prononce** des sons parasites
  (« ogui … haa », « iogué … yo »), et la phrase de référence passe de
  **3,4 s à 4,9 s** ;
- avec un **tiret cadratin en tête de réplique**, il **répète le premier mot**
  (« vous **êteêtes** sûr de vous ») — défaut **invisible aux mesures**
  (durée inchangée : 3,3 s contre 3,4 s), seule l'oreille l'a attrapé ;
- **remplacer** les guillemets par une virgule (intonations très marquées) ou
  par une espace (la voix part dans les aigus) **déforme la lecture** : on
  **retire**, on ne remplace pas.

D'où `nettoyer_pour_xtts()` dans `servir_xtts.py`, appliqué dans
`_lire_un_morceau()` — **le seul endroit où le texte part au moteur** :
guillemets retirés, tiret cadratin **en tête** retiré, tiret d'**incise**
remplacé par une virgule (la respiration reste). Les **tirets d'union**
(« demanda-t-il »), les apostrophes et les points de suspension ne sont **pas**
touchés, et un test le verrouille (`test_voix/test_nettoyage_xtts.py`).

*Deux conséquences* : le texte envoyé change, donc **la clé du cache audio** du
lecteur aussi (les phrases déjà lues gardent l'ancien rendu jusqu'à purge de
`data/tts_cache/`) ; et le nettoyage est **propre à XTTS** — les trois autres
moteurs reçoivent la phrase telle quelle.

*Et à la sortie du moteur* (15/09/2026) : le WAV produit passe par
`rogner_queue()`, qui ramène le **silence de queue** à `SILENCE_QUEUE_S`
(0,25 s, la même marge qu'Edge) au lieu des 0,54 à 0,91 s laissés par le
moteur — voir « Rognage des silences de bord » plus haut.

*Défauts résiduels notés au BACKLOG* (à traiter séparément) : une pause de 3 s
et un souffle final sur un dialogue à ponctuation interne (segments très
courts), et un petit accroc sur « monsieur » en fin de phrase.

### Extraits de voix libres de droits pour XTTS — chantier du 15/09/2026
XTTS v2 est un moteur de **clonage** : il ne parle qu'avec la voix d'un extrait
de référence. En plus des **60 voix CML-TTS** déjà installées, Laurent fabrique
ses propres extraits à partir d'enregistrements du **domaine public**, qu'il
nettoie dans **Audacity** et dépose en **MP3** dans `Extraits de voix\` (dossier
**ignoré par Git**, comme tout l'audio).

*Chaîne de préparation*, reprise de l'atelier NIMM Voix
(`G:\NIMM Voix\outils\xtts_tts\_preparer_reference.py`) :
1. conversion en **WAV mono 24 000 Hz 16 bits** (format natif du moteur) ;
2. **rognage des silences de bord** (ffmpeg `silenceremove` à -45 dB, marge
   conservée 0,10 s) ;
3. dépôt dans `xtts_service\voix_fr\` sous `<identifiant>_enhanced.wav` (le
   suffixe `_enhanced` est la version que le service retient).

*Repères de durée* : **10 à 20 s** (idéal) ; **6 s = minimum** ; au-delà de
**30 s** le moteur tronque et n'utilise rien de plus (config du modèle :
`max_ref_len = 30`, `gpt_cond_len = 30`). Les bords doivent être **propres**
(silences courts) : la référence est rejouée à chaque phrase.

*Outils du projet* :
- `xtts_service/_preparer_extraits.py` — conversion + mesures (durée, silence de
  tête, silence de queue) + verdict ; **refuse d'écraser** une voix en place ;
  `--verser` écrit dans la banque **et recharge le moteur à chaud**
  (`POST /recharger`, sans redémarrage) ;
- `xtts_service/_ecouter_extraits_dp.py` — **lot d'écoute** comparatif : pour
  chaque voix, `..._reference.wav` (l'extrait entendu par le moteur) puis
  `..._clone.wav` (le même passage lu par le clone), avec `index_ecoute.txt` et
  `ECOUTER_LE_LOT.cmd`.

*Ce qu'il reste à faire pour qu'une voix soit utilisable dans le lecteur* : une
entrée dans **`XTTS_VOICES`** (`modules/tts.py`) — cette même liste alimente les
**menus** *et* le **pool du casting automatique** — puis un **redémarrage** du
lecteur (la liste est lue au démarrage). État du chantier, prénoms attribués et
réserve de prénoms : voir le BACKLOG (« Voix XTTS créées à partir d'extraits
libres de droits »).





**Mesures relevées le 14/09/2026** (RTX 4060, machine de Laurent) :

| Mesure | Valeur |
|---|---|
| Modèle chargé en | **9,9 s** |
| Sortie | WAV mono **24 000 Hz** |
| Vitesse | **≈ ×3 plus RAPIDE que le temps réel** (10,8 s d'audio calculés en 4,1 s). Confirmé le 15/09/2026 : **×3,3** (8,3 s de calcul pour 27,4 s d'audio, 3 phrases ; ×2,4 sous 50 caractères, ×3,4 au-delà). Autrement dit **1 h d'audio ≈ 18 min de calcul** |
| Voix disponibles | **35** (les extraits CML-TTS déjà utilisés par Kyutai) |
| Découpage vérifié | texte de 325 caractères → 2 morceaux (209 + 115), relecture **identique** |
| Disque | `.venv` et ses dépendances : **7,7 Go** (PyTorch 2.8 CUDA) |

**Les deux pièges, à ne jamais rouvrir** (chacun coûte une demi-journée) :
PyTorch **2.8** et pas plus récent — à partir de 2.9, `coqui-tts` réclame
`torchcodec`, qui réclame les DLL FFmpeg « partagées » absentes de cette
machine (« Could not load libtorchcodec ») ; et `transformers` **borné à la
branche 4.x** — `coqui-tts` 0.27.5 l'exige sans borne haute, or transformers
5.x a supprimé `isin_mps_friendly`, ce qui fait échouer l'import de `TTS`.

**Licence** : le modèle `coqui/XTTS-v2` est sous « Coqui Public Model
License » — **usage non commercial, valable aussi pour l'audio produit**.
L'usage de Laurent (écoute personnelle, essai) est couvert ; l'audio XTTS
**n'entre pas** dans une banque diffusée (détail :
`xtts_service/ATTRIBUTION.md`). Les 35 extraits de voix, eux, sont en
**CC BY 4.0** (attribution Kyutai + CML-TTS).

**Branché dans le lecteur — session du 14/09/2026 (suite)** : catalogue
`XTTS_VOICES` (35 voix, mêmes identifiants que `KYUTAI_VOICES`, région
« 🇫🇷 France (XTTS) », étoiles **provisoires** reprises de Kyutai en
attendant l'écoute), `synthesize_xtts()` et `XttsIndisponible` dans
`modules/tts.py` (copie exacte du mécanisme Kyutai, port **8083**) ; route
`/api/tts` reconnaît le préfixe `xtts:` ; `/api/voices` ajoute les 35 voix
XTTS **seulement si le moteur est allumé et prêt** (mécanisme du 14/09/2026,
inchangé). Contrôlé de bout en bout, moteur allumé : `/sante` → `pret: true`
en 10,9 s (RTX 4060), `/api/voices` → 35 voix `xtts:`, `/api/tts` → WAV
valide (200, `audio/wav`). Tests mis à jour :
`test_voix/test_voix_ecoutables.py`, `test_voix/test_pool_casting.py`.

**Élargi à 60 voix — 14/09/2026 (soir)** : Laurent a écouté un **lot de 32
voix françaises supplémentaires**, pêchées dans le **jeu public CML-TTS**
(la source même des 35 extraits de Kyutai, en CC BY 4.0) par
`xtts_service\_ecouter_voix_cml.py`. Il en a **retenu 25** (7 notées 0,
écartées) ; elles ont été versées dans `xtts_service\voix_fr\` par
`xtts_service\_verser_voix_cml.py` et ajoutées à `XTTS_VOICES`, **avec un
prénom du XIXᵉ siècle** (Achille, Célestin, Hortense…) et un **genre relevé à
l'oreille**. Résultat : **60 voix XTTS** au catalogue, et deux pools de
casting bien plus larges (**76 voix féminines, 75 masculines** — chiffres du
14/09/2026). L'accent entendu par Laurent est **rappelé dans le libellé**
(« France (XTTS) - accent paysan », « - accent anglais »…) : précieux pour les
personnages étrangers, à assigner à la main.

**Deux pièges rencontrés et corrigés ce soir-là** :
- **convention de genre** : le catalogue des voix utilise **F/M**, alors que
  le casting et l'écoute notent **H/F**. Les 17 premières lignes versées
  portaient `"gender": "H"` → **aucune** n'entrait dans le pool automatique
  masculin (`_xtts_pool("M")` filtre sur `M`). Détecté par simple comptage du
  pool (0 au lieu de 17), corrigé dans le catalogue **et dans l'outil de
  versement** (qui convertit désormais H → M) ;
- **API du jeu** : elle a répondu **429** (trop de requêtes) puis **502**
  (panne) pendant la pêche. D'où un outil qui **télécharge au fur et à mesure**
  (rien n'est perdu), marque une **pause entre les appels**, tient un fichier
  de **reprise** (`_reprise.txt`) et sait **régénérer l'index sans réseau**
  (`--index-seulement`).

**Ce qui reste à faire** (voir BACKLOG) : les **étoiles** des 35 premières
voix XTTS restent **provisoires** (recopiées de Kyutai) — elles mériteraient
une écoute comme les 25 nouvelles ; puis le **bouton de bascule** Kyutai ↔
XTTS avec rallumage automatique du **dernier moteur utilisé** (déjà fait côté
`START.bat`, reste le bouton dans l'interface).

### 🎙️ Moteur de voix NeuTTS (livré le 16/09/2026)

**Ce que c'est** : un troisième moteur de voix « lourd », à côté de Kyutai
(8082) et XTTS v2 (8083), dans son propre service HTTP —
**`neutts_service\`, port 8084** (`/sante`, `/voix`, `/tts`, `/recharger`). Il
vit dans un environnement Python 3.12 séparé, et le lecteur l'appelle **par le
réseau**, exactement comme les deux autres.

**Pourquoi il prend la place d'XTTS comme moteur par défaut** (mesures du
16/09/2026 : atelier NIMM Voix, puis vérification ici) :

- **stable** : à graine fixe, deux synthèses du même texte donnent le même
  fichier **à l'octet près** (empreintes SHA-256 identiques, vérifié sur
  processeur **et** sur la carte graphique) ;
- **pas de babil** sur les phrases courtes (« Manger ? » 1,08 s, contre 8,49 s
  pour XTTS) et **pas de dérive** sur deux minutes de lecture ;
- **plus lent** : environ **×0,8 le temps réel** sur la RTX 4060 (XTTS : ×3),
  d'où l'importance du **cache audio**, déjà en place ;
- **3,50 Go de mémoire vidéo** au pic : il ne cohabite donc **pas** avec XTTS
  ni Kyutai, et la règle « un seul moteur lourd à la fois » continue de
  s'appliquer.

**Les voix** : ce sont des **extraits** (3 à 15 s) **accompagnés du texte
exact** dit dans l'extrait — contrairement à XTTS, le texte est **obligatoire**.
Ils vivent dans `neutts_service\references\` (hors Git), par provenance :
`cml_tts` (60 voix), `voix_libres_dp` (19), `kokoro` (30) — **109 voix** au
16/09/2026. Les 30 voix Kokoro « dites par NeuTTS » gardent leur **timbre** et
perdent leur **accent** (c'est le modèle français de NeuTTS qui réimpose la
prononciation) : constat d'écoute de Laurent, « les accents Kokoro ont
disparu, tout est lu en français très compréhensible ».

**Côté lecteur** :

- catalogue `NEUTTS_VOICES` dans `modules/tts.py`, **généré** par
  `test_voix/_generer_catalogue_neutts.py` — mêmes identifiants, mêmes
  prénoms, genres et étoiles que les voix déjà connues, avec la région
  « France (NeuTTS) » pour ne pas les confondre avec celles d'XTTS ;
- branche `neutts:` dans `POST /api/tts` (`main.py`) + fiche moteur dans
  `MOTEURS_VOIX` (`NEUTTS_URL`, 8084) : le voyant et le bouton de bascule de la
  page fonctionnent donc **sans code spécifique** (l'interface liste les
  moteurs qu'on lui donne) ;
- les voix ne sont proposées **que si le moteur est allumé et prêt**
  (`/api/voices`) ; le catalogue complet (`/api/voix_catalogue`) les nomme
  toujours, même moteur éteint ;
- **pool automatique du casting** : les voix NeuTTS sont ajoutées **en
  dernier** dans chaque palier d'étoiles — la raison est écrite dans
  `voice_casting._pool_par_paliers` (le pool ne connaît pas l'état des
  moteurs).

**Lancement** : `neutts_service\INSTALLER_NEUTTS.bat` (une seule fois, tous les
téléchargements étant déjà en cache), puis `DEMARRER_NEUTTS.bat`. Depuis le
16/09/2026, **`START.bat` l'allume tout seul** et **ne lance plus XTTS ni
Kyutai** : ces deux-là restent disponibles à la main, par leur lanceur ou par
le bouton « Voix de personnages ».

**Deux pièges d'installation** (chacun coûte une demi-journée) : torch
**≥ 2.11** (imposé par `torchtune`) et **`torchao==0.16.0`** épinglée en
`--no-deps`. Détail dans `neutts_service\requirements.txt` et
`neutts_service\LIRE_MOI.md`.

**Vérifications** : `test_voix/test_neutts_service.py` (39 contrôles, sans
charger le moteur) et `test_voix/test_neutts_bout_en_bout.py` (11 contrôles,
moteur allumé : stabilité bit à bit, phrases courtes, phrase longue).




### 🎒 Moteur de voix Pocket TTS (livré le 21/09/2026)

**Aujourd'hui — l'état actuel en clair** (vérifié contre le code le 23/09/2026) :
- **un moteur, un service à part** : `pocket_tts_service/servir_pocket_tts.py`, port
  **8085**, quatre routes — `GET /sante` (dit `pret`), `GET /voix`, `POST /tts`
  (JSON → WAV) et `POST /recharger` (relit le dossier des voix **sans**
  redémarrer) ; un texte est borné à `TEXTE_MAX` = **1200** caractères ;
- **le texte est préparé deux fois, exprès** : le lecteur le nettoie avant
  (`_clean_text()`), et le service en refait un à lui — apostrophe courbe,
  tirets cadratins et `…` deviennent droits (`REMPLACEMENTS`) : un service doit
  rester juste même appelé directement. Le champ `contexte` envoyé par le
  lecteur est **ignoré** (Pocket TTS n'a pas de contexte glissant, contrairement
  à Kyutai) ;
- **une seule phrase à la fois** : `threading.Lock()` — le modèle n'est pas
  thread-safe ; **4 cœurs** par défaut (`NIMM_POCKET_TTS_COEURS`), et
  **auto-extinction après 180 min** sans une seule phrase
  (`NIMM_POCKET_TTS_INACTIF`) ;
- **le catalogue** : `POCKET_VOICES` = **28 voix** (identifiants
  `pocket:<fichier>`), **9 F / 19 M**, **toutes à 3 étoiles** — donc toutes
  éligibles au casting automatique. Mesuré le 23/09/2026 : **28 fichiers
  `*_reference.wav`** dans `pocket_tts_service/voix/`, **aucun manquant, aucun
  orphelin** — une voix du catalogue qui n'a pas son WAV serait injouable.
  Ces 28 références ont été **recoupées le 27/09/2026** (voir la chronique en fin
  de sujet) : elles commencent et finissent désormais dans un **vrai silence**,
  au lieu d'être coupées « au ras du son » ;
- **les critères d'écoute** vivent dans les annotations (27 voix Pocket
  annotées) ; **`pocket:JEAN_EDGAR`** — **Edgar** — reste **volontairement non
  annoté** : `LAISSEES_A_L_OREILLE` (`test_voix/_importer_voix_pocket.py`) existe
  pour ne pas boucher ce trou avec des valeurs inventées ;
- **la TEMPÉRATURE du moteur est fixée à `TEMPERATURE` = 0,3** (27/09/2026,
  `NIMM_POCKET_TTS_TEMPERATURE`) : la configuration française **ne la règle pas**,
  le paquet prenait donc son défaut, **0,7** — le double de ce que Kyutai
  recommande pour l'anglais. C'est **le** réglage qui décide de la stabilité des
  prises (voir la chronique en fin de sujet) ; elle est **exposée par `/sante`**
  (`"temperature"`), donc vérifiable sans ouvrir la fenêtre du moteur ;
- **le tic des phrases courtes** : le service **régénère** tant que la crête de la
  phrase reste sous `NIVEAU_MINI` = **0,05**, **`ESSAIS_MAX` = 4** essais, et il
  garde le meilleur. ⚠️ **Ce garde-fou ne juge que le PIC** : une prise qui a
  **sauté du texte** mais dont le pic est élevé (12 à 40 %) passe quand même —
  c'est le défaut mesuré le 27/09/2026, que la température de 0,3 remet dans la
  famille des quasi-silences qu'il sait attraper ;
- **le niveau est ramené à celui des autres moteurs** dans le lecteur
  (`modules/audio_gain.py`, `normaliser_wav_parole()`) — après la vitesse et la
  hauteur, **avant** le cache ; ni la vitesse ni la hauteur n'existent dans le
  moteur : post-traitement `atempo` puis Rubber Band, comme Kyutai et XTTS ;
- **il cohabite, et c'est contrôlé** : `cohabite: True` dans `MOTEURS_VOIX`
  (`main.py`) — la bascule de moteur ne l'éteint ni ne l'allume jamais ; il est
  **toujours attendu** (`moteurs_attendus()`), donc le **veilleur** du lecteur le
  rallume : ronde toutes les **30 s**, `POCKET_TENTATIVES_MAX` = **6** essais,
  repos de **60 s** entre deux essais (**600 s** après 6 échecs) ;
- **l'arrêt volontaire est respecté** : fermer sa fenêtre écrit
  `arrete_volontaire.txt`, et le veilleur ne le rallume plus ; le marqueur est
  effacé au **démarrage du service**, par `START.bat`, et par le bouton
  « Relancer les moteurs » (`_assurer_pocket_vivant(force=True)`) ;
- **dans la page** : famille `pocket` et icône **🎒** (`FAMILLES_VOIX`,
  `frontend/app.js`), présentes dans le filtre des moteurs (`index.html`) et dans
  `/api/voix_catalogue` (`dispo`) ; ses voix n'entrent dans `/api/voices` que si
  le service **répond et est prêt** ;
- **le modèle** : français `french_24l`, **24 couches**
  (`pocket_tts/config/french_24l.yaml`) — `model.safetensors` de **641 Mo**
  (672 178 676 octets) et **336 M de paramètres** (358 tenseurs, BF16), mesuré le
  23/09/2026 dans le cache Hugging Face ; les autres langues ont des variantes
  plus petites (`english.yaml` : **6 couches**) : c'est de là que vient le
  « 100 M de paramètres » souvent annoncé pour Pocket TTS ;
- *vérifications* : `test_voix/test_reparer_moteurs.py` (**35 contrôles** :
  `START.bat` allume Pocket **avant** le choix du moteur lourd, il est toujours
  attendu, le veilleur le rallume, l'auto-extinction passe à 180 min),
  `test_voix/test_bascule_moteur.py`, `test_voix/test_bouton_moteur.js`,
  `test_voix/test_pool_casting.py`, `test_voix/test_import_main.py`,
  `test_voix/test_lire_moi.py` et `test_js_syntax.py` (racine du projet).


**La recoupe des 28 références de voix (27/09/2026) — les mots mangés venaient
de là.** Laurent entendait Pocket TTS « manger les débuts de phrases » sur les
**petites répliques**. Le défaut n'était **pas dans le moteur** : les **extraits
de référence** — le timbre que Pocket recharge pour parler — étaient **coupés au
ras du premier et du dernier son**. Mesure faite ici, sur les 28 fichiers en
service (`_essais/_etat_pocket_27_09.py`, **lecture seule**) : **23 sur 28**
avaient au moins un bord sale, dont **21 avec une tête à 0 ms**, et **11 fichiers
du cache avec une queue à 0,00 s**. L'atelier **NIMM Voix** a recoupé les 28
fichiers (bornes posées **au milieu d'un vrai silence**, marge conservée à chaque
bord) et livré le lot
`G:\NIMM Voix\sorties\pocket_tts_bords_propres_20260927\C_references_finales\` :
**24 fichiers changent**, **4** étaient déjà propres (on ne change pas une voix
qui va bien). Copie datée prise ici avant remplacement
(`pocket_tts_service/voix.bak_avant_bords_propres_20260927/`), puis installation
**sous les mêmes noms** — rien à renommer, `POCKET_VOICES` ni `modules/tts.py` ne
bougent. Après recoupe, mesuré sur les 28 fichiers : **têtes de 40 à 700 ms**,
**queues de 10 à 500 ms** (une seule queue sous 20 ms, `Homme1122544987`), et les
durées se décalent (le plus court passe à **10,2 s**, le plus long à **21,2 s**).
Verdict de Laurent sur le test A/B de l'atelier :
« **Aucun mot n'est mangé en début de phrase** ». Côté lecteur, `VERSION_CACHE`
passe à **19** : sans cet incrément, les phrases déjà synthétisées du chapitre
d'essai auraient été **resservies à l'ancienne coupe** (leçon du 17/09/2026 —
la clé de cache ne porte ni le contenu ni la date des fichiers de voix).

*Observation du 27/09/2026, **non expliquée*** : quand le lecteur est démarré
**sans fenêtre** par un outil (sorties redirigées vers un journal), le lancement
de Pocket TTS par le **veilleur** (`_demarrer_pocket_avec_fenetre` : `cmd /c
DEMARRER_POCKET_TTS.bat` et `CREATE_NEW_CONSOLE`) n'a **rien produit** — aucun
processus, aucune fenêtre, aucune ligne au journal — alors que le lancement
**manuel** de `DEMARRER_POCKET_TTS.bat` a allumé le moteur en quelques secondes
(`/sante` : **28 voix**, `french_24l`, 4 cœurs). À **confirmer dans le flux
normal** (`START.bat`, la façon habituelle de Laurent) avant d'en faire un
défaut : ici le lecteur avait été lancé de manière inhabituelle.

*Ce que la recoupe ne règle pas, et qui reste ouvert* : **les pauses entre
moteurs**. Pocket ne rogne **rien** (`synthesize_pocket` : vitesse, hauteur,
niveau — c'est tout), donc ses queues **varient d'une prise à l'autre** : sur les
89 fichiers du cache mesurés le 27/09/2026, la queue va de **0,00 à 0,63 s**
(médiane **0,46 s**) et la tête de **0,00 à 1,62 s** (médiane **0,44 s**), soit
une pause perçue entre deux phrases de **0,15 s à 1,70 s** selon le fichier.
Kyutai, lui, est rogné à **0,20 s** depuis le 23/09 ; Kokoro et Piper sortent leur
silence natif (~0,10 s) ; Edge est rogné à ~0,35 s. **Mélanger les moteurs dans un
même chapitre, c'est donc mettre côte à côte quatre règles de respiration
différentes** — c'est très probablement le « parfois ça enchaîne vite, parfois
non » du 24/09. Le remède est écrit, pas encore décidé : rouler `rogner_queue_wav`
(qui existe déjà, `modules/audio_queue.py`) dans `synthesize_pocket`, et poser une
**marge de tête** fixe — ce que Laurent appelle « laisser un peu plus de blanc
avant que Pocket ne lance une réplique ». Voir le BACKLOG, item
« 🎚️ Les pauses restent IRRÉGULIÈRES ».

**Retour d'écoute du même soir — la FIN des phrases part : un seul défaut, trois
symptômes.** Après l'installation des références recoupées, Laurent entend
« **Oui. Je.** » pour « Oui. Je sais. », « **mii** » pour « m'annonça-t-il. »,
« **Du moins i.** » pour « Du moins ici. », « **Ce serait un** » pour « Ce serait
un laser. », plus des « **tic** » légers. La cause est **mesurée** (huit tirages
par phrase, `_essais/_mesurer_tirages_pocket.py`) : le moteur, sur les phrases
**courtes**, rend parfois un **fragment** — pour « Oui. Je sais. », les prises vont
de **0,72 s à 3,44 s** (parole utile **0,10 s à 0,80 s**) et **4 sur 8** ont sauté
du texte. Un fragment a un **pic élevé** (12 à 40 %) : le garde-fou du service,
qui ne juge que le **pic**, le laisse donc passer — alors qu'**avant la recoupe**
ces mauvaises prises étaient des **quasi-silences à 0,7 %**, que le garde-fou
attrapait et faisait régénérer. **La recoupe n'a pas créé le défaut : elle a rendu
ses mauvaises prises plus fortes, donc invisibles au contrôle** (parole moyenne
**1,09 s** avec les recoupées contre **1,08 s** avec les anciennes ; les phrases
longues, elles, ne sautent jamais). Le « tic » est le **même défaut** : une prise
fragmentaire commence par un **transitoire de quelques millisecondes** (mesuré :
une bouffée de **10 ms à la position 0** dans la sortie du lecteur, absente de
celle du moteur), que la normalisation de niveau **amplifie**.
*Correction appliquée le soir même* : **température du moteur ramenée à 0,3**
(mesure : les mauvaises prises redeviennent des quasi-silences que le garde-fou
attrape — **aucune** acceptée sur 32 prises), exposée par `/sante`, et
**`VERSION_CACHE` 19 → 20** (les mauvaises prises déjà en cache auraient été
resservies telles quelles), puis **20 → 21** le 29/09/2026 (le fondu d'entrée de
100 ms du moteur Qwen, ci-dessous). *Restent ouverts, au BACKLOG* : juger le garde-fou sur
la **parole** et non sur le pic, et `eos_threshold` (défaut **−4,0**).


**Quatrième moteur « lourd »** (le septième que compte le lecteur, Edge compris),
et le premier qui **cohabite avec tous les autres**. Pocket
TTS est le « petit frère » de Kyutai TTS 1.6B : **336 M de paramètres** pour le
modèle français `french_24l` qu'on utilise (contre **1,8 milliard** pour Kyutai —
le nom du dépôt dit « 1.6B », sa page annonce 1,8 milliard), il tourne sur le
**processeur** — donc **zéro mémoire vidéo** —
et il **clone** une voix depuis un extrait de référence (sans avoir besoin du
texte dit dans l'extrait, contrairement à NeuTTS).

*Pourquoi il n'entre pas dans la règle « un seul moteur lourd à la fois »* : la
règle existe parce que Kyutai (3,8 à 5,6 Go) et XTTS/NeuTTS (3,8 et 3,5 Go) se
disputent les 8 Go de la carte. Pocket TTS n'y touche pas : il peut donc
tourner **en même temps** que Kyutai, Edge, Kokoro et Piper. Dans
`MOTEURS_VOIX` (`main.py`), il porte un drapeau **`cohabite: True`** qui le
tient à l'écart de la bascule de moteur : celle-ci ne l'allume ni ne l'éteint
jamais.

**Installation** (`pocket_tts_service/`, hors Git) : environnement dédié
**Python 3.14** avec **PyTorch 2.14.0+cpu** et **pocket-tts 3.1.0** — les mêmes
versions que l'atelier NIMM Voix. Le lecteur reste **sans PyTorch** : c'est la
raison du dossier séparé, comme pour Kyutai, XTTS et NeuTTS. Le modèle français
(`french_24l`, 641 Mo, dépôt Hugging Face *gated*, poids **CC BY 4.0**) était
**déjà en cache** sur la machine : aucun téléchargement.

**Les 18 voix** : elles viennent des extraits du domaine public préparés par
Laurent (les mêmes que les voix `dp_*` d'XTTS et de NeuTTS, plus `JEAN_EDGAR`).
Les **prénoms sont donc ceux qui existaient déjà** — décision de Laurent du
20/09/2026 (« s'ils existent déjà dans un autre moteur, autant les utiliser,
c'est bien plus intuitif ») : **Marthe, Solange, Yvette, Henriette, Georgette,
Thérèse, Colette, Juliette, Madeleine, Marius, Théodore, Édouard, Victor,
Robert, Paul, Jules, Arthur**, et **Edgar** (unique prénom nouveau, pour
`JEAN_EDGAR`). Les critères d'écoute (âge, timbre, débit, registre, rôle,
étoiles) sont **hérités** des voix jumelles de NeuTTS par
`test_voix/_heriter_annotations_neutts_vers_pocket.py` : **17 voix héritées**,
Edgar restant à annoter à l'oreille. L'**accent** est à revérifier — Pocket TTS
garde la diction de l'extrait, ce qui n'a jamais été mesuré ici.

**Les 10 voix du lot du 23/09/2026 (importées le 23/09/2026)** : Laurent a
préparé dix nouveaux extraits, clonés par l'atelier NIMM Voix dans un seul lot
(`G:\NIMM Voix\sorties\pocket_tts_retenues_20260923\`) et **tous retenus** par
son écoute du 23/09/2026. Elles **gardent les noms de fichiers de l'atelier**
(`homme_grave_5649798_reference.wav` → voix `homme_grave_5649798`) et portent des
**prénoms neufs**, vérifiés uniques dans les 339 entrées du catalogue :
**Aubin, Cyprien, Lazare, Prosper, Firmin, Gaspard, Timoléon, Sylvain, Anselme,
Barnabé**. Choix de Laurent du 23/09/2026 : entrée directe à **3 étoiles**, donc
**éligibles au casting automatique** (comme les 18 voix du 20/09). Le catalogue
passe à **28 voix Pocket TTS**.

Nouveauté par rapport au premier lot : ces voix n'ont **aucune jumelle** dans un
autre moteur, donc l'héritage des annotations
(`_heriter_annotations_neutts_vers_pocket.py`) ne pouvait rien pour elles. C'est
`test_voix/_importer_voix_pocket.py` (**nouveau**, aperçu par défaut, `--ecrire`
avec copie datée) qui écrit leurs critères : **timbre** lu sur la **hauteur
mesurée dans le clone** par l'atelier (aigu / grave / medium), **débit** `vif`
(les 20-25 car/s du moteur), **accent** `neutre` **à revérifier à l'oreille**
(Pocket TTS garde la diction de l'extrait, jamais mesurée ici), `role` vide (elles
peuvent être castées). **Edgar reste volontairement non annoté** : l'outil porte
une liste `LAISSEES_A_L_OREILLE` justement pour ne pas « boucher » ce trou avec
des valeurs inventées — c'est l'oreille de Laurent qui doit le remplir.

⚠️ **Licences : ce lot n'est PAS comme celui du 20/09.** Ces dix extraits viennent
de **livres audio du commerce** (Lizzie, Audible), lus par des **comédiens
professionnels** : personnes réelles, œuvres protégées. **Écoute privée :
d'accord** (c'est l'usage de Laurent) ; **partage : interdit** sans l'accord de
la personne. Le détail extrait par extrait (livre, auteur, lecteur, année) est
dans `ORIGINE_ET_LICENCE.txt`, dans le dossier du lot ; les **MP3 d'origine**
restent dans `Extraits de voix\`, un dossier **ignoré par Git** (vérifié le
23/09/2026 : ils ne peuvent pas partir dans le dépôt). Voir aussi
`pocket_tts_service/ATTRIBUTION.md`, section 2 bis.

**Le service** (`pocket_tts_service/servir_pocket_tts.py`, port **8085**) suit
exactement le contrat des autres : `GET /sante` (`pret: true/false`),
`GET /voix`, `POST /tts` (JSON → WAV), `POST /recharger`. Trois différences :

- **une seule génération à la fois** (le modèle n'est pas thread-safe, c'est
  écrit dans son code) ;
- **4 cœurs** par défaut (`NIMM_POCKET_TTS_COEURS`) : les 2 autres restent au
  lecteur, à Kokoro et à Piper — mesuré le 20/09/2026, **brider ne coûte rien**
  (ratio 0,82 avec 6 cœurs comme avec 4) ;
- **auto-extinction** après **180 min sans une seule phrase**
  (`NIMM_POCKET_TTS_INACTIF`, porté de 30 à 180 min le 21/09/2026 : à 30 min il
  s'endormait **en pleine journée d'écoute**, et ses voix disparaissaient du
  casting sous les yeux de Laurent) — il ne doit pas garder 2,3 Go pour rien.

**Démarrage** : `START.bat` le lance **dans SA FENÊTRE**, comme Kyutai
(`start "NIMM ePub - appareil de voix Pocket TTS" /D pocket_tts_service cmd /k
DEMARRER_POCKET_TTS.bat`), en même temps que Kyutai — demande de Laurent du
21/09/2026. Comme pour Kyutai : s'il tourne déjà on ne le relance pas, et s'il
n'est pas installé le lecteur démarre quand même.

**Pourquoi une fenêtre et pas un lancement caché** (changement du 21/09/2026 au
soir, demande de Laurent : *« Pocket TTS reste allumé, je n'ai pas moyen de
l'éteindre »*) : **fermer la fenêtre est le seul geste du projet pour éteindre un
moteur de voix** (règle du 12/09/2026). Le service **avait déjà** son gardien de
console (`_surveiller_la_console`), mais lancé caché il n'avait **aucune fenêtre
à fermer** : il tournait indéfiniment. La fenêtre rend donc ce gardien actif, et
**fermer la fenêtre éteint vraiment** Pocket TTS.

**L'arrêt volontaire est RESPECTÉ** (même soir) : quand sa fenêtre se ferme, le
service écrit `pocket_tts_service/arrete_volontaire.txt`, et **le veilleur du
lecteur ne le rallume plus** (`main._pocket_arrete_volontairement`). Sans ce
marqueur, il le rallumait **30 secondes plus tard** : le geste de Laurent
n'aurait servi à rien. Le marqueur disparaît dès que le moteur redémarre,
`START.bat` l'efface à chaque nouveau démarrage, et le bouton **« Relancer les
moteurs »** (un clic explicite) le force aussi.

**Le lecteur le rallume lui aussi dans une fenêtre**
(`main._demarrer_pocket_avec_fenetre`, ex-`_sans_fenetre` : `CREATE_NEW_CONSOLE`
→ `DEMARRER_POCKET_TTS.bat`) : sinon un Pocket TTS rallumé par le lecteur
n'aurait, de nouveau, aucun geste d'arrêt. Conséquence : les journaux
`journal_service*.txt` ne grandissent plus (la fenêtre montre tout) —
`journal_installation.txt` reste le journal de l'installation.

**Dans le lecteur** : `POCKET_VOICES` (28 entrées depuis le 23/09/2026,
identifiants `pocket:<fichier>`),
un client `synthesize_pocket()` / `_demander_au_moteur_pocket()` et une branche
`pocket:` dans `POST /api/tts` (503 et message clair si le moteur est éteint).
Vitesse et hauteur n'existent pas dans le moteur : mêmes post-traitements que
Kyutai, XTTS et NeuTTS (`atempo` puis Rubber Band). Le **niveau** est ramené à
celui des autres moteurs (`modules/audio_gain.py`), comme pour Kyutai, parce que
le moteur ne règle pas son volume et que ses prises varient. Les voix
n'apparaissent dans `/api/voices` que si le service **répond et est prêt** ;
`/api/voix_catalogue` les liste toujours (`famille: "pocket"`, `dispo`). L'icône
de la famille est **🎒** (`FAMILLES_VOIX`, `app.js`) et le filtre de la page la
reprend (`index.html`).

**Mesures du 20/09/2026** (i5-12400F, 6 cœurs, modèle `french_24l`) :

| Mesure | Valeur |
|---|---|
| Chargement du modèle | **1,7 s** |
| Encodage d'une voix | **3,8 s** (une fois par voix et par démarrage) |
| Ratio calcul / audio | **0,82** → **1 h d'audio ≈ 49 min de calcul** |
| Mémoire | 2,0 Go après calcul, **pic 2,3 Go** (RAM) |
| Carte graphique | **0** |

**Trois comportements du moteur à connaître** :

1. **Le « tic » des phrases courtes — corrigé.** Sur un texte de 1 ou 2 mots il
   sort un **quasi-silence** environ une fois sur deux (constat de Laurent,
   20/09/2026 : « juste un tic de quelques millisecondes »). Mesure : 5 prises
   de « Non. » donnent des crêtes de **0,8 / 0,7 / 45,5 / 18,0 / 4,5 %** ; le
   moteur n'a **aucune graine**. Le service **régénère** donc tant que la crête
   reste sous 5 % (`NIVEAU_MINI`), jusqu'à 4 essais, et garde le meilleur :
   après correction, **42,8 / 8,2 / 40,1 / 19,2 / 35,8 %**. Coût nul sur les
   phrases normales (elles sortent au-dessus de 60 %).
2. **Une durée minimale de 0,72 s** : deux textes courts différents donnent des
   WAV de **même taille** mais de contenus différents (« Non. » = 0,15 s de
   parole dans 0,72 s ; « Oui, monsieur. » = 0,69 s). C'est le moteur, pas un
   défaut de cache.
3. **Le débit est élevé** : 20 à 25 caractères/seconde, contre ~15 pour une
   lecture humaine naturelle. C'est le moteur ; le curseur de vitesse du lecteur
   fait le reste.

**Ce qui reste** (BACKLOG) : le **voyant** détaillé du moteur dans la fenêtre du
lecteur (l'état est déjà exposé par `/api/moteurs`), les **étoiles et critères
d'Edgar** (à l'oreille), la **vérification de l'accent** des **28 voix** (les dix
du 23/09/2026 portent elles aussi un accent `neutre` **jamais entendu**), et la
**prégénération** des chapitres (décision différée par Laurent).

**Vérifications du 21/09/2026** : les **19 tests JavaScript** passent ;
`test_bascule_moteur.py` (la bascule n'éteint plus Pocket TTS),
`test_import_main.py`, `test_pool_casting.py`, `test_lire_moi.py`,
`test_ids_ecran.py`, `test_pas_de_secrets.py` et `test_js_syntax.py` : OK. Bout
en bout **à travers le lecteur** : 3 phrases synthétisées avec `pocket:Femme001`
(crêtes 37,7 / 46,1 / 69,2 %), et **163 voix** proposées dont **18 Pocket TTS**.

> **Corrections du 23/09/2026 (audit de la documentation).** Trois affirmations de
> ce sujet ne tenaient pas devant le code :
> - **« 100 M de paramètres »** — c'est le chiffre des variantes légères de Pocket
>   TTS (`config/english.yaml` : **6 couches**). Le modèle que NIMM ePub utilise,
>   `french_24l`, en porte **336 M** (**24 couches**) : mesuré le 23/09/2026 dans
>   l'en-tête de `model.safetensors` (358 tenseurs, BF16, 641 Mo), sans rien
>   charger. Corrigé ici, dans le tableau du Rôle du sujet `modules/tts.py` et
>   dans `pocket_tts_service/LIRE_MOI.md` ;
> - **« Sixième moteur »** — le lecteur en compte **sept** (Edge compris), et
>   Pocket est le **quatrième « lourd »**, après Kyutai, XTTS et NeuTTS, comme le
>   disent les sujets voisins ;
> - **« la vérification de l'accent des 18 voix »** (rubrique « Ce qui reste ») —
>   le catalogue est passé à **28 voix** le 23/09/2026, et les dix nouvelles ont
>   le **même** trou : un accent `neutre` posé par l'outil, jamais entendu.
>
> Le reste des faits du bloc « Aujourd'hui » est désormais **contrôlé** par la
> **section 11** de `_verifier_faits_architecture.py` (preuve :
> `_essais/_preuve_controle_pocket.py`).





---

## ✂️ Le mode dialogue : narration et répliques

### ✂️ Mode dialogue : la narration séparée des répliques — 21/09/2026

**Aujourd'hui — l'état actuel en clair** (vérifié contre le code le 23/09/2026) :
- la règle vit dans `modules/decoupage.py` (`REGLE_DIALOGUE`,
  `VERBES_DE_PAROLE`, `introduit_une_replique()`) et elle est recopiée **mot
  pour mot** dans `frontend/app.js` — un test compare les deux listes de verbes ;
- elle s'applique **livre par livre** : colonne `books.decoupe_dialogue`
  (ajout non destructif), parce que les numéros de phrases des livres déjà castés
  sont **enregistrés** et qu'un découpage différent décalerait leurs voix ;
- **activation automatique au nouveau casting** (22/09/2026) : un livre neuf est
  casté directement en mode dialogue ;
- **migration des livres déjà castés, faite le 23/09/2026** : **9 livres** sont
  passés en mode dialogue (Monte-Cristo T2→T6, Souvenirs d'une gamine,
  Shantaram, Notre-Dame de Paris, le Chevalier Errant) — **327 morceaux** de
  narration remis au narrateur, reprise de lecture remappée, et le **casting
  vérifié intact** (voix, hauteur, vitesse, verrous, fiches, alias) par
  comparaison avec une copie datée de la base. « Dialogues désaccordés »
  (livre d'entretien, 68 morceaux) est **laissé de côté** : ses beats sont du
  discours de personnage, pas de la narration — la problématique est écrite dans
  `PROBLEMATIQUE_decoupage_voix.md` ;
- **la dérive du compteur de citation ouverte, corrigée puis rattrapée**
  (23/09/2026) : `_citation_ouverte()` comptait les guillemets depuis le début du
  **chapitre** au lieu du **paragraphe**, donc après un passage lu à voix haute,
  tout le reste du chapitre était refusé — **244** morceaux mesurés. Le compteur
  est corrigé dans l'outil de migration, et
  `test_voix/_rattraper_beats_derive.py` a remis **155** morceaux au narrateur
  sur les livres déjà migrés (copie datée avant, contrôle après). *Restent* :
  74 morceaux « impurs » (règle R3) et 12 morceaux à 2ᵉ personne, laissés exprès
  (« je vous dirais : » du docteur d'Avrigny est du discours de personnage) ;
- outils : `test_voix/MODE_DIALOGUE.bat` (+ `test_voix/regler_mode_dialogue.py`)
  dit qui est en mode dialogue ; `test_voix/MIGRER_DIALOGUE.bat` (double-clic)
  migre un livre déjà casté, un par un, essai puis écriture ;
  `test_voix/_migrer_index_dialogue.py` fait le travail (**refuse** de tourner
  sur un livre déjà en mode dialogue) ; `test_voix/_etat_migration_dialogue.py`
  dit qui doit migrer, en une page ; `test_voix/_simuler_migration_dialogue.py`
  mesure tous les livres d'un coup ;
- *vérifications* : `test_voix/test_decoupage_phrases.py` (**44 contrôles**) et
  `test_voix/test_decoupage_auto_casting.py`.

Demande de Laurent : « des marqueurs nets sur "dialogue" et "narrateur" […]
c'est vraiment la seule chose qui manque cruellement pour une immersion
totale. » Dans son exemple — `Avant que j'aie pu répondre, Richie est intervenu :
«Non, c'est pas ça.»` — tout était **un seul morceau**, et comme la consigne 8 du
prompt donne un morceau mixte au personnage, c'est **Richie** qui lisait la
narration.

**Le levier n'est pas l'IA.** Le découpage est une **règle locale**
(`modules/decoupage.py`, jumelle de `_buildSentences` dans la page) ; Gemini ne
fait qu'**étiqueter** des morceaux déjà numérotés — il ne peut pas en couper un
en deux. Améliorer le découpage est donc **gratuit**.

**Règle ajoutée** (`REGLE_DIALOGUE`, valeurs mesurées sur « 22/11/63 ») :

- `VERBES_DE_PAROLE` (radicaux) et `introduit_une_replique(avant)` : la coupe n'a
  lieu que si le texte avant la citation **finit par deux-points** ET **contient
  un verbe de parole** ;
- trois garde-fous : une **citation racontée** (`J'ai jamais eu « la larme
  facile », comme on dit.`) reste intacte, un **deux-points sans verbe**
  (`Le sujet que j'avais donné était : …`) ne coupe pas, un **beat sans
  deux-points** non plus. La variante large (298 morceaux dans « 22/11/63 »,
  contre **166** pour la version retenue) attrapait les citations racontées ;
- chaque radical commence par une **lettre ASCII** : `\b` n'a pas la même
  signification en Python (Unicode) et en JavaScript (ASCII) ;
- `_couper_avant_replique()` rend **deux morceaux aux positions exactes**
  (`debut`/`fin`) : la migration des index de `speaker_attribution` s'appuie
  dessus.

**Un mode PAR LIVRE, jamais global** : colonne `books.decoupe_dialogue` (ajout
non destructif, 0 par défaut). Les livres déjà castés gardent le découpage
d'origine **caractère pour caractère** — indispensable, leurs numéros de phrases
étant enregistrés dans `speaker_attribution`. La règle voyage avec le livre
partout où le texte est découpé : `main.py` (`_mode_dialogue`, `_regle_du_livre`),
le casting (`voice_casting.analyze_chapter(..., regle=)`, `analyze_chapters`),
l'estimation de coût (`estimate_cast_cost`), l'extrait de répliques et la
recherche. La page la reçoit dans `/api/books/{id}` (`decoupe_dialogue`) et la
passe à `_buildSentences(text, decoupeDialogue)`.

*Outil* : `test_voix/MODE_DIALOGUE.bat` (+ `regler_mode_dialogue.py`) — liste des
livres, activation/désactivation, **copie datée de la base** avant écriture.

*Vérifications* : `test_voix/test_decoupage_phrases.py` — **44 contrôles** : la
règle et ses trois garde-fous, l'exemple exact de Laurent, les positions exactes,
aucun texte perdu, et l'identité des listes de verbes entre Python et la page.

**Les INCISES DE PAROLE : muettes, ou lues par le narrateur** (22/09/2026, décision
de Laurent). Même famille de réglage — **par livre**, colonne
`books.incises_narrateur`, **0 par défaut** (aucun livre déjà casté ne change de
comportement). L'incise de parole (« , dit-il, », « m'a-t-il dit. ») est soit
retirée du texte parlé (**muette**, comportement historique), soit **confiée au
narrateur** : la page coupe la phrase aux positions que lui donne le serveur
(`GET /api/books/{id}/chapter/{i}/incises`, calculées par `modules/incises.py`) et
donne ce morceau à la voix du narrateur. **Aucun re-cast, aucun re-découpage, aucun
index touché** : le lecteur sait déjà jouer plusieurs morceaux pour une phrase
(phrases longues, `_splitLongSentence`), chacun portant son texte, sa voix, sa
hauteur et sa vitesse, et tous partageant le **même `sentIdx`** (la surbrillance ne
bouge pas). Le libellé du bouton **« Incises »** de la barre du lecteur
(`#incises-btn`) porte l'état : 🔇 muettes / 🗣️ lues par le narrateur.
*Pourquoi par livre* — mesuré le 22/09/2026 (part des incises au « je ») : **0 à
1 %** dans les classiques (Monte-Cristo, Notre-Dame de Paris), **25 %** dans
22/11/63, **51 %** dans Shantaram ; **aucun seuil automatique** ne sépare
proprement ces livres (un critère naïf classerait 22/11/63 en « classique », soit
le contraire de ce que Laurent entend), le style se juge à l'oreille.
*Le piège à connaître* : `/api/tts` reçoit un drapeau **`incise_a_lire`** ; sans
lui, un morceau qui n'est qu'une incise serait remplacé par un **court silence**
(`_est_incise_seule`) et la fonction paraîtrait cassée.
*Vérifications* : `_test_morceaux_incises.py` (positions réelles, reconstruction
caractère pour caractère, **parité Python / JavaScript** sur la vraie fonction
`_morceauxDeLaPhrase`) et `test_voix/test_incise_seule.py` (le drapeau).

**Depuis le 24/09/2026, la règle connaît AUSSI les incises INVERSÉES** — la forme la
plus courante d'un roman à la première personne : « , m'a-t-il dit », « , m'annonça-t-il »,
« , ai-je répondu », « , a-t-il confirmé », et l'incise seule en tête de phrase
(« demanda-t-elle. »). Trois motifs neufs dans `modules/incises.py` (bloc « LES INCISES
INVERSÉES ») : *objet + verbe + inversion*, *objet + auxiliaire + inversion + participe*
(l'objet est facultatif, le sujet peut être « je »), et *incise en tête à pronom* — le
seul motif insensible à la casse, parce qu'une phrase commence par une majuscule.
Mesure avant/après sur les livres 28 et 16 : les incises reconnues passent de **7 à 87**
et de **16 à 50**, les phrases dont la **version parlée** change de **66 à 203** et de
**48 à 51**, avec **ZÉRO effet de bord** sur les 30 343 phrases (aucune phrase vidée,

aucune nouvelle « incise seule »). Aucun `VERSION_CACHE` à incrémenter : la clé du cache
porte le texte après `_clean_text`, donc une incise retirée est une clé différente.
*Vérifications* : `test_voix/test_incises_inversees.py` — **37 contrôles** : les formes
reconnues et leur version parlée, le **cas de Laurent** (phrase #150 du livre 28), les
formes volontairement laissées dehors, le faux positif mesuré puis écarté
(« Dis voir, Mike… » ne perd jamais son « Dis voir, »), et les **vraies questions**
(« A-t-il mangé ? ») qui ne doivent jamais être touchées.

*Prix* : un appel IA coûte **0,0047 €** (journal des appels) ; un livre entier
va de **0,06 €** (Lazarille, 912 phrases) à **1,41 €** (Shantaram, 30 285) —
estimation de l'application, **calibrée sur une facture Google réelle** : le
casting de Shantaram (30 293 phrases, 211 appels) a été **facturé 0,98 €**
(14/09/2026). *(Chiffre corrigé le 22/09/2026 : cette page annonçait « ≈ 1,15 €
l'essai complet », une estimation **d'avant** la calibration, restée là par
erreur ; le BACKLOG portait la même.)*
**Mesure du 22/09/2026, qui répond à une question de Laurent** : **le mode
dialogue ne change pas le prix** d'un casting — « 22/11/63 » 1,141 € → 1,150 €
(**+0,8 %**, moins d'un centime), écart **nul** sur Monte-Cristo T5, Shantaram et
Lazarille. Le découpage fin ajoute des morceaux (375 de plus sur 24 841), mais
chacun est plus court. L'essai complet sur le
livre de test — castage en mode origine, puis re-cast en mode dialogue — revient
à ≈ **0,15 $**.

*À faire* : l'essai à l'oreille sur « Lazarille de Tormes » (livre neuf, choisi
par Laurent pour ne toucher à aucun livre casté), puis la décision **livre par
livre** : migration **gratuite** des index, ou re-cast (≈ **0,06 à 1,41 €** selon
la taille du livre).

**Le découpage est posé AVANT l'IA, automatiquement** (22/09/2026 ; demande de
Laurent : « si je caste un nouveau livre, il doit être découpé avant envoi à
Gemini »). Dans `main.py`, `start_casting` regarde si le livre a **déjà** des
attributions (`_livre_jamais_attribue`, un `COUNT` sur `speaker_attribution`) :

- **aucune** → il active `books.decoupe_dialogue` **avant** le premier appel :
  l'IA étiquette donc le découpage fin, et le prix ne change pas (+0,8 % au pire,
  mesuré : le découpage fin crée quelques morceaux de plus, mais plus courts) ;
- **au moins une** → il ne touche à **rien** : les numéros de phrases sont
  enregistrés, et changer le découpage décalerait les voix — c'est le rôle de la
  **migration** (`test_voix/_migrer_index_dialogue.py`), pas du casting.

L'**estimation de coût** (`GET /api/books/{id}/cast/estimate`) suit la même règle
(`_regle_pour_casting`) : un prix affiché doit correspondre au découpage qui sera
réellement envoyé. *Garde-fou* : `test_voix/test_decoupage_auto_casting.py`
(**11 contrôles**, ajouté au lanceur global).

**Rattachement MANUEL des pseudonymes (12/09/2026)**
La règle automatique ne peut **pas** deviner que « Le comte de Monte-Cristo »,
« Edmond Dantès », « l'abbé Busoni » et « Simbad le marin » sont **un seul
personnage** : rien ne relie ces noms à l'écriture (constat de Laurent, qui
ne « voyait pas » de regroupement — seuls 8 doublons d'écriture avaient été
trouvés sur le Tome 4, et certains portaient 0 réplique, donc tout en bas de
la liste). D'où un bouton **🔗 « rattacher à… »** sur chaque personnage de la
fenêtre du casting :

- on choisit le **personnage principal** dans une **liste déroulante** (les
  plus présents en premier, avec leur nombre de répliques), puis « Rattacher » ;
- une ligne est ajoutée dans `character_aliases` (même table que les doublons
  d'écriture) : le nom s'affiche **en retrait sous le principal** (flèche ↳),
  avec le **total de répliques cumulé** ;
- **les VOIX ne sont PAS touchées** : chaque appellation garde la sienne —
  c'est justement ce que veut Laurent (« Monte-Cristo n'a pas la même voix que
  l'abbé Busoni »). C'est **la** différence avec le regroupement automatique
  des doublons d'écriture, qui aligne les voix sur le principal ;
- **réversible** (bouton ✂), gratuit, aucune donnée supprimée, aucune
  migration de base.

Route : `POST /api/books/{id}/cast/group?user_id=…` avec
`{alias_name, canonical_name}`. Elle refuse l'auto-rattachement, les noms
inconnus et les **cycles** ; si la cible est elle-même un alias, on remonte à
sa **racine** (jamais de chaîne A → B → C) ; les alias déjà rattachés à la
source **suivent le mouvement**. Vérifié par aller-retour sur le Tome 4
(« Edmond Dantès » → « Monte-Cristo » : 9ᵉ alias créé, voix inchangée, puis
détachement = retour à 8 alias).

---

## 📌 Les signets de pré-débug (12/12/2026)

Demande de Laurent, mot pour mot : « ce qui me manque, c'est de pouvoir, quand je
suis en train d'écouter, tagger les phrases problématiques […] un système de
signet avec le problème décrit. » Et sa règle, qui commande toute la conception :
« Les signets ne corrigent rien […] **Pas de correction alors que le lecteur est
en route**. »

**Ce que c'est.** Un outil de PRÉ-DÉBUG : on marque en écoutant, on classe à
l'arrêt, on corrige plus tard — par un autre chemin. La lecture, le casting et
les incises ne changent pas d'une ligne.

**Deux gestes, deux endroits.**
- **Dans le lecteur**, la barre du bas gagne un **huitième** bouton, `🔖`
  (`#signaler-btn`). Un appui = un signet **sans catégorie**, avec le chapitre,
  le numéro de phrase, **le texte de la phrase** et **la voix employée** (sans
  elle, un souffle n'est pas reproductible). La barre passe de sept à huit
  commandes : c'est assumé, Laurent écoute **au volant** et un menu à ouvrir
  serait un geste de trop.
- **Dans la liste** (tiroir du menu → `📌 Signets`, panneau
  `#signalements-panel`), **à l'arrêt** : chaque signet non classé reçoit sa
  catégorie d'un appui, une remarque libre, et un appui sur son texte ramène à la
  phrase. Les **non classés sont rendus en premier**.

**Où ça vit.** `modules/signalements.py` (neuf) porte la table **et** les
catégories : une seule définition, `MOTIFS`, que la page ne recopie jamais (elle
demande `GET /api/signalements/motifs`). Les onze catégories : les trois de
Laurent (`locuteur`, `prononciation`, `parasite`) et huit autres, **chacune avec
un défaut réel derrière** (fin de réplique, nombre, débit, couture, saut, texte,
voix qui ne colle pas, autre). `main.py` crée la table au démarrage et expose
cinq routes : `GET /motifs` (déclarée **avant** `/{book_id}`, sinon FastAPI lit
« motifs » comme un numéro de livre), `POST`, `GET` (non classés d'abord), `PUT`
(classer), `DELETE`. Toutes vérifient que le livre et le signet appartiennent au
profil.

**La table** (état, pas journal) : `signalements (id, user_id, book_id,
chapter_index, sentence_idx, texte, voix, motif, mot, graphie, note, statut,
date, modifie)`. `motif` vide = « pas encore classé » : c'est la trace du geste du
volant, pas une erreur. `mot` et `graphie` sont **prêts** pour l'étape 3 (la
prononciation par livre) mais la page écrit aujourd'hui dans `note`, pour ne pas
alourdir l'écran.

**Comment on vérifie.** `test_voix/test_signalements.py` (base jetable) : refus
d'un motif inconnu, un seul appui = un seul signet, étanchéité entre profils,
non classés d'abord — et surtout **la preuve qu'un signet ne touche ni
`speaker_attribution`, ni `corrections_locuteur`, ni `sentence_parts`**.
`test_voix/test_signalements.js` : le bouton est bien dans la barre de lecture, et
la pose n'appelle ni `loadChapter`, ni le curseur, ni la synthèse, ni le casting.
`_verif_routes_signalements.py` : les cinq routes de bout en bout sur la vraie
base, sans laisser une ligne.

**Ce qui reste** : l'étape 2 (corriger depuis la liste : locuteur →
`modules/corrections.py`, fin de réplique → `modules/morceaux.py`) et l'étape 3
(prononciation par livre, appliquée dans `synthesize_qwen` — où la table de
`modules/prononciation.py` n'arrive **pas** aujourd'hui).

---

## 🔒 Écouter dans de bonnes conditions

### 🔒 Lecture écran éteint (Media Session) — session du 20/08/2026
**Problème :** sur mobile, dès l'écran verrouillé, le navigateur
suspendait la création du prochain lecteur audio (chaque phrase créait
un `new Audio()` indépendant) — la lecture s'arrêtait net à la fin de
la phrase en cours, sans erreur visible.

**Solution :**
- Un seul élément `<audio id="tts-audio-player">` permanent dans le DOM
  (`index.html`), réutilisé pour chaque phrase (`audio.src = url`) au
  lieu d'instancier un nouvel `Audio()` à chaque fois (`_playBlob` /
  `app.js`) — signal beaucoup plus fiable pour le navigateur qu'il
  s'agit d'une vraie lecture continue à maintenir en arrière-plan.
- Déclaration explicite au navigateur via la **Media Session API**
  (`_updateMediaSession()` / `app.js`) : métadonnées (titre du livre,
  auteur) + `playbackState` synchronisé sur les 3 états (`playing` au
  démarrage, `paused` sur pause, `none` sur arrêt complet — y compris
  la fin naturelle du dernier chapitre du livre). Bonus : affiche le
  titre + boutons play/pause/précédent/suivant sur l'écran de
  verrouillage du téléphone, comme une vraie application audio.

**Validation terrain :** testé en conduite réelle (Laurent) — la
lecture continue bien après extinction de l'écran.

**Correctif du 23/08/2026 (persistance du problème en conditions réelles) :**
la lecture s'arrêtait encore après quelques secondes d'écran éteint. Cause :
l'architecture « une phrase = un fetch » ne survit pas à la suspension réseau
du navigateur en arrière-plan (1 seule phrase d'avance en mémoire). Correctif :
- Fusion des phrases en groupes de même voix/pitch/paragraphe, jusqu'à
  `MAX_GROUP_CHARS` = 1500 caractères (~1-2 min d'audio par requête) →
  quelques requêtes par chapitre au lieu d'une par phrase, et plusieurs
  minutes d'audio en mémoire d'avance.
- Retry réseau dans `_fetchAudio` (4 tentatives, backoff 1s/2s/4s) : un
  échec ponctuel ne stoppe plus la lecture.
- Curseur glitch : suivi approximatif pendant un groupe via `timeupdate`.

**Correctif du 08/09/2026 (retour à la lecture phrase par phrase) :** la
fusion en groupes causait un rythme de lecture irrégulier (des blocs de
« quelques mots » à côté de blocs d'un paragraphe presque entier) et une
surbrillance qui dérivait (position estimée au temps dans un bloc
multi-phrases, souvent en avance sur la voix). Le moteur client lit
désormais **une phrase par requête** (`_buildPlaylist`) et :
- **Surbrillance synchrone** : le curseur glitch est posé quand l'audio de
  la phrase démarre, il ne bouge plus jusqu'à la fin de la phrase (le
  suivi `timeupdate` estimé a été supprimé de `_playBlob`).
- **Prefetcher de fond en continu** (`pump()` dans `_runTTS`) : la suite
  du chapitre est préchargée phrase après phrase (parallélisme 2, fenêtre
  glissante plafonnée à `PREFETCH_MAX_AHEAD_CHARS` = 5000 caractères,
  ~5-6 min d'audio). Le buffer dépasse largement l'avance de l'ancien
  pipeline ×2 : au verrouillage de l'écran, la
  lecture continue sur les phrases déjà en mémoire.
- **Timeout par requête** (`FETCH_TIMEOUT_MS` = 20 s) : une requête
  suspendue sans erreur (réseau Android coupé) n'est plus un blocage
  éternel ; elle est relancée. Si le buffer est épuisé, la lecture attend
  le réseau (`waitUnitNetworkRetry`) et repart seule à son retour.
- Côté serveur (`modules/tts.py`), les synthèses locales **Kokoro** et
  **Piper** sont désormais sérialisées par un verrou d'inférence
  (`_kokoro_infer_lock` / `_piper_infer_lock`) : elles ne sont pas
  thread-safe, et le préfetcher maintient désormais 2 requêtes
  simultanées en continu pendant le remplissage du buffer.

Reste un cas limite connu : la bascule d'un chapitre au suivant (fin de
chapitre) peut marquer une courte interruption si le réseau est suspendu.

**Contexte réseau réel (Tailscale + mobile 4G/5G) :** l'appli est servie par
l'ordinateur de la maison, joignable depuis le mobile via le tunnel Tailscale.
Chaque requête TTS traverse le tunnel : si celui-ci est « endormi » (écran
éteint + optimisation batterie active), les fetch échouent et la lecture
s'arrête à la fin du buffer audio. Recommandations côté téléphone pour que la
lecture écran éteint tienne :
- Paramètres → Applications → **Tailscale** → Batterie → **Sans restriction**
  (faire de même pour le navigateur/PWA utilisé : Chrome, Brave, Firefox...).
  ⚠️ **C'est LE réglage qui décide** — confirmé sur le terrain le 20/09/2026 :
  avec Brave sur « optimisée », la lecture s'arrêtait ~20 s après le
  verrouillage ; passé à « **non restreinte** », elle tient (voir « Lire écran
  verrouillé » plus haut).
- Paramètres → Réseau → VPN → Tailscale → **VPN toujours actif** si proposé.
- Utiliser la **PWA installée** (Ajouter à l'écran d'accueil) plutôt que le
  navigateur classique : meilleur traitement en arrière-plan.

### 🔒 Lire écran verrouillé : la « réserve à bloc », et le lecteur (20/09/2026)

**Aujourd'hui — l'état actuel en clair** (vérifié contre le code le 23/09/2026) :
- **le problème, et sa vraie cause** : la lecture qui s'arrêtait écran verrouillé
  ne venait **pas** de l'application, mais de l'**optimisation de batterie
  d'Android** (voir l'encadré daté plus bas : navigateur en Batterie « Sans
  restriction ») ;
- **la réserve « à bloc »** : quand la page passe **en arrière-plan** *pendant* une
  lecture (`visibilitychange` → `document.hidden`, état `playing` ou `loading`),
  `_prechargementBurst` lève le plafond — `limiteFenetre()` renvoie alors
  `PREFETCH_MAX_AHEAD_CHARS_BURST` = **400 000** caractères (tout le reste du
  chapitre) au lieu de `PREFETCH_MAX_AHEAD_CHARS` = **5000** (~5-6 minutes
  d'audio) — et `_pumpCourant()` relance le remplissage tout de suite. **Hors
  lecture, rien ne se déclenche** ; `PREFETCH_CONCURRENCY` = **2** requêtes en
  parallèle ;
- **le lecteur du système** : `_updateMediaSession()` habille la notification et
  l'écran verrouillé (couverture du livre en **URL absolue**, donnée par
  `_urlCouvertureLivre()`, titre, auteur, chapitre) et déclare **huit** actions —
  `play`, `pause`, `stop`, `previoustrack` / `nexttrack` (une phrase),
  `seekbackward` / `seekforward` (**quatre** paragraphes, `_PAS_PARAGRAPHES` = **4**)
  et `seekto` (la barre). La progression part par `_majPositionMediaSession()`, sur
  l'échelle du **chapitre** : **bornée** (`Math.min` / `Math.max`) et **protégée**
  (`try` — un refus du système ne casse jamais la lecture), envoyée à chaque
  phrase puis **en douceur** pendant la phrase (`ontimeupdate` transmet la
  fraction de phrase) ;
- **le lecteur intégré** (`#lecteur-modal`, « façon Deezer ») : ouvert par la
  **barre de progression** (`#tts-progress-row`, qui porte le repère ⤢
  `#tts-progress-ouvrir`), fermé par sa croix, un clic à côté ou Échap ; il
  affiche la couverture (seulement si le livre en a une), le titre, l'auteur, le
  chapitre, **qui parle**, la phrase en cours (coupée à 157 caractères + « … »
  au-delà de 160), la barre et le compteur. Ses **sept** boutons sont des
  **télécommandes** des vrais boutons de la barre du bas (mêmes pas), et
  `_majLecteurEtat()` le remet en phase à chaque changement d'état — il est
  appelé par `setTTSUI()` ;
- **les phrases collées en un seul morceau** : `_collerWav()` fabrique UN blob WAV
  (le silence des pauses entre paragraphes est inséré par `_blobSilence()`), les
  fichiers téléchargés sont gardés dans `blobs[]`, et un format inattendu fait
  renvoyer `null` — la phrase est alors jouée seule (`_playBlob()`), exactement
  comme avant. `_enteteDeBlob()` ne lit que les **64 premiers octets**, mais
  `_enteteWav(octets, tailleFichier)` reçoit la taille **réelle** du fichier ; les
  durées de surbrillance sont **calculées** (`_dureeWav()`) ;
- **la pause venue d'ailleurs** : `audio.onpause` (posé par `_jouerMorceauColle()`)
  écarte notre propre pause (`_ttsState` déjà `'paused'`) et la fin naturelle du
  morceau (`audio.ended`), remet l'état sur `'paused'`, met à jour l'écran et le
  lecteur du système, puis la boucle de lecture **rend la main**
  (`if (_ttsState === 'paused') break;`) ;
- **ce qui ne se prouve qu'au téléphone** : le comportement écran verrouillé — et
  avant de chercher dans le code, vérifier la **batterie** (encadré plus bas) ;
- *vérifications* : `test_voix/test_lecteur_media.js` (**42 contrôles**),
  `test_voix/test_pause_casque.js` (**8**), `test_voix/test_collage_wav.js`
  (**24**, dont 4 ajoutés le 24/09/2026 pour la pause des sauts de ligne),
  `test_voix/test_ids_ecran.py` (**25** contrôles dans sa section
  « 3 sexies », **190** pour le fichier entier).

**Le problème, tel que Laurent l'a décrit** : « la lecture s'arrête si je
verrouille le téléphone (c'est aléatoire, parfois après quelques secondes,
parfois ça tient longtemps) ; par contre quand l'écran s'éteint tout seul, ça ne
semble pas poser de souci. En Chrome (donc pas la PWA), verrouiller arrête la
lecture immédiatement. »

**Ce que dit le code** (et ce qui explique l'aspect « aléatoire ») : la lecture
est **phrase par phrase**, et un **préchargeur de fond** garde une réserve
d'environ **5-6 minutes** d'audio (`PREFETCH_MAX_AHEAD_CHARS` = 5000 caractères,
fenêtre glissante, 2 requêtes en parallèle). Quand Android suspend le réseau de
la page, la lecture continue **sur la réserve**, puis **s'arrête quand elle est
vide** : c'est donc **l'état de la réserve au moment du verrouillage** qui
décide — d'où « parfois quelques secondes, parfois longtemps ». L'écran qui
s'éteint tout seul, lui, laisse la page au premier plan plus longtemps.

**Trois réponses, livrées ensemble :**

1. **La réserve « à bloc »** (`_prechargementBurst`) : dès que la page passe en
   **arrière-plan** pendant une lecture (`visibilitychange` → `hidden`), le
   plafond de la fenêtre est levé (`PREFETCH_MAX_AHEAD_CHARS_BURST` = 400 000
   caractères : tout le reste du chapitre) et le remplissage est relancé
   immédiatement par un **crochet**, `_pumpCourant` (le `pump` de la session en
   cours ; la session sert de garde-fou, un `pump` périmé ne fait rien). Le
   téléphone remplit donc sa réserve **pendant que le réseau répond encore**.
   **Hors lecture, rien ne se déclenche.**
2. **Le lecteur du système complet** : `_updateMediaSession` habille la
   notification et l'écran verrouillé avec la **couverture du livre** (en URL
   **absolue** — un chemin relatif est refusé), le titre, l'auteur et le
   **chapitre**, et déclare les boutons ▶/⏸ · `previoustrack`/`nexttrack` (la
   phrase) · `seekbackward`/`seekforward` (4 paragraphes) · `seekto` (la barre) ·
   `stop`. `_majPositionMediaSession` envoie la **progression** à chaque phrase,
   sur l'échelle du **chapitre** (position = phrases lues, durée = phrases du
   chapitre), avec deux garde-fous : la position est **bornée** et l'appel est
   **protégé** (`setPositionState` lève une `TypeError` hors bornes, et une barre
   ne doit **jamais** pouvoir casser la lecture). Un vrai lecteur média aux yeux
   d'Android, c'est aussi ce qui l'aide à ne pas endormir la page.
3. **Le lecteur intégré « façon Deezer »** (`#lecteur-modal`) : ouvert en tapant
   la **barre de progression** (qui porte un petit ⤢ pour l'annoncer), il affiche
   la couverture, le titre, l'auteur, le chapitre, **qui parle**, **la phrase en
   cours**, la progression et le compteur. Ses **sept boutons sont des
   télécommandes** de la barre du bas : ils cliquent sur les vrais boutons, donc
   **une seule logique de navigation** existe, et les pas sont forcément les bons
   (◀▶ la phrase, ⏪⏩ 4 paragraphes, ⏮⏭ le chapitre). Il suit l'état réel de la
   lecture (`_majLecteurEtat`, appelé par `setTTSUI`).

4. **Les phrases sont COLLÉES en un seul morceau** (demande de Laurent, le soir) :
   la lecture ne joue plus un fichier par phrase, elle joue **un seul long
   morceau**, fabriqué dans le navigateur en recollant les WAV déjà téléchargés.
   Pourquoi : avec un fichier par phrase, **il n'y a plus de son** pendant la
   préparation de la suivante — et Android **range sa modale de lecture** dès
   qu'il n'y a plus de son. Laurent l'a dit mieux que personne : « c'est comme si
   j'avais une playlist de centaines de morceaux de quelques secondes, et entre
   chaque, elle disparaît ». Avec un seul morceau : **la modale reste affichée**
   (comme pour une vidéo) et le son n'a plus de micro-blanc.
   *Comment c'est possible* : les fichiers du lecteur sont des **WAV** (audio non
   compressé) — vérifié sur 400 fichiers du cache : **399 en 24000 Hz mono
   16 bits** (une voix Piper, en 22050 Hz, ne se colle pas aux autres et termine
   simplement le morceau). Le collage ne **copie rien** (`Blob.slice` pointe sur
   les données d'origine, donc pas de mémoire en plus), la **pause entre
   paragraphes est insérée en silence** dans le morceau, et la surbrillance suit
   grâce à des durées **calculées** (taille du son ÷ débit) et non estimées : le
   piège du 15/09/2026 (curseur qui dérive) ne s'applique donc pas.
   *Filet* : si un format est inattendu, `_collerWav` renvoie `null` et la phrase
   est jouée **seule**, exactement comme avant (`_playBlob`). Le lecteur reste le
   même : même élément `audio`, mêmes arrêts, mêmes sauts.
   *Vérification* : **nouveau** `test_voix/test_collage_wav.js` — et il a servi
   tout de suite : il a attrapé une **taille fausse** dans l'en-tête
   (`_enteteDeBlob` ne lit que les **64 premiers octets** du fichier, et le
   garde-fou « fichier tronqué » en déduisait que la phrase ne durait que
   **0,4 ms** ✗) : le morceau collé aurait annoncé une taille minuscule, donc été
   **inaudible**. Corrigé en transmettant la **taille réelle** du blob
   (`_enteteWav(octets, tailleFichier)`). Leçon : **une taille calculée se teste**,
   sinon elle se découvre à l'oreille.

5. **L'application remet son état en phase avec le lecteur** (demande de Laurent,
   le soir : « quand la lecture est arrêtée, le bouton affiche souvent Pause » et
   « je voudrais pouvoir mettre pause avec le casque, et reprendre la lecture » —
   **les deux ont la MÊME cause**). Quand Android met l'audio en pause **sans
   nous** (appel téléphonique, autre application qui prend le son, système…),
   **aucun événement de fin** n'est envoyé : le lecteur attendait alors pour
   toujours et `_ttsState` restait sur `'playing'` ✗ → le bouton disait « Pause »
   alors que plus rien ne jouait, et le bouton du **casque** envoyait « **pause** »
   au lieu de « **play** » (l'application se croyant déjà en lecture).
   Correctif : `audio.onpause` détecte la pause **venue d'ailleurs** — notre propre
   pause et la fin naturelle d'un morceau (qui déclenche aussi cet événement) sont
   écartées — puis remet l'état sur `'paused'`, met à jour **l'écran** et le
   **lecteur du système**, et **rend la main** (`break` dans la boucle). La reprise
   part du curseur à la pression suivante, et ne repart **jamais** toute seule.
   *Vérification* : **nouveau** `test_voix/test_pause_casque.js` (pause externe
   reconnue, notre pause ignorée, fin naturelle non confondue, écouteur retiré).

**Ce qui reste à prouver** : le comportement au verrouillage ne peut être validé
que **sur le téléphone** — et **avec la PWA installée** (une page d'onglet Chrome
survit beaucoup moins bien qu'une application installée : c'est écrit dans ces
notes depuis le 15/09).

**✅ CAUSE TROUVÉE ET CONFIRMÉE SUR LE TERRAIN (20/09/2026, le soir) — et ce
n'était PAS l'application : l'OPTIMISATION DE BATTERIE d'Android.** Laurent
testait dans **Brave installé**, et la lecture s'arrêtait « après une vingtaine
de secondes » écran verrouillé. Son verdict final, en une phrase :
« **je viens de modifier le réglage de la batterie dans l'appli, ça semble ne
plus couper** » — Brave était sur « **optimisée** », il l'a passé à « **non
restreinte** », et la lecture tient depuis (2 minutes et plus, y compris en
quittant le lecteur et en revenant à l'écran d'accueil). Autrement dit : **Android
endormait le navigateur dès le verrouillage**, et l'application n'y pouvait rien
— c'est un réglage du TÉLÉPHONE, pas du code.

*Ce que sa description a confirmé au passage* : la **notification de lecture
apparaît** (couverture, titre, auteur, boutons) et **s'ouvre en plein écran** au
tap → notre Media Session fonctionne, et c'est bien le « lecteur façon Deezer »
demandé. L'écart entre **l'écran qui s'éteint tout seul** (la page reste au premier
plan → ça joue) et le **verrouillage** (la page passe en arrière-plan → ça
s'arrêtait) collait exactement à cette cause.

⚠️ **À retenir pour la prochaine fois** : avant de chercher dans le code, **vérifier
que le navigateur (et Tailscale) sont en Batterie « Sans restriction »**. C'est la
**première** chose à contrôler, et ça a coûté deux jours de doute. Le réglage se
fait dans **Paramètres Android → Applications → [Brave] → Batterie → Sans
restriction**.

*Fichiers* : `frontend/app.js` (`_prechargementBurst`, `_pumpCourant`,
`limiteFenetre`, `_updateMediaSession`, `_majPositionMediaSession`,
`_urlCouvertureLivre`, `_ouvrirLecteur`, `_fermerLecteur`, `_majLecteurIntegre`,
`_majLecteurEtat`), `frontend/index.html` (`#lecteur-modal`, `#tts-progress-row`
cliquable), `frontend/styles.css`. *Vérifications* :
`test_voix/test_lecteur_media.js` (**42 contrôles**, sans navigateur) et
`test_voix/test_ids_ecran.py` (§ 3 sexies — les identifiants du lecteur, ses
fonctions et ses styles ; le compte des contrôles est tenu par le bloc
« Aujourd'hui » en tête de ce sujet).

### 💾 Cache audio serveur — session du 08/09/2026
La synthèse TTS est déterministe : le même texte (après `_clean_text`), la
même voix, le même `rate` et le même `pitch` produisent toujours le même
audio. Depuis le passage à la lecture phrase par phrase, chaque écoute
re-sollicitait le moteur pour chaque phrase. Un **cache disque** évite de
re-générer un passage déjà synthétisé.

**Module `modules/tts_cache.py`** :
- Dossier `data/tts_cache/` (ignoré par Git), fichiers nommés par
  `sha256(texte_nettoyé + voix + rate + pitch)`, extension `.mp3` pour
  Edge, `.wav` pour Kokoro/Piper.
- **Quota 20 Go** par défaut, réglable via `NIMM_TTS_CACHE_GB` ; purge
  automatique des fichiers les plus anciens (par date) quand le quota est
  dépassé (reciblage à 75 %).
- Écriture **atomique** (fichier temporaire + `os.replace`) : on ne lit
  jamais un fichier à moitié écrit, deux requêtes simultanées sur la même
  clé ne se marchent pas dessus.

**Intégration (`modules/tts.py`)** : le cache est consulté dans
`synthesize_stream` (Edge, par chunk MP3) et dans `synthesize_kokoro` /
`synthesize_piper` (WAV complet), avant même le chargement du modèle — un
passage en cache est renvoyé sans toucher au moteur ni au réseau.

**Effets** : relecture quasi instantanée des chapitres déjà écoutés,
moins d'appels vers Microsoft Edge TTS, et lecture possible sans réseau
pour les passages déjà générés (écran verrouillé inclus).

### ✂️ Rognage des silences de bord — session du 08/09/2026

**Aujourd'hui — l'état actuel en clair** (vérifié contre le code le 23/09/2026) :
- **le rognage d'Edge est le seul fait par FFmpeg** (`modules/audio_trim.py`) :
  seuil de silence **-45 dB**, filtre `silenceremove` appliqué dans les deux sens
  (`areverse`), **0,08 s** de marge en tête et **0,35 s** en queue — et non
  0,15 s : la marge de fin est passée à 0,25 s le 15/09/2026, puis à 0,35 s le
  17/09/2026 (écoute de Kyutai : « le point passe très vite »). Il est appelé
  dans `synthesize_stream`, **avant** la mise en cache — le fichier stocké et
  servi est déjà nettoyé — et en cas d'échec l'audio d'origine est renvoyé ;
- **XTTS rogne dans son service** (`xtts_service/servir_xtts.py`) :
  `rogner_queue()`, `SILENCE_QUEUE_S = 0,25`, seuil `SEUIL_SON = 0,012`, blocs
  d'analyse de 20 ms (`BLOC_ANALYSE_S`) — en numpy, aucune dépendance ajoutée.
  Le service pose un silence de `SILENCE_PHRASE_S = 0,35` **entre deux vraies
  phrases** seulement, jamais à l'intérieur d'une phrase redécoupée ;
- **les deux filets anti-babil de XTTS** gardent leurs bornes : la longueur de
  génération est plafonnée par `tokens_max_morceau()` (`TOKENS_MINIMUM` = 24, soit
  ~1 s, `TOKENS_PLAFOND` = 900, soit ~38 s) et la coupure après un long silence
  utilise `SEUIL_SILENCE_LONG_S` = 0,30 s et `RESIDU_MAX_S` = 0,35 s ;
- **NeuTTS rogne aussi, dans son service**
  (`neutts_service/servir_neutts.py`) : le même `rogner_queue()`, la même marge
  de 0,25 s et le même seuil que XTTS, plus un **filet anti-dérive très large**
  (`duree_max_derivee()` : 3 × la durée plausible + 1 s, plancher de 3 s) que la
  mesure du 16/09/2026 (huit phrases de 4 à 117 caractères) n'a jamais déclenché ;
- **Qwen3-TTS a reçu le même filet anti-dérive le 29/09/2026**, **renforcé le
  01/10/2026** (`qwentts_service/servir_qwentts_cpp.py`) : le plafond d'images
  est **proportionnel au texte** et **borné dur** à `PLAFOND_IMAGES` = **540
  images = 43,2 s** (calcul : `VITESSE_LECTURE` = 15 caractères/s,
  `MARGE_PLAFOND` = 2,5, `DUREE_MINI_ATTENDUE` = 8 s) ; ce plafond est **passé au
  moteur** (`max_new_tokens`), qui ne peut donc plus courir jusqu'à ses 2 048
  images (163,84 s). Une sortie qui **atteint 90 % du plafond** — ou qui dépasse
  2,5 × la durée attendue (`FACTEUR_SUSPECT`) — est jugée **dérivée** : la phrase
  est **relancée coupée en deux** (`couper_en_deux`, au plus près d'une
  ponctuation ; 0,10 s de silence entre les moitiés), parce que c'est la
  **longueur** qui cause la dérive. Une moitié qui dérape **encore** est gardée
  telle quelle et **étiquetée** ; une sortie **vide** est relancée à l'identique
  (`REPRISES` = 2). Tout est dit dans la fenêtre du moteur et dans l'en-tête
  `X-NIMM-Etiquettes` (`derivee`, `coupee_en_deux`, `vide_relancee`,
  `moitie1_derivee`…). *Pourquoi ce jour-là* : Laurent a entendu un
  **gargouillis** en changeant la voix de Lord_ivrogne (livre 35) ; le journal du
  moteur montrait **163,84 s d'audio pour une réplique de 8 jetons**, soit
  **exactement son plafond de 2 048 frames** sans aucun EOS — le texte de
  référence de cette voix est **transcrit** (« le trois **mâles** pharaon » pour
  « le trois-**mâts** le Pharaon »). Vérifié **à froid** par
  `test_voix/test_garde_fou_derive_qwentts.py` (faux moteur, aucun modèle
  chargé) ;
- **le 26/10/2026, le CONTEXTE GLISSANT entre en service** (même idée que Kyutai,
  mais sans jamais réémettre le contexte) : le lecteur envoie les **3 derniers
  mots** de la phrase précédente, le service lit « contexte + phrase » et ne
  livre que la phrase, **coupée dans un silence**. La coupe n'est pas un prorata :
  la mesure sur **25 phrases réelles** (`test_voix/_mesurer_coupe_contexte_qwen.py`)
  a montré que l'estimation au prorata laissait **4 phrases sur 24** commencer par
  la fin du contexte (le moteur pose 0,3 à 0,4 s de silence **au début** de sa
  prise, et c'était ce silence qui était pris pour la frontière). La règle en
  service — **fin du silence initial + temps de parole du contexte**, silence
  franc de **0,25 s** au moins, coupe **60 ms avant sa fin** — donne **0 résidu
  sur 22**, et **3 replis sûrs** (aucun silence franc → la phrase est **refaite
  sans contexte**, étiquette `repli_contexte`) : jamais d'audio douteux.
  `NIMM_QWEN_CONTEXTE=0` remet le comportement d'avant sans toucher au code ; le
  contexte **entre dans la clé du cache** (`modules/tts.py`, clé supplémentaire
  de `tts_cache`, vide pour tous les autres moteurs — donc **aucun cache vidé**).
  Côté lecteur : **rien à changer**, la page envoyait déjà le contexte (3 mots,
  même voix, même paragraphe — les règles du 17/09/2026) ; `main.py` le transmet
  désormais à Qwen comme il le faisait pour Kyutai ;
- **le 25/10/2026, le service Qwen reçoit trois champs d'ESSAI facultatifs**
  (banc de continuité entre les phrases, `test_voix/ECOUTER_LA_CONTINUITE_QWEN.bat`) :
  `graine` (figer le tirage d'une requête ; `-1` = aléatoire, le défaut),
  `temperature` (par requête), et `reference_audio` + `reference_texte` +
  `garder_timbre` (la **voix de référence devient un audio fourni** au lieu de
  l'extrait du catalogue). **Le lecteur ne les envoie jamais** : sans eux, le
  comportement est celui d'avant. `/sante` publie `graine`, ce qui permet au banc
  de **refuser** un service plus ancien qui les ignorerait en silence ; le coût
  de l'empreinte d'une référence revient dans `X-NIMM-Empreinte` (voir
  `qwentts_service/LIRE_MOI.md`) ;
- **le service de Kyutai ne rogne pas ses bords, il règle sa respiration**
  (`kyutai_service/servir_kyutai.py`, `SILENCE_QUEUE_S`) : ajoutée le
  17/09/2026 au soir, **retirée le même soir**, elle vaut donc **0** par défaut
  — le modèle produit déjà la sienne (0,30 à 0,43 s mesurées ; queue **médiane
  de 0,37 s** sur les 300 fichiers du cache le 23/09/2026). **C'est le LECTEUR
  qui rogne cette queue depuis le 23/09/2026** : `modules/audio_queue.py`
  (`QUEUE_GARDEE_S = 0,20`, appelé par `synthesize_kyutai` **avant** la vitesse,
  la hauteur et le niveau — donc avant la mise en cache), et
  `PARAGRAPH_PAUSE_MS` remonte à 600 ms dans le même mouvement — puis à **800 ms**
  le 24/09/2026 au soir, avec la réparation du collage qui la faisait disparaître
  quand un morceau commençait sur un saut de ligne (voir la chronique en fin de
  sujet) ;
- **Kokoro, Piper et Pocket ne rognent rien** : Pocket pare au « quasi-silence »
  des phrases de un ou deux mots en **régénérant** la prise
  (`NIVEAU_MINI = 0,05`, `ESSAIS_MAX = 4`, le meilleur essai gardé) ;
- **la clé du cache audio ne porte pas le rognage** : elle vaut `VERSION_CACHE`
  (`modules/tts_cache.py`, **26** aujourd'hui) + le texte + la voix + la vitesse
  + la hauteur. C'est donc **la version**, incrémentée à la main, qui force un
  nouveau rendu : changer une marge de rognage sans y toucher laisse les phrases
  déjà générées sur l'ancien rendu jusqu'à purge de `data/tts_cache/` ;
- **quatre tests protègent ces filets, et les contrôles sont comptés en les
  lançant** (leçon du 23/09/2026) : `test_voix/test_rogner_queue_xtts.py`
  (**14**), `test_voix/test_borne_babil_xtts.py` (**16**),
  `test_voix/test_rogner_babil_xtts.py` (**11** — 12 était faux) et
  `test_voix/test_neutts_service.py` (**46**). **Aucun des quatre n'est dans la
  liste du lanceur** (`test_voix/lancer_tous_les_tests.py`) : ils ne tournent que
  si on les appelle à la main — le piège du 21/09/2026 ;
- **les outils d'atelier du sujet** : `xtts_service/_mesurer_bords_xtts.py` (la
  mesure d'origine), `test_voix/_inspecter_phrase_xtts.py` (le texte envoyé au
  moteur), `test_voix/_tracer_phrase_cache.py` (le fichier de cache et sa
  durée), `test_voix/_chercher_babil_cache.py` (le balayage d'un livre, avec
  `--purger`), `test_voix/_mesurer_phrases_courtes.py` (les motifs de babil, sur
  de vraies synthèses) et les copies d'écoute `test_voix/ecoute_babil/`.

Les MP3 produits par Edge TTS contiennent ~0,25 s de silence en tête et
~1 s de silence en fin de phrase (pause de fin d'énoncé ajoutée par le
service). En lecture phrase par phrase, ces blancs s'accumulaient (~1,2 s
entre deux phrases) : rythme haché, et surbrillance qui semblait flotter.

`modules/audio_trim.py` rogne ces silences tout en **conservant des
micro-pauses naturelles** (~0,08 s en tête, **0,35 s** en fin aujourd'hui —
0,15 s à l'origine, voir l'état actuel en tête de sujet). Technique :
le binaire `ffmpeg` **déjà embarqué** par le paquet `imageio-ffmpeg`
(installé) avec le filtre `silenceremove` appliqué dans les deux sens —
**aucune dépendance ajoutée**. En cas d'échec quelconque, l'audio original
est renvoyé : la lecture n'est jamais cassée.

Le rognage est appliqué dans `synthesize_stream` (Edge) **avant la mise en
cache** : le fichier stocké et envoyé au client est déjà nettoyé. Les voix
locales Kokoro/Piper (WAV) ont des silences courts et naturels
(0,03-0,25 s mesurés) → non rognées.

**Complément du 15/09/2026 — XTTS v2 est rogné à son tour (même marge).**
Constats d'écoute de Laurent (une heure du Comte de Monte-Cristo) : pauses de
fin de phrase **plus longues** qu'avec Kokoro ou Edge, et encore des
**respirations** en fin de phrase. Mesure sur 19 fichiers réels
(`xtts_service/_mesurer_bords_xtts.py`) : **silence de queue de 0,54 à 0,91 s,
variable d'une phrase à l'autre** (silence de tête négligeable), donc un
espacement **irrégulier** d'une phrase à l'autre — très audible dans les
dialogues. Le rognage se fait **dans le service** (`servir_xtts.py`,
`rogner_queue()`, constante `SILENCE_QUEUE_S = 0,25 s`, en numpy, aucune
dépendance ajoutée), **pas** dans `modules/tts.py` qui est partagé par tous
les moteurs. Mesure après rognage sur les mêmes fichiers : **0,26 s partout**
(0,25 s + arrondi du bloc d'analyse de 20 ms). *Vérification sans moteur* :
`test_voix/test_rogner_queue_xtts.py` (14 contrôles). *À savoir* : les phrases
déjà générées gardent l'ancien rendu jusqu'à purge de `data/tts_cache/` — ce
n'est pas le rognage qui décide de la **clé du cache audio**, mais la version du
prétraitement (`VERSION_CACHE`, voir l'état actuel en tête de sujet).

**Complément du 16/09/2026 — le BABIL sur les phrases courtes (corrigé).**
Constat de Laurent, chapitre 2 du *Chevalier Errant* : après la réplique
« Il y a un bon agneau rôti aux herbes… Que préférez-vous ? », l'Aubergiste
« parle » près de **4 secondes** de bouillie inintelligible. Le texte reçu par
le moteur était **propre** (vérifié : `test_voix/_inspecter_phrase_xtts.py`
montre le découpage et le nettoyage, guillemet fermant retiré) : la cause est le
**moteur lui-même**. XTTS est **auto-régressif** : sur un texte court, il n'a
pas assez de matière pour s'arrêter et **continue d'inventer**.

Mesures (`test_voix/_tracer_phrase_cache.py` et `_chercher_babil_cache.py`,
qui retrouvent l'audio en cache d'une phrase à partir de sa clé SHA-256) :

| Phrase | Texte | Rendu | Attendu |
|---|---|---|---|
| « Que préférez-vous ? » | 19 car. | **9,11 s** | ~1,4 s |
| « — Manger ? » | 10 car. | **8,49 s** | ~0,8 s |
| « Elles sont toutes à Sorbier. » | 28 car. | **6,27 s** | ~2,0 s |

Les **3 seules** phrases fautives du livre sont les plus **courtes**, et le
balayage des **8 autres livres castés** ne trouve **rien** : le défaut est
propre au **clonage XTTS**, jamais aux moteurs Edge/Kokoro/Piper ni à Kyutai.

**Correction** (dans le service, comme le rognage des silences) : la longueur
de génération est **bornée d'après le texte** — `max_new_tokens` calculé par
`tokens_max_morceau()` (14 car./s × 1,8 + 0,6 s de marge, plancher 24 jetons
≈ 1 s, plafond 900 jetons ≈ 38 s) et transmis à la génération HuggingFace par
`inference(**hf_generate_kwargs)`. Un **rognage de secours**
(`rogner_a_duree()`) coupe la fin si le moteur ignore la borne. Bornes obtenues :
19 car. → **3,04 s**, 28 car. → 4,20 s, 250 car. → **32,7 s** : les phrases de
longueur normale ne sont donc jamais contraintes (leur rythme naturel reste
très en deçà).

*À savoir* : les phrases déjà générées **restent baveuses** tant que leur
fichier de cache existe — les 3 fautives du livre 35 ont été **purgées**
(copies d'écoute conservées dans `test_voix/ecoute_babil/`) et seront
régénérées proprement. Le **service doit être redémarré** (le code vit en
mémoire).

*Vérification sans moteur* : `test_voix/test_borne_babil_xtts.py` (**16
contrôles** : bornes, plancher/plafond de jetons, rognage de secours, cas
limites). *Diagnostic* : `_inspecter_phrase_xtts.py` (texte exact envoyé),
`_tracer_phrase_cache.py` (fichier de cache et durée), `_chercher_babil_cache.py`
(balayage d'un livre, avec `--purger` pour supprimer les audios fautifs).

**Second filet le même jour — le petit résidu après un silence.** Deuxième
constat de Laurent : sur `— Non.`, une pause puis un court « babile ». Comme le
moteur était cette fois **allumé**, la mesure est directe :
`test_voix/_mesurer_phrases_courtes.py` demande de **vraies synthèses** au
service et découpe l'audio en segments de parole (blocs de 20 ms, seuil
`SEUIL_SON`). Résultat, motif identique sur les deux cas gênants :

| Phrase | Parole | Silence | Résidu |
|---|---|---|---|
| `Non.` | 0,02-0,28 s | **0,34 s** | 0,62-0,80 s (babil) |
| `…pour la nuit ?` | 0,00-1,82 s | **0,36 s** | 2,18-2,24 s (micro-résidu) |

Le babil est donc **séparé de la phrase par un silence franc** — on peut le
couper **dans le silence**, sans jamais toucher à la parole. C'est le rôle de
`rogner_babil_apres_silence()` (appelée après `rogner_a_duree()` dans
`_lire_un_morceau()`) : s'il existe un silence ≥ `SEUIL_SILENCE_LONG_S`
(0,30 s) suivi d'au plus `RESIDU_MAX_S` (0,35 s) de parole, on coupe à la fin
du segment précédent + la marge de queue habituelle.

Garde-fous : les pauses **internes** d'une phrase sont bien plus courtes
(0,04 s mesurées) et un long silence suivi d'une **vraie** suite de phrase
(> 0,35 s) ne déclenche rien ; audio vide et silence total sont renvoyés tels
quels. *Vérification* : `test_voix/test_rogner_babil_xtts.py` (**11 contrôles**,
sans moteur, sur les motifs mesurés).

*À savoir* : le moteur est **stochastique** — la même phrase donne des durées
différentes d'une synthèse à l'autre (0,93 / 1,07 / 1,11 s observées pour
`Non.`). C'est précisément pourquoi il y a **deux** filets : la borne de
longueur (dérives longues) et la coupure après silence (petits résidus).

**Complément du 23/09/2026 — Kyutai est rogné à son tour (0,20 s), et la pause
entre paragraphes remonte à 600 ms.** Constat d'écoute de Laurent, sur Kyutai :
les pauses « après les points » sont **un peu longues**, et les sauts de ligne
enchaînent **trop rapidement**. Les deux se **cumulent** : le silence entendu
après un point est le silence de queue du moteur ; celui entendu après un saut
de ligne est cette même queue **plus** `PARAGRAPH_PAUSE_MS` (le lecteur). Mesure
du jour (`_essais/_mesurer_bords_cache.py`, **lecture seule**, sur les **300 WAV
du cache** — donc le son réellement servi, sans allumer aucun moteur) : queue
**médiane de 0,37 s**, minimum 0,00 s, maximum **1,15 s**, et **219 fichiers sur
300** au-delà de 0,18 s. C'est la respiration du modèle (0,30 à 0,43 s mesurées
les 17 et 21/09/2026), que **rien ne rognait** : le service de Kyutai ne règle
que sa respiration (`SILENCE_QUEUE_S`, **0** par défaut).

Décision de Laurent : la queue est ramenée à **0,20 s** par
`modules/audio_queue.py` (`QUEUE_GARDEE_S = 0,20`), appelé par
`synthesize_kyutai` **avant** la vitesse, la hauteur et le niveau — donc **avant
la mise en cache**, comme le rognage d'Edge. Il se fait **côté lecteur** et non
dans le service du moteur, pour une raison de méthode : le rognage se **teste à
froid** (`test_voix/test_rogner_queue_kyutai.py`, **18 contrôles** — le Python du
lecteur suffit, aucun moteur, aucune carte graphique). En parallèle,
`PARAGRAPH_PAUSE_MS` passe de **300 à 600 ms** : sans cela, les sauts de ligne
auraient **perdu** de l'air au lieu d'en gagner (0,37 + 0,30 avant ; 0,20 + 0,60
après). Effet à l'oreille : environ **0,20 s après un point** (au lieu de 0,37 s)
et **0,80 s après un saut de ligne** (au lieu de 0,67 s).

*À savoir* : les phrases déjà écoutées gardent l'ancien silence jusqu'à purge du
cache — ici `VERSION_CACHE` a été incrémenté (**18**, voir l'état actuel en tête
de sujet), et le **serveur NIMM doit être redémarré** (`START.bat`). Mesures pour
vérifier : `test_voix/_mesurer_pause_phrases.py` (via le lecteur allumé, moteur
par moteur) et `_essais/_mesurer_bords_cache.py` (à froid, sur le cache).

**Retour d'écoute du 24/09/2026 — le rognage marche, mais il reste une
irrégularité, et sa cause est identifiée.** Laurent : « les pauses ont l'air un
peu aléatoires avec Kyutai, parfois ça enchaîne vite, parfois non ; à l'oreille,
la pause des sauts de ligne et des points est sensiblement identique ». Deux
mesures, toutes deux en lecture seule sur le cache réel :
`_essais/_mesurer_bords_cache.py --recent 304` montre que **203 fichiers sur
303** produits depuis le changement ont une queue **≤ 0,25 s** (médiane
**0,19 s** : le rognage fait donc son travail), mais que **80** gardent **0,45 à
0,80 s** de queue. Le profil de fin (`--profil`) montre, sur l'un d'eux, la
parole qui s'arrête à **0,85 s** de la fin, suivie de **0,7 s de silence quasi
pur** : ce fichier **n'est pas passé par le rognage**. L'explication est donnée
par `_essais/_repartition_moteurs_voix.py` : **les livres mélangent les
moteurs** (**682** personnages en Piper, **203** en Kyutai, **161** en Kokoro,
**78** en Edge, 2 en Pocket), et seuls Kyutai, Edge, XTTS et NeuTTS rognent leur
queue — **Piper, Kokoro et Pocket ne rognent rien**. La variabilité n'est donc
pas du hasard : elle suit la **voix qui parle** (narrateur Kyutai vs réplique en
Piper, dans le même chapitre). Deuxième source, plus discrète : le silence de
**tête** va de 0,00 à **1,77 s** (médiane 0,08 s), et la pause entendue est
`queue + tête`. **Décision de Laurent, même jour : on ne touche à rien pour le
moment** — l'item est ouvert au BACKLOG (priorité 1), avec le remède possible
(brancher `rogner_queue_wav` sur Piper, Kokoro et Pocket), à trancher plus tard.

> **Suite, le soir du 24/09/2026** : ce n'est pas le rognage qui a changé, mais la
> **pause entre paragraphes** — Laurent trouvait les sauts de ligne « encore trop
> rapides » : `PARAGRAPH_PAUSE_MS` passe de 600 à **800 ms**, et un **défaut du
> collage** (`_collerWav`) qui faisait **disparaître** cette pause quand un morceau
> commençait sur un saut de ligne est réparé (voir « Pause entre paragraphes »).
> Le remède ci-dessus (rognage de Piper, Kokoro et Pocket) reste, lui, **à
> trancher**.


---

## 📜 Journal des sessions passées

### 🎬 Pistes ouvertes de la session du 21/08/2026 — déménagées

Les idées ouvertes ce soir-là **vivent maintenant dans `BACKLOG.md`**, qui est la
liste de travail : le **réglage du pitch par personnage** (« Édition du pitch par
personnage dans la fenêtre du casting »), le **regroupement des voix par pays**
(`<optgroup>`), la **surveillance des voix Edge « trop robotiques »** et le
**gard « citation ouverte »** (les tirets de dialogue coupés par un `!` ou un `?`
interne). Retirées le **22/09/2026**, avec l'accord de Laurent, parce qu'elles
n'étaient plus vraies ou plus utiles :
- l'état Git de ce soir-là (4 fichiers non commités — sans objet aujourd'hui) ;
- le compte de voix des menus (« 12 Edge + 54 Kokoro = 66 entrées » : il y en a
  **175** aujourd'hui, et la question du rangement est déjà au BACKLOG) ;
- « Nettoyage de `test_voix/` », note vague jamais traitée ;
- « ✅ Profil Nadia créé » : c'est du **déjà livré**, et ce qui compte — le
  profil — est écrit dans « Profils familiaux » (la base a **3 profils**).

*Le texte d'origine (journal du 21/08/2026) est conservé dans
`ARCHITECTURE.md.bak_avant_demenagement_20260922`.*
### ✅ Validation terrain complète — session du 21/08/2026
Système multi-moteur + Kokoro + gard citation ouverte testés de bout en
bout sur le Tome II du Comte de Monte-Cristo en conditions réelles :
20/20 chapitres analysés avec DeepSeek, 56 voix générées (dont la voix
italienne Kokoro pour Pastrini/Vampa), aucune erreur, écoute réelle
confirmée concluante par Laurent.


### 🎭 Les voix à rôle réservé passent en dernier — 21/11/2026

**Question de Laurent** (mot pour mot) : « *est-ce que les voix, même celles qui ont
un tag Rôle qui n'est pas rempli, peuvent quand même être sélectionnées comme des
voix de personnages par le casting ? La logique que j'aimerais, c'est que la qualité
prime, puis le rôle étranger doit être conditionné au fait qu'un personnage est
explicitement "vu" comme étranger. Un accent qui correspond au personnage.* »

**Ce qui était vrai, et ce qui ne l'était pas.** Un `role` **vide** n'a jamais rien
empêché : `_voix_reservee()` ne réserve une voix que si son rôle est rempli *et*
hors de l'âge visé. Les 68 voix sans rôle du pool automatique sont donc bien
sélectionnables (comportement voulu). Le trou était ailleurs : le **pool par
paliers** (`_pool_par_paliers`, qui compose `DEDICATED_VOICES_F/M`, la liste que
`assign_voices` parcourt quand `par_criteres=False`) ne consultait **pas du tout**
les annotations de rôle, alors que le re-cast **par critères** (`_classement_voix`)
les filtre depuis le 16/09/2026.

**Mesure du 21/11/2026, avant correctif.** Le pool automatique compte **137 voix**,
dont **69 annotées `role=etranger`** et 68 sans rôle. Dans le pool par paliers :
**31 voix de femme** et **33 d'homme** sont des voix étrangères, dont trois voix
Kokoro de femme à **3 étoiles**. Croisement avec la table `voices` : sur trois
livres, **47 rôles dédiés** portaient une voix étrangère — **1** dans *Terrienne*
(Bran, 528 répliques), **40** dans *22/11/63* (Lee Oswald avec une voix allemande,
George de Mohrenschildt avec une voix germanophone), **6** dans *Shantaram*.

**La règle retenue** (choix de Laurent, option « dernier recours ») : les voix dont
le rôle est **`narrateur`, `etranger` ou `secondaire`** ne sortent qu'**après
toutes les autres**, à l'intérieur de chaque genre. Le critère passe **avant** les
paliers d'étoiles : une voix étrangère à 3 étoiles vient après une voix française à
1 étoile. Conséquences :

- **aucune voix n'est retirée du pool** — un livre qui a besoin de plus de voix que
  le pool français les trouve encore (sur *22/11/63*, 91 rôles dédiés : 33 gardent
  une voix étrangère, contre 40 avant) ;
- les voix restent **choisissables à la main** dans la fenêtre du casting (le
  catalogue n'est pas touché) ;
- les rôles d'**âge** (`enfant`, `vieux`) ne sont **pas** concernés : ce sont des
  indications de timbre, pas des exclusions — et aucune voix d'âge n'est
  aujourd'hui dans le pool.

**Simulation sur cinq livres** (mêmes personnages et mêmes comptes de répliques,
sans les voix figées) : 3 personnages changent de voix dans *Terrienne*, 44 dans
*22/11/63*, 38 dans *Shantaram*, 16 dans *Notre-Dame de Paris*, 7 dans le tome 5 de
*Monte-Cristo*. Les étoiles moyennes des rôles dédiés restent stables (3,00 → 3,00 ;
2,56 → 2,53 ; 2,49 → 2,49 ; 2,86 → 2,84 ; 3,00 → 2,96).

**Ce qui reste ouvert** : le pool ne sait pas reconnaître un **personnage** étranger
(les fiches du casting n'ont que `genre` et `age`). Tant que cette donnée n'existe
pas, une voix étrangère ne peut pas être **ouverte volontairement** à un personnage
qui l'est — elle ne sort qu'en dernier recours. C'est l'étape suivante de l'item du
BACKLOG « les voix étrangères qui passent dans le casting ».

**Le piège technique à connaître** : l'appel `_recalculer_pools()` a été **déplacé**
en bas du fichier (après `_role_en_dernier`, `lire_annotations_voix` et
`_jumelle_neutts`). Le laisser à sa place d'origine plantait le module au
chargement — `NameError` — puisque le pool consulte désormais les annotations.

*Copie datée* : `modules/voice_casting.py.bak_avant_roles_en_dernier_20261121`.
*Vérifications* : `test_voix/test_pool_casting.py` (section **1** : l'ordre tient
compte du rôle avant les étoiles ; section **4 bis** nouvelle : les voix réservées
forment un bloc d'un seul tenant en fin de pool) et
`test_voix/test_attribution_criteres.py` — **TOUT EST OK**.

