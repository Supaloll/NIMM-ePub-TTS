# -*- coding: utf-8 -*-
"""Appareil de voix qwentts.cpp -- service local de NIMM ePub (port 8086).

CE QUE C'EST : Qwen3-TTS **en C++/GGML** (`qwentts.cpp`), donc SANS PyTorch. Il
remplace notre ancien service Transformers (`qwen_tts_service/`), qui demandait
Python 3.12 + PyTorch + 2,6 a 3,8 Go de carte, et qui n'arrivait qu'a x0,45 a
x0,51 le temps reel.

SUR QUOI IL TOURNE (ajout du 01/10/2026) : par DEFAUT sur le PROCESSEUR (il ne
prend pas la carte, il cohabite avec Pocket) ; `NIMM_QWENTTS_MOTEUR=gpu` le fait
tourner sur la CARTE GRAPHIQUE (mesure de NIMM Voix le 01/10/2026 : x6,5 a x7,5
le temps reel en generation complete, contre x0,85 sur le processeur). SI LA
CARTE ECHOUE, le service REPLIE TOUT SEUL sur le processeur et le dit dans
`/sante` (`repli: true` + la raison) -- il ne s'arrete jamais.

VALIDATION (28/09/2026) : Laurent a ECOUTE et valide -- « c'est vraiment bon,
pas d'accrocs, prosodie impec, on a notre moteur ! » -- sur un banc d'ecoute
100 % Qwen (le chapitre d'essai, 15 personnages et le narrateur).

CONTRAT, le meme que tous nos services de voix :
    GET  /sante      -> {"pret": true, ...} : c'est LUI qui decide de tout, car
                        tant qu'il ne repond pas, le lecteur ne propose AUCUNE
                        voix `qwen:` (choix du 14/09/2026) ;
    GET  /voix       -> {"voix": [...], "nombre": N}
    POST /tts        -> {"texte": "...", "voix": "..."} -> OCTETS WAV
    POST /recharger  -> re-scanne le dossier des voix sans recharger le moteur.

DEUX CHOIX DE MISE EN OEUVRE, mesures le 28/09/2026 (3 prises par reglage) :
  1. on consomme le FLUX du moteur (`stream`) -- son mode le plus rapide, **x0,94
     le temps reel** contre x0,66 sans le chevauchement -- puis on rend un WAV
     COMPLET : le contrat ne bouge pas pour le lecteur, et le defaut des « 2 s
     perdues » du flux disparait puisqu'on le consomme jusqu'au bout ;
  2. les trois reglages qui font ce gain : fils dedies au decodage du codec,
     livraison par tranches de 2 images, et priorite d'entame. Cette derniere
     EXIGE les deux autres : le moteur REFUSE au lieu de degrader en silence.

LES VOIX : les 35 memes extraits que Kyutai (`qwen_tts_service/voix/`, avec leur
TEXTE exact dans `references.csv`), lues ici avec le meme identifiant que dans le
lecteur : `10087_11650_000028-0002`, sans le suffixe du fichier. Le texte active
le mode **ICL** (reference plus son texte), celui qui ameliore la ressemblance.

CE QU'ON SAIT DU MOTEUR (i5-12400F, 6 coeurs, mesures des 28 et 29/09/2026) :
  - chargement 1,4 a 2,2 s ; premier son 0,51 a 0,63 s (a chaud : 5,0 a 5,6 s
    sur la TOUTE premiere phrase d'un moteur fraichement charge) ;
  - debit x0,94 le temps reel le 28/09 (Q8_0, flux, trois reglages) ; **x1,04 a
    x1,20 le 29/09 avec les GGUF Q4_K_M** (banc de debit : 4, 6, 8 et 12 coeurs
    mesures -- 6 coeurs, le reglage de ce service, est le MEILLEUR ; 12 coeurs
    tombent a x0,25, l'hyperthreading cassant tout) ;
  - 1,2 Go de fichiers sur le disque (Q4_K_M : 884 Mo au lieu de 1,2 Go),
    AUCUNE carte graphique ;
  - le PREMIER appel d'une voix est plus lent (empreinte a preparer, une fois par
    voix : x0,53 puis x0,93). `NIMM_QWENTTS_PRECHAUFFE=1` les prepare en tache de
    fond au demarrage : desactive par defaut, a decider a l'usage -- Laurent a
    trouve cette attente perfectible le 28/09/2026.

Lancement : DEMARRER_QWENTTS_CPP.bat       (processeur -- le defaut)
            DEMARRER_QWENTTS_CPP_GPU.bat   (carte graphique -- le plus rapide)
Variables : NIMM_QWENTTS_PORT (8086), _HOST, _VOIX, _LANGUE (french),
            _CODEC_FILS (4), _FRAMES (2), _COEURS (6), _PRECHAUFFE (0),
            _MODELES (q4 ; « q8 » force les anciens GGUF, cote processeur),
            _MOTEUR (cpu ; « gpu » = la carte, avec repli processeur),
            _VARIANTE (Q4_K_M ; la quantification a charger sur la carte),
            _TEMPERATURE (0.9 ; la « chaleur » du tirage, pour les essais),
            _GRAINE (-1 ; le tirage : -1 = aleatoire, comme avant),
            _CONTEXTE (1 ; le contexte glissant -- « 0 » le remet en sommeil)

LE CONTEXTE GLISSANT (26/10/2026) : le lecteur envoie les 3 derniers mots de la
phrase precedente (`contexte`), le moteur lit « contexte + phrase » et ne livre
que la phrase -- elle demarre « en cours de lecture » au lieu de repartir a
froid. La coupe suit la regle eprouvee le 26/10 sur 25 phrases reelles (voir le
bloc de constantes plus bas) ; au moindre doute, la phrase est refaite SANS
contexte et l'etiquette `repli_contexte` le dit.

Le champ « graine » du POST /tts (25/10/2026) : il permet de FIGER le tirage
d'une requete precise, sans redemarrer le service. Ajoute pour le banc de
CONTINUITE (`test_voix/_banc_qwen_continuite.py`) ; le lecteur, lui, n'envoie
rien, donc rien ne change pour lui.

Le champ « reference_audio » du POST /tts (25/10/2026) : un WAV (base64) que le
moteur prend pour REFERENCE de voix au lieu de l'extrait du catalogue, avec son
texte exact (`reference_texte`) et `garder_timbre` pour conserver le timbre
canonique. C'est ce qui permet d'essayer « la phrase A sert de reference a la
phrase B » (banc de continuite). Le lecteur ne l'envoie jamais.

Licences : port et code **MIT**, modele et codec **Apache-2.0**, voix **CC BY
4.0** (Kyutai + CML-TTS) : l'audio produit peut sortir de l'atelier, avec
attribution (voir ATTRIBUTION.md).
"""

import base64
import inspect
import io
import json
import os
import sys
import threading
import time
import wave
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

ICI = Path(__file__).resolve().parent
MODELS = ICI / 'models'

# ============================================================
# LES MODELES EN SERVICE (29/09/2026) : les GGUF **Q4_K_M**
# ============================================================
# Laurent a ECOUTE les deux quantifications du meme moteur, cote a cote (banc
# `test_voix/LANCER_BANC_ECOUTE_QWENTTS_Q4.bat` : 2 voix, 2 phrases par voix,
# meme phrase et memes reglages). Verdict, mot pour mot : « les versions Q4_K_M
# sont les plus jolies a l'oreille. La prosodie et la clarte sont un demi-cran
# au-dessus. » La mesure dit la meme chose : **+20 % de debit** en moyenne (de
# +7 a +46 % selon la phrase), pour des durees d'audio equivalentes -- donc le
# candidat ne derape pas.
#
# Les Q8_0 (947 + 278 Mo, les anciens) RESTENT sur le disque : c'est eux, le
# retour arriere. Trois facons de revenir, de la plus simple a la plus explicite :
#   1. supprimer les deux fichiers Q4 -> repli AUTOMATIQUE sur les Q8_0 ;
#   2. NIMM_QWENTTS_MODELES=q8 (variable d'environnement) ;
#   3. reprendre `servir_qwentts_cpp.py.bak_avant_bascule_q4_20260929`.
NOMS_Q4 = ('qwen-talker-0.6b-base-Q4_K_M.gguf',
           'qwen-tokenizer-12hz-Q4_K_M.gguf')
