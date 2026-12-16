# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')

import json
import os
import re
import shutil
import sqlite3
import asyncio
import subprocess
import urllib.request
import time
import traceback
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from core.epub_parser import sniff_image_type

# Le module qui compose le pool automatique du casting : il a besoin des notes
# (etoiles) des voix Edge, qui vivent ici meme (FRENCH_VOICES) -- voir l'appel
# definir_voix_edge() juste apres la definition du catalogue.
from modules import voice_casting

# La memoire des corrections de locuteur (08/12/2026) : un journal de ce que
# l'oreille de Laurent a corrige (livre, chapitre, phrase, texte, avant, apres,
# source, date). Le lecteur ne la lit pas : `speaker_attribution` reste la
# reference. Elle garde la TRACE, pour que chaque ecoute serve plus tard.
from modules import corrections as memoire_corrections
from modules import morceaux as memoire_morceaux
# Les SIGNETS DE PRE-DEBUG (12/12/2026) : Laurent marque en écoutant ce qui le
# dérange, et on regarde ensemble à la maison. Sa demande est explicite : « pas
# de correction alors que le lecteur est en route ». Ce module n'écrit donc
# JAMAIS dans les tables de casting ni de lecture.
from modules import signalements as memoire_signalements

# --- Chemins ---
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
LIBRARY_DIR = DATA_DIR / "library"
DB_PATH = DATA_DIR / "nimm_epub.db"
FRONTEND_DIR = BASE_DIR / "frontend"
PIPER_TAGS_PATH = DATA_DIR / "piper_gender_tags.json"
# Ce que Laurent note en ecoutant une voix dans la fenetre « Ecouter les voix »
# (genre entendu, etoiles, remarque). Reglage LOCAL, hors Git : il SURCHARGE
# le catalogue sans le modifier. Reporter ces notes dans le catalogue
# (modules/tts.py) reste une etape volontairement manuelle.
ANNOTATIONS_VOIX_PATH = DATA_DIR / "annotations_voix.json"

DATA_DIR.mkdir(exist_ok=True)
LIBRARY_DIR.mkdir(exist_ok=True)

# Cascade de secours pour les passages qu'un moteur distant REFUSE (filtre de
# contenu). Essayee dans l'ordre (session du 14/09/2026) :
#   1. DeepSeek -- resultat quasi identique a Gemini (97,3 % d'accord, mesure)
#      pour environ 1 centime par chapitre ;
#   2. le moteur local, en tout dernier recours : gratuit, sans filtre de
#      contenu, mais son resultat est inutilisable a l'ecoute (verdict mesure
#      du 14/09/2026) -- mieux vaut cela que rien du tout.
MOTEURS_DE_SECOURS = ["deepseek", "local"]

# --- Voix françaises ---
FRENCH_VOICES = [
    {"id": "fr-FR-VivienneMultilingualNeural", "name": "Vivienne", "region": "France",   "gender": "F", "stars": 3},
    {"id": "fr-FR-DeniseNeural",               "name": "Denise",   "region": "France",   "gender": "F", "stars": 3},
    {"id": "fr-FR-EloiseNeural",               "name": "Eloise",   "region": "France",   "gender": "F", "stars": 2},
    {"id": "fr-FR-HenriNeural",                "name": "Henri",    "region": "France",   "gender": "M", "stars": 3},
    {"id": "fr-FR-RemyMultilingualNeural",      "name": "Remy",     "region": "France",   "gender": "M", "stars": 3},
    {"id": "fr-BE-CharlineNeural",             "name": "Charline", "region": "Belgique", "gender": "F", "stars": 2},
    {"id": "fr-BE-GerardNeural",               "name": "Gerard",   "region": "Belgique", "gender": "M", "stars": 3},
    {"id": "fr-CA-SylvieNeural",               "name": "Sylvie",   "region": "Canada",   "gender": "F", "stars": 2},
    {"id": "fr-CA-AntoineNeural",              "name": "Antoine",  "region": "Canada",   "gender": "M", "stars": 0},
    {"id": "fr-CA-JeanNeural",                 "name": "Jean",     "region": "Canada",   "gender": "M", "stars": 0},
    {"id": "fr-CH-ArianeNeural",               "name": "Ariane",   "region": "Suisse",   "gender": "F", "stars": 3},
    {"id": "fr-CH-FabriceNeural",              "name": "Fabrice",  "region": "Suisse",   "gender": "M", "stars": 0},
]
DEFAULT_VOICE = "fr-CH-ArianeNeural"

# --- Pool automatique du casting : regle des paliers d'etoiles ---
# Decision de Laurent (15/09/2026) : le pool se parcourt par paliers d'etoiles
# (3, puis 2, puis 1) et, dans chaque palier, Edge, puis XTTS v2, puis Kokoro ;
# une voix notee 0 etoile a l'ecoute est ECARTEE du pool (elle reste
# choisissable a la main). Les etoiles des voix Edge vivent dans FRENCH_VOICES
# et nulle part ailleurs : on les transmet une fois au demarrage, pour que le
# report des notes d'ecoute (test_voix/_appliquer_annotations_voix.py) soit la
# seule chose a mettre a jour quand une note change.
voice_casting.definir_voix_edge(FRENCH_VOICES)

# --- Base de données ---
def get_db():
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()

    # --- Profils familiaux ---
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id    INTEGER PRIMARY KEY AUTOINCREMENT,
            name  TEXT NOT NULL
        )
    """)
    existing_users = conn.execute("SELECT COUNT(*) AS n FROM users").fetchone()
    if existing_users["n"] == 0:
        conn.execute("INSERT INTO users (name) VALUES ('Laurent')")
        conn.execute("INSERT INTO users (name) VALUES ('Maya')")

    nadia_exists = conn.execute("SELECT COUNT(*) AS n FROM users WHERE name = 'Nadia'").fetchone()
    if nadia_exists["n"] == 0:
        conn.execute("INSERT INTO users (name) VALUES ('Nadia')")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id                   INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id              INTEGER NOT NULL,
            filename             TEXT NOT NULL,
            title                TEXT,
            author               TEXT,
            cover_path           TEXT,
            date_added           TEXT DEFAULT (datetime('now')),
            multi_voice_enabled  INTEGER DEFAULT 0,
            cast_status          TEXT DEFAULT 'none',
            decoupe_dialogue      INTEGER DEFAULT 0,
            decoupe_recolle       INTEGER DEFAULT 0
        )
    """)
    # Ajout non destructif de la colonne "saga" -- regroupe des tomes
    # d'une meme oeuvre pour partager le casting entre eux (session du
    # 22/08/2026). NULL = livre autonome, comportement inchange.
    books_cols = [r["name"] for r in conn.execute("PRAGMA table_info(books)").fetchall()]
    if "saga" not in books_cols:
        conn.execute("ALTER TABLE books ADD COLUMN saga TEXT DEFAULT NULL")
    # Ajout non destructif de la colonne "narrator_voice" (17/09/2026, demande
    # de Laurent) : la voix du NARRATEUR choisie pour CE livre. Elle n'etait
    # gardee nulle part -- le menu de la page repartait donc de la voix par
    # defaut a chaque rechargement, alors que Laurent n'utilise pas la meme
    # voix pour Monte-Cristo et pour 22/11/63. NULL = voix par defaut.
    if "narrator_voice" not in books_cols:
        conn.execute("ALTER TABLE books ADD COLUMN narrator_voice TEXT DEFAULT NULL")
    # Ajout non destructif de la colonne "incises_narrateur" (22/09/2026, decision
    # de Laurent). Les INCISES DE PAROLE (« , dit-il, », « m'a-t-elle repondu. »)
    # sont soit MUETTES -- retirees du texte parle, comportement historique -- soit
    # LUES PAR LE NARRATEUR. Le bon choix depend du STYLE du livre, et de lui
    # seul : dans Monte-Cristo ce sont des etiquettes redondantes ; dans 22/11/63
    # (« j'ai dit », « m'a-t-il dit ») elles font partie du recit. Mesure du
    # 22/09/2026 (part des incises au « je ») : 0 a 1 % dans les classiques, 25 %
    # dans 22/11/63, 51 % dans Shantaram -- AUCUN seuil automatique ne separe
    # proprement ces livres (22/11/63 serait classe « classique » a tort). D'ou un
    # reglage PAR LIVRE, et un bouton dans le lecteur pour le changer a l'ecoute.
    # 0 = muettes (defaut : aucun livre deja caste ne change de comportement).
    if "incises_narrateur" not in books_cols:
        conn.execute(
            "ALTER TABLE books ADD COLUMN incises_narrateur INTEGER DEFAULT 0")
    # Ajout non destructif de la colonne "narrateur_par_chapitre" (15/10/2026,
    # chantier « le narrateur d'un chapitre est le personnage du chapitre »). Dans
    # une saga comme *Le Trone de Fer*, chaque chapitre est ecrit du point de vue
    # d'un personnage : le narrateur du chapitre EST ce personnage. Quand ce
    # reglage est ALLUME, la narration d'un chapitre est lue par la voix de ce
    # personnage (voir `modules/pov.py`, et `GET /api/books/{id}/pov`) ; quand il
    # n'y a pas de personnage reconnu (prologue, page de garde, surnom non relie),
    # c'est la voix du narrateur du livre qui lit -- comportement d'avant.
    # 0 = un seul narrateur pour tout le livre (defaut) : AUCUN livre deja caste
    # ne change de comportement du seul fait de cette colonne.
    if "narrateur_par_chapitre" not in books_cols:
        conn.execute(
            "ALTER TABLE books ADD COLUMN narrateur_par_chapitre INTEGER DEFAULT 0")
    # Ajout non destructif de la colonne "decoupe_dialogue" (21/09/2026,
    # demande de Laurent) : le livre est en « mode dialogue », ou la NARRATION
    # est separee de la REPLIQUE au decoupage -- le beat (« Richie est
    # intervenu : ») revient au narrateur, et la replique au personnage.
    # 0 = decoupage d'origine : les livres deja castes ne bougent pas d'un
    # caractere, ce qui est indispensable (leurs index de phrases sont
    # enregistres). Voir modules/decoupage.py (REGLE_DIALOGUE).
    if "decoupe_dialogue" not in books_cols:
        conn.execute("ALTER TABLE books ADD COLUMN decoupe_dialogue INTEGER DEFAULT 0")
    # Ajout non destructif de la colonne "decoupe_recolle" (18/11/2026, retour
    # d'un relecteur exterieur, mesure de Laurent) : les morceaux de 3 caracteres
    # ou moins (guillemet fermant isole, « 1. », « Va. », « Il… ») ne sont plus
    # JETES mais RECOLLES a un voisin. Mesure du 18/11/2026 : 9 663 guillemets
    # fermants recuperes sur 18 livres, et 17 livres sur 18 SANS un seul index
    # decale (donc sans migration). 0 = decoupage d'origine : aucun livre deja
    # caste ne bouge d'un caractere. Voir modules/decoupage.py
    # (REGLE_ACTUELLE_RECOLLE, REGLE_DIALOGUE_RECOLLE) et `correspondance()`,
    # qui donne la table ancien index -> nouvel index quand il faut migrer.
    if "decoupe_recolle" not in books_cols:
        conn.execute("ALTER TABLE books ADD COLUMN decoupe_recolle INTEGER DEFAULT 0")
    # Ajout non destructif de la colonne "chapter_words" (08/12/2026, remarque de
    # Laurent : les barres de progression de la bibliotheque faisaient TOUTES la
    # meme longueur, donc elles disaient seulement « livre entame »).
    # Elle garde le nombre de mots de chaque chapitre, a la suite, separes par des
    # virgules : « 1200,3400,... ». C'est ce qui permet de calculer un pourcentage
    # d'avancee SANS rouvrir l'EPUB a chaque affichage de la bibliotheque (mesure
    # du 08/12/2026 : 5,5 s pour les 18 livres). Vide = pas encore rempli : la
    # barre reste alors a zero, et l'outil `_remplir_chapitres_livres.py` remplit.
    if "chapter_words" not in books_cols:
        conn.execute("ALTER TABLE books ADD COLUMN chapter_words TEXT DEFAULT ''")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS progress (
            user_id          INTEGER NOT NULL,
            book_id          INTEGER NOT NULL,
            chapter_index    INTEGER DEFAULT 0,
            scroll_position  INTEGER DEFAULT 0,
            cursor_idx       INTEGER DEFAULT 0,
            last_read        TEXT DEFAULT (datetime('now')),
            PRIMARY KEY (user_id, book_id)
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS voices (
            book_id         INTEGER NOT NULL,
            character_name  TEXT NOT NULL,
            voice_id        TEXT NOT NULL,
            pitch           TEXT NOT NULL,
            genre           TEXT DEFAULT 'H',
            line_count      INTEGER DEFAULT 0,
            PRIMARY KEY (book_id, character_name)
        )
    """)
    # Ajout non destructif de la colonne "rate" (vitesse) si elle n'existe
    # pas encore -- evite de supprimer/recreer la base maintenant qu'elle
    # contient de vraies donnees (bibliotheque, progression de lecture).
    voices_cols = [r["name"] for r in conn.execute("PRAGMA table_info(voices)").fetchall()]
    if "rate" not in voices_cols:
        conn.execute("ALTER TABLE voices ADD COLUMN rate TEXT DEFAULT '+0%'")
    # Verrou manuel par personnage (case "garder" de la fenetre du casting) :
    # un personnage verrouille conserve sa voix lors d'un re-cast, les autres
    # sont redistribues dans le catalogue courant (session du 12/09/2026).
    if "locked" not in voices_cols:
        conn.execute("ALTER TABLE voices ADD COLUMN locked INTEGER DEFAULT 0")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS speaker_attribution (
            book_id         INTEGER NOT NULL,
            chapter_index   INTEGER NOT NULL,
            sentence_idx    INTEGER NOT NULL,
            speaker         TEXT NOT NULL,
            PRIMARY KEY (book_id, chapter_index, sentence_idx)
        )
    """)
    # Memoire des corrections de locuteur (08/12/2026). Table ADDITIVE : elle
    # n'est lue par aucune route du lecteur, elle garde la trace de ce que
    # l'oreille a corrige (avant / apres / source / date), avec la phrase
    # elle-meme pour survivre a un re-decoupage. Voir `modules/corrections.py`.
    memoire_corrections.assurer_table(conn)
    # Les MORCEAUX de phrase (08/12/2026) : la partie d'une phrase qui doit etre
    # lue par quelqu'un d'autre que son locuteur principal (la queue « bouche
    # ouverte » apres une incise, par exemple). Journal additif lui aussi ; le
    # lecteur s'en servira comme des incises. Voir `modules/morceaux.py`.
    memoire_morceaux.assurer_table(conn)
    # Les SIGNETS DE PRE-DEBUG (12/12/2026) : la table ou Laurent pose ce qui l'a
    # derange en ecoutant. AUCUNE route de lecture ne la lit : marquer ne change
    # pas un mot de ce qu'il entend (« pas de correction alors que le lecteur est
    # en route », sa demande du jour). Voir `modules/signalements.py`.
    memoire_signalements.assurer_table(conn)
    # Regroupement d'alias : "ces noms designent la meme personne"
    # (session du 12/09/2026). Le nom principal garde sa fiche ; chaque
    # alias garde sa propre ligne de voix (donc sa voix reste modifiable
    # independamment), mais partage la meme voix de base au moment du
    # regroupement. Table purement descriptive : aucun nom n'est supprime.
    conn.execute("""
        CREATE TABLE IF NOT EXISTS character_aliases (
            book_id         INTEGER NOT NULL,
            alias_name      TEXT NOT NULL,
            canonical_name  TEXT NOT NULL,
            PRIMARY KEY (book_id, alias_name)
        )
    """)
    # Fiche de personnages memorisee au fil de l'analyse multi-voix
    # (session du 13/09/2026). Sans elle, une analyse interrompue en cours
    # de route obligeait a tout refaire -- et donc a tout repayer -- depuis
    # le premier chapitre. Avec elle, la reprise retrouve la fiche exacte
    # du dernier chapitre analyse et repart de la, sans rien recalculer.
    conn.execute("""
        CREATE TABLE IF NOT EXISTS cast_fiche (
            book_id         INTEGER NOT NULL,
            character_name  TEXT NOT NULL,
            genre           TEXT DEFAULT 'H',
            age             TEXT DEFAULT 'adulte',
            PRIMARY KEY (book_id, character_name)
        )
    """)
    # Au demarrage du serveur, aucun traitement IA ne peut etre en cours :
    # les taches de fond ne survivent pas a un arret du programme. Un livre
    # laisse en 'processing' par un arret en pleine analyse resterait sinon
    # bloque pour toujours (le bouton refuserait de relancer). On le repasse
    # en 'error' : la reprise repartira du premier chapitre manquant, sans
    # rien recalculer (session du 13/09/2026).
    # --- Onglets (marque-pages) de lecture (demande de Laurent, 19/09/2026) ---
    # `progress` ne garde QU'UN endroit par livre (le dernier visite) : Laurent
    # veut pouvoir poser PLUSIEURS marques lui-meme pendant l'ecoute, et
    # retrouver chacune d'un clic. Chaque profil a les siennes.
    conn.execute("""
        CREATE TABLE IF NOT EXISTS bookmarks (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id       INTEGER NOT NULL,
            book_id       INTEGER NOT NULL,
            chapter_index INTEGER DEFAULT 0,
            cursor_idx    INTEGER DEFAULT 0,
            label         TEXT DEFAULT '',
            created_at    TEXT DEFAULT (datetime('now'))
        )
    """)
    # --- Table des SURNOMS de POV (15/10/2026) ---
    # Un titre de chapitre peut porter un SURNOM et non un prenom (« LE PROPHETE »,
    # « LE NOYE », « SCHLINGUE », « Le lord perdu »), et le texte ne le donne pas
    # toujours : d'ou une TABLE, ecrite une fois, qui dit a quel personnage du
    # CASTING chaque surnom correspond. SA DEFINITION VIT AILLEURS, avec la regle qui
    # la lit (`modules/pov.py`, `creer_table_surnoms`) : l'outil de l'atelier qui
    # remplit la table la cree par la MEME fonction, il n'y a donc qu'une seule
    # definition et aucune derive possible. La table est VIDE au depart : aucun livre
    # ne change de comportement du seul fait de sa creation.
    from modules.pov import creer_table_surnoms
    creer_table_surnoms(conn)
    # --- Table des NARRATEURS DE CHAPITRE (14/12/2026) ---
    # Quand le titre d'un chapitre ne dit PAS qui raconte (les chapitres de
    # *Terrienne* s'appellent « Chapitre N »), la regle du titre et de la
    # premiere ligne n'a rien a se mettre sous la dent. Cette table dit, chapitre
    # par chapitre, qui raconte : le nom d'un personnage du CASTING, ou `externe`
    # (le narrateur du livre, celui du menu). Sa definition vit avec la regle qui
    # la lit (`modules/pov.py`, `creer_table_narrateurs`) : une seule definition,
    # donc aucune derive possible. La table est VIDE au depart : aucun livre ne
    # change de comportement du seul fait de sa creation.
    from modules.pov import creer_table_narrateurs
    creer_table_narrateurs(conn)
    conn.execute("UPDATE books SET cast_status = 'error' WHERE cast_status LIKE 'processing%'")
    conn.commit()
    conn.close()

# --- Démarrage ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    # KOKORO N'EST PLUS PRECHARGE AU DEMARRAGE (29/09/2026, demande de Laurent :
    # « debrancher Kokoro et Kyutai du demarrage, on ne garde que les moteurs
    # dont j'ai besoin »). Kokoro est un moteur INTERNE (aucune fenetre, aucun
    # service a part) : le precharger ne faisait qu'occuper ~357 Mo de memoire
    # (kokoro-v1.0.onnx 310 Mo + voices-v1.0.bin 47 Mo) et quelques secondes de
    # processeur a chaque lancement du lecteur.
    # RIEN N'EST PERDU : `synthesize_kokoro` charge lui-meme le modele a la
    # PREMIERE phrase Kokoro (modules/tts.py, « if not _kokoro_ready :
    # _load_kokoro() »), une seule fois. Le premier personnage Kokoro d'un
    # chapitre met donc quelques secondes de plus -- puis plus jamais.
    # POUR REVENIR EN ARRIERE : retirer le « # » de ensure_kokoro_loaded()
    # ci-dessous (la fonction est restee dans modules/tts.py), ou reprendre le
    # fichier main.py.bak_avant_debrancher_kokoro_20260929.
    from modules.tts import ensure_kokoro_loaded, ensure_piper_loaded
    # ensure_kokoro_loaded()
    ensure_piper_loaded()
    # Le lecteur VEILLE SUR POCKET TTS (21/09/2026, panne constatee par
    # Laurent) : ce moteur s'endort tout seul apres 3 h sans phrase, et comme le
    # casting ne propose que les voix ECOUTABLES TOUT DE SUITE, ses 18 voix
    # disparaissaient des menus -- sans aucun moyen de les rallumer depuis le
    # telephone. Voir _veiller_moteurs : une ronde discrete, toutes les 30 s.
    tache_veilleur = asyncio.create_task(_veiller_moteurs())
    print("NIMM ePub demarre sur http://0.0.0.0:8081")
    yield
    tache_veilleur.cancel()

