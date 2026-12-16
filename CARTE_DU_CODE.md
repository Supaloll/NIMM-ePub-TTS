# Carte du code — NIMM ePub

*Une page pour trouver vite **où se trouve une règle**. Ce document ne remplace
ni `ARCHITECTURE.md` (la mémoire technique : comment ça marche et **pourquoi**)
ni `BACKLOG.md` (les décisions, les mesures, ce qui reste à faire) : ici, il n'y
a que **« je cherche quoi → je regarde où »**.*

**Comment lire cette carte.** Chaque repère s'écrit `fichier` → `nom exact du
code` (fonction, route, colonne, identifiant de la page). Ces repères sont
**vérifiés** : `test_voix/test_carte_du_code.py` relit cette page et échoue si un
fichier ou un nom cité n'existe plus. Une règle renommée sans mise à jour de la
carte ne peut donc pas passer inaperçue — et la carte ne peut pas se mettre à
mentir en silence.

**L'ordre de lecture, quand on arrive sans rien savoir :**

1. le haut de `BACKLOG.md`, section **« REPRENDRE ICI »** — ce qui est en cours ou
   tout juste décidé, souvent avec les noms de code et le numéro de ligne ;
2. le **bloc « Aujourd'hui »** en tête du sujet concerné dans `ARCHITECTURE.md`
   (l'état actuel, court et vérifiable) ;
3. **cette carte**, pour aller droit au fichier et à la fonction ;
4. `test_voix/LIRE_MOI.md` pour savoir **quoi lancer** sans rien casser.

---

## 1. Le trajet d'une phrase, de bout en bout

1. **L'EPUB devient des chapitres** : `core/epub_parser.py` → `get_chapters`.
2. **Un chapitre devient des phrases numérotées** : route `main.py` →
   `/api/books/{book_id}/chapter/{chapter_index}`. Le découpage lui-même est
   dans `modules/decoupage.py` → `phrases_avec_positions`. Sa **règle vient du
   livre** : les colonnes `books.decoupe_dialogue` et `books.decoupe_recolle`
   (colonnes de la table `books`), lues une seule fois par `main.py` →
   `_regle_du_livre`.
3. **Qui parle, phrase par phrase** : la table `speaker_attribution`, écrite par
   le **casting** (`main.py` → `/api/books/{book_id}/cast`), lue par la page dans
   `frontend/app.js` → `loadChapter`.
4. **Quelle voix pour cette phrase** : `frontend/app.js` →
   `_voiceForSentence`. C'est **LA règle unique** de la voix : la playlist
   l'appelle pour chaque phrase. Trois voisines à connaître autour d'elle :
   `frontend/app.js` → `_voixDuNarrateur` (la voix du menu du bas : récit,
   petits rôles, incises confiées au narrateur), `frontend/app.js` →
   `_estLecteurUnique` (le mode de lecture du livre, voix multiples ou lecteur
   unique) et `frontend/app.js` → `_cibleDeLaPhrase` (« qui on change » quand on
   change la voix d'une phrase : ce que Laurent change reste ce qu'il entend).
5. **La liste de ce qui sera lu** : `frontend/app.js` → `_buildPlaylist` (une
   unité = une phrase, ou un morceau de phrase ; le découpage en morceaux est
   fait par `frontend/app.js` → `_morceauxDeLaPhrase`, à partir des incises et
   des morceaux décidés).
6. **Le texte part au moteur** : `frontend/app.js` → `_fetchAudio` appelle la
   route `main.py` → `/api/tts`, qui aiguille vers `modules/tts.py` →
   `synthesize_qwen`, `synthesize_kokoro`, `synthesize_piper`,
   `synthesize_kyutai`, `synthesize_xtts`, `synthesize_neutts`,
   `synthesize_pocket`. **Avant** le moteur, le texte est nettoyé par
   `modules/tts.py` → `_clean_text`, qui passe par `modules/nombres.py` →
   `pour_lecture` ; `modules/prononciation.py` → `pour_lecture` ;
   `modules/majuscules.py` → `reduire_majuscules`.
7. **Le son est conservé** : `modules/tts_cache.py` → `get_audio`, `put_audio`.
   La clé du cache porte le texte, la voix, la vitesse, la hauteur et
   `modules/tts_cache.py` → `VERSION_CACHE` : la monter refait toutes les
   phrases déjà écoutées.
8. **La page joue, et suit** : `frontend/app.js` → `_startTTS`, `_stopTTS` ; la
   fenêtre « façon Deezer » se met à jour avec `frontend/app.js` →
   `_majLecteurIntegre`.

## 2. La page (`frontend/app.js`, un seul fichier, ~8 000 lignes)

Tout le code de la page est dans **un fichier**, coupé en **sections annoncées
par un bandeau** (`// ====` suivi du titre en majuscules). Pour les lister avec
leur numéro de ligne sans rien ouvrir d'autre :