NOMS_Q8 = ('qwen-talker-0.6b-base-Q8_0.gguf',
           'qwen-tokenizer-12hz-Q8_0.gguf')


def _gguf(variante):
    """Les deux GGUF d'une quantification (« Q4_K_M » ou « Q8_0 »).

    Chemins construits par NOM : les deux paires existent dans `models\\`
    (Q8_0 depuis le 28/09, Q4_K_M depuis le 29/09), donc le choix se fait a
    l'execution sans retelecharger quoi que ce soit.
    """
    return (MODELS / ('qwen-talker-0.6b-base-%s.gguf' % variante),
            MODELS / ('qwen-tokenizer-12hz-%s.gguf' % variante))


def _variante_cpu():
    """Notre variante PROCESS EUR en service : Q4_K_M (le choix de Laurent,
    29/09/2026). NIMM_QWENTTS_MODELES=q8 force les anciens Q8_0 ; si les Q4
    manquent, on retombe tout seul sur les Q8_0.
    """
    choix = (os.environ.get('NIMM_QWENTTS_MODELES') or '').strip().lower()
    if choix in ('q8', 'q8_0'):
        return 'Q8_0'
    if (MODELS / NOMS_Q4[0]).exists() and (MODELS / NOMS_Q4[1]).exists():
        return 'Q4_K_M'
    return 'Q8_0'


def _choisir_modeles():
    """(talker, codec, nom lisible) -- les Q4_K_M par defaut, les Q8_0 en repli.

    Le repli est SILENCIEUX cote lecteur (le contrat ne bouge pas), mais il est
    DIT dans la fenetre du moteur : sans cela, un retour aux Q8_0 passerait
    inapercu -- la lecon des trois fenetres du 28/09/2026.
    """
    choix = (os.environ.get('NIMM_QWENTTS_MODELES') or '').strip().lower()
    if choix in ('q4', 'q4_k_m'):
        return (MODELS / NOMS_Q4[0], MODELS / NOMS_Q4[1], '0.6B base Q4_K_M')
    if choix in ('q8', 'q8_0'):
        return (MODELS / NOMS_Q8[0], MODELS / NOMS_Q8[1], '0.6B base Q8_0')
    if (MODELS / NOMS_Q4[0]).exists() and (MODELS / NOMS_Q4[1]).exists():
        return (MODELS / NOMS_Q4[0], MODELS / NOMS_Q4[1], '0.6B base Q4_K_M')
    print('NOTE : les GGUF Q4_K_M sont absents -- repli sur les Q8_0 '
          '(NIMM_QWENTTS_MODELES=q4 pour forcer les Q4).', flush=True)
    return (MODELS / NOMS_Q8[0], MODELS / NOMS_Q8[1], '0.6B base Q8_0')


TALKER, CODEC, NOM_MODELE = _choisir_modeles()

# Dossier des voix : par defaut celles de NOTRE atelier (les 35 extraits communs
# avec Kyutai, et leur texte exact). Reglable si un jour on ecoute un autre jeu.
DOSSIER_VOIX = Path(os.environ.get('NIMM_QWENTTS_VOIX')
                    or (ICI.parent / 'qwen_tts_service' / 'voix'))
FICHIER_TEXTES = DOSSIER_VOIX / 'references.csv'
# ============================================================
# LES TEXTES PRIVES (29/09/2026) : les voix de la famille
# ============================================================
# Premier cas : `Maya_normale`, la voix de la fille de Laurent, clonee par
# NIMM Voix. Son texte de reference ne peut PAS etre versionne : `references.csv`
# est suivi par Git (il porte les corrections de texte relues a la main), et
# Maya a lu le debut d'un roman du commerce. Une regle ecrite du BACKLOG est
# claire -- « aucun extrait d'oeuvre sous droits dans les fichiers versionnes ».
#
# Le service lit donc les DEUX fichiers : le public (`references.csv`) puis
# celui-ci, qui est **HORS Git** (`.gitignore`). Une voix presente dans les deux
# prend le texte du PRIVE. Le fichier est optionnel : s'il n'existe pas, rien ne
# change (c'est ce qui rend l'ajout sans risque).
FICHIER_TEXTES_PRIVES = DOSSIER_VOIX / 'references_privees.csv'
# Suffixes de fichiers de reference reconnus : les NOTRES (`..._enhanced_reference.wav`,
# les 35 extraits Kyutai) et ceux des voix clonees par NIMM Voix
# (`..._reference.wav` : 94 Kokoro + 28 « Decoupage OK », arrives le 28/09/2026).
# L'identifiant de voix est le nom du fichier SANS le suffixe reconnu,
# exactement comme dans le catalogue du lecteur (`10087_11650_000028-0002`,
# `ff_romane`, `Femme001`) : c'est ce que la page envoie, et la moindre
# difference laisserait le personnage muet.
SUFFIXES_FICHIERS = ('_enhanced_reference.wav', '_reference.wav')

HOTE = os.environ.get('NIMM_QWENTTS_HOST', '127.0.0.1') or '127.0.0.1'
PORT = int(os.environ.get('NIMM_QWENTTS_PORT', '8086') or '8086')
LANGUE = os.environ.get('NIMM_QWENTTS_LANGUE', 'french') or 'french'
CODEC_FILS = int(os.environ.get('NIMM_QWENTTS_CODEC_FILS', '4') or '4')
FRAMES = int(os.environ.get('NIMM_QWENTTS_FRAMES', '2') or '2')
COEURS = int(os.environ.get('NIMM_QWENTTS_COEURS', '6') or '6')
PRECHAUFFE = os.environ.get('NIMM_QWENTTS_PRECHAUFFE', '') == '1'

# SUR QUOI LE MOTEUR TOURNE (ajout du 01/10/2026, repris du service de NIMM
# Voix) :
#   _MOTEUR      « cpu » (defaut, inchange) ou « gpu » (la carte graphique).
#                Avec « gpu », si la carte refuse de demarrer, le service
#                REPLIE sur le processeur au lieu de s'arreter, et /sante le dit.
#   _VARIANTE    la quantification a charger SUR LA CARTE : « Q4_K_M » (notre
#                choix a l'oreille du 29/09) ou « Q8_0 ». Cote processeur, la
#                variante reste celle de `_choisir_modeles` (Q4_K_M par defaut).
#   _TEMPERATURE la « chaleur » du tirage du moteur (0,9 = son defaut) : sert
#                aux essais (0,6 contre 0,9) et n'a pas d'autre role.
MOTEUR_DEMANDE = (os.environ.get('NIMM_QWENTTS_MOTEUR', 'cpu')
                  or 'cpu').strip().lower()
VARIANTE_DEMANDEE = (os.environ.get('NIMM_QWENTTS_VARIANTE', 'Q4_K_M')
                     or 'Q4_K_M').strip()
TEMPERATURE = float(os.environ.get('NIMM_QWENTTS_TEMPERATURE', '0.9') or '0.9')
# GRAINE du tirage (ajoutee le 25/10/2026). -1 = le defaut du moteur : chaque
# phrase est tiree au hasard, et deux demandes du meme texte ne sonnent pas
# pareil. C'est le comportement d'AVANT, et il ne bouge pas : le lecteur ne
# demande rien, donc la graine reste -1. Le banc de continuite, lui, peut figer
# la graine d'UNE requete (champ « graine » du POST /tts) pour entendre ce que
# la variation aleatoire ajoute aux ruptures entre deux phrases.
GRAINE = int(os.environ.get('NIMM_QWENTTS_GRAINE', '-1') or '-1')