app = FastAPI(lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.middleware("http")
async def no_cache_api(request, call_next):
    """Empeche tout navigateur de mettre en cache les reponses de l'API,
    quelle que soit la route -- evite les soucis de donnees perimees
    (titres, couvertures, statut du cast...) constates sur Firefox mobile."""
    response = await call_next(request)
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response

# --- Modèles Pydantic ---
class ProgressData(BaseModel):
    chapter_index: int
    scroll_position: int
    cursor_idx: int = 0

class BookmarkData(BaseModel):
    """Un onglet de lecture : ou il est, et comment le reconnaitre a l'oeil."""
    chapter_index: int = 0
    cursor_idx: int = 0
    label: str = ""

class SignalementData(BaseModel):
    """Un signet de PRE-DEBUG : ou l'on etait, ce qu'on a entendu, et pourquoi.

    Tous les champs sont facultatifs sauf la position : le geste du volant
    n'envoie QUE le chapitre et la phrase ; le motif et la note se donnent a
    l'arret, depuis la liste (voir `modules/signalements.py`).
    """
    chapter_index: int = 0
    sentence_idx: int = 0
    motif: str = ""
    texte: str = ""
    voix: str = ""
    mot: str = ""
    graphie: str = ""
    note: str = ""

class SignalementClassement(BaseModel):
    """Le classement d'un signet, a l'arret. `None` = ne pas y toucher."""
    motif: "str | None" = None
    mot: "str | None" = None
    graphie: "str | None" = None
    note: "str | None" = None
    statut: "str | None" = None

# --- Vocabulaire d'un livre (les MAJUSCULES, demande de Laurent, 19/09/2026) ---
# Pour remettre en casse normale les mots ecrits TOUT EN MAJUSCULES, il faut
# savoir lesquels sont des mots du livre : un mot que le livre ecrit AUSSI en
# casse normale est un mot de la langue (« DE » et « de », « JIM » et « Jim ») ;
# un mot qui n'apparait jamais autrement est un SIGLE (« JFK », « FBI ») et
# reste tel quel -- c'est voulu, le moteur l'epelle.
# Le vocabulaire est construit UNE fois par livre, puis garde en memoire.
# Mesure du 19/09/2026 : moins d'une seconde, meme sur 25 000 phrases (0,8 s pour
# 22/11/63) -- donc aucun risque de faire attendre la lecture.
_VOCABULAIRES = {}


def _vocabulaire_du_livre(book_id: int) -> dict:
    """Les mots d'un livre ecrits en casse normale (construits une seule fois).

    Renvoie {mot_en_minuscules: forme_canonique}, par exemple
    {'de': 'de', 'bastille': 'Bastille', 'jim': 'Jim'}.
    """
    if not book_id:
        return {}
    connu = _VOCABULAIRES.get(book_id)
    if connu is not None:
        return connu
    from core.epub_parser import get_chapters
    from modules.majuscules import enrichir_vocabulaire
    conn = get_db()
    book = conn.execute("SELECT filename FROM books WHERE id = ?",
                        (book_id,)).fetchone()
    conn.close()
    vocabulaire = {}
    if book:
        try:
            for chapitre in get_chapters(str(LIBRARY_DIR / book["filename"])):
                enrichir_vocabulaire(chapitre["text"], vocabulaire)
        except Exception as erreur:            # livre illisible : on continue
            print("Vocabulaire du livre %s indisponible : %s" % (book_id, erreur))
    _VOCABULAIRES[book_id] = vocabulaire
    return vocabulaire


class TTSRequest(BaseModel):
    text: str
    voice: str = DEFAULT_VOICE
    rate: str = "+0%"
    pitch: str = "+0Hz"
    # Fin de la phrase PRECEDENTE (facultatif) : donnee au moteur Kyutai pour
    # qu'il ne demarre pas a froid (idee de Laurent, 17/09/2026). Ignoree par
    # les autres moteurs.
    context: str = ""
    # Livre en cours de lecture (facultatif) : sert a corriger les mots TOUT EN
    # MAJUSCULES avec le vocabulaire de CE livre (demande de Laurent,
    # 19/09/2026). Sans lui, le nettoyage garde son comportement d'avant.
    book_id: int = 0
    # La piece envoyee EST une incise de parole, et elle doit etre LUE (decision de
    # Laurent, 22/09/2026 : « incises lues par le narrateur »). Sans ce drapeau,
    # le serveur la rendrait MUETTE : un texte qui n'est qu'une incise
    # (« , dit-il. ») est remplace par un court silence (voir `_est_incise_seule`).
    # Le lecteur ne l'envoie que pour les morceaux qu'il confie au narrateur.
    incise_a_lire: bool = False

class VoiceUpdateRequest(BaseModel):
    character_name: str
    voice_id: str
    rate: str = "+0%"
    pitch: str = "+0Hz"

class VoiceLockRequest(BaseModel):
    character_name: str
    locked: bool

class AliasDetachRequest(BaseModel):
    alias_name: str

class AliasGroupRequest(BaseModel):
    alias_name: str
    canonical_name: str

class SagaUpdateRequest(BaseModel):
    saga: str

# ==============================================================
# ROUTES
# ==============================================================

@app.get("/")
async def index():
    return FileResponse(
        str(FRONTEND_DIR / "index.html"),
        headers={"Cache-Control": "no-store"}
    )

@app.get("/sw.js")
async def service_worker():
    return FileResponse(
        str(FRONTEND_DIR / "sw.js"),
        media_type="application/javascript",
        headers={"Service-Worker-Allowed": "/", "Cache-Control": "no-cache"},
    )

@app.get("/api/voices")
async def get_voices():
    from modules.tts import (KOKORO_VOICES, PIPER_VOICES, KYUTAI_VOICES,
                             XTTS_VOICES, NEUTTS_VOICES, POCKET_VOICES,
                             QWEN_VOICES)
    # Seules les voix ECOUTABLES TOUT DE SUITE sont proposees (14/09/2026,
    # demande de Laurent). Edge, Kokoro et Piper le sont toujours ; les voix
    # Kyutai, XTTS v2, NeuTTS et Pocket TTS seulement si LEUR moteur est
    # ALLUME ET PRET. Sinon on pouvait en choisir une moteur eteint et ne le
    # decouvrir qu'en plein chapitre. Voir /api/moteurs pour l'etat affiche.
    etat = etat_moteurs_voix()
    # KOKORO N'EST PLUS PROPOSE (29/09/2026, demande de Laurent : « il faudrait
    # debrancher Kokoro, sinon je vais me retrouver avec des doublons »).
    # POURQUOI : les 94 voix Kokoro portent EXACTEMENT le meme identifiant que 94
    # des 157 voix Qwen (`kokoro:af_nicole` et `qwen:af_nicole` : meme extrait,
    # donc meme timbre et meme prenom). Les menus proposaient donc les memes
    # prenoms DEUX FOIS, et il fallait se souvenir lequel etait le bon.
    # CE QUI N'EST PAS TOUCHE : le CATALOGUE complet (`/api/voix_catalogue`), qui
    # sert a NOMMER un personnage deja caste en `kokoro:`, et le moteur Kokoro
    # lui-meme (chargement a la demande, plus de prechargement depuis le meme
    # jour) : aucun livre deja caste ne perd sa voix.
    # POUR LES REMETTRE : ecrire `+ KOKORO_VOICES` ci-dessous, comme avant.
    voix = FRENCH_VOICES + PIPER_VOICES
    if _moteur_voix_pret(etat, "kyutai"):
        voix = voix + KYUTAI_VOICES
    if _moteur_voix_pret(etat, "xtts"):
        voix = voix + XTTS_VOICES
    if _moteur_voix_pret(etat, "neutts"):
        voix = voix + NEUTTS_VOICES
    # Pocket TTS (21/09/2026) : lui aussi n'est propose que si son service
    # repond -- mais il n'a pas besoin d'etre allume a la main, START.bat s'en
    # charge (et il cohabite avec tous les autres).
    if _moteur_voix_pret(etat, "pocket"):
        voix = voix + POCKET_VOICES
    # Qwen3-TTS (26/09/2026) : moteur LOURD, comme Kyutai : ses voix ne sont
    # proposees que si son service est allume ET pret.
    if _moteur_voix_pret(etat, "qwen"):
        voix = voix + QWEN_VOICES
    return voix

@app.get("/api/voix_catalogue")
async def get_voix_catalogue():
    """TOUTES les voix du catalogue, moteurs eteints compris.

    A ne pas confondre avec /api/voices, qui ne propose que les voix ECOUTABLES
    TOUT DE SUITE (decision de Laurent du 14/09/2026). Celle-ci sert a NOMMER :
    une voix deja attribuee a un personnage doit s'afficher
    « Alphonse — France (XTTS) », jamais « xtts:cml9804 ».

    Pourquoi (constat de Laurent, 15/09/2026, apres un re-cast d'un roman contemporain) :
    la fenetre du casting affichait l'identifiant brut des voix XTTS. Cause :
    la liste des voix proposees ne contient les XTTS que si LEUR MOTEUR EST
    PRET, et cette liste peut dater d'avant l'allumage du moteur. Le catalogue
    complet, lui, est toujours joignable.

    Chaque voix porte `famille` (edge, kokoro, piper, kyutai, xtts) et `dispo`
    (lisible tout de suite, ou non).
    """
    from modules.tts import (KOKORO_VOICES, PIPER_VOICES, KYUTAI_VOICES,
                             XTTS_VOICES, NEUTTS_VOICES, POCKET_VOICES,
                             QWEN_VOICES)
    etat = etat_moteurs_voix()
    dispo = {"kyutai": _moteur_voix_pret(etat, "kyutai"),
             "xtts": _moteur_voix_pret(etat, "xtts"),
             "neutts": _moteur_voix_pret(etat, "neutts"),
             "qwen": _moteur_voix_pret(etat, "qwen"),
             "pocket": _moteur_voix_pret(etat, "pocket")}

    def _famille(identifiant: str) -> str:
        return identifiant.split(":")[0] if ":" in identifiant else "edge"

    voix = (FRENCH_VOICES + KOKORO_VOICES + PIPER_VOICES + KYUTAI_VOICES
            + XTTS_VOICES + NEUTTS_VOICES + POCKET_VOICES + QWEN_VOICES)
    return [{**v, "famille": _famille(v["id"]),
             "dispo": dispo.get(_famille(v["id"]), True)} for v in voix]


@app.get("/api/moteurs")
async def get_moteurs():
    """Etat des moteurs de voix lourds : Kyutai (8082), XTTS v2 (8083).

    Sert au voyant affiche sous les reglages du lecteur : sans lui, l'absence
    des voix d'un moteur eteint ressemblerait a un bug, et un moteur encore en
    train de charger son modele ressemblerait a une panne. Depuis le
    21/09/2026, chaque moteur porte aussi `cohabite` (il vit avec les autres,
    comme Pocket TTS sur le processeur) et `attendu` (il DEVRAIT tourner
    maintenant) : le voyant ne parle que de ceux-la.
    """
    return etat_moteurs_voix()


@app.post("/api/moteurs/relancer")
async def relancer_moteurs():
    """Rallume les moteurs qui DEVRAIENT tourner -- sans jamais en eteindre un.

    Demande de Laurent (21/09/2026) : « si quelque chose cloche, je peux le
    relancer depuis l'application ». Les deux cas reels :
      - Pocket TTS s'endort tout seul, et comme le casting ne propose que les
        voix ECOUTABLES TOUT DE SUITE, ses 18 voix disparaissent des menus --
        donc impossible de les rallumer en les demandant (c'est le veilleur qui
        s'en charge, mais ce bouton permet aussi de le faire a la main) ;
      - un moteur a plante, ou Laurent a ferme sa fenetre.

    Le moteur LOURD passe par `basculer_moteur_voix`, qui n'en laisse qu'un seul
    (la regle de la carte graphique) ; Pocket TTS, lui, cohabite.
    """
    messages = []

    # 1. Pocket TTS : il tourne sur le processeur, donc il est TOUJOURS attendu.
    resultat = await asyncio.to_thread(_assurer_pocket_vivant, True)
    if resultat.get("message"):
        messages.append(resultat["message"])

    # 2. Le moteur LOURD retenu (data/moteur_voix.txt) : un seul a la fois.
    retenu = _moteur_lourd_retenu()
    etat = await asyncio.to_thread(etat_moteurs_voix, True)
    if retenu and not (etat.get(retenu) or {}).get("pret"):
        bascule = await asyncio.to_thread(basculer_moteur_voix, retenu)
        nom = MOTEURS_VOIX[retenu]["nom"]
        messages.append(nom + " : " + str(bascule.get("message")))
        if not bascule.get("ok"):
            raise HTTPException(
                status_code=400,
                detail="{} ; {}".format(" ; ".join(messages),
                                        "pour voir l'erreur, lance son lanceur "
                                        "sur le PC"))

    if not messages:
        messages.append("rien a relancer : tout tourne")
    return {"ok": True, "message": " ; ".join(messages),
            "etat": etat_moteurs_voix(force=True)}


@app.post("/api/serveur/redemarrer")
async def redemarrer_serveur():
    """Relance START.bat -- le geste « je repars de zero », depuis l'application.

    Demande de Laurent (21/09/2026). Ce que fait START.bat, exactement comme un
    double-clic sur le PC : il ARRETE le serveur qui ecoute sur 8081 (donc celui
    qui repond a cette requete) puis en demarre un neuf, avec le code a jour.
    La page perd donc sa connexion une quinzaine de secondes -- elle est prevue
    pour : elle affiche un voile et se recharge des que le serveur repond.

    On repond D'ABORD, et START.bat part 1,5 s plus tard (voir
    `_lancer_start_bat_apres_reponse`) : sinon le serveur serait tue avant
    d'avoir envoye sa reponse, et la page croirait a un echec.
    """
    if not START_BAT_PATH.exists():
        raise HTTPException(status_code=404,
                            detail="START.bat est introuvable : relance depuis le PC")
    if _redemarrage_en_cours["demande"]:
        return {"ok": True, "message": "redemarrage deja demande"}
    _redemarrage_en_cours["demande"] = True
    asyncio.create_task(_lancer_start_bat_apres_reponse())
    return {"ok": True, "message": "NIMM ePub redemarre : la page se rechargera "
                                   "toute seule"}


class BasculeMoteurRequest(BaseModel):
    moteur: str        # "xtts", "kyutai" ou "aucun"


@app.post("/api/moteur/basculer")
async def basculer_moteur(request: BasculeMoteurRequest):
    """Allume UN moteur de voix et eteint l'AUTRE -- jamais les deux.

    Appelee par le bouton de bascule du lecteur (le voyant « Voix de
    personnages », sous les reglages). Elle note aussi le choix dans
    data/moteur_voix.txt, pour que START.bat rallume le MEME moteur au prochain
    demarrage. Renvoie l'etat frais des moteurs, pour que le voyant se mette a
    jour tout de suite (sans attendre les 5 s de memoire du serveur).
    """
    resultat = basculer_moteur_voix(request.moteur)
    if not resultat.get("ok"):
        raise HTTPException(status_code=400, detail=resultat.get("message"))
    return resultat


# --- Cache audio : etat et purge a la main (demande de Laurent, 18/09/2026) ---
# Le cache se purge deja tout seul par quota (2 Go, modules/tts_cache.py) et par
# VERSION_CACHE, mais Laurent n'avait AUCUN moyen de le vider a la main -- et
# c'est exactement ce qui manque quand on doute d'un rendu (le 18/09/2026, il a
# fallu vider le dossier a la main). Le cache est REGENERABLE : c'est de l'audio
# deja synthetise, le moteur le refera a l'identique.

@app.get("/api/cache_audio")
async def get_cache_audio():
    """Taille du cache audio, quota et nombre de fichiers. LECTURE SEULE.

    Sert au bouton « 🧹 Vider le cache » du lecteur, qui affiche le compte.
    """
    from modules import tts_cache
    return tts_cache.stats()


@app.post("/api/cache_audio/vider")
async def vider_cache_audio():
    """Vide le cache audio et dit ce qui a ete libere.

    Sans danger pour les donnees : le cache ne contient que de l'audio deja
    synthetise (regenerable). Seule consequence : la premiere ecoute d'un
    passage deja lu redemandera le calcul au moteur.
    """
    from modules import tts_cache
    return tts_cache.purger()

# --- Annotations des voix (fenetre « Ecouter les voix », 14/09/2026) ---
# Permet d'ecouter n'importe quelle voix disponible et de la noter SANS
# toucher au catalogue : c'est ce qui remplace les lots d'ecoute par fichiers.
# Le fichier de notes est local (data/annotations_voix.json, hors Git).
#
# Depuis le 16/09/2026 (demande de Laurent), les annotations ne sont plus
# seulement du texte libre : elles comportent des CRITERES FIXES, choisis dans
# des listes fermees (age, timbre, debit, accent, registre, role). Objectif :
# des annotations calibrees, que l'attribution automatique des voix pourra lire
# plus tard. La remarque libre reste disponible pour les nuances.
#
# Les listes ci-dessous sont la SEULE source de verite : elles sont servies a
# la page par GET /api/annotations_voix/criteres, donc une valeur ajoutee ici
# apparait aussitot dans les menus du lecteur (aucune liste a tenir en double).
# Chaque entree : (cle technique, libelle affiche, [(valeur, libelle), ...]).
# Depuis le 20/09/2026, la page ecrit devant chaque menu un libelle COURT
# (`_libelleCourtCritere`, frontend/app.js : « Âge », « Timbre », « Débit »...)
# et garde ce libelle-ci en INFOBULLE -- les deux se completent, aucune liste a
# tenir en double cote serveur.
CRITERES_VOIX = [
    # QUATRE ages depuis le 21/09/2026 (demande de Laurent : « On retire mur sur
    # les voix. On garde juste enfant ; jeune ; adulte ; vieux »). La valeur
    # « mur » disparait donc de cette liste, et les **73 voix** qui la portaient
    # ont ete migrees vers « adulte » (data/annotations_voix.json, copie datée
    # `...bak_avant_4_ages_20260921_1904`) : sans cette migration, ce controle
    # aurait refuse d'enregistrer la moindre modification sur ces fiches, car il
    # rejette toute valeur hors liste.
    # Cette liste sert DEUX choses, et c'est voulu (une seule source de verite) :
    # les menus d'annotation de la fenetre « Ecouter les voix », et les boutons
    # de filtre de la fenetre du casting.
    ("age", "Âge perçu", [
        ("enfant", "enfant"), ("jeune", "jeune"), ("adulte", "adulte"),
        ("vieux", "vieux"),
    ]),
    # « tres grave » et « tres aigu » ajoutes le 19/09/2026 (demande de
    # Laurent) : ses notes couvraient trois hauteurs (grave / medium / aigu),
    # mais les deux EXTREMES manquaient pour ranger les voix qui sortent de
    # l'echelle. Les trois anciennes valeurs restent, ainsi que les trois
    # textures (rocailleux, cristallin, voile) : 250 voix sont deja annotees
    # avec, dont 26 en texture -- retirer une valeur perdrait ces notes.
    ("timbre", "Timbre", [
        ("tres_grave", "très grave"), ("grave", "grave"),
        ("medium", "médium"), ("aigu", "aigu"), ("tres_aigu", "très aigu"),
        ("rocailleux", "rocailleux"), ("cristallin", "cristallin"),
        ("voile", "voilé"),
    ]),
    ("debit", "Débit", [
        ("lent", "lent"), ("pose", "posé"), ("normal", "normal"),
        ("vif", "vif"),
    ]),
    # « asiatique » et « hindou » ajoutes le 19/10/2026 (demande de Laurent :
    # « il faudrait aussi ajouter dans accent ce qu'on a deja en voix,
    # asiatique et hindou »). Ils servent a TAGUER une voix dont l'accent ne se
    # lit pas dans sa region : le drapeau du libelle vient alors de
    # `DRAPEAUX_PAR_MOT` (frontend/app.js) -- 🇮🇳 pour « hindou », et le globe
    # Asie pour « asiatique », qui n'est pas un pays. « autre » et le role
    # « etranger » affichent le globe quand aucun pays plus precis n'est connu.
    ("accent", "Accent", [
        ("neutre", "neutre"), ("paysan", "paysan"), ("canadien", "canadien"),
        ("anglais", "anglais"), ("allemand", "allemand"),
        ("espagnol", "espagnol"), ("italien", "italien"),
        ("asiatique", "asiatique"), ("hindou", "hindou"),
        ("autre", "autre"),
    ]),
    ("registre", "Registre", [
        ("noble", "noble"), ("neutre", "neutre"), ("populaire", "populaire"),
        ("savant", "savant"),
    ]),
    ("role", "Rôle réservé", [
        ("narrateur", "narrateur"), ("enfant", "enfant"), ("vieux", "vieux"),
        ("etranger", "étranger"), ("secondaire", "secondaire"),
    ]),
]
CRITERES_VOIX_CLES = [cle for cle, _, _ in CRITERES_VOIX]
CRITERES_VOIX_VALEURS = {cle: [v for v, _ in valeurs]
                         for cle, _, valeurs in CRITERES_VOIX}


def _lire_annotations_voix() -> dict:
    if ANNOTATIONS_VOIX_PATH.exists():
        try:
            donnees = json.loads(ANNOTATIONS_VOIX_PATH.read_text(encoding="utf-8"))
            return donnees if isinstance(donnees, dict) else {}
        except Exception:
            return {}
    return {}


def _ecrire_annotations_voix(annotations: dict):
    ANNOTATIONS_VOIX_PATH.write_text(
        json.dumps(annotations, ensure_ascii=False, indent=2, sort_keys=True),
        encoding="utf-8",
    )


class AnnotationVoixRequest(BaseModel):
    voice_id: str
    genre: str = ""     # "H", "F" ou "" (non renseigne)
    stars: int = -1     # -1 = non renseigne ; 0 = a ecarter ; 1 a 3 = note
    note: str = ""      # remarque libre, en complement des criteres fixes
    # Criteres FIXES (voir CRITERES_VOIX) : "" = non renseigne.
    age: str = ""
    timbre: str = ""
    debit: str = ""
    accent: str = ""
    registre: str = ""
    role: str = ""


@app.get("/api/annotations_voix")
async def get_annotations_voix():
    """Notes prises par Laurent en ecoutant les voix (dict indexe par voix)."""
    return _lire_annotations_voix()


@app.get("/api/annotations_voix/criteres")
async def get_criteres_voix():
    """Listes FERMEES des criteres d'annotation d'une voix.

    Source de verite unique : la page construit ses menus deroulants a partir
    de cette reponse, donc les valeurs proposees sont exactement celles que le
    serveur accepte (aucune liste a tenir en double).
    """
    return [
        {"cle": cle, "libelle": libelle,
         "valeurs": [{"valeur": v, "libelle": l} for v, l in valeurs]}
        for cle, libelle, valeurs in CRITERES_VOIX
    ]


@app.post("/api/annotations_voix")
async def set_annotation_voix(request: AnnotationVoixRequest):
    """Enregistre (ou efface) l'annotation d'une voix.

    Une annotation entierement vide est SUPPRIMEE : le catalogue reprend alors
    ses propres valeurs, comme si rien n'avait ete annote.

    Les criteres fixes sont VERIFIES : une valeur hors liste est refusee
    (erreur 400), pour que le fichier de notes reste exploitable par la machine
    (l'attribution automatique des voix lira ces criteres).
    """
    if not request.voice_id:
        raise HTTPException(status_code=400, detail="voice_id manquant")

    criteres = {
        "age": request.age.strip(),
        "timbre": request.timbre.strip(),
        "debit": request.debit.strip(),
        "accent": request.accent.strip(),
        "registre": request.registre.strip(),
        "role": request.role.strip(),
    }
    for cle, valeur in criteres.items():
        if valeur and valeur not in CRITERES_VOIX_VALEURS[cle]:
            raise HTTPException(
                status_code=400,
                detail="valeur inconnue pour « %s » : %s" % (cle, valeur))

    annotations = _lire_annotations_voix()
    vide = (not request.genre.strip() and request.stars < 0
            and not request.note.strip()
            and not any(criteres.values()))
    if vide:
        annotations.pop(request.voice_id, None)
    else:
        entree = {
            "genre": request.genre.strip(),
            "stars": int(request.stars),
            "note": request.note.strip(),
        }
        entree.update(criteres)
        annotations[request.voice_id] = entree
    _ecrire_annotations_voix(annotations)
    return {"ok": True, "annotations": annotations}


# --- Profils ---

@app.get("/api/users")
async def list_users():
    conn = get_db()
    rows = conn.execute("SELECT * FROM users ORDER BY id").fetchall()
    conn.close()
    return [dict(r) for r in rows]

# --- Bibliothèque ---

def _liste_mots_des_chapitres(epub_path: str) -> str:
    """Nombre de mots de chaque chapitre, sur une seule ligne : « 1200,3400,... ».

    Sert au pourcentage d'avancee de la bibliotheque (demande de Laurent,
    08/12/2026). Le calcul se fait UNE fois par livre -- a l'import, ou par
    l'outil `_remplir_chapitres_livres.py` pour les livres deja en base -- parce
    que rouvrir l'EPUB a chaque affichage de la bibliotheque coutait 5,5 s pour
    18 livres (mesure du 08/12/2026). Renvoie '' si le fichier est illisible :
    la barre reste alors a zero, ce qui n'empeche pas de lire le livre.
    """
    from core.epub_parser import get_chapters
    try:
        chapitres = get_chapters(epub_path)
    except Exception:
        return ""
    return ",".join(str(len(chapitre["text"].split())) for chapitre in chapitres)


def _pourcentage_avancee(chapitres_mots: str, chapter_index) -> int:
    """Pourcentage d'avancee dans un livre, arrondi a l'entier (0 a 100).

    `chapitres_mots` est la liste laissee par `_liste_mots_des_chapitres`, et
    `chapter_index` le chapitre ou la lecture reprend (None = livre jamais
    ouvert, donc 0 %).

    On mesure la position au POIDS DES MOTS, pas au numero de chapitre : dans un
    meme livre les chapitres vont de 1 000 a 40 000 mots (mesure du 08/12/2026
    sur les 18 livres), donc un simple « chapitre 3 sur 38 » annoncerait 8 % la
    ou le lecteur est a 3 %. La position retenue est le DEBUT du chapitre en
    cours : c'est volontairement approximatif -- Laurent demande « a peu pres ou
    j'en suis », pas au pixel pres.
    """
    if chapter_index is None or not chapitres_mots:
        return 0
    try:
        mots = [int(nombre) for nombre in chapitres_mots.split(",") if nombre.strip()]
    except ValueError:
        return 0
    total = sum(mots)
    if total <= 0:
        return 0
    avant = sum(mots[:max(0, min(int(chapter_index), len(mots)))])
    return max(0, min(100, round(100 * avant / total)))


@app.get("/api/books")
async def list_books(user_id: int):
    conn = get_db()
    rows = conn.execute("""
        SELECT b.*, p.chapter_index, p.last_read
        FROM books b
        LEFT JOIN progress p ON b.id = p.book_id AND p.user_id = b.user_id
        WHERE b.user_id = ?
        ORDER BY p.last_read DESC, b.date_added DESC
    """, (user_id,)).fetchall()
    conn.close()
    livres = []
    for row in rows:
        livre = dict(row)
        # La barre de progression de la bibliotheque est calculee ICI (08/12/2026) :
        # le navigateur recoit un simple nombre, et la liste des mots par chapitre
        # ne sort pas de la base.
        livre["progress_pct"] = _pourcentage_avancee(
            livre.pop("chapter_words", ""), livre.get("chapter_index"))
        livres.append(livre)
    return livres

@app.post("/api/books/upload")
async def upload_book(user_id: int, file: UploadFile = File(...)):
    if not file.filename.endswith(".epub"):
        raise HTTPException(400, "Format accepte : .epub uniquement")

    dest = LIBRARY_DIR / file.filename
    with open(str(dest), "wb") as f:
        shutil.copyfileobj(file.file, f)

    from core.epub_parser import get_metadata
    meta = get_metadata(str(dest))

    cover_path = None
    cover_bytes = meta.get("cover_bytes")
    if cover_bytes:
        cover_ext = sniff_image_type(cover_bytes)
        if cover_ext:
            cover_filename = Path(file.filename).stem + "_cover." + cover_ext
            cover_dest = LIBRARY_DIR / cover_filename
            with open(str(cover_dest), "wb") as f:
                f.write(cover_bytes)
            cover_path = cover_filename

    conn = get_db()
    # Le poids de chaque chapitre est note A L'IMPORT (08/12/2026) : c'est ce qui
    # permet a la barre de progression de la bibliotheque de dire « 42 % du livre »
    # sans rouvrir l'EPUB a chaque affichage de la liste.
    chapitres_mots = _liste_mots_des_chapitres(str(dest))
    cursor = conn.execute(
        "INSERT INTO books (user_id, filename, title, author, cover_path, chapter_words)"
        " VALUES (?, ?, ?, ?, ?, ?)",
        (user_id, file.filename, meta.get("title", file.filename),
         meta.get("author", "Auteur inconnu"), cover_path, chapitres_mots)
    )
    book_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return {"id": book_id, "title": meta.get("title"), "author": meta.get("author")}

@app.delete("/api/books/{book_id}")
async def delete_book(book_id: int, user_id: int):
    conn = get_db()
    book = conn.execute(
        "SELECT * FROM books WHERE id = ? AND user_id = ?", (book_id, user_id)
    ).fetchone()
    if not book:
        conn.close()
        raise HTTPException(404, "Livre introuvable")
    book = dict(book)
    epub_path = LIBRARY_DIR / book["filename"]
    if epub_path.exists():
        epub_path.unlink()
    if book["cover_path"]:
        cover_path = LIBRARY_DIR / book["cover_path"]
        if cover_path.exists():
            cover_path.unlink()
    conn.execute("DELETE FROM books WHERE id = ? AND user_id = ?", (book_id, user_id))
    conn.execute("DELETE FROM progress WHERE book_id = ? AND user_id = ?", (book_id, user_id))
    conn.commit()
    conn.close()
    return {"ok": True}

# --- Lecture ---

@app.get("/api/books/{book_id}")
async def get_book(book_id: int, user_id: int):
    conn = get_db()
    book = conn.execute(
        "SELECT * FROM books WHERE id = ? AND user_id = ?", (book_id, user_id)
    ).fetchone()
    conn.close()
    if not book:
        raise HTTPException(404, "Livre introuvable")
    book = dict(book)
    epub_path = str(LIBRARY_DIR / book["filename"])
    from core.epub_parser import get_chapters
    chapters = get_chapters(epub_path)
    book["chapters"] = [{"index": c["index"], "title": c["title"], "word_count": len(c["text"].split())} for c in chapters]
    book["chapter_count"] = len(chapters)

    conn = get_db()
    voice_rows = conn.execute(
        "SELECT character_name, voice_id, pitch, rate, genre, line_count, locked FROM voices WHERE book_id = ?", (book_id,)
    ).fetchall()
    alias_rows = conn.execute(
        "SELECT alias_name, canonical_name FROM character_aliases WHERE book_id = ?", (book_id,)
    ).fetchall()
    conn.close()
    book["voices"] = {
        row["character_name"]: {
            "voice_id": row["voice_id"],
            "pitch": row["pitch"],
            "rate": row["rate"] or "+0%",
            "genre": row["genre"],
            "line_count": row["line_count"],
            "locked": row["locked"] or 0
        }
        for row in voice_rows
    }
    # alias -> nom principal (regroupement affiche dans la fenetre du casting)
    book["aliases"] = {row["alias_name"]: row["canonical_name"] for row in alias_rows}

    return book


class NarratorVoiceRequest(BaseModel):
    """Voix du narrateur choisie pour un livre."""
    voice: str = ""


@app.put("/api/books/{book_id}/narrator")
async def set_narrator_voice(book_id: int, demande: NarratorVoiceRequest,
                             user_id: int):
    """Retient la voix du NARRATEUR pour CE livre.

    Demande de Laurent (17/09/2026) : le menu de la page n'etait sauvegarde
    nulle part, et il n'utilise pas la meme voix de narration d'un livre a
    l'autre. La valeur voyage avec le LIVRE (et son proprietaire), pas avec
    l'appareil : elle suit donc d'un appareil a l'autre.
    """
    conn = get_db()
    conn.execute(
        "UPDATE books SET narrator_voice = ? WHERE id = ? AND user_id = ?",
        (demande.voice, book_id, user_id))
    conn.commit()
    conn.close()
    return {"ok": True, "narrator_voice": demande.voice}


class IncisesRequest(BaseModel):
    """Incises de parole lues par le narrateur, pour un livre (22/09/2026)."""
    narrateur: bool = False


@app.put("/api/books/{book_id}/incises")
async def set_incises_narrateur(book_id: int, demande: IncisesRequest,
                                user_id: int):
    """Retient, POUR CE LIVRE, si les incises de parole sont LUES PAR LE NARRATEUR.

    Decision de Laurent (22/09/2026) : « Entre un Monte-Cristo, ou elles sont
    inutiles la plupart du temps, et Stephen King, c'est tout a fait different :
    quand il ecrit des "j'ai dit", ca fait partie du recit. » Le reglage appartient
    donc au LIVRE (comme la voix du narrateur), et il est modifiable a l'ecoute :
    c'est le bouton « Incises » du lecteur.

    Ce reglage ne touche a AUCUNE donnee : ni le texte affiche, ni l'attribution
    des locuteurs, ni les voix du casting. Il ne change que la FACON DE LIRE :
    muettes = l'incise est retiree du texte parle (comportement historique) ;
    lues = le lecteur confie le morceau au narrateur.
    """
    conn = get_db()
    conn.execute(
        "UPDATE books SET incises_narrateur = ? WHERE id = ? AND user_id = ?",
        (1 if demande.narrateur else 0, book_id, user_id))
    conn.commit()
    conn.close()
    return {"ok": True, "incises_narrateur": bool(demande.narrateur)}


class NarrateurParChapitreRequest(BaseModel):
    """Le narrateur change-t-il a chaque chapitre, pour un livre ?"""
    actif: bool = False


@app.put("/api/books/{book_id}/narrateur_par_chapitre")
async def set_narrateur_par_chapitre(book_id: int,
                                     demande: NarrateurParChapitreRequest,
                                     user_id: int):
    """Retient, POUR CE LIVRE, si le narrateur change a chaque chapitre (15/10/2026).

    Dans une saga comme *Le Trone de Fer*, chaque chapitre est ecrit du point de vue
    d'un personnage : le narrateur du chapitre EST ce personnage. Reglage allume, la
    narration d'un chapitre est lue par la voix de ce personnage ; s'il n'y en a pas
    (prologue, page de garde, surnom non relie), c'est la voix du narrateur du livre
    qui lit -- le repli est sur, et c'est exactement le comportement d'avant.

    Ce reglage ne touche a AUCUNE donnee : ni le texte affiche, ni l'attribution des
    locuteurs, ni les voix du casting. Il ne change que la FACON DE LIRE. Le defaut
    est a 0, donc aucun livre deja caste ne change tant que Laurent ne l'allume pas.
    """
    conn = get_db()
    conn.execute(
        "UPDATE books SET narrateur_par_chapitre = ? WHERE id = ? AND user_id = ?",
        (1 if demande.actif else 0, book_id, user_id))
    conn.commit()
    conn.close()
    return {"ok": True, "narrateur_par_chapitre": bool(demande.actif)}


class MultiVoiceRequest(BaseModel):
    """Le MODE DE LECTURE d'un livre : voix multiples, ou un seul lecteur ?"""
    actif: bool = True


@app.put("/api/books/{book_id}/multi_voice")
async def set_multi_voice(book_id: int, demande: MultiVoiceRequest,
                          user_id: int):
    """Retient, POUR CE LIVRE, son MODE DE LECTURE (16/12/2026, demande de Laurent).

    Deux facons de lire le MEME livre caste :
      - voix multiples (1) : chaque personnage lu par SA voix, comme avant ;
      - lecteur unique (0) : UNE seule voix pour tout le livre -- la narration ET
        les repliques --, celle du narrateur, le menu du bas. Motif de Laurent :
        « ca me permettra de tester les qualites des voix sur du long terme ».

    Ce reglage ne touche a AUCUNE donnee : ni `speaker_attribution`, ni `voices`,
    ni `cast_fiche`, ni `pov_narrateurs`. Comme la route du narrateur par chapitre,
    « il ne change que la FACON DE LIRE » : on rebascule en voix multiples sans
    rien refaire, et sans rien repayer. Les audios deja synthetises restent dans
    le cache (chacun porte sa voix) : seul change ce qui est DEMANDE au moteur.

    La page suit ce drapeau dans `_estLecteurUnique` (app.js) : le mode unique y
    neutralise AUSSI le reglage « narrateur par chapitre » (sans le modifier en
    base), pour que « lecteur unique » veuille dire UNE voix pour tout.

    Garde-fou : un livre qui n'est PAS caste n'a rien a lire en plusieurs voix
    (la page grise deja le cote « Voix multiples » dans ce cas) -- on refuse donc
    de l'allumer. `cast_status` reste le marqueur « caste ou non » ; ce drapeau-ci
    n'est que le MODE DE LECTURE.
    """
    conn = get_db()
    book = conn.execute(
        "SELECT cast_status FROM books WHERE id = ? AND user_id = ?",
        (book_id, user_id)).fetchone()
    if not book:
        conn.close()
        raise HTTPException(404, "Livre introuvable")
    if demande.actif and (book["cast_status"] or "none") != "done":
        conn.close()
        raise HTTPException(
            400, "Ce livre n'est pas caste : les voix multiples ne sont pas"
                 " disponibles.")
    conn.execute(
        "UPDATE books SET multi_voice_enabled = ? WHERE id = ? AND user_id = ?",
        (1 if demande.actif else 0, book_id, user_id))
    conn.commit()
    conn.close()
    return {"ok": True, "multi_voice_enabled": bool(demande.actif)}


@app.get("/api/books/{book_id}/pov")
async def get_pov_du_livre(book_id: int, user_id: int):
    """Qui raconte chaque chapitre de ce livre ? (15/10/2026)

    Repond `{chapter_index: {"nom", "source"}}` -- **le nom seulement**, et c'est
    volontaire : la voix, la hauteur et la vitesse se relisent dans le CASTING a
    chaque phrase, cote page, comme pour les repliques. Les figer dans la carte les
    rendrait perimes jusqu'a la reouverture du livre, et un personnage dont on
    change la voix aurait deux voix differentes (narration et dialogue) -- leçon de
    l'audit du 15/10/2026.

    Les chapitres SANS personnage reconnu n'y figurent PAS : le lecteur leur garde
    la voix du narrateur du livre. Ceux dont le nom est reconnu mais qui n'ont PAS
    de voix au casting sont listes a part dans `sans_voix`, pour que la page le
    DISE (limite connue, pas une panne).

    La regle de reconnaissance est ecrite UNE SEULE FOIS (`modules/pov.py`) et sert
    aussi l'outil de controle `test_voix/_voir_pov_chapitres.py` : deux copies de la
    regle auraient derive, c'est deja arrive avec le decoupage des phrases. Le
    rapprochement se fait avec le CASTING du livre (alias compris) : c'est lui le
    vrai filtre.

    Calcul a la demande, sans cache : le fichier est relu a chaque appel, donc la
    reponse ne peut pas etre perimee par un re-cast. Aucune ecriture, rien n'est
    modifie.
    """
    from modules.pov import (carte_du_livre, carte_pour_api,
                             narrateurs_du_livre, personnages_du_livre,
                             sans_voix_pour_api)

    conn = get_db()
    book = conn.execute(
        "SELECT filename FROM books WHERE id = ? AND user_id = ?",
        (book_id, user_id)).fetchone()
    if not book:
        conn.close()
        raise HTTPException(404, "Livre introuvable")

    personnes = personnages_du_livre(conn, book_id)
    # Les DESIGNATIONS explicites du livre (table `pov_narrateurs`, 14/12/2026) :
    # elles passent AVANT la regle du titre et de la premiere ligne. Un livre sans
    # designation rend un dict vide, donc la carte est exactement celle d'avant.
    narrateurs = narrateurs_du_livre(conn, book_id)
    conn.close()

    if not personnes:
        # Livre pas encore caste : il n'y a rien a rapprocher, donc rien a dire.
        return {"book_id": book_id, "pov": {}, "sans_voix": {},
                "raison": "aucun casting"}

    lignes = carte_du_livre(LIBRARY_DIR / book["filename"], personnes,
                            narrateurs)
    return {"book_id": book_id,
            "pov": carte_pour_api(lignes),
            "sans_voix": sans_voix_pour_api(lignes)}


@app.get("/api/books/{book_id}/chapter/{chapter_index}")
async def get_chapter(book_id: int, chapter_index: int, user_id: int):
    conn = get_db()
    book = conn.execute(
        "SELECT * FROM books WHERE id = ? AND user_id = ?", (book_id, user_id)
    ).fetchone()
    conn.close()
    if not book:
        raise HTTPException(404, "Livre introuvable")
    epub_path = str(LIBRARY_DIR / book["filename"])
    from core.epub_parser import get_chapter
    chapter = get_chapter(epub_path, chapter_index)
    if chapter is None:
        raise HTTPException(404, "Chapitre introuvable")

    conn = get_db()
    speaker_rows = conn.execute(
        "SELECT sentence_idx, speaker FROM speaker_attribution WHERE book_id = ? AND chapter_index = ?",
        (book_id, chapter_index)
    ).fetchall()
    conn.close()
    chapter["speakers"] = {
        row["sentence_idx"]: row["speaker"] for row in speaker_rows
    }

    return chapter


@app.get("/api/books/{book_id}/chapter/{chapter_index}/incises")
async def get_chapter_incises(book_id: int, chapter_index: int, user_id: int):
    """Positions des incises de parole d'un chapitre : {n° de phrase: [[début, fin]]}.

    Demande de Laurent (22/09/2026, reglage « incises lues par le narrateur ») :
    pour que l'incise soit dite par le NARRATEUR sans re-cast, sans re-decoupage et
    sans toucher aux index attribues, la page coupe la phrase aux positions des
    incises et donne le morceau au narrateur.

    POURQUOI C'EST LE SERVEUR QUI LES CALCULE : la regle reste ecrite UNE SEULE
    FOIS (`modules/incises.py`). La page ne connait aucune regle, elle applique des
    positions -- et le jour ou l'on apprendra de nouvelles formes d'incises (item
    ouvert du BACKLOG, « les incises a la 1re personne »), la lecture en profitera
    SANS qu'une ligne du JavaScript ne bouge. Deux copies de la regle auraient
    derive, c'est deja arrive avec le decoupage des phrases.

    Cout : un calcul par chapitre, et il n'est demande QUE si le livre est regle
    sur « lues ». Reglage eteint = ce point d'entree n'est jamais appele.
    """
    conn = get_db()
    book = conn.execute(
        "SELECT * FROM books WHERE id = ? AND user_id = ?", (book_id, user_id)
    ).fetchone()
    conn.close()
    if not book:
        raise HTTPException(404, "Livre introuvable")

    from core.epub_parser import get_chapter
    chapter = get_chapter(str(LIBRARY_DIR / book["filename"]), chapter_index)
    if chapter is None:
        raise HTTPException(404, "Chapitre introuvable")

    from modules.decoupage import phrases as _phrases
    from modules.incises import incises as _incises
    # La regle du LIVRE : la page decoupe avec la meme, sinon les numeros de phrase
    # ne seraient plus les bons (voir `_regle_du_livre`). `chapter["incises"]` est
    # aligne sur le meme chapitre que celui renvoye par `get_chapter`.
    regle = _regle_du_livre(book)
    trouvees = {}
    for idx, texte in enumerate(_phrases(chapter.get("text") or "", regle)):
        spans = _incises(texte)
        if spans:
            trouvees[idx] = [[debut, fin] for debut, fin in spans]

    return {"chapter_index": chapter_index, "regle": regle, "incises": trouvees}


@app.get("/api/books/{book_id}/chapter/{chapter_index}/morceaux")
async def get_chapter_morceaux(book_id: int, chapter_index: int, user_id: int):
    """Les MORCEAUX déjà DÉCIDÉS d'un chapitre : {n° de phrase: [[début, fin, locuteur]]}.

    Demande de Laurent, 08/12/2026, dans la suite des incises : une phrase peut
    mélanger deux voix, et ce qui RESTE après l'incise n'est pas toujours une
    suite de réplique.

        – Non, dit-il, pas ça.                    -> « pas ça » est PRONONCÉ
        – Aa arhh…, fit Virgil, bouche ouverte.   -> « bouche ouverte » est RACONTÉ

    Même forme, sens opposé : aucune règle ne tranche, donc la décision est prise
    par une IA ciblée (passe 1 bis) ou par l'oreille, et gardée dans
    `sentence_parts` (voir `modules/morceaux.py`).

    POURQUOI UN POINT D'ENTRÉE SÉPARÉ de celui des incises : le contrat des
    incises ne bouge pas (aucun risque de régression), et surtout ces morceaux-ci
    s'appliquent TOUJOURS, même quand le livre est réglé sur « incises muettes » :
    ce n'est pas une incise qu'on choisit de taire, c'est du texte du livre qu'il
    faut lire -- par le narrateur au lieu du personnage.

    La page ne connaît aucune règle : elle reçoit des positions et coupe.
    """
    conn = get_db()
    book = conn.execute(
        "SELECT id FROM books WHERE id = ? AND user_id = ?", (book_id, user_id)
    ).fetchone()
    if not book:
        conn.close()
        raise HTTPException(404, "Livre introuvable")
    from modules import morceaux as _morceaux
    decides = _morceaux.pour_chapitre(conn, book_id, chapter_index)
    conn.close()
    return {
        "chapter_index": chapter_index,
        "morceaux": {str(idx): [[debut, fin, locuteur]
                                for debut, fin, locuteur in liste]
                     for idx, liste in decides.items()},
    }

# --- Distribution de voix par personnage (IA) ---

# --- Moteur de voix Kyutai et analyse locale : la bataille pour la carte ---
# Le moteur de voix Kyutai occupe environ 5,6 Go des 8 Go de memoire video.
# Un modele de langage local en a besoin de 5 a 6 Go : les deux ne peuvent pas
# cohabiter. Pendant une analyse en LOCAL, on eteint donc le moteur de voix
# (on n'ecoute pas de livre pendant ce temps), et on le rallume a la fin
# (session du 13/09/2026, demande de Laurent).
# Un casting en ligne (Gemini, DeepSeek, Mistral) ne touche a RIEN : le texte
# part sur internet, la carte reste libre.

KYUTAI_URL = "http://127.0.0.1:8082/sante"
XTTS_URL = "http://127.0.0.1:8083/sante"
NEUTTS_URL = "http://127.0.0.1:8084/sante"
# Pocket TTS (21/09/2026) : service sur le port 8085, PROCESSEUR seulement.
POCKET_URL = "http://127.0.0.1:8085/sante"
# Qwen3-TTS (26/09/2026) : service sur le port 8086, MEME contrainte que
# Kyutai (3,8 Go de carte graphique) -- un seul moteur lourd a la fois.
# ESSAI qwentts.cpp (28/09/2026) : le service de NIMM Voix expose le MEME
# contrat -- /sante, /voix, /tts -- mais sur le port 8087 et sur le PROCESSEUR.
# L'adresse est donc reglable par `NIMM_QWEN_URL`, la MEME variable que lit
# `modules/tts.py` : sans cela, le lecteur interrogerait /sante sur 8086, ne
# verrait aucun moteur pret et ne proposerait AUCUNE voix `qwen:` (donc celles
# du livre 28, basculees pour l'essai, disparaitraient des menus). Verifie le
# 28/09/2026 en preparant l'essai, avant meme de lancer la page.
QWEN_URL = os.environ.get("NIMM_QWEN_URL", "http://127.0.0.1:8086").rstrip("/") + "/sante"
_kyutai_coupe_pour_casting = False


def _moteur_voix_actif(prefixe: str) -> bool:
    """Le moteur repond-il ? (donc occupe-t-il deja la carte graphique ?)"""
    try:
        urllib.request.urlopen(MOTEURS_VOIX[prefixe]["sante"], timeout=2).read()
        return True
    except Exception:
        return False


def _moteur_kyutai_actif() -> bool:
    """Le moteur de voix Kyutai repond-il ? (donc occupe-t-il la carte ?)"""
    return _moteur_voix_actif("kyutai")


# --- Quelles voix sont ECOUTABLES tout de suite ? (session du 14/09/2026) ---
# Demande de Laurent : les menus ne doivent proposer que des voix qu'on peut
# ecouter immediatement. Avant, les 35 voix Kyutai etaient listees en
# permanence : on pouvait en choisir une moteur eteint et ne le decouvrir qu'en
# plein chapitre (erreur 503 bien expliquee, mais au mauvais moment).
#
# Les moteurs LEGERS n'ont aucun service a allumer -> leurs voix sont toujours
# proposees : Edge (en ligne), Kokoro et Piper (processeur).
# Les moteurs LOURDS doivent etre ALLUMES **et PRETS** (modele charge, donc
# /sante renvoie « pret: true ») : Kyutai sur le port 8082, XTTS v2 sur 8083.
# Rappel : un seul des deux peut tourner a la fois (carte graphique).

# Fiche de chaque moteur de voix LOURD : nom affiche, adresse de sante, dossier
# et lanceur (exactement ceux de START.bat), et les motifs qui permettent de
# RETROUVER ses processus. On ne tue jamais un python au hasard : on cible la
# ligne de commande (le serveur, ou la fenetre de console qui l'heberge).
MOTEURS_VOIX = {
    "kyutai": {"nom": "Kyutai",  "sante": KYUTAI_URL,
               "dossier": "kyutai_service", "lanceur": "DEMARRER_KYUTAI.bat",
               "motifs": ("servir_kyutai", "DEMARRER_KYUTAI")},
    "xtts":   {"nom": "XTTS v2", "sante": XTTS_URL,
               "dossier": "xtts_service", "lanceur": "DEMARRER_XTTS.bat",
               "motifs": ("servir_xtts", "DEMARRER_XTTS")},
    "neutts": {"nom": "NeuTTS", "sante": NEUTTS_URL,
               "dossier": "neutts_service", "lanceur": "DEMARRER_NEUTTS.bat",
               "motifs": ("servir_neutts", "DEMARRER_NEUTTS")},
    # Pocket TTS (21/09/2026) : il tourne sur le PROCESSEUR et n'occupe donc
    # PAS la carte graphique -- il COHABITE avec tous les autres moteurs. Le
    # drapeau `cohabite` le tient a l'ecart du choix « un seul moteur lourd a
    # la fois » : la bascule ne l'eteint jamais et ne l'allume jamais a la
    # place d'un autre. C'est START.bat qui l'allume, sans fenetre.
    "pocket": {"nom": "Pocket TTS", "sante": POCKET_URL,
               "dossier": "pocket_tts_service", "lanceur": "DEMARRER_POCKET_TTS.bat",
               "motifs": ("servir_pocket_tts", "DEMARRER_POCKET_TTS"),
               "cohabite": True},
    # Qwen3-TTS : DEPUIS LE 28/09/2026, c'est le portage **qwentts.cpp** qui sert
    # (moteur valide a l'oreille par Laurent : « c'est vraiment bon, pas
    # d'accrocs, prosodie impec »). Il tourne sur le PROCESSEUR, donc il
    # N'OCCUPE PAS la carte graphique : comme Pocket, il COHABITE -- le drapeau
    # `cohabite` le tient a l'ecart de la regle « un seul moteur lourd a la
    # fois », et c'est le veilleur qui le rallume au besoin.
    # Ses 35 voix sont les MEMES extraits que celles de Kyutai : basculer un
    # livre d'un moteur a l'autre ne change ni les voix, ni les prenoms, ni les
    # annotations d'ecoute.
    # L'ancien service (`qwen_tts_service/`, Python 3.12 + PyTorch + 3,8 Go de
    # carte graphique, x0,45 le temps reel) reste dans son dossier, mais il n'est
    # PLUS branche ici : c'est l'historique du 26/09/2026.
    "qwen":   {"nom": "Qwen3-TTS", "sante": QWEN_URL,
               "dossier": "qwentts_service", "lanceur": "DEMARRER_QWENTTS_CPP.bat",
               "motifs": ("servir_qwentts_cpp", "DEMARRER_QWENTTS_CPP"),
               "cohabite": True},
}

# Le pense-bete du DERNIER moteur utilise. Il est ecrit par les deux lanceurs de
# moteur et relu par START.bat : c'est ce qui fait revenir le bon moteur au
# prochain demarrage (demande de Laurent, 14/09/2026). Le bouton de bascule du
# lecteur ecrit ici, lui aussi.
MOTEUR_VOIX_PATH = DATA_DIR / "moteur_voix.txt"

# Le resultat est garde 5 s en memoire : /api/voices et /api/moteurs sont
# appeles a chaque affichage de menu, on ne va pas interroger les services
# a chaque fois (et un moteur eteint fait attendre 1 s avant d'abandonner).
_ETAT_MOTEURS = {"quand": 0.0, "etat": None}
ETAT_MOTEURS_TTL_S = 5.0


def _sante_moteur(sante: str) -> dict:
    """Interroge le /sante d'un moteur : repond-il ? a-t-il fini de charger ?

    `actif` = le service repond (il charge peut-etre encore son modele) ;
    `pret`  = le modele est charge, donc ses voix peuvent vraiment etre lues.
    """
    try:
        with urllib.request.urlopen(sante, timeout=1) as reponse:
            infos = json.loads(reponse.read().decode("utf-8", "replace"))
        return {"actif": True, "pret": bool(infos.get("pret"))}
    except Exception:
        return {"actif": False, "pret": False}


def _moteur_lourd_retenu() -> str:
    """Le moteur de voix LOURD note dans data/moteur_voix.txt ("" si aucun).

    C'est le pense-bete que START.bat relit au demarrage, et que l'ancien bouton
    de bascule du lecteur ecrivait. Les moteurs qui COHABITENT (Pocket TTS) n'y
    sont jamais : eux ne remplacent personne.
    """
    try:
        valeur = MOTEUR_VOIX_PATH.read_text(encoding="utf-8").strip().lower()
    except Exception:
        return ""
    # Un fichier ecrit par PowerShell peut commencer par un BOM (caractere
    # invisible) : il collerait au mot et l'empecherait de correspondre. On le
    # retire, comme les espaces (constate le 21/09/2026, en remettant ce
    # fichier a la main).
    valeur = valeur.lstrip("\ufeff").strip()
    if valeur in MOTEURS_VOIX and not MOTEURS_VOIX[valeur].get("cohabite"):
        return valeur
    return ""


def moteurs_attendus() -> list:
    """Les moteurs qui DEVRAIENT tourner maintenant.

    Deux familles :
      - ceux qui COHABITENT (Pocket TTS : processeur, il ne gene personne, et
        START.bat l'allume a chaque demarrage) ;
      - le moteur de voix LOURD retenu dans data/moteur_voix.txt.

    Sert au voyant du lecteur : lui seul peut dire « il manque quelque chose ».
    Sans cette liste, le voyant crierait pour XTTS eteint VOLONTAIREMENT (Kyutai
    est le moteur en service), et un voyant qui crie tout le temps ne dit plus
    rien.

    DEPUIS LE 29/09/2026 : un moteur COHABITANT eteint VOLONTAIREMENT n'est plus
    attendu. Pocket TTS est SUSPENDU (marqueur `arrete_volontaire.txt`, demande
    de Laurent) : sans cette regle, le voyant aurait crie « il manque Pocket »
    en permanence, alors que c'est un CHOIX -- et le bouton « Relancer les
    moteurs » (force) reste le geste pour le rallumer.
    """
    attendus = [p for p, infos in MOTEURS_VOIX.items() if infos.get("cohabite")]
    if "pocket" in attendus and _pocket_arrete_volontairement():
        attendus.remove("pocket")
    retenu = _moteur_lourd_retenu()
    if retenu and retenu not in attendus:
        attendus.append(retenu)
    return attendus


def etat_moteurs_voix(force: bool = False) -> dict:
    """Etat des moteurs de voix : {prefixe: {nom, actif, pret, cohabite, attendu}}.

    `cohabite` : le moteur vit AVEC les autres (Pocket TTS tourne sur le
    processeur) ; il n'entre jamais dans la regle « un seul moteur lourd a la
    fois ». `attendu` : il devrait tourner maintenant (voir moteurs_attendus).
    """
    maintenant = time.time()
    if (not force and _ETAT_MOTEURS["etat"] is not None
            and maintenant - _ETAT_MOTEURS["quand"] < ETAT_MOTEURS_TTL_S):
        return _ETAT_MOTEURS["etat"]

    attendus = moteurs_attendus()
    etat = {}
    for prefixe, infos in MOTEURS_VOIX.items():
        detail = _sante_moteur(infos["sante"])
        detail["nom"] = infos["nom"]
        detail["cohabite"] = bool(infos.get("cohabite"))
        detail["attendu"] = prefixe in attendus
        etat[prefixe] = detail

    _ETAT_MOTEURS["quand"] = maintenant
    _ETAT_MOTEURS["etat"] = etat
    return etat


def _moteur_voix_pret(etat: dict, prefixe: str) -> bool:
    """Les voix de ce moteur peuvent-elles etre lues tout de suite ?"""
    return bool((etat.get(prefixe) or {}).get("pret"))


def _pids_moteur_voix(prefixe: str) -> list:
    """PIDs des processus d'un moteur : le serveur lui-meme (servir_kyutai.py,
    servir_xtts.py) et la fenetre de console qui l'heberge (DEMARRER_KYUTAI.bat,
    DEMARRER_XTTS.bat). Les deux sont necessaires : tuer la fenetre avec ses
    enfants ferme aussi le moteur proprement. On cible la LIGNE DE COMMANDE :
    jamais un python au hasard."""
    motifs = MOTEURS_VOIX[prefixe]["motifs"]
    cible = ("Get-CimInstance Win32_Process | Where-Object { "
             + " -or ".join("$_.CommandLine -like '*{}*'".format(m) for m in motifs)
             + " } | Select-Object -ExpandProperty ProcessId")
    try:
        r = subprocess.run(['powershell', '-NoProfile', '-Command', cible],
                           capture_output=True, text=True, timeout=25)
        return [int(x) for x in r.stdout.split() if x.strip().isdigit()]
    except Exception as e:
        print("   Impossible de reperer le moteur {} : {}".format(
            MOTEURS_VOIX[prefixe]["nom"], str(e)[:120]))
        return []


def _arreter_moteur_voix(prefixe: str) -> bool:
    """Eteint un moteur de voix pour liberer la memoire video."""
    pids = _pids_moteur_voix(prefixe)
    if not pids:
        return False
    for pid in pids:
        # /T tue aussi les processus enfants (le serveur python).
        subprocess.run(['taskkill', '/F', '/T', '/PID', str(pid)],
                       capture_output=True, text=True)
    return True


def _relancer_moteur_voix(prefixe: str) -> bool:
    """Rallume un moteur de voix dans sa propre fenetre, exactement comme le
    fait START.bat (meme dossier, meme lanceur).

    Le lanceur est appele par son **CHEMIN COMPLET**, avec une console neuve
    (`CREATE_NEW_CONSOLE`) : c'est le double-clic exact. On n'ecrit donc PAS
    « start ... cmd /k DEMARRER_XXX.bat » : un nom court, dans une console
    heritee du lecteur, ne se resout plus -- lecon du 21/09/2026, depuis que
    Python met `NoDefaultCurrentDirectoryInExePath=1` dans l'environnement de
    ses processus enfants (cmd ne cherche alors plus dans le dossier courant).
    """
    infos = MOTEURS_VOIX[prefixe]
    dossier = BASE_DIR / infos["dossier"]
    bat = dossier / infos["lanceur"]
    if not bat.exists():
        return False
    try:
        subprocess.Popen([str(bat)], cwd=str(dossier),
                         creationflags=subprocess.CREATE_NEW_CONSOLE)
        return True
    except Exception as e:
        print("   Impossible de relancer le moteur {} : {}".format(
            infos["nom"], str(e)[:120]))
        return False


# Noms historiques : le moteur Kyutai etait le seul pilotable a ses debuts
# (analyse locale en repli). On les garde pour ne rien casser.
def _pids_moteur_kyutai() -> list:
    return _pids_moteur_voix("kyutai")


def _arreter_moteur_kyutai() -> bool:
    return _arreter_moteur_voix("kyutai")


def _relancer_moteur_kyutai() -> bool:
    return _relancer_moteur_voix("kyutai")
# --- Changer de moteur de voix : UN SEUL a la fois (15/09/2026) ---
# Demande de Laurent : un bouton sous les reglages du lecteur pour passer d'un
# moteur a l'autre, « soit l'un, soit l'autre ». Raison technique : Kyutai et
# XTTS v2 occupent chacun environ 3,8 Go de carte graphique, les deux ensemble
# ne tiennent pas (mesure du 15/09/2026 : 7,6 Go sur 8). C'est aussi la reponse
# au mauvais moteur qui se lancait tout seul : plus rien ne s'allume sans que
# Laurent l'ait demande, et l'autre est TOUJOURS eteint avant.

def _moteur_voix_installe(prefixe: str) -> bool:
    """Le moteur est-il installe sur ce PC ? Meme controle que START.bat :
    sans son environnement, son lanceur ne pourrait rien demarrer."""
    return (BASE_DIR / MOTEURS_VOIX[prefixe]["dossier"] / ".venv" / "Scripts"
            / "python.exe").exists()



# --- Pocket TTS : LE LECTEUR VEILLE SUR LUI (21/09/2026) --------------------
# Panne constatee par Laurent le 21/09/2026 : il lance NIMM ePub, ecoute une
# voix Pocket TTS... puis le moteur s'endort (il s'arrete tout seul apres
# plusieurs minutes sans phrase, c'est prevu) et ses 18 voix DISPARAISSENT du
# casting -- normal, le casting ne propose que les voix ECOUTABLES TOUT DE
# SUITE. Mais alors impossible de les rallumer en les demandant : plus aucun
# menu ne les montre. Il fallait revenir au PC.
#
# Deux reponses, complementaires :
#   1. START.bat allume Pocket TTS a CHAQUE demarrage (son bloc etait
#      inatteignable jusqu'ici : il vivait apres le choix de Kyutai, dont tous
#      les chemins faisaient « goto lecteur ») ;
#   2. le lecteur lui-meme rallume le moteur s'il le trouve eteint : c'est ce
#      veilleur-ci. Cout mesure : le modele se charge en 1,7 s, et ce moteur
#      tourne sur le PROCESSEUR (il ne prend pas un octet de carte graphique).
#
# Pourquoi il ne peut pas y avoir de va-et-vient sans fin : le moteur ne
# s'endort qu'apres NIMM_POCKET_TTS_INACTIF minutes sans phrase (3 h depuis le
# 21/09/2026, contre 30 min avant -- a 30 min, il s'endormait EN PLEINE JOURNEE
# d'ecoute, et les voix disparaissaient sous les yeux de Laurent).
POCKET_TENTATIVES_MAX = 6        # apres 6 essais sans reponse, on espace
POCKET_REPOS_S = 60.0            # jamais deux essais a moins d'une minute
POCKET_REPOS_LONG_S = 600.0      # apres POCKET_TENTATIVES_MAX echecs
VEILLEUR_INTERVALLE_S = 30.0     # la ronde : 4 appels /sante toutes les 30 s
VEILLEUR_PREMIER_PASSAGE_S = 15.0   # on laisse START.bat finir son travail
_veilleur_pocket = {"dernier_essai": 0.0, "echecs": 0, "lancements": 0}


def _pocket_arrete_volontairement() -> bool:
    """Pocket TTS a-t-il ete eteint VOLONTAIREMENT (fenetre du moteur fermee) ?

    Le service ecrit un marqueur quand sa FENETRE se ferme (voir
    `pocket_tts_service/servir_pocket_tts.py`). Sans cette lecture, le veilleur
    rallumait le moteur 30 secondes plus tard : le geste naturel de Laurent --
    fermer la fenetre pour l'eteindre -- n'aurait servi a rien (constat du
    21/09/2026). Le marqueur disparait des que le moteur redemarre, et
    START.bat l'efface a chaque nouveau demarrage.
    """
    dossier = BASE_DIR / MOTEURS_VOIX["pocket"]["dossier"]
    return (dossier / "arrete_volontaire.txt").exists()


def _demarrer_pocket_avec_fenetre() -> bool:
    """Allume le service Pocket TTS DANS SA FENETRE (comme Kyutai).

    Pourquoi une fenetre, alors que ce moteur tournait cache (21/09/2026) :
    fermer la fenetre est le SEUL geste du projet pour eteindre un moteur de voix
    (regle du 12/09/2026). Cache, Pocket TTS n'avait aucun geste d'arret : il
    restait allume indefiniment -- constat de Laurent, qui l'a dit ainsi :
    « Pocket TTS reste allume, je n'ai pas moyen de l'eteindre ».
    """
    dossier = BASE_DIR / MOTEURS_VOIX["pocket"]["dossier"]
    python = dossier / ".venv" / "Scripts" / "python.exe"
    if not python.exists():
        return False
    try:
        subprocess.Popen(["cmd", "/c", "DEMARRER_POCKET_TTS.bat"],
                         cwd=str(dossier),
                         creationflags=subprocess.CREATE_NEW_CONSOLE)
        return True
    except Exception as e:
        print("   Pocket TTS n'a pas pu etre lance : {}".format(str(e)[:120]))
        return False


def _assurer_pocket_vivant(force: bool = False) -> dict:
    """Rallume Pocket TTS s'il est eteint. Rend {lance, message}.

    `force=True` vient d'un clic de Laurent (le bouton « Relancer les
    moteurs ») : on ne respecte alors ni le delai de repos du veilleur, ni
    l'arret volontaire (un clic est une demande explicite).
    """
    etat = etat_moteurs_voix(force=True)
    if (etat.get("pocket") or {}).get("actif"):
        return {"lance": False, "message": "Pocket TTS repond deja"}
    if not _moteur_voix_installe("pocket"):
        return {"lance": False,
                "message": "Pocket TTS n'est pas installe : ses voix resteront "
                           "indisponibles"}
    if not force and _pocket_arrete_volontairement():
        # Laurent a ferme la fenetre du moteur : c'est un arret VOULU, on ne le
        # contredit pas (sinon le geste ne servirait a rien). Le message se voit
        # dans le panneau « Réparer », et START.bat rallume tout au prochain
        # demarrage -- ou le bouton « Relancer les moteurs » tout de suite.
        return {"lance": False,
                "message": "Pocket TTS a ete eteint volontairement (fenetre "
                           "fermee) : il ne se rallume pas tout seul"}
    if force:
        try:
            (BASE_DIR / MOTEURS_VOIX["pocket"]["dossier"]
             / "arrete_volontaire.txt").unlink()
        except FileNotFoundError:
            pass
    maintenant = time.time()
    if not force:
        repos = (POCKET_REPOS_LONG_S
                 if _veilleur_pocket["echecs"] >= POCKET_TENTATIVES_MAX
                 else POCKET_REPOS_S)
        if maintenant - _veilleur_pocket["dernier_essai"] < repos:
            return {"lance": False, "message": ""}   # trop tot : on se tait
    _veilleur_pocket["dernier_essai"] = maintenant
    if not _demarrer_pocket_avec_fenetre():
        return {"lance": False, "message": "Pocket TTS n'a pas pu etre lance"}
    _veilleur_pocket["lancements"] += 1
    return {"lance": True,
            "message": "Pocket TTS relance (ses voix reviennent dans les menus "
                       "dans quelques secondes)"}


async def _veiller_moteurs() -> None:
    """Ronde discrete du lecteur : Pocket TTS doit tourner.

    C'est un FIL DE FOND du serveur (lance au demarrage, arrete avec lui) : il
    ne bloque jamais une requete, et il se tait quand tout va bien.
    """
    await asyncio.sleep(VEILLEUR_PREMIER_PASSAGE_S)
    while True:
        try:
            await _veiller_une_fois()
        except asyncio.CancelledError:
            raise
        except Exception as e:
            print("   Veilleur des moteurs : {}".format(str(e)[:120]))
        await asyncio.sleep(VEILLEUR_INTERVALLE_S)


async def _veiller_une_fois() -> None:
    """Un tour de ronde : Pocket TTS tourne-t-il ? Sinon, on le rallume."""
    etat = await asyncio.to_thread(etat_moteurs_voix, True)
    if (etat.get("pocket") or {}).get("actif"):
        _veilleur_pocket["echecs"] = 0
        return
    if not _moteur_voix_installe("pocket"):
        return                                  # pas installe : rien a rallumer
    resultat = await asyncio.to_thread(_assurer_pocket_vivant)
    if not resultat.get("lance"):
        return
    # On compte l'echec si le tour SUIVANT le trouve encore eteint : le compte
    # repart a zero des qu'il repond (voir plus haut).
    _veilleur_pocket["echecs"] += 1
    print("Pocket TTS s'etait eteint : le lecteur le rallume tout seul.")
    if _veilleur_pocket["echecs"] == POCKET_TENTATIVES_MAX:
        print("Pocket TTS ne repond toujours pas apres {} essais : ses voix "
              "resteront indisponibles.\n  Pour voir l'erreur : "
              "pocket_tts_service\\DEMARRER_POCKET_TTS.bat".format(
                  POCKET_TENTATIVES_MAX))


# --- Redemarrer NIMM ePub depuis l'application (21/09/2026) ----------------
# Demande de Laurent : « un bouton qui me propose de relancer START.bat, comme
# ca si quelque chose cloche je peux le relancer depuis l'application ». Le
# lanceur du PC, lui, REFUSE de relancer quand le lecteur tourne deja (« deja
# en marche, rien a lancer ») : c'est exactement le cas ou l'on en a besoin.
START_BAT_PATH = BASE_DIR / "START.bat"
_redemarrage_en_cours = {"demande": False}


async def _lancer_start_bat_apres_reponse() -> None:
    """Lance START.bat comme un double-clic, 1,5 s APRES la reponse HTTP.

    Pourquoi attendre : START.bat ARRETE le serveur qui ecoute sur 8081 -- celui
    qui vient de repondre a la demande. Le tuer avant que la reponse soit partie
    ferait croire, dans la page, que la demande a echoue.
    """
    await asyncio.sleep(1.5)
    dossier = str(BASE_DIR)
    try:
        # CHEMIN COMPLET du lanceur + console neuve : le double-clic exact.
        # Passer par « start "..." /D ... cmd /k START.bat » (nom court) NE
        # MARCHE PAS depuis le lecteur : le cmd enfant herite de
        # `NoDefaultCurrentDirectoryInExePath=1` (Python depuis 3.11), donc il
        # ne cherche plus dans le dossier courant. Panne constatee le
        # 21/09/2026 : la fenetre s'ouvrait en disant « START.bat n'est pas
        # reconnu... », et le lecteur n'etait jamais relance.
        subprocess.Popen([str(START_BAT_PATH)], cwd=dossier,
                         creationflags=subprocess.CREATE_NEW_CONSOLE)
        print("Redemarrage demande depuis le lecteur : START.bat est lance.")
    except Exception as e:
        _redemarrage_en_cours["demande"] = False
        print("   Redemarrage impossible : {}".format(str(e)[:160]))


def _ecrire_moteur_retenu(valeur: str) -> None:
    """Note le choix pour le PROCHAIN demarrage : c'est ce fichier que START.bat
    relit (meme pense-bete que les deux lanceurs de moteur)."""
    try:
        MOTEUR_VOIX_PATH.write_text(valeur + "\n", encoding="utf-8")
    except Exception as e:
        print("   Impossible d'enregistrer le moteur de voix retenu : {}".format(
            str(e)[:120]))


def _attendre_extinction(prefixe: str, secondes: float = 20.0) -> bool:
    """Attend qu'un moteur ait vraiment rendu la carte graphique.

    Le port se ferme quand le processus est parti : on attend sa disparition
    AVANT d'allumer l'autre, sinon les deux se croiseraient en memoire video.
    """
    fin = time.time() + secondes
    while time.time() < fin:
        if not _moteur_voix_actif(prefixe):
            return True
        time.sleep(0.5)
    return not _moteur_voix_actif(prefixe)


def basculer_moteur_voix(cible: str) -> dict:
    """Allume UN moteur de voix et eteint l'AUTRE -- jamais les deux.

    `cible` : "xtts", "kyutai" ou "aucun" (demarrer sans moteur lourd).
    Renvoie toujours un compte rendu lisible, jamais une exception : c'est le
    bouton de bascule du lecteur qui appelle cette fonction.
    """
    cible = (cible or "").strip().lower()
    if cible != "aucun" and cible not in MOTEURS_VOIX:
        return {"ok": False,
                "message": "Moteur de voix inconnu : {}".format(cible or "(vide)")}

    etat = etat_moteurs_voix(force=True)
    messages = []

    # 1. Eteindre ce qui doit l'etre : l'AUTRE moteur, ou les deux pour "aucun".
    # Jamais un moteur qui COHABITE (Pocket TTS, 21/09/2026) : il ne prend pas
    # la carte graphique, il n'a donc aucune raison d'etre eteint quand on
    # change de moteur lourd.
    a_eteindre = [p for p in MOTEURS_VOIX
                  if not MOTEURS_VOIX[p].get("cohabite")
                  and (cible == "aucun" or p != cible)]
    eteints = []
    for prefixe in a_eteindre:
        if not (etat.get(prefixe) or {}).get("actif"):
            continue
        nom = MOTEURS_VOIX[prefixe]["nom"]
        if _arreter_moteur_voix(prefixe) and _attendre_extinction(prefixe):
            eteints.append(nom)
        else:
            # On refuse d'allumer quoi que ce soit : deux moteurs ne tiennent
            # pas ensemble sur la carte graphique.
            return {"ok": False, "moteur": cible,
                    "message": ("{} tourne encore et n'a pas pu etre eteint : "
                                "rien n'a ete allume".format(nom))}
    if eteints:
        messages.append(" et ".join(eteints) + " eteint")

    # 2. Allumer le moteur demande... s'il ne tourne pas deja.
    demarre = False
    if cible in MOTEURS_VOIX:
        infos = MOTEURS_VOIX[cible]
        frais = (etat_moteurs_voix(force=True).get(cible) or {})
        if frais.get("pret"):
            messages.append(infos["nom"] + " etait deja pret")
        elif frais.get("actif"):
            messages.append(infos["nom"] + " finit de charger")
        elif not _moteur_voix_installe(cible):
            return {"ok": False, "moteur": cible,
                    "message": "{} n'est pas installe sur ce PC".format(infos["nom"])}
        elif _relancer_moteur_voix(cible):
            demarre = True
            messages.append(infos["nom"]
                            + " demarre, pret dans une quinzaine de secondes")
        else:
            return {"ok": False, "moteur": cible,
                    "message": "Impossible de demarrer {}".format(infos["nom"])}
    elif cible == "aucun" and not eteints:
        messages.append("aucun moteur ne tournait")

    # 3. Noter le choix : c'est ce que START.bat relira au prochain demarrage.
    _ecrire_moteur_retenu(cible)

    return {"ok": True, "moteur": cible, "demarre": demarre,
            "message": " ; ".join(messages) if messages else "rien a faire",
            "etat": etat_moteurs_voix(force=True)}





def _liberer_la_carte_pour_analyse_locale() -> None:
    """Avant une analyse en LOCAL : eteint le moteur de voix s'il tourne, et
    retient qu'on l'a fait (pour pouvoir le rallumer ensuite)."""
    global _kyutai_coupe_pour_casting
    if not _moteur_kyutai_actif():
        return
    if _arreter_moteur_kyutai():
        _kyutai_coupe_pour_casting = True
        print("Moteur de voix Kyutai eteint : la carte graphique est liberee "
              "pour l'analyse locale (il sera rallume a la fin).")


def _restaurer_moteur_kyutai() -> None:
    """Apres une analyse locale : rallume le moteur de voix, mais seulement
    si c'est NOUS qui l'avions eteint, et s'il ne tourne pas deja (au cas ou
    Laurent l'aurait rallume entre-temps)."""
    global _kyutai_coupe_pour_casting
    if not _kyutai_coupe_pour_casting:
        return
    _kyutai_coupe_pour_casting = False
    if _moteur_kyutai_actif():
        return
    if _relancer_moteur_kyutai():
        print("Analyse terminee : moteur de voix Kyutai rallume.")


# --- Reprise d'un casting interrompu (session du 13/09/2026) ---
# Objectif : ne JAMAIS refaire payer un chapitre deja analyse. L'attribution
# etant enregistree chapitre par chapitre, la base suffit a savoir ou
# l'analyse s'est arretee ; la fiche de personnages, elle, est memorisee
# dans la table cast_fiche pour que la reprise reparte avec la meme fiche
# que celle qu'avait l'IA au moment de l'interruption.

def _chapitres_deja_traites(conn, book_id: int) -> set:
    """Index des chapitres deja analyses -- donc deja payes."""
    rows = conn.execute(
        "SELECT DISTINCT chapter_index FROM speaker_attribution WHERE book_id = ?",
        (book_id,)
    ).fetchall()
    return {row["chapter_index"] for row in rows}


def _sauver_fiche(conn, book_id: int, personnages: list) -> None:
    """Memorise la fiche de personnages construite par l'IA."""
    for perso in personnages or []:
        nom = (perso.get("nom") or "").strip()
        if not nom:
            continue
        conn.execute("""
            INSERT INTO cast_fiche (book_id, character_name, genre, age)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(book_id, character_name) DO UPDATE SET
                genre = excluded.genre,
                age   = excluded.age
        """, (book_id, nom, perso.get("genre", "H"), perso.get("age", "adulte")))


def _journaliser_erreur_casting(book_id: int, erreur, chapitre=None) -> str:
    """
    Conserve la raison d'un echec de casting dans
    data/journal_erreurs_casting.log (session du 14/09/2026).

    Pourquoi : le message n'apparaissait que dans la console du serveur, donc
    il etait perdu des que Laurent ne l'avait pas sous les yeux. Avec ce
    journal, on peut diagnostiquer un echec a posteriori, sans refaire d'appel
    payant.
    """
    try:
        chemin = DATA_DIR / "journal_erreurs_casting.log"
        with open(chemin, "a", encoding="utf-8") as f:
            f.write("\n" + "=" * 72 + "\n")
            f.write("{}  livre {}  {}\n".format(
                time.strftime("%Y-%m-%d %H:%M:%S"), book_id,
                "chapitre {}".format(chapitre) if chapitre is not None else ""))
            f.write("Erreur : {}\n".format(erreur))
            f.write(traceback.format_exc()[:4000] + "\n")
        return str(chemin)
    except Exception:
        return ""


def _fiche_de_la_saga(conn, saga: str, user_id: int, exclude_book_id: int) -> list:
    """
    Fiche de personnages construite a partir des AUTRES tomes de la meme saga
    (session du 14/09/2026).

    Sans cela, un tome neuf repart d'une fiche VIDE : le modele reinvente les
    noms (« Albert » au lieu d'« Albert de Morcerf »), le personnage n'est donc
    pas reconnu a l'heure d'attribuer les voix, et il en recoit une NOUVELLE --
    alors que la saga est justement faite pour eviter cela. Mesure du
    14/09/2026 sur le tome 5 de Monte-Cristo : 32 personnages sur 42
    consideres comme nouveaux, faute de fiche heritee.
    """
    if not saga:
        return []
    rows = conn.execute("""
        SELECT v.character_name AS nom, v.genre AS genre
        FROM voices v JOIN books b ON b.id = v.book_id
        WHERE b.saga = ? AND b.user_id = ? AND b.id != ?
        GROUP BY v.character_name
        ORDER BY v.character_name
    """, (saga, user_id, exclude_book_id)).fetchall()
    return [{"nom": row["nom"], "genre": row["genre"] or "H", "age": "adulte"}
            for row in rows]


def _charger_fiche(conn, book_id: int) -> list:
    """Fiche de personnages memorisee (liste vide si aucune)."""
    rows = conn.execute(
        "SELECT character_name, genre, age FROM cast_fiche WHERE book_id = ? ORDER BY character_name",
        (book_id,)
    ).fetchall()
    return [{"nom": r["character_name"], "genre": r["genre"], "age": r["age"]} for r in rows]


def _fiche_de_secours(conn, book_id: int) -> list:
    """Fiche reconstruite a partir des noms deja attribues, quand la fiche
    d'origine n'a pas ete memorisee (cas du tout premier plantage, anterieur
    a l'ajout de la table cast_fiche). Le genre est alors devine d'apres le
    prenom -- une erreur de genre ne change qu'une voix, et se corrige a la
    main dans la fenetre du casting."""
    from modules.voice_casting import deviner_genre
    rows = conn.execute("""
        SELECT speaker AS nom, COUNT(*) AS nb FROM speaker_attribution
        WHERE book_id = ? AND speaker != 'narration'
        GROUP BY speaker ORDER BY nb DESC
    """, (book_id,)).fetchall()
    return [{"nom": r["nom"], "genre": deviner_genre(r["nom"]), "age": "adulte"} for r in rows]


def _charger_resultats_en_base(conn, book_id: int) -> dict:
    """Relit en base l'attribution des chapitres deja traites, sous la meme
    forme que les resultats renvoyes par l'IA. Indispensable pour que la
    Passe 2 (fusion des noms) s'applique AUSSI a ces chapitres, et pour que
    la reecriture finale en base reste complete."""
    rows = conn.execute("""
        SELECT chapter_index, sentence_idx, speaker FROM speaker_attribution
        WHERE book_id = ? ORDER BY chapter_index, sentence_idx
    """, (book_id,)).fetchall()
    par_chapitre = {}
    for r in rows:
        par_chapitre.setdefault(r["chapter_index"], []).append(
            {"id": r["sentence_idx"], "locuteur": r["speaker"]}
        )
    return {
        idx: {"personnages": [], "phrases": phrases}
        for idx, phrases in par_chapitre.items()
    }


def _save_attribution(conn, book_id: int, chapter_index: int, phrases: list) -> None:
    """Enregistre le locuteur de chaque phrase d'un chapitre en base."""
    for p in phrases:
        conn.execute("""
            INSERT INTO speaker_attribution (book_id, chapter_index, sentence_idx, speaker)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(book_id, chapter_index, sentence_idx) DO UPDATE SET speaker = excluded.speaker
        """, (book_id, chapter_index, p["id"], p.get("locuteur", "narration")))
    conn.commit()


def _mode_dialogue(book) -> bool:
    """Ce livre est-il en « mode dialogue » (decoupage narration / replique) ?

    Tolerant par construction : un livre sans la colonne (base non migree, ou
    appelant qui ne l'a pas demandee) repond NON -- donc decoupage d'origine,
    jamais une surprise.
    """
    try:
        return bool(book["decoupe_dialogue"])
    except (KeyError, IndexError, TypeError):
        return False


def _mode_recolle(book) -> bool:
    """Ce livre RECOLLE-t-il ses petits morceaux (18/11/2026) ?

    Meme tolerance que `_mode_dialogue` : un livre sans la colonne (base non
    migree, ou appelant qui ne l'a pas demandee) repond NON -- donc decoupage
    d'origine, jamais une surprise.
    """
    try:
        return bool(book["decoupe_recolle"])
    except (KeyError, IndexError, TypeError):
        return False


def _regle_du_livre(book) -> str:
    """Regle de decoupage a utiliser pour ce livre (`modules/decoupage.py`).

    C'est UNE seule regle par livre, et elle doit etre la meme partout : au
    casting (les numeros enregistres dans `speaker_attribution`), dans la page
    (`_buildSentences`), dans la recherche et dans l'extrait des repliques.

    Les deux reglages se COMBINENT (18/11/2026) : le recollage est une variante
    de la meme regle de base, pas une troisieme facon de decouper.
    """
    from modules.decoupage import (REGLE_ACTUELLE, REGLE_DIALOGUE,
                                   REGLE_ACTUELLE_RECOLLE,
                                   REGLE_DIALOGUE_RECOLLE)
    if _mode_dialogue(book):
        return REGLE_DIALOGUE_RECOLLE if _mode_recolle(book) else REGLE_DIALOGUE
    return REGLE_ACTUELLE_RECOLLE if _mode_recolle(book) else REGLE_ACTUELLE


def _livre_jamais_attribue(conn, book_id: int) -> bool:
    """Le livre n'a AUCUNE attribution enregistree ?

    C'est la seule condition qui autorise a CHANGER le decoupage : sans
    attribution, il n'y a aucun numero de phrase a respecter. D'ou le compte en
    base plutot qu'une lecture de `cast_status` -- un livre interrompu en plein
    casting a des chapitres deja attribues, et ceux-la doivent garder leur
    decoupage.
    """
    return conn.execute(
        "SELECT COUNT(*) FROM speaker_attribution WHERE book_id = ?",
        (book_id,)).fetchone()[0] == 0


def _regle_pour_casting(book, jamais_attribue: bool) -> str:
    """La regle que le PROCHAIN casting de ce livre utilisera vraiment.

    Un livre jamais attribue passe en narration separee AVANT le premier appel a
    l'IA (voir `start_casting`) : l'estimation de cout doit donc etre calculee
    avec la meme regle, sinon on annonce un prix pour un autre decoupage. L'ecart
    mesure est faible (moins de 1 % : +375 morceaux sur 24 841 pour « 22/11/63 »),
    mais un prix affiche doit dire la verite.
    """
    from modules.decoupage import (REGLE_ACTUELLE, REGLE_DIALOGUE,
                                   REGLE_ACTUELLE_RECOLLE,
                                   REGLE_DIALOGUE_RECOLLE)
    if _mode_dialogue(book) or jamais_attribue:
        return REGLE_DIALOGUE_RECOLLE if _mode_recolle(book) else REGLE_DIALOGUE
    return REGLE_ACTUELLE_RECOLLE if _mode_recolle(book) else REGLE_ACTUELLE


async def _passe_echanges_du_casting(conn, book_id: int, chapters: list,
                                     regle: str, provider: str = "gemini") -> dict:
    """LA PASSE ECHANGES dans le casting (15/12/2026).

    Demande de Laurent : « un LLM n'est pas au niveau d'un enfant de 12 ans
    pour comprendre qui parle ». La Passe 1 envoie des lots de 150 phrases et
    demande un locuteur par phrase : un formulaire. Ici, on renvoie a l'IA
    chaque ECHANGE SUSPECT -- la CONVERSATION ENTIERE, un appel par echange
    (`modules/echanges.py`). Le declencheur est l'INCOHERENCE : un
    paragraphe-replique qui porte deux personnages differents. Mesure du
    15/12/2026 sur *Terrienne* : 4 incoherences contre 128 simples ruptures
    d'alternance, dont 4 sur 5 sont un enchainement NORMAL -- le casting ne
    paie donc que pour les vrais defauts (`forts_seulement=True`).

    GARDE-FOU DE QUALITE : une relecture n'est ecrite QUE si elle REDUIT le
    nombre de defauts mesures sur cet echange. Sinon on garde l'attribution de
    la Passe 1 -- une passe de plus ne doit pas ajouter de la variance la ou
    tout allait bien. Un nom de personnage inconnu du casting n'est jamais
    ecrit.

    Rien n'est jamais bloquant : une erreur ici laisse le casting tel qu'il
    est (meme principe que la fiche de narration).
    """
    from modules import echanges as _echanges
    from modules import corrections as _corrections
    from modules.pov import narrateurs_du_livre

    fiches = {}
    for nom, genre, age in conn.execute(
            "SELECT character_name, genre, age FROM cast_fiche "
            "WHERE book_id = ?", (book_id,)):
        fiches[nom] = {'nom': nom, 'genre': genre, 'age': age}

    attributions = {}
    for chapitre, idx, speaker in conn.execute(
            "SELECT chapter_index, sentence_idx, speaker "
            "FROM speaker_attribution WHERE book_id = ?", (book_id,)):
        attributions.setdefault(chapitre, {})[idx] = speaker

    narrateurs = narrateurs_du_livre(conn, book_id)
    noms_du_livre = {ligne[0] for ligne in conn.execute(
        "SELECT character_name FROM voices WHERE book_id = ?", (book_id,))}

    appels = ecrits = refuses = 0
    for ch in chapters:
        locuteurs = dict(attributions.get(ch['index'], {}))
        if not locuteurs:
            continue
        noms = {v for v in locuteurs.values() if v != 'narration'}
        fiche_chapitre = [fiches[n] for n in sorted(noms) if n in fiches]
        if not fiche_chapitre:
            continue
        resultats, nb = await _echanges.analyser_chapitre(
            ch['text'], regle, locuteurs, fiche_chapitre, provider=provider,
            narration=narrateurs.get(ch['index']), forts_seulement=True)
        appels += nb
        for r in resultats:
            debut, fin = r['debut'], r['fin']
            apres = dict(locuteurs)
            for idx, nom in r['propose'].items():
                if not debut <= idx <= fin:
                    continue
                if nom != 'narration' and nom not in noms_du_livre:
                    continue          # jamais un personnage hors casting
                apres[idx] = nom
            changements = [(idx, locuteurs.get(idx), apres.get(idx))
                           for idx in sorted(apres)
                           if debut <= idx <= fin
                           and locuteurs.get(idx) != apres.get(idx)]
            if not changements:
                continue
            avant_n = _echanges.defauts(ch['text'], regle, locuteurs, debut, fin)
            apres_n = _echanges.defauts(ch['text'], regle, apres, debut, fin)
            if apres_n >= avant_n:
                refuses += 1
                continue
            for idx, _avant, nouveau in changements:
                if _corrections.corriger_phrase(
                        conn, book_id, ch['index'], idx, nouveau,
                        source='ia', note='passe echanges (casting)'):
                    ecrits += 1
            locuteurs.update(apres)
    return {'appels': appels, 'ecrits': ecrits, 'refuses': refuses}



async def _process_remaining_chapters(book_id: int, chapters: list, fiche_depart: list, premier_resultat: dict, premier_index: int, provider: str = "gemini", voix_figees: dict = None, regle: str = None) -> None:
    """
    Tache de fond : analyse les chapitres qui n'ont pas encore d'attribution
    (le premier d'entre eux -- premier_index -- a deja ete traite et
    sauvegarde avant l'appel a cette fonction, de facon synchrone, pour la
    barre de progression visible cote UI).
    Les chapitres deja en base, meme issus d'un lancement precedent
    interrompu, ne sont JAMAIS reanalyses : ils sont relus tels quels
    (session du 13/09/2026 -- on ne paie jamais deux fois le meme chapitre).
    Une fois tous les chapitres traites, lance la Passe 2 (fusion des
    doublons + attribution des voix) et enregistre le resultat final.
    premier_resultat / premier_index valent None quand l'analyse reprend
    alors que tous les chapitres sont deja en base : il ne reste plus que
    la Passe 2 a faire.
    """
    from modules import voice_casting

    total = len(chapters)

    conn = get_db()
    resultats_base = _charger_resultats_en_base(conn, book_id)
    # La fiche de narration deja connue du livre (table `pov_narrateurs`,
    # 14/12/2026) : le prompt du casting la lit, une ligne par chapitre.
    from modules.pov import (enregistrer_narrateur, narrateurs_du_livre)
    narrateurs = narrateurs_du_livre(conn, book_id)
    conn.close()

    # Un emplacement par chapitre, dans l'ordre du livre : rempli soit par la
    # relecture en base (deja paye), soit par le chapitre fait en direct,
    # soit laisse vide pour l'analyse a venir.
    resultats = [None] * total
    for i, chapter in enumerate(chapters):
        if premier_index is not None and chapter["index"] == premier_index:
            resultats[i] = premier_resultat
        elif chapter["index"] in resultats_base:
            resultats[i] = resultats_base[chapter["index"]]

    fiche = fiche_depart
    faits = sum(1 for r in resultats if r is not None)

    try:
        # La fiche est memorisee des maintenant : si l'analyse s'arrete ici,
        # une reprise repartira de la fiche exacte du dernier chapitre
        # analyse, au lieu de la reconstruire a l'aveugle.
        conn = get_db()
        _sauver_fiche(conn, book_id, fiche)
        conn.execute(
            "UPDATE books SET cast_status = ? WHERE id = ?",
            (f"processing:{faits}/{total}", book_id)
        )
        conn.commit()
        conn.close()

        for i, chapter in enumerate(chapters):
            if resultats[i] is not None:
                continue  # deja paye lors d'un lancement precedent

            result = await voice_casting.analyze_chapter(
                chapter["text"], fiche_personnages=fiche, provider=provider,
                provider_repli=MOTEURS_DE_SECOURS, regle=regle,
                narration=narrateurs.get(chapter["index"]),
            )
            fiche = result["personnages"]
            resultats[i] = result
            faits += 1

            conn = get_db()
            _save_attribution(conn, book_id, chapter["index"], result["phrases"])
            _sauver_fiche(conn, book_id, fiche)
            conn.execute(
                "UPDATE books SET cast_status = ? WHERE id = ?",
                (f"processing:{faits}/{total}", book_id)
            )
            conn.commit()
            conn.close()

        # fiche_brute est transmise explicitement : sur une reprise, la fiche
        # ne peut pas etre deduite des resultats, puisque les chapitres relus
        # en base ne portent pas de fiche de personnages.
        consolidation = await voice_casting.consolidate_book(
            resultats, provider=provider, voix_figees=voix_figees, fiche_brute=fiche or None
        )
        if not consolidation.get("voix"):
            raise RuntimeError("Passe 2 sans voix generee (fiche vide ou reponse IA incomplete)")

        conn = get_db()
        # La fusion des doublons a deja ete appliquee en memoire a
        # 'resultats' par consolidate_book -- on reecrit donc l'attribution
        # complete en base pour que les noms de personnages soient definitifs.
        conn.execute("DELETE FROM speaker_attribution WHERE book_id = ?", (book_id,))
        for chapter, result in zip(chapters, resultats):
            _save_attribution(conn, book_id, chapter["index"], result["phrases"])

        conn.execute("DELETE FROM voices WHERE book_id = ?", (book_id,))
        for nom, v in consolidation["voix"].items():
            conn.execute(
                "INSERT INTO voices (book_id, character_name, voice_id, pitch, rate, genre, line_count) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (book_id, nom, v["voice_id"], v["pitch"], v.get("rate", "+0%"), v.get("genre", "H"), v.get("line_count", 0))
            )

        # LA « FICHE DE NARRATION » (14/12/2026) : qui raconte chaque chapitre ?
        # Posee APRES la Passe 2 -- l'attribution est en base (aux numeros du
        # livre) et les noms de `voices` sont definitifs. GRATUITE si le livre
        # n'alterne pas : la mesure de `modules/pov.py` l'ecarte avant tout
        # appel (un roman a un seul narrateur ne paie rien). Un chapitre deja
        # designe (decision humaine, ou outil de l'atelier) n'est PAS reecrit.
        try:
            attributions = {
                (ligne[0], ligne[1]): ligne[2] for ligne in conn.execute(
                    "SELECT chapter_index, sentence_idx, speaker "
                    "FROM speaker_attribution WHERE book_id = ?", (book_id,))
            }
            deja = narrateurs_du_livre(conn, book_id)
            ligne_titre = conn.execute(
                "SELECT title FROM books WHERE id = ?", (book_id,)).fetchone()
            resultat = await voice_casting.analyser_narration(
                chapters, attributions, list(consolidation["voix"].keys()),
                titre_livre=(ligne_titre[0] if ligne_titre else "") or "",
                provider=provider, regle=regle, deja=set(deja))
            ecrits = 0
            for index, designation in resultat["designations"].items():
                if index in deja:
                    continue
                enregistrer_narrateur(conn, book_id, index,
                                      designation["narrateur"], "ia",
                                      designation.get("preuve") or "")
                ecrits += 1
            conn.commit()
            if resultat["alterne"]:
                print("Narration : %d chapitre(s) designe(s) (%d appel(s))"
                      % (ecrits, resultat["appels"]))
            else:
                print("Narration : le livre n'alterne pas deux instances --"
                      " passe non demandee (0 appel)")
        except Exception as erreur_narration:
            # Une passe de plus ne doit JAMAIS faire echouer un casting paye.
            print("Narration non etablie (le casting reste valable) : %s"
                  % str(erreur_narration)[:160])

        # LA PASSE ECHANGES (15/12/2026) : les DIALOGUES relus comme des
        # conversations. Elle ne coute QUE les echanges suspects (0 appel sur un
        # chapitre sans defaut) et n'ecrit une relecture que si elle REDUIT le
        # nombre de defauts mesures sur l'echange.
        try:
            bilan = await _passe_echanges_du_casting(conn, book_id, chapters,
                                                     regle, provider)
            if bilan['appels']:
                print("Echanges : %d appel(s), %d phrase(s) corrigee(s), "
                      "%d relecture(s) ecartee(s) (elle n'ameliorait rien)"
                      % (bilan['appels'], bilan['ecrits'], bilan['refuses']))
            else:
                print("Echanges : aucun echange suspect -- passe non demandee"
                      " (0 appel)")
        except Exception as erreur_echanges:
            print("Echanges non etablis (le casting reste valable) : %s"
                  % str(erreur_echanges)[:160])

        # Cout reel mesure (session du 13/09/2026). Le fournisseur annonce
        # lui-meme ses tokens, y compris ceux de reflexion que l'estimation
        # d'avant-lancement ne comptait pas : on les affiche pour pouvoir
        # comparer avec la facture reelle.
        t = voice_casting.tokens_session(provider)
        print("Tokens IA mesures : {} appels | entree {} | sortie {} | reflexion {} "
              "-> ~{:.2f} $ estimes (tarifs de reference de l'app)".format(
                  t["appels"], t["entree"], t["sortie"], t["reflexion"], t["cout_usd_estime"]))

        conn.execute("UPDATE books SET cast_status = 'done' WHERE id = ?", (book_id,))
        conn.commit()
        conn.close()

    except Exception as e:
        conn = get_db()
        conn.execute("UPDATE books SET cast_status = 'error' WHERE id = ?", (book_id,))
        conn.commit()
        conn.close()
        _journaliser_erreur_casting(book_id, e)
        print(f"Erreur casting voix (livre {book_id}) : {e}")

    finally:
        # Quoi qu'il arrive -- succes ou echec -- on rallume le moteur de voix
        # s'il avait ete eteint pour liberer la carte pendant cette analyse.
        _restaurer_moteur_kyutai()


@app.get("/api/books/{book_id}/cover")
async def get_cover(book_id: int, user_id: int):
    conn = get_db()
    book = conn.execute(
        "SELECT cover_path FROM books WHERE id = ? AND user_id = ?", (book_id, user_id)
    ).fetchone()
    conn.close()
    if not book or not book["cover_path"]:
        raise HTTPException(404, "Couverture introuvable")
    cover_path = LIBRARY_DIR / book["cover_path"]
    if not cover_path.exists():
        raise HTTPException(404, "Couverture introuvable")

    # Le type MIME est deduit du contenu reel du fichier, pas de son
    # extension : certains fichiers sont des PNG stockes avec .jpg.
    with open(str(cover_path), "rb") as f:
        head = f.read(16)
    ext = sniff_image_type(head)
    media = {
        "png":  "image/png",
        "jpg":  "image/jpeg",
        "gif":  "image/gif",
        "webp": "image/webp",
    }.get(ext)
    if media:
        return FileResponse(str(cover_path), media_type=media, headers={"Cache-Control": "no-store"})
    return FileResponse(str(cover_path), headers={"Cache-Control": "no-store"})

def _fetch_saga_voix_figees(conn, saga: str, user_id: int, exclude_book_id: int) -> dict:
    """
    Recupere les voix deja figees sur les autres tomes de la meme saga
    (le tome le plus anciennement ajoute fait reference en cas de
    divergence). Cle = nom de personnage exact (session du 22/08/2026).
    """
    if not saga:
        return {}
    rows = conn.execute(
        """
        SELECT v.character_name, v.voice_id, v.pitch, v.rate, v.genre
        FROM voices v
        JOIN books b ON v.book_id = b.id
        WHERE b.saga = ? AND b.user_id = ? AND b.id != ?
        ORDER BY b.date_added ASC, b.id ASC
        """,
        (saga, user_id, exclude_book_id)
    ).fetchall()
    figees = {}
    for row in rows:
        figees.setdefault(row["character_name"], {
            "voice_id": row["voice_id"],
            "pitch": row["pitch"],
            "rate": row["rate"] or "+0%",
            "genre": row["genre"],
        })
    return figees


@app.get("/api/llm/local")
async def local_engine_status():
    """
    Etat du moteur de langage LOCAL (Ollama) : l'interface s'en sert pour
    proposer -- ou desactiver -- le choix « modele local » dans la fenetre de
    selection du moteur, et pour expliquer quoi faire si Ollama ne repond pas
    (session du 13/09/2026). Aucun appel payant, aucun texte transmis.
    """
    from modules import voice_casting
    return voice_casting.local_disponible()


@app.get("/api/books/{book_id}/cast/estimate")
async def get_cast_estimate(book_id: int, user_id: int, provider: str = "gemini"):
    """
    Estimation du cout d'un lancement voix multiples (tokens + USD) SANS
    lancer d'appel IA : decoupe les chapitres en phrases, compte les appels
    Passe 1 + Passe 2, applique les tarifs du provider choisi. Affiche a
    l'utilisateur avant qu'il ne valide ("Activer voix multiples").
    Seuls les chapitres RESTANT a analyser sont comptes : sur une reprise,
    l'estimation annonce ce qui reste reellement a payer, jamais le livre
    entier (session du 13/09/2026).
    """
    conn = get_db()
    book = conn.execute(
        "SELECT * FROM books WHERE id = ? AND user_id = ?", (book_id, user_id)
    ).fetchone()
    deja_traites = _chapitres_deja_traites(conn, book_id)
    # Un livre jamais attribue passera en narration separee au lancement du
    # casting (voir start_casting) : l'estimation doit donc compter les MEMES
    # phrases que lui, sans quoi on annoncerait un prix pour un autre decoupage.
    jamais_attribue = _livre_jamais_attribue(conn, book_id)
    conn.close()
    if not book:
        raise HTTPException(404, "Livre introuvable")

    epub_path = str(LIBRARY_DIR / book["filename"])
    from core.epub_parser import get_chapters
    from modules import voice_casting

    chapters = get_chapters(epub_path)
    if not chapters:
        raise HTTPException(400, "Livre vide, impossible d'estimer le cout")

    restants = [c for c in chapters if c["index"] not in deja_traites]
    texts = [c.get("text") or "" for c in restants]
    # L'estimation doit compter les MEMES phrases que le casting : en mode
    # dialogue, le decoupage cree quelques morceaux de plus (les beats de
    # narration separes des repliques).
    return voice_casting.estimate_cast_cost(
        texts, provider, _regle_pour_casting(book, jamais_attribue))


@app.post("/api/books/{book_id}/cast")
async def start_casting(book_id: int, user_id: int, provider: str = "gemini"):
    """
    Demarre -- ou REPREND -- l'analyse multi-voix d'un livre. Traite le
    premier chapitre restant en direct (l'appelant attend la reponse --
    d'ou la barre de progression visible cote UI), puis lance les chapitres
    suivants en tache de fond.
    Les chapitres deja analyses lors d'un lancement precedent ne sont JAMAIS
    refactures : la reprise repart exactement ou l'analyse s'etait arretee,
    et si tous les chapitres sont deja la, seule la Passe 2 est relancee
    (session du 13/09/2026 -- plus jamais deux fois le meme chapitre paye).
    Si le livre appartient a une saga, les personnages deja castes sur
    d'autres tomes gardent leur voix/pitch/vitesse (session du 22/08/2026).
    """
    conn = get_db()
    book = conn.execute(
        "SELECT * FROM books WHERE id = ? AND user_id = ?", (book_id, user_id)
    ).fetchone()
    if not book:
        conn.close()
        raise HTTPException(404, "Livre introuvable")
    book = dict(book)

    # Garde-fou : deux lancements simultanes sur le meme livre feraient payer
    # deux fois les memes chapitres (deux taches de fond en parallele, chacune
    # ignorant le travail de l'autre).
    if str(book.get("cast_status") or "").startswith("processing"):
        conn.close()
        raise HTTPException(409, "Un traitement voix multiples est deja en cours pour ce livre.")

    # --- DECOUPAGE D'ABORD, PUIS L'IA (22/09/2026) ---------------------------
    # Demande de Laurent : « Il faut que ce soit automatique : si je caste un
    # nouveau livre, il doit etre decoupe avant envoi a Gemini. » Pour un livre
    # JAMAIS attribue, on active donc la narration separee AVANT le premier appel.
    #   - le prix ne change pas (mesure du 22/09/2026 : +0,8 % sur « 22/11/63 »,
    #     ecart nul sur les autres -- le decoupage fin cree quelques morceaux de
    #     plus, mais chacun est plus court) ;
    #   - la qualite, si : le beat de narration revient au NARRATEUR et la
    #     replique au personnage, du premier coup -- donc pas de second passage
    #     a payer, et rien a corriger a la main.
    # Un livre DEJA attribue n'est jamais touche ici : ses numeros de phrases
    # sont enregistres, changer le decoupage decalerait ses voix (c'est le role
    # de la migration, `test_voix/_migrer_index_dialogue.py`, qui repare les
    # index existants).
    if _livre_jamais_attribue(conn, book_id) and not _mode_dialogue(book):
        conn.execute("UPDATE books SET decoupe_dialogue = 1 WHERE id = ?",
                     (book_id,))
        conn.commit()
        book["decoupe_dialogue"] = 1
        print("Casting livre %s : jamais attribue -> narration separee (mode "
              "dialogue) activee AVANT le premier appel a l'IA." % book_id)

    voix_figees = _fetch_saga_voix_figees(conn, book.get("saga"), user_id, book_id)
    deja_traites = _chapitres_deja_traites(conn, book_id)
    # Fiche de depart, par ordre de fiabilite :
    #   1. la fiche memorisee de CE livre (reprise apres une erreur) ;
    #   2. a defaut, une fiche reconstruite depuis ses noms deja en base ;
    #   3. a defaut, la fiche des AUTRES TOMES de la meme saga -- indispensable
    #      pour qu'un tome neuf reutilise les noms canoniques des precedents
    #      (sinon les personnages changent de voix d'un tome a l'autre).
    fiche_depart = (_charger_fiche(conn, book_id)
                    or _fiche_de_secours(conn, book_id)
                    or _fiche_de_la_saga(conn, book.get("saga"), user_id, book_id))

    # La fiche de narration deja connue du livre (table `pov_narrateurs`,
    # 14/12/2026) : si le livre a deja ses designations, le prompt du casting
    # les lit (une ligne par chapitre). Sinon : dict vide, prompt inchange.
    from modules.pov import narrateurs_du_livre
    narrateurs = narrateurs_du_livre(conn, book_id)

    conn.execute(
        "UPDATE books SET multi_voice_enabled = 1, cast_status = 'processing' WHERE id = ?",
        (book_id,)
    )
    conn.commit()
    conn.close()

    epub_path = str(LIBRARY_DIR / book["filename"])
    from core.epub_parser import get_chapters
    from modules import voice_casting

    chapters = get_chapters(epub_path)
    if not chapters:
        raise HTTPException(400, "Livre vide, impossible d'analyser les voix")

    # Analyse en LOCAL : le modele de langage a besoin de la carte graphique,
    # que le moteur de voix Kyutai occupe (5,6 Go sur 8). On l'eteint donc le
    # temps du traitement, et on le rallume a la fin. Un casting EN LIGNE
    # (Gemini, DeepSeek, Mistral) ne touche a rien : le texte part sur
    # internet, la carte reste libre.
    if provider == "local":
        _liberer_la_carte_pour_analyse_locale()

    restants = [c for c in chapters if c["index"] not in deja_traites]

    if not restants:
        # Tous les chapitres sont deja payes : on ne relance QUE la Passe 2
        # (fusion des noms + attribution des voix), bien moins couteuse
        # qu'une nouvelle Passe 1.
        conn = get_db()
        conn.execute(
            "UPDATE books SET cast_status = ? WHERE id = ?",
            (f"processing:{len(chapters)}/{len(chapters)}", book_id)
        )
        conn.commit()
        conn.close()

        asyncio.create_task(
            _process_remaining_chapters(book_id, chapters, fiche_depart, None, None, provider, voix_figees, _regle_du_livre(book))
        )

        return {
            "ok": True,
            "reprise": True,
            "chapter_count": len(chapters),
            "cast_status": f"processing:{len(chapters)}/{len(chapters)}"
        }

    premier = restants[0]
    try:
        first_result = await voice_casting.analyze_chapter(
            premier["text"], fiche_personnages=fiche_depart, provider=provider,
            provider_repli=MOTEURS_DE_SECOURS, regle=_regle_du_livre(book),
            narration=narrateurs.get(premier["index"]),
        )
    except Exception as e:
        # L'echec du premier chapitre ne doit pas laisser le livre bloque en
        # 'processing' (le bouton refuserait alors de relancer, et il
        # faudrait redemarrer l'app). On repasse en 'error' : la reprise
        # repartira de CE chapitre, rien d'autre n'a ete facture entre-temps.
        conn = get_db()
        conn.execute("UPDATE books SET cast_status = 'error' WHERE id = ?", (book_id,))
        conn.commit()
        conn.close()
        print(f"Erreur casting voix (livre {book_id}, chapitre {premier['index'] + 1}) : {e}")
        # L'analyse s'arrete : on rend le moteur de voix tout de suite.
        _restaurer_moteur_kyutai()
        raise HTTPException(502, f"Analyse du chapitre {premier['index'] + 1} impossible : {e}")

    conn = get_db()
    _save_attribution(conn, book_id, premier["index"], first_result["phrases"])
    _sauver_fiche(conn, book_id, first_result["personnages"])
    faits = len(deja_traites) + 1
    conn.execute(
        "UPDATE books SET cast_status = ? WHERE id = ?",
        (f"processing:{faits}/{len(chapters)}", book_id)
    )
    conn.commit()
    conn.close()

    asyncio.create_task(
        _process_remaining_chapters(book_id, chapters, first_result["personnages"], first_result, premier["index"], provider, voix_figees, _regle_du_livre(book))
    )

    return {
        "ok": True,
        "reprise": bool(deja_traites),
        "chapter_count": len(chapters),
        "cast_status": f"processing:{faits}/{len(chapters)}"
    }


@app.get("/api/books/{book_id}/cast/status")
async def get_cast_status(book_id: int, user_id: int):
    """Renvoie l'avancement du traitement multi-voix pour un livre."""
    conn = get_db()
    book = conn.execute(
        "SELECT cast_status, multi_voice_enabled FROM books WHERE id = ? AND user_id = ?",
        (book_id, user_id)
    ).fetchone()
    conn.close()
    if not book:
        raise HTTPException(404, "Livre introuvable")
    return dict(book)


@app.put("/api/books/{book_id}/cast/voice")
async def update_character_voice(book_id: int, user_id: int, request: VoiceUpdateRequest):
    """Change manuellement la voix attribuee a un personnage."""
    conn = get_db()
    book = conn.execute(
        "SELECT id FROM books WHERE id = ? AND user_id = ?", (book_id, user_id)
    ).fetchone()
    if not book:
        conn.close()
        raise HTTPException(404, "Livre introuvable")

    conn.execute(
        "UPDATE voices SET voice_id = ?, rate = ?, pitch = ? WHERE book_id = ? AND character_name = ?",
        (request.voice_id, request.rate, request.pitch, book_id, request.character_name)
    )

    # Propagation automatique aux autres tomes de la meme saga (choix de
    # Laurent, session du 22/08/2026) : si ce personnage existe deja dans
    # un tome frere (meme nom exact), sa voix/pitch/vitesse est alignee.
    # Ne cree jamais de nouvelle ligne dans un tome frere -- uniquement
    # les personnages qui y sont deja references.
    saga_row = conn.execute("SELECT saga FROM books WHERE id = ?", (book_id,)).fetchone()
    if saga_row and saga_row["saga"]:
        conn.execute(
            """
            UPDATE voices SET voice_id = ?, rate = ?, pitch = ?
            WHERE character_name = ? AND book_id IN (
                SELECT id FROM books WHERE saga = ? AND user_id = ? AND id != ?
            )
            """,
            (request.voice_id, request.rate, request.pitch,
             request.character_name, saga_row["saga"], user_id, book_id)
        )

    conn.commit()
    conn.close()
    return {"ok": True}


@app.put("/api/books/{book_id}/cast/lock")
async def lock_character_voice(book_id: int, user_id: int, request: VoiceLockRequest):
    """
    Verrouille (ou deverrouille) la voix d'un personnage : un personnage
    verrouille garde sa voix lors d'un re-cast, les autres sont redistribues
    par POST /cast/reassign (session du 12/09/2026).
    """
    conn = get_db()
    book = conn.execute(
        "SELECT id FROM books WHERE id = ? AND user_id = ?", (book_id, user_id)
    ).fetchone()
    if not book:
        conn.close()
        raise HTTPException(404, "Livre introuvable")

    conn.execute(
        "UPDATE voices SET locked = ? WHERE book_id = ? AND character_name = ?",
        (1 if request.locked else 0, book_id, request.character_name)
    )
    conn.commit()
    conn.close()
    return {"ok": True, "locked": bool(request.locked)}


def _preparer_recaste(rows, alias_rows, fiche_rows, figees_saga):
    """Prepare un re-cast : groupes d'alias, personnages, voix figees.

    PARTAGEE par les DEUX re-casts -- le gratuit (par criteres) et celui avec
    l'IA -- pour qu'ils ne divergent jamais sur les verrous et la coherence de
    saga. C'est la seule facon d'etre sur que « Re-caster » et « Re-caster avec
    l'IA » respectent exactement les memes regles.

    Renvoie (groupes, personnages, compte_phrases, voix_figees, by_name).
    """
    # Un personnage peut etre un GROUPE d'alias : on traite le groupe comme
    # une seule fiche (repliques additionnees) et on applique la meme voix a
    # tous ses membres, sauf ceux verrouilles individuellement.
    alias_map = {r["alias_name"]: r["canonical_name"] for r in alias_rows}
    by_name = {r["character_name"]: r for r in rows}
    groupes = {}
    for r in rows:
        canon = alias_map.get(r["character_name"], r["character_name"])
        if canon not in by_name:
            canon = r["character_name"]
        groupes.setdefault(canon, []).append(r)

    # On rejoue la meme attribution que lors du casting initial, en passant
    # les groupes verrouilles comme "voix figees" -- mecanisme deja utilise
    # pour les sagas, donc comportement identique et eprouve.
    personnages = []
    compte_phrases = {}
    voix_figees = {}
    ages_fiche = {r["character_name"]: (r["age"] or "adulte") for r in fiche_rows}
    for canon, membres in groupes.items():
        head = by_name.get(canon, membres[0])
        personnages.append({"nom": canon, "genre": head["genre"] or "H",
                            "age": ages_fiche.get(canon) or "adulte"})
        compte_phrases[canon] = sum((m["line_count"] or 0) for m in membres)
        if head["locked"]:
            voix_figees[canon] = {
                "voice_id": head["voice_id"],
                "pitch": head["pitch"],
                "rate": head["rate"] or "+0%",
                "genre": head["genre"] or "H",
            }

    # Les voix des AUTRES TOMES completent les verrous, sans les ecraser : un
    # personnage deja caste dans la saga (voir le tome le plus ancien) garde sa
    # voix, meme s'il n'est pas verrouille dans ce tome-ci. C'est ce qui preserve
    # la coherence d'une saga lors d'un re-cast.
    for nom, fiche in figees_saga.items():
        voix_figees.setdefault(nom, fiche)

    return groupes, personnages, compte_phrases, voix_figees, by_name


@app.post("/api/books/{book_id}/cast/reassign")
async def reassign_voices(book_id: int, user_id: int, par_criteres: bool = True):
    """
    Re-cast GRATUIT d'un livre deja caste : on garde l'attribution des
    locuteurs deja stockee (table speaker_attribution) et on redistribue
    uniquement les voix dans le catalogue courant -- nouvelles voix Kokoro
    incluses -- sans AUCUN appel IA.

    Les personnages verrouilles (case "garder" de la fenetre du casting)
    conservent exactement leur voix ; les autres recoivent une nouvelle voix
    dediee ou generique selon leur nombre de repliques. Le pitch et la
    vitesse existants sont conserves : seule la voix change.

    par_criteres (16/09/2026, actif par defaut) : les voix sont choisies
    d'apres les ANNOTATIONS D'ECOUTE de Laurent (age, timbre, debit -- voir
    voice_casting._classement_voix), et d'apres l'AGE reel des personnages
    (table cast_fiche). Les personnages verrouilles et les voix figees de
    saga restent prioritaires.
    `?par_criteres=false` revient au tri precedent, par paliers d'etoiles :
    utile pour comparer les deux attributions sur un meme livre.
    """
    conn = get_db()
    book = conn.execute(
        "SELECT id, cast_status, saga FROM books WHERE id = ? AND user_id = ?",
        (book_id, user_id)
    ).fetchone()
    if not book:
        conn.close()
        raise HTTPException(404, "Livre introuvable")
    if (book["cast_status"] or "none") != "done":
        conn.close()
        raise HTTPException(400, "Ce livre n'est pas encore caste")

    rows = conn.execute(
        "SELECT character_name, voice_id, pitch, rate, genre, line_count, locked FROM voices WHERE book_id = ?",
        (book_id,)
    ).fetchall()
    alias_rows = conn.execute(
        "SELECT alias_name, canonical_name FROM character_aliases WHERE book_id = ?", (book_id,)
    ).fetchall()
    # L'AGE des personnages n'est pas dans la table voices (qui ne stocke que la
    # voix attribuee) : il vient de la FICHE du casting. Sans lui, l'attribution
    # par criteres traiterait tout le monde comme un adulte (constat du
    # 16/09/2026 : l'ancien re-cast forcait "adulte" en dur).
    fiche_rows = conn.execute(
        "SELECT character_name, age FROM cast_fiche WHERE book_id = ?", (book_id,)
    ).fetchall()
    # Coherence de SAGA (16/09/2026, demande de Laurent) : les voix des AUTRES
    # TOMES font reference, comme au casting complet. Sans cela, un re-cast sur
    # un tome rendait a un personnage une voix DIFFERENTE de celle de son tome
    # de reference (le plus ancien ajoute) -- la saga partait en morceaux.
    # Le re-cast ne le faisait pas jusqu'ici : seul le casting complet appelait
    # cette fonction. Les verrous locaux du livre re-caste restent prioritaires
    # (voir plus bas : ils sont ecrits en premier dans voix_figees).
    figees_saga = _fetch_saga_voix_figees(conn, book["saga"], user_id, book_id)
    conn.close()
    if not rows:
        raise HTTPException(400, "Aucun personnage a re-caster")

    from modules import voice_casting

    # Preparation PARTAGEE avec le re-cast par IA (voir _preparer_recaste) :
    # groupes d'alias, ages lus dans cast_fiche, verrous, voix figees de saga.
    groupes, personnages, compte_phrases, voix_figees, by_name = _preparer_recaste(
        rows, alias_rows, fiche_rows, figees_saga)

    nouvelles = voice_casting.assign_voices(personnages, compte_phrases,
                                            voix_figees=voix_figees,
                                            par_criteres=par_criteres)

    conn = get_db()
    modifies = 0
    for canon, membres in groupes.items():
        head = by_name.get(canon, membres[0])
        if head["locked"]:
            voix_groupe = head["voice_id"]
        else:
            cible = nouvelles.get(canon)
            if not cible:
                continue
            voix_groupe = cible["voice_id"]
        for m in membres:
            # un alias verrouille individuellement garde sa voix propre
            if m["locked"] and m["character_name"] != canon:
                continue
            conn.execute(
                "UPDATE voices SET voice_id = ? WHERE book_id = ? AND character_name = ?",
                (voix_groupe, book_id, m["character_name"])
            )
            modifies += 1
    conn.commit()
    conn.close()
    return {"ok": True, "modifies": modifies, "gardes": len(voix_figees)}


def _decouper_phrases_du_chapitre(texte: str, regle: str = None) -> list:
    """Les phrases d'un chapitre, decoupees COMME LE FAIT LA PAGE.

    C'est indispensable : `speaker_attribution.sentence_idx` est calcule sur ce
    decoupage precis (frontend/app.js, `_buildSentences`) -- paragraphes
    separes par une ligne vide, puis phrases coupees apres un point, un point
    d'interrogation, d'exclamation, une ellipse ou un guillemet fermant, SAUF
    apres une abreviation de civilite (M., Mme... : le nom qui suit fait partie
    de la meme phrase), et phrases de 4 caracteres ou plus conservees.

    Depuis le 18/09/2026, il n'y a plus qu'UNE regle, ecrite une seule fois
    (`modules/decoupage.py`) et appelee par la page, le casting, le re-cast et
    la recherche. Les index de `speaker_attribution` ont ete migres en
    consequence (`test_voix/_migrer_index_phrases.py`).

    Si ce decoupage s'ecarte de celui de la page, l'appelant s'en apercoit (il
    compare les indices au nombre de phrases) et se passe des repliques :
    mieux vaut un re-cast sans extraits qu'un re-cast avec les repliques d'un
    AUTRE personnage.
    """
    from modules.decoupage import phrases as _decouper, REGLE_ACTUELLE
    return _decouper(texte or "", regle or REGLE_ACTUELLE)


def _repliques_des_personnages(conn, book, personnages, maximum=3,
                               chapitres_max=20):
    """{nom: [replique, ...]} : quelques repliques des premiers chapitres.

    Le texte n'est pas en base (la table `speaker_attribution` ne garde que
    « qui parle ») : il faut donc relire l'epub. On borne le travail -- on
    s'arrete des que chaque personnage a ses repliques, et apres
    `chapitres_max` chapitres. Un re-cast doit rester une operation de
    quelques secondes, pas une relecture complete du livre.

    Renvoie aussi les chapitres ECARTES (decoupage non aligne sur celui de la
    page), pour pouvoir le dire a l'utilisateur plutot que de faire semblant.
    """
    from core.epub_parser import get_chapters

    noms = {p["nom"] for p in personnages}
    trouvees = {}
    ecartes = set()
    chemin = str(LIBRARY_DIR / book["filename"])

    try:
        chapitres = get_chapters(chemin)
    except Exception:
        return trouvees, ecartes

    # Une SEULE lecture du livre (l'analyse est faite une fois), puis on
    # parcourt les premiers chapitres : c'est la que les personnages se
    # presentent, et cela suffit pour entendre leur facon de parler.
    for position, chapitre in enumerate(chapitres[:chapitres_max]):
        index = chapitre.get("index", position)
        rows = conn.execute(
            "SELECT sentence_idx, speaker FROM speaker_attribution "
            "WHERE book_id = ? AND chapter_index = ?",
            (book["id"], index)
        ).fetchall()
        if not rows:
            continue
        phrases = _decouper_phrases_du_chapitre(chapitre.get("text") or "",
                                                _regle_du_livre(book))
        if not phrases or max(r["sentence_idx"] for r in rows) >= len(phrases):
            ecartes.add(index)
            continue
        for row in rows:
            nom = row["speaker"]
            if nom not in noms or len(trouvees.get(nom, [])) >= maximum:
                continue
            trouvailles = trouvees.setdefault(nom, [])
            texte = phrases[row["sentence_idx"]]
            if texte not in trouvailles:
                trouvailles.append(texte)

    return trouvees, ecartes


@app.post("/api/books/{book_id}/cast/reassign_ia")
async def reassign_voices_ia(book_id: int, user_id: int, provider: str = "gemini"):
    """
    Re-cast AVEC l'IA (etape 2, livree le 16/09/2026) -- le second bouton de la
    fenetre du casting, a cote du re-cast gratuit.

    Ce que l'IA apporte : elle LIT des repliques du personnage et en deduit sa
    position sociale, son registre de langue, le fait de parler etranger et son
    temperament -- ce qu'aucune table ne contient. Comme elle n'entend pas les
    timbres, elle choisit sur DESCRIPTION (les annotations d'ecoute).

    Garde-fous, identiques au re-cast gratuit :
      - « qui parle » n'est PAS recalcule : seules les voix changent, donc
        c'est rapide et sans reabonnement (quelques centimes) ;
      - les personnages VERROUILLES et les voix FIGEES DE SAGA ne bougent pas ;
      - les PETITS ROLES (< MINOR_THRESHOLD repliques) ne sont pas soumis a
        l'IA : ils gardent la voix generique, comme aujourd'hui ;
      - l'IA ne peut choisir que parmi les voix que le re-cast par criteres
        autorise deja (voir voice_casting.voix_proposees_pour) ;
      - tout ce que l'IA rend d'illisible ou d'interdit est ECARTE, et le
        personnage garde alors sa voix par criteres (repli).
    Rien n'est ecrit tant que la reponse de l'IA n'a pas ete verifiee.
    """
    from modules import voice_casting

    conn = get_db()
    book = conn.execute(
        "SELECT id, filename, cast_status, saga FROM books WHERE id = ? AND user_id = ?",
        (book_id, user_id)
    ).fetchone()
    if not book:
        conn.close()
        raise HTTPException(404, "Livre introuvable")
    if (book["cast_status"] or "none") != "done":
        conn.close()
        raise HTTPException(400, "Ce livre n'est pas encore caste")

    rows = conn.execute(
        "SELECT character_name, voice_id, pitch, rate, genre, line_count, locked FROM voices WHERE book_id = ?",
        (book_id,)
    ).fetchall()
    if not rows:
        conn.close()
        raise HTTPException(400, "Aucun personnage a re-caster")
    alias_rows = conn.execute(
        "SELECT alias_name, canonical_name FROM character_aliases WHERE book_id = ?",
        (book_id,)
    ).fetchall()
    fiche_rows = conn.execute(
        "SELECT character_name, age FROM cast_fiche WHERE book_id = ?", (book_id,)
    ).fetchall()
    figees_saga = _fetch_saga_voix_figees(conn, book["saga"], user_id, book_id)

    groupes, personnages, compte_phrases, voix_figees, by_name = _preparer_recaste(
        rows, alias_rows, fiche_rows, figees_saga)

    # Seuls les roles qui comptent sont soumis a l'IA : les petits roles
    # gardent leur voix generique (regle du 22/08/2026, inchangee).
    soumis = [p for p in personnages
              if compte_phrases.get(p["nom"], 0) >= voice_casting.MINOR_THRESHOLD]
    repliques, ecartes = _repliques_des_personnages(conn, book, soumis)
    conn.close()
    for personnage in soumis:
        personnage["repliques"] = compte_phrases.get(personnage["nom"], 0)
        personnage["repliques_texte"] = repliques.get(personnage["nom"], [])

    if not soumis:
        raise HTTPException(400, "Aucun personnage assez present pour un re-cast IA")

    exclues = {fiche["voice_id"] for fiche in voix_figees.values()}
    try:
        resultat = await voice_casting.attribuer_voix_avec_ia(
            soumis, exclues=exclues, provider=provider)
    except Exception as erreur:
        raise HTTPException(
            502, "L'IA n'a pas pu repondre ({}). RIEN n'a ete modifie.".format(
                str(erreur)[:160]))
    attributions = resultat.get("attributions") or {}

    # Repli pour tout ce que l'IA n'a pas attribue (ou a attribue a tort) : le
    # personnage garde alors exactement la voix du re-cast par criteres.
    nouvelles = voice_casting.assign_voices(personnages, compte_phrases,
                                            voix_figees=voix_figees,
                                            par_criteres=True)

    conn = get_db()
    modifies = 0
    par_ia = 0
    for canon, membres in groupes.items():
        head = by_name.get(canon, membres[0])
        if head["locked"]:
            voix_groupe = head["voice_id"]
        elif canon in attributions:
            voix_groupe = attributions[canon]
            par_ia += 1
        else:
            cible = nouvelles.get(canon)
            if not cible:
                continue
            voix_groupe = cible["voice_id"]
        for membre in membres:
            if membre["locked"] and membre["character_name"] != canon:
                continue
            conn.execute(
                "UPDATE voices SET voice_id = ? WHERE book_id = ? AND character_name = ?",
                (voix_groupe, book_id, membre["character_name"])
            )
            modifies += 1
    conn.commit()
    conn.close()

    return {"ok": True, "modifies": modifies, "gardes": len(voix_figees),
            "par_ia": par_ia, "soumis": len(soumis),
            "petits_roles": len(personnages) - len(soumis),
            "extraits": sum(1 for p in soumis if p["repliques_texte"]),
            "chapitres_ecartes": sorted(ecartes),
            "problemes": (resultat.get("problemes") or [])[:5],
            "tokens": voice_casting.tokens_session(provider)}
@app.post("/api/books/{book_id}/cast/autogroup")
async def autogroup_voice_duplicates(book_id: int, user_id: int, apply: bool = False):
    """
    Detecte les personnages ecrits de plusieurs facons (accents, tirets,
    article initial) et propose de les regrouper. Sans 'apply', renvoie
    seulement les groupes detectes (apercu) ; avec 'apply=1', cree les
    regroupements et aligne la voix de base des alias sur le principal.
    Gratuit (aucun appel IA), reversible (aucun nom n'est supprime).
    """
    conn = get_db()
    book = conn.execute(
        "SELECT id FROM books WHERE id = ? AND user_id = ?", (book_id, user_id)
    ).fetchone()
    if not book:
        conn.close()
        raise HTTPException(404, "Livre introuvable")

    rows = conn.execute(
        "SELECT character_name, line_count FROM voices WHERE book_id = ?", (book_id,)
    ).fetchall()
    deja_alias = {r["alias_name"] for r in conn.execute(
        "SELECT alias_name FROM character_aliases WHERE book_id = ?", (book_id,))}

    from modules import voice_casting

    items = [
        {"nom": r["character_name"], "line_count": r["line_count"] or 0}
        for r in rows if r["character_name"] not in deja_alias
    ]
    groupes = voice_casting.find_writing_duplicate_groups(items)
    apercu = [{"principal": g[0], "doublons": g[1:]} for g in groupes]

    if not apply:
        conn.close()
        return {"ok": True, "applied": False, "groupes": apercu, "count": len(groupes)}

    nb_alias = 0
    for groupe in groupes:
        principal = groupe[0]
        canon_row = conn.execute(
            "SELECT voice_id, pitch, rate FROM voices WHERE book_id = ? AND character_name = ?",
            (book_id, principal)
        ).fetchone()
        for alias in groupe[1:]:
            conn.execute(
                """
                INSERT INTO character_aliases (book_id, alias_name, canonical_name)
                VALUES (?, ?, ?)
                ON CONFLICT(book_id, alias_name) DO UPDATE SET canonical_name = excluded.canonical_name
                """,
                (book_id, alias, principal)
            )
            if canon_row:
                conn.execute(
                    "UPDATE voices SET voice_id = ?, pitch = ?, rate = ? WHERE book_id = ? AND character_name = ?",
                    (canon_row["voice_id"], canon_row["pitch"], canon_row["rate"] or "+0%", book_id, alias)
                )
            nb_alias += 1

    conn.commit()
    conn.close()
    return {"ok": True, "applied": True, "groupes": apercu,
            "count": len(groupes), "alias_crees": nb_alias}


@app.post("/api/books/{book_id}/cast/ungroup")
async def ungroup_voice_alias(book_id: int, user_id: int, request: AliasDetachRequest):
    """Detache un alias de sa fiche : le nom n'a jamais ete supprime, il
    redevient un personnage independant avec sa propre voix."""
    conn = get_db()
    book = conn.execute(
        "SELECT id FROM books WHERE id = ? AND user_id = ?", (book_id, user_id)
    ).fetchone()
    if not book:
        conn.close()
        raise HTTPException(404, "Livre introuvable")

    conn.execute(
        "DELETE FROM character_aliases WHERE book_id = ? AND alias_name = ?",
        (book_id, request.alias_name)
    )
    conn.commit()
    conn.close()
    return {"ok": True}


@app.post("/api/books/{book_id}/cast/group")
async def group_voice_alias(book_id: int, user_id: int, request: AliasGroupRequest):
    """Rattache MANUELLEMENT un nom a un personnage : « ces deux noms
    designent la meme personne ».

    Sert aux PSEUDONYMES, que la regle automatique ne peut pas deviner :
    « Edmond Dantes », « Le comte de Monte-Cristo », « l'abbe Busoni »,
    « Simbad le marin » sont un seul et meme personnage (demande de Laurent,
    12/09/2026). Meme table que les doublons d'ecriture, donc meme affichage
    en retrait sous le principal, meme bouton ✂ pour detacher.

    DIFFERENCE IMPORTANTE avec le regroupement automatique : ici les VOIX ne
    sont pas touchees. Chaque appellation garde la sienne, ce qui est
    justement voulu (« Monte-Cristo n'a pas la meme voix que l'abbe Busoni »).
    """
    conn = get_db()
    book = conn.execute(
        "SELECT id FROM books WHERE id = ? AND user_id = ?", (book_id, user_id)
    ).fetchone()
    if not book:
        conn.close()
        raise HTTPException(404, "Livre introuvable")

    alias = (request.alias_name or "").strip()
    canon = (request.canonical_name or "").strip()
    if not alias or not canon:
        conn.close()
        raise HTTPException(400, "Les deux noms sont necessaires.")
    if alias == canon:
        conn.close()
        raise HTTPException(400, "Un nom ne peut pas etre rattache a lui-meme.")

    noms = {r["character_name"] for r in conn.execute(
        "SELECT character_name FROM voices WHERE book_id = ?", (book_id,))}
    if alias not in noms or canon not in noms:
        conn.close()
        raise HTTPException(404, "Nom inconnu dans ce livre.")

    # Le principal vise doit etre une RACINE : s'il est lui-meme rattache a
    # quelqu'un, on remonte a sa racine, pour ne jamais creer de chaine
    # (A -> B -> C) que l'affichage ne saurait pas representer.
    for _ in range(10):
        row = conn.execute(
            "SELECT canonical_name FROM character_aliases WHERE book_id = ? AND alias_name = ?",
            (book_id, canon)
        ).fetchone()
        if not row or not row["canonical_name"] or row["canonical_name"] == canon:
            break
        canon = row["canonical_name"]
    if canon == alias:
        conn.close()
        raise HTTPException(400, "Rattachement impossible : cela creerait un cycle.")

    # Les noms deja rattaches a `alias` suivent le mouvement (sinon ils
    # resteraient accroches a un nom devenu alias lui-meme).
    conn.execute(
        "UPDATE character_aliases SET canonical_name = ? WHERE book_id = ? AND canonical_name = ?",
        (canon, book_id, alias)
    )
    conn.execute(
        """
        INSERT INTO character_aliases (book_id, alias_name, canonical_name)
        VALUES (?, ?, ?)
        ON CONFLICT(book_id, alias_name) DO UPDATE SET canonical_name = excluded.canonical_name
        """,
        (book_id, alias, canon)
    )
    conn.commit()
    conn.close()
    return {"ok": True, "alias_name": alias, "canonical_name": canon}


@app.get("/api/sagas")
async def list_sagas(user_id: int):
    """Liste les noms de saga deja utilises par cet utilisateur (autocompletion cote UI)."""
    conn = get_db()
    rows = conn.execute(
        "SELECT DISTINCT saga FROM books WHERE user_id = ? AND saga IS NOT NULL AND saga != '' ORDER BY saga",
        (user_id,)
    ).fetchall()
    conn.close()
    return [row["saga"] for row in rows]


@app.put("/api/books/{book_id}/saga")
async def update_book_saga(book_id: int, user_id: int, request: SagaUpdateRequest):
    """Associe (ou retire, si vide) ce livre a une saga."""
    conn = get_db()
    book = conn.execute(
        "SELECT id FROM books WHERE id = ? AND user_id = ?", (book_id, user_id)
    ).fetchone()
    if not book:
        conn.close()
        raise HTTPException(404, "Livre introuvable")

    saga = request.saga.strip() or None
    conn.execute("UPDATE books SET saga = ? WHERE id = ?", (saga, book_id))
    conn.commit()
    conn.close()
    return {"ok": True, "saga": saga}


@app.post("/api/books/{book_id}/cast/propagate-saga")
async def propagate_saga_casting(book_id: int, user_id: int):
    """
    Pousse le casting actuel de ce livre (voix + pitch + vitesse par
    personnage) vers tous les autres tomes de la meme saga. Cree la
    ligne si le personnage n'existe pas encore chez le tome frere, la
    met a jour sinon (ne touche jamais au line_count existant du tome
    frere). Pense pour les sagas partiellement castees avant l'existence
    de ce systeme (ex: Monte-Cristo, session du 22/08/2026).
    """
    conn = get_db()
    book = conn.execute(
        "SELECT saga FROM books WHERE id = ? AND user_id = ?", (book_id, user_id)
    ).fetchone()
    if not book:
        conn.close()
        raise HTTPException(404, "Livre introuvable")
    if not book["saga"]:
        conn.close()
        raise HTTPException(400, "Ce livre n'a pas de saga renseignee")

    siblings = conn.execute(
        "SELECT id FROM books WHERE saga = ? AND user_id = ? AND id != ?",
        (book["saga"], user_id, book_id)
    ).fetchall()

    source_voices = conn.execute(
        "SELECT character_name, voice_id, pitch, rate, genre FROM voices WHERE book_id = ?",
        (book_id,)
    ).fetchall()

    for sibling in siblings:
        for v in source_voices:
            conn.execute(
                """
                INSERT INTO voices (book_id, character_name, voice_id, pitch, rate, genre, line_count)
                VALUES (?, ?, ?, ?, ?, ?, 0)
                ON CONFLICT (book_id, character_name) DO UPDATE SET
                    voice_id = excluded.voice_id,
                    rate     = excluded.rate,
                    pitch    = excluded.pitch,
                    genre    = excluded.genre
                """,
                (sibling["id"], v["character_name"], v["voice_id"], v["pitch"], v["rate"] or "+0%", v["genre"])
            )

    conn.commit()
    conn.close()
    return {"ok": True, "tomes_mis_a_jour": len(siblings)}


# --- Progression ---

@app.get("/api/progress/{book_id}")
async def get_progress(book_id: int, user_id: int):
    conn = get_db()
    progress = conn.execute(
        "SELECT * FROM progress WHERE book_id = ? AND user_id = ?", (book_id, user_id)
    ).fetchone()
    conn.close()
    if not progress:
        return {"book_id": book_id, "user_id": user_id, "chapter_index": 0, "scroll_position": 0, "cursor_idx": 0}
    return dict(progress)

@app.post("/api/progress/{book_id}")
async def save_progress(book_id: int, user_id: int, data: ProgressData):
    conn = get_db()
    conn.execute("""
        INSERT INTO progress (user_id, book_id, chapter_index, scroll_position, cursor_idx, last_read)
        VALUES (?, ?, ?, ?, ?, datetime('now'))
        ON CONFLICT(user_id, book_id) DO UPDATE SET
            chapter_index   = excluded.chapter_index,
            scroll_position = excluded.scroll_position,
            cursor_idx      = excluded.cursor_idx,
            last_read       = excluded.last_read
    """, (user_id, book_id, data.chapter_index, data.scroll_position, data.cursor_idx))
    conn.commit()
    conn.close()
    return {"ok": True}

# --- Onglets de lecture (demande de Laurent, 19/09/2026) ---
# Laurent : « actuellement si je vais a un endroit du livre, l'endroit est le
# dernier visite, mais j'aimerais bien pouvoir me faire une liste d'onglets ».
# Trois routes suffisent : lister, poser, supprimer.

@app.get("/api/bookmarks/{book_id}")
async def get_bookmarks(book_id: int, user_id: int):
    """Les onglets d'un livre, dans l'ordre de lecture."""
    conn = get_db()
    lignes = conn.execute(
        "SELECT * FROM bookmarks WHERE book_id = ? AND user_id = ?"
        " ORDER BY chapter_index, cursor_idx, id", (book_id, user_id)
    ).fetchall()
    conn.close()
    return [dict(ligne) for ligne in lignes]

@app.post("/api/bookmarks/{book_id}")
async def add_bookmark(book_id: int, user_id: int, data: BookmarkData):
    """Pose un onglet a l'endroit donne (le libelle est prepare par la page)."""
    conn = get_db()
    curseur = conn.execute(
        "INSERT INTO bookmarks (user_id, book_id, chapter_index, cursor_idx, label)"
        " VALUES (?, ?, ?, ?, ?)",
        (user_id, book_id, data.chapter_index, data.cursor_idx, data.label)
    )
    conn.commit()
    ligne = conn.execute("SELECT * FROM bookmarks WHERE id = ?",
                         (curseur.lastrowid,)).fetchone()
    conn.close()
    return {"ok": True, "bookmark": dict(ligne)}

@app.delete("/api/bookmarks/{book_id}/{bookmark_id}")
async def delete_bookmark(book_id: int, bookmark_id: int, user_id: int):
    """Supprime un onglet (seulement ceux de ce profil, sur ce livre)."""
    conn = get_db()
    conn.execute(
        "DELETE FROM bookmarks WHERE id = ? AND book_id = ? AND user_id = ?",
        (bookmark_id, book_id, user_id)
    )
    conn.commit()
    conn.close()
    return {"ok": True}

# --- SIGNETS DE PRE-DEBUG (demande de Laurent, 12/12/2026) ---
# Ses mots : « Les signets ne corrigent rien, ils servent juste a ce que je puisse
# acceder plus rapidement aux soucis constates, puis on regarde ensemble ici. Pas
# de correction alors que le lecteur est en route. » Cinq routes, donc, et AUCUNE
# n'ecrit dans le casting : on marque en ecoutant, on classe a l'arret, et on
# corrigera plus tard, par un autre chemin.

@app.get("/api/signalements/motifs")
async def get_motifs_signalement():
    """Les categories de signet, telles que le module les definit.

    La page ne recopie PAS la liste : elle la demande. Un libelle change dans
    `modules/signalements.py` arrive donc a l'ecran sans retoucher `app.js`.
    (Cette route est declaree AVANT `/api/signalements/{book_id}` : sinon
    FastAPI tenterait de lire « motifs » comme un numero de livre.)
    """
    return memoire_signalements.libelles()

@app.post("/api/signalements/{book_id}")
async def add_signalement(book_id: int, user_id: int, data: SignalementData):
    """Pose un signet. Un motif vide est NORMAL : c'est le geste du volant."""
    conn = get_db()
    livre = conn.execute("SELECT id FROM books WHERE id = ? AND user_id = ?",
                         (book_id, user_id)).fetchone()
    if not livre:
        conn.close()
        raise HTTPException(404, "Livre introuvable")
    try:
        identifiant, nouveau = memoire_signalements.enregistrer(
            conn, user_id, book_id, data.chapter_index, data.sentence_idx,
            motif=data.motif, texte=data.texte, voix=data.voix,
            mot=data.mot, graphie=data.graphie, note=data.note)
    except ValueError as erreur:
        conn.close()
        raise HTTPException(400, str(erreur))
    conn.close()
    return {"ok": True, "id": identifiant, "nouveau": nouveau}

@app.get("/api/signalements/{book_id}")
async def get_signalements(book_id: int, user_id: int, motif: str = None):
    """Les signets d'un livre : les NON CLASSES d'abord, puis les plus recents.

    `motif` est facultatif : absent, on rend tout (c'est ce que la liste
    affiche) ; `motif=` (vide) ne rend que les signets pas encore classes.
    """
    conn = get_db()
    signets = memoire_signalements.lister(conn, book_id, user_id, motif=motif)
    statistiques = memoire_signalements.statistiques(conn, book_id, user_id)
    conn.close()
    return {"signalements": signets, "statistiques": statistiques}

@app.put("/api/signalements/{book_id}/{identifiant}")
async def classer_signalement(book_id: int, identifiant: int, user_id: int,
                              data: SignalementClassement):
    """Classe un signet (categorie, mot, graphie, note, statut). A l'ARRET."""
    conn = get_db()
    appartient = conn.execute(
        "SELECT 1 FROM signalements WHERE id = ? AND book_id = ? AND user_id = ?",
        (identifiant, book_id, user_id)).fetchone()
    if not appartient:
        conn.close()
        raise HTTPException(404, "Signet introuvable")
    try:
        memoire_signalements.classer(
            conn, identifiant, motif=data.motif, mot=data.mot,
            graphie=data.graphie, note=data.note, statut=data.statut)
    except ValueError as erreur:
        conn.close()
        raise HTTPException(400, str(erreur))
    conn.close()
    return {"ok": True}

@app.delete("/api/signalements/{book_id}/{identifiant}")
async def delete_signalement(book_id: int, identifiant: int, user_id: int):
    """Retire un signet -- seulement les siens, et seulement sur ce livre."""
    conn = get_db()
    appartient = conn.execute(
        "SELECT 1 FROM signalements WHERE id = ? AND book_id = ? AND user_id = ?",
        (identifiant, book_id, user_id)).fetchone()
    if not appartient:
        conn.close()
        raise HTTPException(404, "Signet introuvable")
    memoire_signalements.supprimer(conn, identifiant, user_id=user_id)
    conn.close()
    return {"ok": True}

# --- Recherche ---

import re as _re
import unicodedata as _unicodedata


def _normalize_for_search(s: str) -> str:
    """Minuscules + suppression des accents, pour une recherche souple."""
    s = s.lower()
    s = _unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if _unicodedata.category(c) != 'Mn')
    return s