```
findstr /N "// ====" frontend\app.js
```

Les repères les plus utiles :

- **entrer dans un livre** : `frontend/app.js` → `openBook` ;
- **charger un chapitre** (phrases, locuteurs, incises, morceaux, carte des POV) :
  `frontend/app.js` → `loadChapter` ;
- **lire** : `frontend/app.js` → `_startTTS`, `_stopTTS`, `_buildPlaylist` ;
- **quelle voix** : `frontend/app.js` → `_voiceForSentence`, `_voixDuNarrateur`,
  `_fichePersonnage`, `_vitesseDeFiche` ;
- **les réglages du livre** (chacun a son bouton dans `#reader-settings`) :
  `frontend/app.js` → `_restaurerVoixNarrateur`, `_restaurerIncises`,
  `_restaurerNarrateurParChapitre`, `_updateMultivoiceBtn`,
  `_basculerModeLecture`, `_majBoutonNarrateurChapitre` ;
- **le panneau « Voir la voix » d'une phrase** : `frontend/app.js` →
  `_openVoicePanel`, `_peindreListeVoixPhrase`, `_choisirVoixPhrase` ;
- **la fenêtre du casting** : `frontend/app.js` → `_openCastModal`,
  `_demanderPartage`, `_ouvrirVoixLibres` ;
- **la fenêtre « Écouter les voix »** : `frontend/app.js` →
  `_ouvrirEcouteurVoix` ;
- **le lecteur intégré** : `frontend/app.js` → `_ouvrirLecteur`,
  `_majLecteurIntegre` ;
- **les vues** (profil, bibliothèque, lecteur, RSVP) : `frontend/app.js` →
  `showView` ; **le tiroir du menu du bas** : `frontend/app.js` →
  `_tiroirLecteurDoitEtreOuvert` ;
- **lecture rapide** : `frontend/app.js` → `openRSVP` ;
- **signets de pré-débug** : `frontend/app.js` → `_majCompteSignets` (la liste et
  le classement vivent dans `modules/signalements.py`).

## 3. Les réglages qui appartiennent au LIVRE

Chacun est une **colonne de la table `books`**, écrite par sa **route** et
affichée par son **bouton** dans la barre du lecteur. Aucun ne touche les
données du casting : ils changent seulement la **façon de lire**.

| Réglage | Colonne | Route (`main.py`) | Bouton (page) |
|---|---|---|---|
| Voix du narrateur | `books.narrator_voice` | `main.py` → `/api/books/{book_id}/narrator` | le menu `frontend/index.html` → `id="voice-select"` |
| Incises lues ou muettes | `books.incises_narrateur` | `main.py` → `/api/books/{book_id}/incises` | `frontend/index.html` → `id="incises-btn"` |
| Narrateur par chapitre | `books.narrateur_par_chapitre` | `main.py` → `/api/books/{book_id}/narrateur_par_chapitre` | `frontend/index.html` → `id="narrateur-chapitre-btn"` |
| Mode de lecture (voix multiples / lecteur unique) | `books.multi_voice_enabled` | `main.py` → `/api/books/{book_id}/multi_voice` | `frontend/index.html` → `id="multivoice-bascule"` |
| Livre casté ou non | `books.cast_status` | `main.py` → `/api/books/{book_id}/cast/status` | le même (`#multivoice-bascule`) |

Piège de vocabulaire, écrit au BACKLOG le 16/12/2026 : **`cast_status` dit
« casté ou non »**, `multi_voice_enabled` dit **comment on lit** (1 = voix
multiples, 0 = lecteur unique). Ne pas confondre les deux.

## 4. La base (`data/nimm_epub.db`)

Toutes les tables sont créées à **un seul endroit** : `main.py` → `init_db`
(plus, pour deux d'entre elles, `modules/pov.py` → `creer_table_surnoms` et
`modules/pov.py` → `creer_table_narrateurs`).