# Une phrase plus longue que ca est refusee : le lecteur n'en envoie jamais
# d'aussi longues, et on ne laisse pas un texte enorme occuper le processeur.
TEXTE_MAX = 5000
# Nombre de reprises si le moteur rend un silence (meme garde-fou que le service
# Kyutai et que notre ancien service Qwen : une sortie vide n'est pas une phrase).
REPRISES = 2
# En dessous de ce niveau, la sortie du moteur est un SILENCE (meme garde-fou
# que le service Kyutai et que leur service : une sortie vide n'est pas une phrase).
SEUIL_SILENCE = 0.01

# ============================================================
# GARDE-FOU DE DERIVE (renforce le 01/10/2026, repris du service de NIMM Voix)
# ============================================================
# LA DERIVE : le moteur produit des images audio (12,5 par seconde) jusqu'a ce
# qu'il decide de s'arreter (jeton de fin). Parfois il n'arrete JAMAIS : il court
# jusqu'au plafond par defaut du moteur, 2048 images = 163,84 s. Constat de NIMM
# ePub le 30/09/2026 (une phrase de 196 caracteres -> 163,8 s), reproduit par
# NIMM Voix le 01/10/2026 sur la phrase 31 du chapitre 3 (377 caracteres).
#
# DEUX PARADES, DANS CET ORDRE (mesure du 01/10/2026 chez NIMM Voix : 8 phrases
# derivees sur 2 037 appels, toutes rattrapees par la coupe en deux, 0 echec) :
#   1. PLAFOND D'IMAGES proportionnel a la longueur du texte, borne dur a
#      540 images = 43,2 s : on le PASSE au moteur (`max_new_tokens`), qui ne
#      peut donc plus courir 164 s ;
#   2. COUPE EN DEUX : si la sortie atteint quand meme ce plafond, la phrase est
#      RELANCEE en DEUX moities (au plus pres d'une ponctuation), recollées avec
#      0,10 s de silence. Le defaut depend de la longueur, donc relancer la
#      phrase ENTIERE a peu de chances de faire mieux.
VITESSE_LECTURE = 15.0          # caracteres/seconde en lecture naturelle
IMAGES_PAR_SECONDE = 12.5       # debit du codec audio (modele 12 Hz)
PLAFOND_IMAGES = 540            # 43,2 s : borne dure, quelle que soit la taille
MARGE_PLAFOND = 2.5             # le plafond vaut 2,5 fois la duree attendue...
DUREE_MINI_ATTENDUE = 8.0       # ... mais jamais moins de 8 s
FACTEUR_SUSPECT = 2.5           # au-dela, la sortie est jugee derivee
SILENCE_ENTRE_MOITIES = 0.10    # s de silence insere entre les deux moities


def duree_attendue(texte):
    """La duree d'audio a attendre pour un texte (lecture naturelle)."""
    return max(DUREE_MINI_ATTENDUE, len(texte) / VITESSE_LECTURE)


def plafond_pour(texte):
    """Le plafond d'images pour un texte : proportionnel, borne dur a 540."""
    images = int(duree_attendue(texte) * MARGE_PLAFOND * IMAGES_PAR_SECONDE)
    return max(100, min(PLAFOND_IMAGES, images))


def sortie_derivee(duree, texte):
    """Vrai si l'audio est parti au plafond (le moteur n'a pas fini).

    DEUX CRITERES, expres :
      - le critere SUR : la duree atteint 90 % du plafond -> le moteur n'a pas
        trouve son jeton de fin (la signature exacte du defaut) ;
      - le critere PROPORTIONNEL : la duree depasse 2,5 fois la duree attendue
        (il attrape le cas ou le plafond ne serait pas la cause).
    """
    plafond = plafond_pour(texte) / IMAGES_PAR_SECONDE
    return (duree >= 0.9 * plafond) or (duree > FACTEUR_SUSPECT
                                        * duree_attendue(texte))


def couper_en_deux(texte):
    """Coupe une phrase en DEUX, au plus pres du milieu.

    On PREFERE une ponctuation (le moteur termine alors une proposition, ce qui
    l'aide a trouver son jeton de fin), mais on prend l'espace le plus proche du
    milieu si aucune ponctuation n'est assez proche : c'est l'EQUILIBRE des deux
    moities qui fait tomber la derive. Renvoie (moitie1, moitie2), ou None si la
    phrase est trop courte pour etre coupee.
    """
    if len(texte) < 60:
        return None
    milieu = len(texte) // 2
    marge = 20
    candidats = {}
    for signe in (', ', '; ', ': ', '. ', '! ', '? ', '… '):
        debut = 0
        while True:
            position = texte.find(signe, debut)
            if position < 0:
                break
            coupe = position + len(signe)
            if marge < coupe < len(texte) - marge:
                candidats[coupe] = 0.0          # ponctuation : prioritaire
            debut = position + 1
    for position, lettre in enumerate(texte):
        if lettre == ' ':
            coupe = position + 1
            if marge < coupe < len(texte) - marge:
                candidats.setdefault(coupe, 8.0)   # espace : penalise de 8
    if not candidats:
        return None
    coupe = min(candidats, key=lambda p: abs(p - milieu) + candidats[p])
    return texte[:coupe].strip(), texte[coupe:].strip()

# ============================================================
# LE CONTEXTE GLISSANT (26/10/2026) : la fin de la phrase precedente
# ============================================================
# CE QUE C'EST : le LECTEUR envoie les 3 derniers mots de la phrase precedente
# (meme voix, meme paragraphe -- les regles validees pour Kyutai le 17/09/2026).
# Le moteur lit « ces mots + la phrase », et on ne garde QUE la phrase : elle
# demarre alors « en cours de lecture » au lieu de repartir a froid, ce qui
# repond aux ruptures entendues par Laurent (« comme si la phrase etait lue avec
# une intention differente »). Mesure du 26/10/2026 sur son banc : cette variante
# est jugee « tres bien, fluide, rien a signaler ».
#
# POURQUOI PAS LE PRORATA DES CARACTERES : la mesure du meme jour, sur 25
# phrases reelles d'un chapitre (`test_voix/_mesurer_coupe_contexte_qwen.py`),
# a montre que cette estimation se trompe de **4 phrases sur 24** -- le moteur
# pose 0,3 a 0,4 s de silence AU DEBUT de sa prise, et c'etait ce silence-la qui
# etait pris pour la frontiere : la phrase commencait alors par la fin du
# contexte (« encore entre nous. Et si elle avait... »). Avec la regle ci-dessous
# (frontiere = fin du silence initial + temps de parole du contexte, et silence
# franc de 0,25 s au moins), **0 residu sur 22**.
#
# ET SI LA COUPE N'EST PAS SURE : on ne coupe pas. La phrase est refaite SANS
# contexte dans le meme appel (le comportement d'avant), et l'etiquette
# `repli_contexte` le dit. 3 fois sur 25 dans la mesure.
CONTEXTE_ACTIF = os.environ.get('NIMM_QWEN_CONTEXTE', '1') != '0'
SEUIL_SILENCE_FRONTIERE = 0.25   # s : un vrai silence de fin de phrase
MARGE_FIN_COUPE_S = 0.06         # on coupe 60 ms AVANT la fin de ce silence
PLANCHER_CONTEXTE = 0.55         # le contexte doit avoir eu le temps d'etre dit
MARGE_RECHERCHE_S = 0.40
TOLERANCE_CONTEXTE = 0.60
VITESSE_MOTEUR = 18.5            # caracteres/s -- mesure du 26/10/2026
PAS_SILENCE_S = 0.02             # tranches de 20 ms
SEUIL_SILENCE_RELATIF = 0.02     # un silence : moins de 2 % du pic
SILENCE_MINI_S = 0.06            # en dessous, c'est une occlusion, pas une pause
TOLERANCE_BORD_S = 0.08          # un silence « de tete » commence a zero

_moteur = None                   # le moteur, charge une fois
_voix_cache = {}                 # identifiant de voix -> (chemin WAV, texte)
_empreintes = {}                 # identifiant -> empreinte (timbre + codes ICL)
_verrou = threading.Lock()       # une seule generation a la fois
_contexte_signale = False        # le contexte desactive a-t-il ete signale ?
_infos = {
    "pret": False,
    "moteur": "qwentts.cpp (%s)" % NOM_MODELE,
    "appareil": "chargement...",
    "variante": VARIANTE_DEMANDEE,
    "repli": False,
    "repli_raison": "",
    "temperature": TEMPERATURE,
    "graine": GRAINE,
    "contexte": CONTEXTE_ACTIF,
    "langue": LANGUE,
    "codec_fils": CODEC_FILS,
    "frames": FRAMES,
    "coeurs": COEURS,
    "voix": 0,
    "charge_en": 0.0,
}