def _split_sentences(paragraph: str, regle: str = None) -> list:
    """Les phrases d'un paragraphe pour la RECHERCHE dans le livre.

    Meme regle que la page et le casting (`modules/decoupage.py`) : sans cela,
    la phrase trouvee ne correspondrait a aucun morceau de l'ecran, et le clic
    sur un resultat ne poserait pas le curseur au bon endroit.
    """
    from modules.decoupage import phrases_d_un_paragraphe, REGLE_ACTUELLE
    return phrases_d_un_paragraphe(paragraph, regle or REGLE_ACTUELLE)


@app.get("/api/books/{book_id}/search")
async def search_book(book_id: int, q: str, user_id: int):
    if not q or len(q.strip()) < 1:
        return {"query": q, "results": []}

    conn = get_db()
    book = conn.execute(
        "SELECT * FROM books WHERE id = ? AND user_id = ?", (book_id, user_id)
    ).fetchone()
    conn.close()
    if not book:
        raise HTTPException(404, "Livre introuvable")

    epub_path = str(LIBRARY_DIR / book["filename"])
    from core.epub_parser import get_chapters
    chapters = get_chapters(epub_path)

    needle = _normalize_for_search(q.strip())
    results = []

    for chapter in chapters:
        text = chapter.get("text", "") or ""
        paras = [p.strip() for p in _re.split(r'\n\n+', text) if len(p.strip()) > 5]

        for para_idx, para in enumerate(paras):
            sentences = _split_sentences(para, _regle_du_livre(book))
            for sentence in sentences:
                norm_sentence = _normalize_for_search(sentence)
                # recherche mot exact (bordures de mot) dans la phrase normalisee
                pattern = r'\b' + _re.escape(needle) + r'\b'
                if _re.search(pattern, norm_sentence):
                    results.append({
                        "chapter_index": chapter["index"],
                        "chapter_title": chapter.get("title") or ("Chapitre " + str(chapter["index"] + 1)),
                        "paragraph_index": para_idx,
                        "sentence_text": sentence,
                    })

    return {"query": q, "results": results}