| Table | Ce qu'elle garde |
|---|---|
| `books` | un livre, et **ses réglages de lecture** (voir § 3) + `chapter_words` (poids des chapitres pour la barre de progression) |
| `progress` | où Laurent en est : dernier chapitre, défilement, curseur |
| `users` | les profils familiaux (chaque donnée est filtrée par `user_id`) |
| `voices` | **la voix de chaque personnage** (voix, hauteur, vitesse, genre, nombre de répliques, verrou) |
| `cast_fiche` | la fiche déduite par le casting (nom, genre, âge) |
| `speaker_attribution` | **qui parle**, phrase par phrase (une ligne par phrase) |
| `character_aliases` | les variantes d'un même nom (« Bran » → « Bran Ashelbi ») |
| `pov_narrateurs` | qui raconte chaque chapitre, quand le titre ne le dit pas |
| `pov_surnoms` | à quel personnage du casting correspond un surnom de chapitre |
| `sentence_parts` | les morceaux de phrase lus par quelqu'un d'autre (`modules/morceaux.py`) |
| `corrections_locuteur` | la mémoire des corrections de locuteur (`modules/corrections.py`) |
| `signalements` | les signets de pré-débug posés à l'écoute (`modules/signalements.py`) |
| `bookmarks` | les onglets de lecture |

**Deux réflexes** : vérifier les colonnes avant d'écrire (`PRAGMA table_info(...)`)
plutôt que de les supposer, et **copier la base** avant toute écriture
(`data/nimm_epub.db.bak_avant_<quoi>_<AAAAMMJJ>`).

## 5. Les modules (`modules/` et `core/`)

- **le découpage en phrases** : `modules/decoupage.py` → `phrases_avec_positions` ;
- **les incises de parole** : `modules/incises.py` → `incises_gardees`,
  `retirer_incises` ;
- **ce que le moteur reçoit** : `modules/tts.py` → `_clean_text` (qui appelle
  `modules/nombres.py` → `pour_lecture` ; `modules/prononciation.py` →
  `pour_lecture` ; `modules/majuscules.py` → `reduire_majuscules`) ;