# ============================================================
# LES VOIX : un WAV de reference ET son texte exact
# ============================================================

def _lire_un_fichier_de_textes(chemin):
    """{nom de fichier: texte} d'UN fichier de textes (colonnes separees par ;).

    Le format est celui du projet : fichier;texte;duree;hauteur;source.
    """
    textes = {}
    if not chemin.exists():
        return textes
    with open(chemin, encoding='utf-8-sig') as fichier:
        for ligne in fichier.read().splitlines():
            if not ligne.strip() or ligne.startswith('fichier;'):
                continue
            morceaux = ligne.split(';')
            if len(morceaux) >= 2:
                textes[morceaux[0].strip()] = morceaux[1].strip()
    return textes


def _lire_textes():
    """{nom de fichier: texte} : le fichier PUBLIC, puis le PRIVE par-dessus.

    Colonnes separees par des points-virgules : fichier;texte;duree;hauteur;source.
    Le texte de reference est ce qui active le mode **ICL** (reference plus son
    texte) : sans lui, le moteur clone le timbre seul, et la ressemblance est
    moins bonne -- c'est la difference entre « ca ressemble a la voix » et « c'est
    la voix ». D'ou l'interet de garder le texte de chaque voix, y compris celui
    de Maya, mais HORS du fichier versionne (voir `FICHIER_TEXTES_PRIVES`).
    """
    textes = _lire_un_fichier_de_textes(FICHIER_TEXTES)
    if not textes:
        print("ATTENTION : %s est absent ou vide -- lecture en mode timbre seul."
              % FICHIER_TEXTES.name, flush=True)
    textes.update(_lire_un_fichier_de_textes(FICHIER_TEXTES_PRIVES))
    return textes


def _compter_textes_prives():
    """Combien de textes viennent du fichier PRIVE (pour le dire au demarrage)."""
    return len(_lire_un_fichier_de_textes(FICHIER_TEXTES_PRIVES))


def _repertorier_voix():
    """Re-scanne le dossier des voix : identifiant -> (chemin WAV, texte).

    L'identifiant est le nom du fichier **sans son suffixe**, exactement comme
    dans le catalogue du lecteur (`10087_11650_000028-0002`) : c'est ce que la
    page envoie, et la moindre difference laisserait le personnage muet.
    """
    global _voix_cache
    textes = _lire_textes()
    trouvees = {}
    manquants = []
    if DOSSIER_VOIX.is_dir():
        for fichier in sorted(DOSSIER_VOIX.glob('*.wav')):
            identifiant = fichier.name
            for suffixe in SUFFIXES_FICHIERS:
                if identifiant.endswith(suffixe):
                    identifiant = identifiant[:-len(suffixe)]
                    break
            texte = textes.get(fichier.name, '')
            if not texte:
                manquants.append(fichier.name)
            trouvees[identifiant] = (fichier, texte)
    _voix_cache = trouvees
    _infos["voix"] = len(trouvees)
    if manquants:
        print("ATTENTION : %d voix sans texte dans les fichiers de textes (%s, "
              "%s) -- lues en mode timbre seul."
              % (len(manquants), FICHIER_TEXTES.name,
                 FICHIER_TEXTES_PRIVES.name), flush=True)


def _audio_24k(chemin):
    """Un WAV mono 24 kHz en float32 entre -1 et 1 (ce que le moteur attend)."""
    import numpy as np

    with wave.open(str(chemin), 'rb') as fichier:
        canaux = fichier.getnchannels()
        largeur = fichier.getsampwidth()
        frequence = fichier.getframerate()
        brut = fichier.readframes(fichier.getnframes())
    if largeur != 2:
        raise ValueError('WAV non 16 bits : %s' % chemin)
    donnees = np.frombuffer(brut, dtype=np.int16).astype(np.float32)
    if canaux > 1:
        donnees = donnees.reshape(-1, canaux).mean(axis=1)
    if frequence != 24000:
        raise ValueError('WAV en %d Hz, or le moteur attend 24 000 : %s'
                         % (frequence, chemin))
    return donnees / 32768.0


def _wav_depuis_pcm(sons, frequence):
    """Des echantillons float32 -> un WAV mono 16 bits, pret a envoyer."""
    import numpy as np

    entier = np.clip(np.asarray(sons, dtype=np.float32), -1.0, 1.0)
    entier = (entier * 32767.0).astype('<i2')
    memoire = io.BytesIO()
    with wave.open(memoire, 'wb') as sortie:
        sortie.setnchannels(1)
        sortie.setsampwidth(2)
        sortie.setframerate(int(frequence))
        sortie.writeframes(entier.tobytes())
    return memoire.getvalue()


def _est_vide(sons):
    """Le moteur a-t-il rendu un silence ? (meme garde-fou que Kyutai).

    On ne juge PAS le pic absolu d'une phrase : une phrase courte peut etre
    faible. On juge un seuil tres bas -- en dessous, c'est un silence.
    """
    import numpy as np

    if sons is None or len(sons) == 0:
        return True
    return float(np.abs(np.asarray(sons)).max()) < SEUIL_SILENCE


# ============================================================
# LE MOTEUR : charge une fois, puis chaque phrase sans rien recharger
# ============================================================

def _ouvrir_moteur(moteur, variante):
    """Ouvre le moteur : 'gpu' (paquet `qwentts_cpp`) ou 'cpu' (`qwentts_cpp_cpu`).

    Le paquet PROCESS EUR recoit nos reglages (coeurs, fils de codec, tranches
    du flux) ; le paquet CARTE ne les connait pas et n'en a pas besoin (il ne
    prend que la memoire video).
    """
    talker, codec = _gguf(variante)
    for chemin in (talker, codec):
        if not chemin.is_file():
            raise FileNotFoundError("GGUF manquant : %s" % chemin)
    if moteur == 'gpu':
        from qwentts_cpp import QwenTTS
        return QwenTTS(str(talker), str(codec)), 'carte graphique'
    from qwentts_cpp_cpu import QwenTTS
    if 'cpu_threads' in inspect.signature(QwenTTS.__init__).parameters:
        return (QwenTTS(str(talker), str(codec), cpu_threads=COEURS,
                        cpu_codec_threads=CODEC_FILS,
                        cpu_stream_frames=FRAMES), 'processeur')
    return QwenTTS(str(talker), str(codec)), 'processeur'