# --- TTS ---

def _est_incise_seule(texte: str) -> bool:
    """La phrase ne contient-elle RIEN d'autre qu'une incise de parole ?

    Cas constaté (Laurent, 18/09/2026) : « — Ah ! vraiment ? dit Monte-Cristo. »
    est découpée en TROIS phrases par le « ! » et le « ? », et la dernière —
    « dit Monte-Cristo. » — n'est que l'incise. Mesure : **91 phrases** de ce
    genre dans le seul tome 5.

    On ne peut pas la vider (le moteur refuse un texte vide, et la phrase
    disparaîtrait de l'écoute) : on joue donc un **court silence**
    (`modules/silence.py`), et l'auditeur n'entend plus l'incise.
    """
    if not texte:
        return False
    from modules.incises import incises
    retirees = incises(texte)
    if not retirees:
        return False
    reste = texte
    for debut, fin in sorted(retirees, reverse=True):
        reste = reste[:debut] + ' ' + reste[fin:]
    return not _re.search(r'[A-Za-z\u00c0-\u024f]', reste)


def _doit_taire_l_incise(texte: str, incise_a_lire: bool = False) -> bool:
    """Le serveur doit-il remplacer ce texte par un COURT SILENCE ?

    Toute la decision est ici, pour qu'elle soit testable sans lancer de moteur
    (`test_voix/test_incise_seule.py`). Deux cas :
      - `incise_a_lire` : le LECTEUR a isole ce morceau pour le confier au
        narrateur (reglage « incises lues par le narrateur », 22/09/2026) : il faut
        la DIRE ;
      - sinon, la regle historique s'applique : une phrase qui n'est QU'une incise
        est tue (sinon le moteur refuserait un texte vide).
    """
    return (not incise_a_lire) and _est_incise_seule(texte)