- **le silence des incises muettes** : `modules/silence.py` → `wav_silence` ;
- **le casting** : `modules/voice_casting.py` → `analyze_chapter` (l'IA),
  `modules/voice_casting.py` → `_pool_par_paliers` (le pool de voix par étoiles) ;
- **la passe échanges** (relire les échanges de répliques incohérents) :
  `modules/echanges.py` → `suspects` ; `modules/echanges.py` → `defauts` ;
- **qui raconte (POV)** : `modules/pov.py` → `resoudre_chapitre` ;
  `modules/pov.py` → `carte_du_livre` ;
- **la mémoire** : `modules/corrections.py` → `enregistrer` ;
  `modules/morceaux.py` → `pour_chapitre` ; `modules/signalements.py` →
  `classer` ;
- **les moteurs de voix** : `modules/tts.py` → `synthesize_qwen` ;
  `modules/tts.py` → `synthesize_stream` ; le cache : `modules/tts_cache.py` →
  `get_audio` ; `modules/tts_cache.py` → `purger` ;
- **les services lourds** vivent à part, chacun avec son mode d'emploi :
  `qwen_tts_service/`, `qwentts_service/`, `kyutai_service/`, `xtts_service/`,
  `neutts_service/`, `pocket_tts_service/`.

## 6. Les tests (tous dans `test_voix/`)

- **la batterie complète** : `test_voix/lancer_tous_les_tests.py` (il lance tous
  les `test_*.js` avec Node et les tests Python de sa liste) ;
- **quoi lance quoi** : `test_voix/LIRE_MOI.md` — et `test_voix/test_lire_moi.py`
  vérifie que ce mode d'emploi ne cite que des fichiers qui existent ;
- **les tests JavaScript n'exécutent pas `frontend/app.js`** : ils en
  **extraient** des morceaux. Soit une fonction, par son nom
  (`test_voix/test_lecteur_unique.js` → `extraireFonction`), soit une tranche
  entière prise entre deux bornes (`source.slice(debut, fin)` dans
  `test_voix/test_voix_narrateur_chapitre.js`). **Conséquence à connaître** :
  si une fonction extraite se met à appeler une autre fonction, il faut
  **extraire la seconde aussi** — sinon le test tombe sur un `ReferenceError`.
  C'est arrivé deux fois le 16/12/2026 ;
- **les identifiants de la page** : `test_voix/test_ids_ecran.py` vérifie que
  chaque `getElementById('x')` du code existe dans `frontend/index.html`, et que
  certaines règles de `frontend/styles.css` sont bien là ;
- **les faits écrits dans la doc** : `_verifier_faits_architecture.py` compare
  `ARCHITECTURE.md` au code (nombres annoncés, valeurs de constantes, liste des
  sélecteurs, noms cités). `test_voix/_auditer_documentation.py` relit tous les
  documents et signale les références mortes ;
- **ce qui ne doit jamais partir** : `test_voix/test_pas_de_secrets.py` ;
- **deux tests de RENDU** demandent Playwright (ils mesurent dans un vrai
  navigateur) : `test_voix/test_tiroir_lecteur_rendu.py` et
  `test_voix/test_filtres_rendu.py`.

## 7. Les pièges qui coûtent du temps

1. **La recherche plein dépôt expire.** Sur ce dépôt (BACKLOG 780 Ko,
   ARCHITECTURE 426 Ko, JOURNAL 200 Ko…), l'outil de recherche global a dépassé
   ses 30 secondes. Passer par `findstr /N /I "motif" fichier` (ou `/S` pour un
   dossier) — et se souvenir que **`findstr` n'accepte pas l'alternance `\|`** :
   enchaîner plusieurs recherches, ou passer par Python.
2. **Une nouvelle route ne s'écoute qu'après avoir relancé `START.bat`**
   (le serveur ne se recharge pas tout seul) — et la page se recharge avec
   **Ctrl+F5**.
3. **`frontend/app.js`, `frontend/index.html` ou `frontend/styles.css`
   modifiés → monter `?v=`** dans `frontend/index.html` (une seule valeur pour
   toute la page), sinon le téléphone garde l'ancien fichier en cache.
4. **Un nouvel élément de page doit exister dans `frontend/index.html`** dès que
   le code l'appelle (sinon `test_voix/test_ids_ecran.py` échoue — et l'écran
   resterait mort au chargement).
5. **Avant toute écriture en base : une copie datée**
   (`data/nimm_epub.db.bak_avant_<quoi>_<AAAAMMJJ>`). Un test ne touche
   **jamais** la base vivante : il travaille sur une base **jetable** ou **en
   mémoire** (voir `test_voix/test_lecteur_unique.py`, `test_voix/test_pov_carte.py`).
6. **Une écriture et sa vérification ne partent jamais dans le même appel** :
   la vérification peut lire avant que l'écriture soit finie.
7. **Tout appel payant porte `PAYANT` dans son nom** et refuse de partir sans
   `--je-paie` (`test_voix/_PAYANT_recaster_un_livre.py`).
8. **Les commandes qui dépassent ~25 s partent en tâche de fond** avec leur
   sortie dans un journal, sinon la commande expire et on croit à un échec.
9. **La « copie pour Claude »** se lance en fin de session :
   `python _synchroniser_copie_claude.py` ; la liste de ce qui est copié est
   `copie_pour_Claude_liste.txt` (à compléter quand un document neuf doit partir).
10. **Les règles de travail** (la collaboration, les garde-fous, l'encodage) sont
    dans `.clinerules` : Partie A pour la façon de travailler avec Laurent,
    Partie B pour la technique de ce projet.

## 8. Où lire la suite

- `ARCHITECTURE.md` — **le pourquoi** de chaque pièce, sujet par sujet ; le bloc
  « Aujourd'hui » en tête d'un sujet dit l'état actuel.
- `BACKLOG.md` — les décisions datées, les mesures, et ce qui reste à faire (en
  haut du fichier). Les items livrés sont en bas, dans « Déjà livré ».
- `JOURNAL.md` — le carnet de session (local, hors dépôt).
- `METHODE_DE_TRAVAIL.md` — la boucle de travail de l'atelier.
- `MOTEURS_DE_VOIX.md` — les moteurs de voix et leurs pièges.
- `CONTRIBUER.md` — installer, lancer, les conventions, ce qui n'est jamais
  versionné.
- `test_voix/LIRE_MOI.md` — les outils de l'atelier, et lesquels ne pas lancer
  sans précaution.