def charger_moteur():
    """Charge qwentts.cpp : sur la carte si on le demande, sinon sur le processeur.

    REGLE (01/10/2026) : avec `NIMM_QWENTTS_MOTEUR=gpu`, le service essaie la
    carte ; si elle echoue (pilote, DLL, VRAM, GGUF absent), il REPLIE sur le
    processeur, le dit a l'ecran, et `/sante` porte `repli: true` avec la raison.
    Le service ne s'arrete JAMAIS parce que la carte manque.
    """
    global _moteur

    _repertorier_voix()
    if not _voix_cache:
        print("ARRET : aucune voix exploitable dans %s" % DOSSIER_VOIX)
        print("(il faut un .wav ET sa ligne dans %s)" % FICHIER_TEXTES.name)
        sys.exit(1)

    # La priorite d'entame EXIGE le chevauchement du codec ET une cadence de 2 ou
    # 4 images : sans les deux, le moteur REFUSE au lieu de degrader en silence
    # (contrainte decouverte le 28/09/2026). On la pose donc AVANT de construire
    # le contexte, et nos deux autres reglages la respectent. Elle ne concerne
    # que le processeur ; la carte l'ignore.
    os.environ.setdefault('QWENTTS_CPU_STARTUP_PRIORITY', 'second_chunk')

    essais = []
    if MOTEUR_DEMANDE in ('gpu', 'carte', 'cuda'):
        essais.append(('gpu', VARIANTE_DEMANDEE,
                       'carte graphique (%s)' % VARIANTE_DEMANDEE))
        essais.append(('cpu', _variante_cpu(),
                       'processeur (%s), REPLI' % _variante_cpu()))
    else:
        if MOTEUR_DEMANDE != 'cpu':
            print("Reglage NIMM_QWENTTS_MOTEUR inconnu (« %s ») : on reste sur le "
                  "processeur." % MOTEUR_DEMANDE, flush=True)
        essais.append(('cpu', _variante_cpu(),
                       'processeur (%s)' % _variante_cpu()))

    for rang, (moteur, variante, libelle) in enumerate(essais):
        print("Chargement du moteur qwentts.cpp -- %s..." % libelle, flush=True)
        debut = time.time()
        try:
            _moteur, appareil = _ouvrir_moteur(moteur, variante)
        except Exception as erreur:
            print("  ECHEC sur %s : %s : %s"
                  % (libelle, type(erreur).__name__, erreur), flush=True)
            if rang == 0:
                print("  -> on REPLIE sur le processeur.", flush=True)
                _infos["repli"] = True
                _infos["repli_raison"] = '%s : %s' % (type(erreur).__name__,
                                                      erreur)
                continue
            print("ARRET : ni la carte ni le processeur n'ont pu demarrer.",
                  flush=True)
            sys.exit(1)
        _infos["appareil"] = appareil
        _infos["variante"] = variante
        _infos["moteur"] = "qwentts.cpp (0.6B base %s)" % variante
        _infos["charge_en"] = round(time.time() - debut, 1)
        _infos["voix"] = len(_voix_cache)
        print("Moteur pret en %.1f s sur %s -- %d voix disponibles."
              % (_infos["charge_en"], appareil, len(_voix_cache)), flush=True)
        if _infos["repli"]:
            print("  (REPLI : la carte a echoue -- %s)" % _infos["repli_raison"],
                  flush=True)
        break

    # Le prechauffage se fait AVANT d'annoncer « pret » : tant que les empreintes
    # ne sont pas pretes, la premiere phrase de chaque voix paie l'attente (x0,53
    # puis x0,93) -- exactement ce que Laurent a entendu le 28/09/2026. Desactive
    # par defaut : 35 empreintes prennent quelques minutes.
    if PRECHAUFFE:
        _prechauffer_les_voix()

    _infos["pret"] = True
    print("Service pret : http://%s:%d   (/sante, /voix, /tts)"
          % (HOTE, PORT), flush=True)


def _prechauffer_les_voix():
    """Prepare les empreintes de toutes les voix, une par une.

    Appele seulement si NIMM_QWENTTS_PRECHAUFFE=1 (voir `charger_moteur`).
    """
    debut = time.time()
    for identifiant in sorted(_voix_cache):
        try:
            with _verrou:
                _empreinte(identifiant)
        except Exception as erreur:
            print("  empreinte impossible pour %s : %s" % (identifiant, erreur),
                  flush=True)
    print("Empreintes prechauffees : %d voix en %.1f s"
          % (len(_voix_cache), time.time() - debut), flush=True)


def _empreinte(identifiant):
    """L'empreinte d'une voix (timbre + codes ICL), calculee UNE fois puis gardee.

    POURQUOI UN CACHE : la preparation coute une dizaine de secondes par voix
    (mesure du 28/09/2026) ; la refaire a chaque phrase serait ruineux.

    L'appelant doit tenir le VERROU : le moteur n'accepte qu'un appel a la fois.
    """
    if identifiant not in _empreintes:
        chemin, _texte = _voix_cache[identifiant]
        debut = time.time()
        reference = _moteur.extract_voice_ref(_audio_24k(chemin))
        _empreintes[identifiant] = (reference.ref_spk_emb,
                                    reference.ref_codes)
        print("  empreinte de la voix %s prete en %.1f s"
              % (identifiant, time.time() - debut), flush=True)
    return _empreintes[identifiant]


# ============================================================
# LA GENERATION D'UNE PHRASE
# ============================================================

def _une_prise(texte, spk, codes, texte_reference, plafond, graine=None,
               temperature=None):
    """UNE generation en flux, avec le plafond d'images PASSE au moteur.

    POURQUOI LE FLUX : c'est le mode le plus rapide du moteur (mesure du
    28/09/2026 : x0,94 le temps reel avec les trois reglages, contre x0,66 sans
    le chevauchement). On consomme jusqu'au bout puis on rend un WAV COMPLET.

    `max_new_tokens` BORNE la generation : c'est ce qui empeche une DERIVE de
    courir jusqu'aux 2048 images du moteur (163,84 s). `temperature` est la
    « chaleur » du tirage (0,9 par defaut), reglable pour les essais.

    `graine` (25/10/2026) : None = la graine du service (`GRAINE`, -1 par
    defaut = aleatoire, le comportement d'avant). Le banc de continuite la fige
    pour comparer deux variantes a tirage egal.
    """
    import numpy as np

    morceaux = []
    taux = 24000
    for bloc, taux in _moteur.stream(
            text=texte, lang=LANGUE, ref_spk_emb=spk, ref_codes=codes,
            ref_text=texte_reference, max_new_tokens=plafond,
            temperature=(TEMPERATURE if temperature is None
                         else float(temperature)),
            seed=(GRAINE if graine is None else int(graine))):
        morceaux.append(bloc)
    if not morceaux:
        return np.zeros(0, dtype=np.float32), taux
    return np.concatenate(morceaux), taux


def _samples_24k(octets):
    """Un WAV recu (octets) -> mono 24 kHz en float32 entre -1 et 1.

    Sert a la REFERENCE envoyee par un client (banc de continuite, 25/10/2026) :
    le moteur ne sait prendre qu'un tableau d'echantillons, pas un fichier.
    Meme exigence que `_audio_24k` : 16 bits, et 24 000 Hz (ce que le moteur
    rend toujours, donc ce que le banc lui renvoie tel quel).
    """
    import numpy as np

    with wave.open(io.BytesIO(octets), 'rb') as fichier:
        canaux = fichier.getnchannels()
        largeur = fichier.getsampwidth()
        frequence = fichier.getframerate()
        brut = fichier.readframes(fichier.getnframes())
    if largeur != 2:
        raise ValueError('reference : WAV non 16 bits (%d octets/echantillon)'
                         % largeur)
    if frequence != 24000:
        raise ValueError('reference : WAV en %d Hz, or le moteur attend 24 000'
                         % frequence)
    donnees = np.frombuffer(brut, dtype=np.int16).astype(np.float32)
    if canaux > 1:
        donnees = donnees.reshape(-1, canaux).mean(axis=1)
    return donnees / 32768.0


def _reference_du_client(reference, spk_voix, mesures=None):
    """L'empreinte d'un audio ENVOYE PAR LE CLIENT (banc de continuite).

    POURQUOI CE DETOUR : le moteur n'a AUCUNE entree « continue apres cet
    audio ». Sa seule entree audio est la REFERENCE DE CLONAGE (timbre + codes
    ICL + le texte exact de l'audio). On peut donc lui donner la phrase A comme
    reference pour qu'il enchaine sur B -- c'est l'essai du 25/10/2026 autour de
    ce que Laurent decrit (« on lui donne la phrase A qu'il a generee, et il
    fait la phrase B »).

    `garder_timbre` : True = on garde le TIMBRE de la voix du catalogue et on ne
    prend que les codes de l'audio fourni (parade a la derive du timbre quand
    chaque phrase devient la reference de la suivante). False = l'empreinte
    complete de l'audio fourni, comme un clonage ordinaire.

    Le texte est OBLIGATOIRE : sans lui, le moteur clone en mode timbre seul et
    la ressemblance baisse -- et un texte qui ne colle pas a l'audio fait
    begayer le clone (constat des 9 voix du 19/10/2026).

    L'appelant doit tenir le VERROU : `extract_voice_ref` touche le moteur.
    Renvoie (spk, codes, texte_reference).
    """
    audio = (reference or {}).get('audio') or b''
    texte = ((reference or {}).get('texte') or '').strip()
    if not audio:
        raise ValueError('reference_audio vide')
    if not texte:
        raise ValueError('reference_texte obligatoire avec reference_audio '
                         '(le mode ICL exige le texte exact de l\'audio)')
    debut = time.time()
    empreinte = _moteur.extract_voice_ref(_samples_24k(audio))
    calcul = time.time() - debut
    if mesures is not None:
        mesures['empreinte_s'] = calcul
    print("  reference du client : empreinte en %.2f s%s"
          % (calcul, ' (timbre du catalogue garde)' if reference.get('garder_timbre')
             else ''), flush=True)
    if reference.get('garder_timbre'):
        return spk_voix, empreinte.ref_codes, texte
    return empreinte.ref_spk_emb, empreinte.ref_codes, texte