@app.post("/api/tts")
async def tts(request: TTSRequest):
    # Une phrase qui n'est qu'une incise ne se lit pas : court silence. SAUF si
    # c'est le LECTEUR qui l'a isolee pour la confier au narrateur (22/09/2026,
    # reglage « incises lues par le narrateur ») : le drapeau `incise_a_lire` dit
    # alors qu'elle doit etre DITE, et non pas tue. Verifie le 22/09/2026 : sans
    # ce garde-fou, les incises de forme connue (« , dit-il. ») sortiraient en
    # silence, et la fonction semblerait cassee.
    if _doit_taire_l_incise(request.text, request.incise_a_lire):
        from modules.silence import wav_silence
        return Response(content=wav_silence(), media_type="audio/wav")

    # Vocabulaire du livre en cours : il sert a remettre en casse normale les
    # mots TOUT EN MAJUSCULES qui sont des mots de CE livre (« DE », « LUI »),
    # sans toucher aux sigles (« JFK », « FBI »). Construit une seule fois.
    vocabulaire = _vocabulaire_du_livre(request.book_id)

    if request.voice.startswith("kokoro:"):
        from modules.tts import synthesize_kokoro
        audio = await synthesize_kokoro(request.text, request.voice,
                                        request.rate, request.pitch,
                                        vocabulaire=vocabulaire)
        async def generate_kokoro():
            yield audio
        return StreamingResponse(generate_kokoro(), media_type="audio/wav")

    if request.voice.startswith("piper:"):
        from modules.tts import synthesize_piper
        audio = await synthesize_piper(request.text, request.voice,
                                       request.rate, request.pitch,
                                       vocabulaire=vocabulaire)
        async def generate_piper():
            yield audio
        return StreamingResponse(generate_piper(), media_type="audio/wav")

    if request.voice.startswith("kyutai:"):
        # Le moteur Kyutai tourne dans SON PROPRE service (Python 3.12 +
        # PyTorch, lance par kyutai_service/DEMARRER_KYUTAI.bat) : on l'appelle
        # en HTTP local, comme Edge TTS est appele par le reseau.
        # `request.context` (fin de la phrase precedente) est transmis : c'est
        # ce qui evite au moteur de demarrer a froid (17/09/2026).
        from modules.tts import synthesize_kyutai, KyutaiIndisponible
        try:
            audio = await synthesize_kyutai(request.text, request.voice,
                                            request.rate, request.pitch,
                                            request.context,
                                            vocabulaire=vocabulaire)
        except KyutaiIndisponible as erreur:
            # 503 : erreur "definitive" (moteur eteint), pas une coupure
            # reseau. Le client affiche le message et arrete la lecture au
            # lieu de reessayer sans fin.
            raise HTTPException(status_code=503, detail=str(erreur))
        async def generate_kyutai():
            yield audio
        return StreamingResponse(generate_kyutai(), media_type="audio/wav")

    if request.voice.startswith("qwen:"):
        # Qwen3-TTS (26/09/2026) tourne dans SON PROPRE service (qwentts.cpp en
        # C++, lance par qwentts_service/DEMARRER_QWENTTS_CPP.bat, port 8086),
        # exactement comme Kyutai -- dont il reprend LES MEMES 35 voix.
        # `request.context` EST transmis DEPUIS LE 26/10/2026 : le service lit
        # « contexte + phrase » et ne livre que la phrase (coupee dans un
        # silence), ce qui supprime les ruptures entendues par Laurent
        # (« comme si la phrase etait lue avec une intention differente »).
        # Les regles du 17/09/2026 s'appliquent telles quelles : 3 derniers
        # mots, meme voix, meme paragraphe -- c'est la page qui les choisit.
        from modules.tts import synthesize_qwen, QwenIndisponible
        try:
            audio = await synthesize_qwen(request.text, request.voice,
                                          request.rate, request.pitch,
                                          request.context,
                                          vocabulaire=vocabulaire)
        except QwenIndisponible as erreur:
            # 503 : erreur "definitive" (moteur eteint), pas une coupure
            # reseau. Le client affiche le message et arrete la lecture au
            # lieu de reessayer sans fin.
            raise HTTPException(status_code=503, detail=str(erreur))
        async def generate_qwen():
            yield audio
        return StreamingResponse(generate_qwen(), media_type="audio/wav")

    if request.voice.startswith("xtts:"):
        # Le moteur XTTS v2 tourne dans SON PROPRE service (Python 3.12 +
        # PyTorch, lance par xtts_service/DEMARRER_XTTS.bat) : on l'appelle
        # en HTTP local, exactement comme Kyutai.
        from modules.tts import synthesize_xtts, XttsIndisponible
        try:
            audio = await synthesize_xtts(request.text, request.voice,
                                          request.rate, request.pitch,
                                          vocabulaire=vocabulaire)
        except XttsIndisponible as erreur:
            # 503 : erreur "definitive" (moteur eteint), pas une coupure
            # reseau. Le client affiche le message et arrete la lecture au
            # lieu de reessayer sans fin.
            raise HTTPException(status_code=503, detail=str(erreur))
        async def generate_xtts():
            yield audio
        return StreamingResponse(generate_xtts(), media_type="audio/wav")

    if request.voice.startswith("neutts:"):
        # Le moteur NeuTTS tourne dans SON PROPRE service (Python 3.12 +
        # PyTorch, lance par neutts_service/DEMARRER_NEUTTS.bat) : on l'appelle
        # en HTTP local, exactement comme Kyutai et XTTS v2.
        from modules.tts import synthesize_neutts, NeuttsIndisponible
        try:
            audio = await synthesize_neutts(request.text, request.voice,
                                             request.rate, request.pitch,
                                             vocabulaire=vocabulaire)
        except NeuttsIndisponible as erreur:
            # 503 : erreur "definitive" (moteur eteint), pas une coupure
            # reseau. Le client affiche le message et arrete la lecture au
            # lieu de reessayer sans fin.
            raise HTTPException(status_code=503, detail=str(erreur))
        async def generate_neutts():
            yield audio
        return StreamingResponse(generate_neutts(), media_type="audio/wav")

    if request.voice.startswith("pocket:"):
        # Pocket TTS tourne dans SON PROPRE service (processeur, port 8085,
        # allume par START.bat sans fenetre) : appele ici en HTTP local, comme
        # les autres. Lui n'occupe PAS la carte graphique : il cohabite donc
        # avec Kyutai, Edge, Kokoro et Piper.
        from modules.tts import synthesize_pocket, PocketIndisponible
        try:
            audio = await synthesize_pocket(request.text, request.voice,
                                            request.rate, request.pitch,
                                            vocabulaire=vocabulaire)
        except PocketIndisponible as erreur:
            # 503 : erreur "definitive" (moteur eteint), pas une coupure reseau.
            raise HTTPException(status_code=503, detail=str(erreur))
        async def generate_pocket():
            yield audio
        return StreamingResponse(generate_pocket(), media_type="audio/wav")

    from modules.tts import synthesize_stream
    async def generate():
        async for chunk in synthesize_stream(
            request.text, request.voice, request.rate, request.pitch,
            vocabulaire=vocabulaire
        ):
            yield chunk
    return StreamingResponse(generate(), media_type="audio/mpeg")


# --- Piper : outil de tagging Homme/Femme ---

class PiperTagRequest(BaseModel):
    model: str
    speaker_id: int
    gender: str  # "H" ou "F"

def _load_piper_tags() -> dict:
    if PIPER_TAGS_PATH.exists():
        return json.loads(PIPER_TAGS_PATH.read_text(encoding="utf-8"))
    return {}

def _save_piper_tags(tags: dict):
    PIPER_TAGS_PATH.write_text(json.dumps(tags, ensure_ascii=False, indent=2), encoding="utf-8")

@app.get("/api/piper/models")
async def piper_models():
    from modules.tts import PIPER_MODEL_FILES, _piper_voices, _load_piper_model
    result = {}
    for key in PIPER_MODEL_FILES:
        _load_piper_model(key)
        result[key] = _piper_voices[key].config.num_speakers
    return result

@app.get("/api/piper/tags")
async def get_piper_tags():
    return _load_piper_tags()

@app.post("/api/piper/tags")
async def save_piper_tag(request: PiperTagRequest):
    tags = _load_piper_tags()
    tags[f"{request.model}:{request.speaker_id}"] = request.gender
    _save_piper_tags(tags)
    return {"ok": True, "count": len(tags)}

@app.get("/api/piper/preview")
async def piper_preview(model: str, speaker_id: int):
    from modules.tts import synthesize_piper
    voice = f"piper:{model}:{speaker_id}"
    audio = await synthesize_piper("Bonjour, je suis d'humeur bavarde ce soir.", voice)
    async def generate():
        yield audio
    return StreamingResponse(generate(), media_type="audio/wav")

# --- Lancement direct ---
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8081, reload=False)