def _silences(sons, taux):
    """[(debut_s, fin_s)] des silences francs du signal (tranches de 20 ms).

    « Franc » = au moins `SILENCE_MINI_S` sous `SEUIL_SILENCE_RELATIF` fois le
    pic. Meme detection que la mesure du 26/10/2026
    (`test_voix/_mesurer_coupe_contexte_qwen.py`) : c'est elle qui a ete
    eprouvee sur 25 phrases reelles.
    """
    import numpy as np

    pas = max(1, int(PAS_SILENCE_S * taux))
    nombre = len(sons) // pas
    if nombre <= 0:
        return []
    blocs = np.abs(np.asarray(sons[:nombre * pas],
                              dtype=np.float32)).reshape(nombre, pas)
    energie = np.sqrt((blocs ** 2).mean(axis=1))
    seuil = max(0.003, SEUIL_SILENCE_RELATIF * float(energie.max()))
    muet = energie < seuil
    trous = []
    debut = None
    for index, valeur in enumerate(muet):
        if valeur and debut is None:
            debut = index
        elif not valeur and debut is not None:
            if (index - debut) * pas / float(taux) >= SILENCE_MINI_S:
                trous.append((debut * pas / float(taux),
                              index * pas / float(taux)))
            debut = None
    if (debut is not None
            and (nombre - debut) * pas / float(taux) >= SILENCE_MINI_S):
        trous.append((debut * pas / float(taux), nombre * pas / float(taux)))
    return trous


def _coupe_du_contexte(sons, taux, contexte, phrase):
    """Ou commencer la phrase dans « contexte + phrase » : (coupe_s, largeur).

    LA FRONTIERE N'EST PAS UN PRORATA. On l'estime comme la **fin du silence
    initial** (le moteur en pose souvent 0,3 a 0,4 s) **plus le temps qu'il faut
    au contexte pour etre dit**. Et on n'accepte qu'un silence FRANC
    (`SEUIL_SILENCE_FRONTIERE`) qui commence APRES que le contexte ait eu le
    temps d'etre prononce -- sinon ce serait une pause a l'interieur du contexte.

    La coupe tombe `MARGE_FIN_COUPE_S` AVANT la fin de ce silence : la partie
    gardee commence par 60 ms de silence, jamais par une attaque de mot, et la
    pause du lecteur (0,30 s) n'est pas rallongee.

    Renvoie (None, 0.0) quand ce n'est pas sur : l'appelant refait alors la
    phrase SANS contexte.
    """
    trous = _silences(sons, taux)
    debut_parole = 0.0
    if trous and trous[0][0] <= TOLERANCE_BORD_S:
        debut_parole = trous[0][1]
    parole_contexte = len(contexte) / VITESSE_MOTEUR
    position = debut_parole + parole_contexte
    marge = max(MARGE_RECHERCHE_S, TOLERANCE_CONTEXTE * parole_contexte)
    plancher = debut_parole + PLANCHER_CONTEXTE * parole_contexte
    attendue = len(phrase) / VITESSE_MOTEUR
    candidats = [(debut, fin) for debut, fin in trous
                 if fin - debut >= SEUIL_SILENCE_FRONTIERE
                 and plancher <= debut <= position + marge
                 and debut <= position + attendue]
    if not candidats:
        return None, 0.0
    debut, fin = min(candidats, key=lambda t: abs(t[0] - position))
    return fin - MARGE_FIN_COUPE_S, fin - debut


def _essai_avec_contexte(texte, contexte, spk, codes, texte_reference, graine,
                         temperature, etiquettes):
    """La phrase AVEC son contexte, prete a livrer -- ou None (on refera sans).

    Une prise. `None` veut dire : silence, derivee, ou aucune coupe sure. Dans
    les trois cas la phrase est refaite SANS contexte par l'appelant, donc
    l'auditeur entend le comportement d'avant, jamais un audio douteux.
    """
    import numpy as np

    demande = (contexte + ' ' + texte).strip()
    sons, taux = _une_prise(demande, spk, codes, texte_reference,
                            plafond_pour(demande), graine=graine,
                            temperature=temperature)
    duree = len(sons) / float(taux) if taux else 0.0
    if _est_vide(sons) or sortie_derivee(duree, demande):
        print("  contexte : prise inutilisable (%.2f s) -- phrase refaite SANS "
              "contexte" % duree, flush=True)
        return None
    coupe, largeur = _coupe_du_contexte(sons, taux, contexte, texte)
    if coupe is None:
        print("  contexte : aucun silence franc apres le contexte -- phrase "
              "refaite SANS contexte", flush=True)
        return None
    sons = np.asarray(sons[int(coupe * taux):], dtype=np.float32)
    duree = len(sons) / float(taux)
    print("  contexte : coupe a %.2f s (silence de %.2f s) -> %.2f s gardees"
          % (coupe, largeur, duree), flush=True)
    return (_wav_depuis_pcm(sons, taux), duree, _vram_maintenant(),
            etiquettes + "|contexte")


def _vram_maintenant():
    """La memoire video utilisee, en Mo -- ou None si on est sur le processeur.

    Sert a la ligne de journal par phrase (demande de Laurent, 01/10/2026 : « note
    pour chaque phrase le x temps reel et la memoire video »). C'est un NIVEAU lu
    juste apres la phrase, pas un pic : le PIC se mesure en echantillonnant
    pendant toute la duree de l'appel.
    """
    if 'carte' not in str(_infos.get('appareil', '')):
        return None
    try:
        import subprocess
        sortie = subprocess.run(
            ['nvidia-smi', '--query-gpu=memory.used',
             '--format=csv,noheader,nounits'],
            capture_output=True, text=True, timeout=20)
        return float(sortie.stdout.strip())
    except Exception:
        return None


def generer_wav(texte, identifiant_voix, graine=None, temperature=None,
                reference=None, mesures=None, contexte=''):
    """Genere une phrase : plafond d'images, reprise si vide, coupe en deux si derive.

    1. la phrase ENTIERE, avec le plafond d'images (proportionnel, borne a 540) :
       le moteur ne peut plus courir 163,84 s sans fin de phrase ;
    2. le SILENCE PUR (pic < `SEUIL_SILENCE`) : une reprise a l'identique ;
    3. la DERIVE (la sortie atteint le plafond) : relance COUPEE EN DEUX MOITIES,
       recollées avec 0,10 s de silence.

    `graine` et `temperature` (25/10/2026) : None = les reglages du service,
    donc le comportement d'avant. Le banc de continuite s'en sert.
    `reference` : {'audio': octets WAV, 'texte': str, 'garder_timbre': bool} --
    la voix de reference devient cet audio au lieu de l'extrait du catalogue
    (banc de continuite ; le lecteur ne l'envoie jamais).
    `contexte` (26/10/2026) : la fin de la phrase precedente (3 mots, envoyes par
    le LECTEUR). Le moteur lit « contexte + phrase » et on ne garde que la
    phrase -- voir `_essai_avec_contexte`. Vide = comportement d'avant ; et si
    la prise avec contexte n'est pas sure, on refait SANS (etiquette
    `repli_contexte`).
    `mesures` : dict facultatif, rempli avec le temps d'empreinte de la
    reference (`empreinte_s`) -- c'est le cout de cette piste, a mesurer.

    Renvoie (octets WAV, duree, VRAM en Mo ou None, etiquettes de journal).
    """
    import numpy as np

    if _moteur is None:
        raise RuntimeError("le moteur n'est pas encore charge")
    if identifiant_voix not in _voix_cache:
        raise ValueError("voix inconnue : %s" % identifiant_voix)

    etiquettes = ""
    with _verrou:
        spk, codes = _empreinte(identifiant_voix)
        _chemin, texte_reference = _voix_cache[identifiant_voix]
        if reference:
            spk, codes, texte_reference = _reference_du_client(
                reference, spk, mesures)

        # --- 0) LE CONTEXTE GLISSANT (26/10/2026) : on essaie d'abord « contexte
        #        + phrase ». Au moindre doute (`None`), le chemin normal
        #        ci-dessous s'applique -- exactement comme avant.
        contexte = (contexte or '').strip() if CONTEXTE_ACTIF else ''
        if contexte:
            fait = _essai_avec_contexte(texte, contexte, spk, codes,
                                        texte_reference, graine, temperature,
                                        etiquettes)
            if fait is not None:
                return fait
            etiquettes += "|repli_contexte"
        plafond = plafond_pour(texte)

        # --- 1) la phrase entiere, avec le plafond, et la reprise si silence
        taux = 24000
        sons = np.zeros(0, dtype=np.float32)
        for essai in range(REPRISES + 1):
            sons, taux = _une_prise(texte, spk, codes, texte_reference, plafond,
                                    graine=graine, temperature=temperature)
            if not _est_vide(sons):
                if essai:
                    print("  phrase relancee (1re sortie vide)", flush=True)
                    etiquettes += "|vide_relancee"
                break
            print("  phrase VIDE (silence) -- tentative %d sur %d"
                  % (essai + 1, REPRISES + 1), flush=True)
        duree = len(sons) / float(taux) if taux else 0.0

        # --- 2) la derive : la phrase est reprise en DEUX moities
        if sortie_derivee(duree, texte):
            print("  phrase DERIVEE : %.2f s d'audio pour %d caracteres "
                  "(plafond %.1f s atteint)"
                  % (duree, len(texte), plafond / IMAGES_PAR_SECONDE), flush=True)
            etiquettes += "|derivee"
            moities = couper_en_deux(texte)
            if moities:
                print("  -> relance COUPEE EN DEUX : %d + %d caracteres"
                      % (len(moities[0]), len(moities[1])), flush=True)
                morceaux = []
                for index, moitie in enumerate(moities, 1):
                    sous, taux = _une_prise(moitie, spk, codes, texte_reference,
                                            plafond_pour(moitie),
                                            graine=graine,
                                            temperature=temperature)
                    sous_duree = len(sous) / float(taux) if taux else 0.0
                    if sortie_derivee(sous_duree, moitie):
                        print("  la moitie %d DERIVE aussi (%.2f s) : elle est "
                              "gardee" % (index, sous_duree), flush=True)
                        etiquettes += "|moitie%d_derivee" % index
                    morceaux.append(sous)
                if len(morceaux) == 2 and morceaux[0].size and morceaux[1].size:
                    silence = np.zeros(int(SILENCE_ENTRE_MOITIES * taux),
                                       dtype=np.float32)
                    sons = np.concatenate([morceaux[0], silence, morceaux[1]])
                    duree = len(sons) / float(taux)
                    etiquettes += "|coupee_en_deux"
                    print("  -> phrase rendue COUPEE EN DEUX : %.2f s au total"
                          % duree, flush=True)
                else:
                    print("  -> une moitie est vide : on garde la prise entiere",
                          flush=True)
            else:
                print("  -> phrase trop courte pour etre coupee : gardee telle "
                      "quelle", flush=True)

    return _wav_depuis_pcm(sons, taux), duree, _vram_maintenant(), etiquettes


# ============================================================
# LE SERVICE HTTP (bibliotheque standard : rien a installer en plus)
# ============================================================

class Repondeur(BaseHTTPRequestHandler):
    server_version = "NIMMQwentts/1.0"

    # --- reponses -------------------------------------------------

    def _envoyer(self, code, contenu, type_contenu, etiquettes="", entetes=None):
        self.send_response(code)
        self.send_header("Content-Type", type_contenu)
        self.send_header("Content-Length", str(len(contenu)))
        self.send_header("Cache-Control", "no-store")
        # Les ETIQUETTES de la generation (`derivee`, `coupee_en_deux`, ...) :
        # ajoutees le 01/10/2026 (reprises de NIMM Voix) pour que l'outil qui
        # interroge le service puisse COMPTER les phrases derivees et coupees
        # sans lire le journal. Le lecteur de NIMM ePub IGNORE cet en-tete.
        if etiquettes:
            self.send_header("X-NIMM-Etiquettes", etiquettes.strip("|"))
        # En-tetes de MESURE (25/10/2026, banc de continuite) : par exemple
        # `X-NIMM-Empreinte` = le temps passe a calculer l'empreinte de la
        # reference envoyee. Le lecteur les ignore.
        for nom, valeur in (entetes or {}).items():
            self.send_header(nom, valeur)
        self.end_headers()
        self.wfile.write(contenu)

    def _envoyer_json(self, code, donnees):
        contenu = json.dumps(donnees, ensure_ascii=False).encode("utf-8")
        self._envoyer(code, contenu, "application/json; charset=utf-8")

    def _lire_corps(self):
        taille = int(self.headers.get("Content-Length") or 0)
        if taille <= 0:
            return {}
        return json.loads(self.rfile.read(taille).decode("utf-8"))

    # --- routes ---------------------------------------------------

    def do_GET(self):
        chemin = self.path.split("?")[0]
        if chemin == "/sante":
            self._envoyer_json(200, dict(_infos))
        elif chemin == "/voix":
            self._envoyer_json(200, {
                "voix": sorted(_voix_cache.keys()),
                "nombre": len(_voix_cache),
            })
        else:
            self._envoyer_json(404, {"erreur": "adresse inconnue"})

    def do_POST(self):
        chemin = self.path.split("?")[0]

        if chemin == "/recharger":
            # Re-scanne le dossier des voix SANS recharger le moteur : on peut
            # ainsi ajouter une voix sans redemarrer le service (nos 35 voix
            # viendront peut-etre s'agrandir -- voix Kokoro clonees, langues
            # etrangeres...).
            #
            # ATTENTION, CORRIGE LE 03/10/2026 : l'empreinte d'une voix est
            # calculee a sa PREMIERE utilisation et gardee en memoire. Sans le
            # `clear` ci-dessous, remplacer le WAV d'une voix DEJA UTILISEE ne
            # changeait RIEN : le service continuait de parler avec l'ancienne
            # reference, et en silence. On accepte donc de recalculer les
            # empreintes (quelques secondes a la premiere phrase de chaque voix)
            # plutot que de servir une reference qui n'existe plus.
            _repertorier_voix()
            oubliees = len(_empreintes)
            _empreintes.clear()
            print("voix rechargees : %d (empreintes oubliees : %d)"
                  % (len(_voix_cache), oubliees), flush=True)
            self._envoyer_json(200, {"voix": len(_voix_cache),
                                     "empreintes_oubliees": oubliees,
                                     "liste": sorted(_voix_cache.keys())})
            return

        if chemin != "/tts":
            self._envoyer_json(404, {"erreur": "adresse inconnue"})
            return

        try:
            demande = self._lire_corps()
        except Exception:
            self._envoyer_json(400, {"erreur": "demande illisible (JSON attendu)"})
            return

        texte = (demande.get("texte") or "").strip()
        voix = (demande.get("voix") or "").strip()

        if not texte:
            self._envoyer_json(400, {"erreur": "texte vide"})
            return
        if len(texte) > TEXTE_MAX:
            self._envoyer_json(400, {"erreur": "texte trop long"})
            return
        if not _infos["pret"]:
            self._envoyer_json(503, {"erreur": "moteur en cours de chargement"})
            return

        # LE CONTEXTE GLISSANT (26/10/2026) : il est maintenant UTILISE -- voir
        # `_essai_avec_contexte`. Le lecteur l'envoie deja, avec les regles
        # validees le 17/09/2026 (meme voix, meme paragraphe, 3 derniers mots).
        # `NIMM_QWEN_CONTEXTE=0` le remet en sommeil sans toucher au code.
        contexte = (demande.get("contexte") or "").strip()
        global _contexte_signale
        if contexte and not CONTEXTE_ACTIF and not _contexte_signale:
            _contexte_signale = True
            print("NOTE : champ « contexte » recu, mais NIMM_QWEN_CONTEXTE=0 : "
                  "il est ignore.", flush=True)

        # --- les reglages d'ESSAI (25/10/2026, banc de continuite) ---------
        # Rien de tout cela n'est envoye par le lecteur : quand les champs sont
        # absents, on retombe exactement sur le comportement d'avant.
        try:
            graine = (None if demande.get("graine") in (None, "")
                      else int(demande.get("graine")))
            temperature = (None if demande.get("temperature") in (None, "")
                           else float(demande.get("temperature")))
        except (TypeError, ValueError):
            self._envoyer_json(400, {"erreur": "graine ou temperature illisible"})
            return
        if temperature is not None and not 0.01 <= temperature <= 2.0:
            self._envoyer_json(400, {"erreur": "temperature hors limites"})
            return

        reference = None
        if demande.get("reference_audio"):
            try:
                reference = {
                    "audio": base64.b64decode(demande.get("reference_audio")),
                    "texte": demande.get("reference_texte") or "",
                    "garder_timbre": bool(demande.get("garder_timbre")),
                }
            except Exception:
                self._envoyer_json(400, {"erreur": "reference_audio "
                                                  "illisible (base64 attendu)"})
                return

        mesures = {}
        debut = time.time()
        try:
            wav, duree, vram, etiquettes = generer_wav(
                texte, voix, graine=graine, temperature=temperature,
                reference=reference, mesures=mesures, contexte=contexte)
        except ValueError as erreur:
            self._envoyer_json(400, {"erreur": str(erreur)})
            return
        except Exception as erreur:          # panne du moteur
            print("ERREUR generation : %s" % erreur, flush=True)
            self._envoyer_json(500, {"erreur": "generation impossible : %s"
                                              % erreur})
            return

        # Les reglages d'essai sont rappeles DANS les etiquettes : l'outil qui
        # interroge le service sait ainsi ce qu'il a reellement obtenu.
        if graine is not None:
            etiquettes += "|graine%d" % graine
        if temperature is not None:
            etiquettes += "|t%.2f" % temperature
        if reference:
            etiquettes += "|ref_audio"
            if reference.get("garder_timbre"):
                etiquettes += "_timbre_canonique"

        calcul = time.time() - debut
        # Le RAPPORT AU TEMPS REEL est le chiffre qui dit si le moteur tient sur
        # un chapitre (> 1 = plus vite qu'on ne lit).
        rapport = (duree / calcul) if calcul else 0.0
        print("phrase generee  voix=%-28s  %5.1f s de calcul  %5.1f s d'audio"
              "  x%.2f le temps reel%s%s"
              % (voix, calcul, duree, rapport,
                 ("  | VRAM %d Mo" % vram) if vram else "",
                 ("  | %s" % etiquettes.strip("|")) if etiquettes else ""),
              flush=True)
        entetes = {}
        if "empreinte_s" in mesures:
            entetes["X-NIMM-Empreinte"] = "%.2f" % mesures["empreinte_s"]
        self._envoyer(200, wav, "audio/wav", etiquettes, entetes)

    # --- journal lisible ------------------------------------------

    def log_message(self, format, *args):
        """Une ligne courte par appel, lisible dans la fenetre du moteur.

        Les interrogations `GET /sante` ne sont PAS affichees : c'est le voyant du
        lecteur, qui demande toutes les 5 secondes si le moteur est pret -- cela
        remplirait la fenetre sans rien apprendre (meme regle que Kyutai, XTTS et
        Pocket).
        """
        if args and isinstance(args[0], str) and "GET /sante" in args[0]:
            return
        BaseHTTPRequestHandler.log_message(self, format, *args)


class ServiceQwentts(ThreadingHTTPServer):
    """Le serveur du moteur.

    `allow_reuse_address = False` est VOLONTAIRE : si le port est deja pris par un
    moteur encore allume, on veut une erreur claire -- pas deux services qui se
    partagent le meme port. C'est exactement ce qui est arrive le 28/09/2026, avec
    trois fenetres de moteur ouvertes en meme temps : les phrases se repartissaient
    entre elles, et chacune devait recharger les voix.
    """

    daemon_threads = True
    allow_reuse_address = False


def _moteur_deja_en_route():
    """Un service repond-il deja sur notre port ? (garde-fou du double lancement)"""
    import socket

    try:
        with socket.create_connection((HOTE, PORT), timeout=0.5):
            return True
    except OSError:
        return False


def _charger_en_fond():
    """Charge le moteur sans bloquer l'ouverture du port.

    POURQUOI : le lecteur interroge /sante et attend `pret`. Il vaut mieux qu'il
    voie « en chargement » pendant 1,5 s plutot que de ne rien voir du tout.
    """
    try:
        charger_moteur()
    except Exception as erreur:
        print("ECHEC du chargement : %s : %s" % (type(erreur).__name__, erreur),
              flush=True)
        print("Le service repond, mais il restera « non pret ».", flush=True)


def main():
    print("=" * 70)
    print("NIMM ePub : appareil de voix qwentts.cpp (Qwen3-TTS en C++/GGML)")
    print("=" * 70)
    print("moteur   : %s" % TALKER.name)
    print("codec    : %s" % CODEC.name)
    print("voix     : %s" % DOSSIER_VOIX)
    _prives = _compter_textes_prives()
    if _prives:
        print("textes   : %s + %d texte(s) PRIVE(S) dans %s (hors Git)"
              % (FICHIER_TEXTES.name, _prives, FICHIER_TEXTES_PRIVES.name))
    print("adresse  : http://%s:%d   (fermer la fenetre ARRETE le moteur)"
          % (HOTE, PORT))
    print("reglages : %d coeurs | %d fils de codec | tranches de %d images | %s"
          % (COEURS, CODEC_FILS, FRAMES, LANGUE))
    print("demande  : moteur %s | variante carte %s | temperature %.2f"
          "  (repli processeur automatique)"
          % (MOTEUR_DEMANDE, VARIANTE_DEMANDEE, TEMPERATURE))
    print("tirage   : graine %d (%s)"
          % (GRAINE, "aleatoire" if GRAINE < 0 else "FIGEE"))
    print("contexte : %s"
          % ("ACTIF (fin de la phrase precedente, coupee au silence)"
             if CONTEXTE_ACTIF else "desactive (NIMM_QWEN_CONTEXTE=0)"))
    print("prechauffage des empreintes : %s" % ("oui" if PRECHAUFFE else "non"))
    print("")

    if not TALKER.exists() or not CODEC.exists():
        print("ARRET : il manque un modele dans %s" % MODELS)
        print("  attendu : %s" % TALKER.name)
        print("            %s" % CODEC.name)
        return 1

    if _moteur_deja_en_route():
        print("Un moteur repond deja sur le port %d : rien a faire." % PORT)
        print("(garde-fou : deux moteurs sur le meme port se partageraient les "
              "phrases, et chacun rechargerait les voix)")
        return 0

    threading.Thread(target=_charger_en_fond, daemon=True).start()

    try:
        service = ServiceQwentts((HOTE, PORT), Repondeur)
    except OSError as erreur:
        print("ARRET : impossible d'ouvrir le port %d : %s" % (PORT, erreur))
        return 1

    print("Service en ecoute. Cette fenetre EST le moteur.", flush=True)
    try:
        service.serve_forever()
    except KeyboardInterrupt:
        print("")
        print("Arret demande : le moteur s'arrete.")
    return 0


if __name__ == '__main__':
    sys.exit(main())

